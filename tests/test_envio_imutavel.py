"""Corridas de verdade, em repositório Git local: o que sobe é o MP4 homologado, e mudança na main cancela o envio."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

try:
    from ei.producao import estoque as E, homologacao as Hm, publicacao as P, registro as R, youtube as Y
    TEM = True
except ImportError:
    TEM = False
RAIZ = Path(__file__).resolve().parents[1]
ID = 'ei-006-pilar-dentro-do-rio'
ITENS = {'fatos': 'aprovado', 'audiovisual': 'aprovado', 'direitos': 'aprovado'}
REG = 'dados/publicacoes.json'


def git(em, *a, ok=True):
    amb = {**os.environ, 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}
    return subprocess.run(['git', *a], cwd=em, env=amb, check=ok, capture_output=True, text=True)


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestCorrida(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = d = Path(t.name)
        git(d, 'init', '-q', '--bare', '-b', 'main', 'o.git'); git(d, 'clone', '-q', 'o.git', 'outro'); o = self.outro = d / 'outro'
        git(o, 'checkout', '-q', '-B', 'main')
        for p in ('config', 'dados', 'dados/pareceres', 'roteiros'):
            (o / p).mkdir()
        shutil.copy(RAIZ / 'roteiros' / f'{ID}.json', o / 'roteiros')
        self.saida = d / 'saida'; (self.saida / ID).mkdir(parents=True); self.mp4 = self.saida / ID / f'{ID}.mp4'; self.mp4.write_bytes(b'video homologado')
        P.gravar(self.saida / ID / 'relatorio.json', {'id': ID, 'aprovado': True, 'rascunho': False, 'duracao_s': 79, 'segundos_de_render': 1, 'linha_do_tempo': []})
        cfg = json.loads(P.CONFIG.read_text(encoding='utf-8')); cfg['fila'] = [ID]; cfg['publicacao']['ligada'] = True; cfg['publicacao'].pop('bloqueio', None)
        h = {'sha256': P.sha(self.mp4), 'relatorio_sha256': P.sha(self.saida / ID / 'relatorio.json'), 'roteiro_sha256': P.sha(o / 'roteiros' / f'{ID}.json')}
        agora = datetime.now(timezone.utc); parecer = o / f'dados/pareceres/{ID}.md'; parecer.write_text(f"MP4 {h['sha256']}: aprovado")
        self.hom = {**h, 'revisor': 'dot', 'produtor': 'claude-gestor', 'em': P.iso(agora), 'parecer': f'dados/pareceres/{ID}.md', 'parecer_sha256': P.sha(parecer), 'itens': ITENS}
        for nome, x in (('config/canal.json', cfg), ('dados/publicacoes.json', {'canal_id': 'C', 'videos': {}}),
                        ('dados/homologacoes.json', {ID: self.hom}), ('dados/estoque.json', {ID: {**h, 'aprovado': True, 'em': P.iso(agora - timedelta(hours=1)), 'execucao': '7', 'artefato': 'estoque-7'}})):
            P.gravar(o / nome, x)
        git(o, 'add', '.'); git(o, 'commit', '-qm', '1'); git(o, 'push', '-q', 'origin', 'main')
        git(d, 'clone', '-q', '--depth', '1', f'file://{d}/o.git', 'job'); j = self.job = d / 'job'
        self.envio = mock.Mock(return_value='vid')
        for alvo, nomes in ((R, {'RAIZ': j}), (P, {'RAIZ': j, 'CONFIG': j / 'config/canal.json', 'REGISTRO': j / 'dados/publicacoes.json', 'FICHAS': j / 'dados/fichas',
                                 'MANIFESTO': j / 'dados/estoque.json', 'HOMOLOGACOES': j / 'dados/homologacoes.json'}),
                            (Y, {'token': lambda: 't', 'conferir_canal': lambda *a, **k: {'id': 'C'}, 'enviar_video': self.envio})):
            m = mock.patch.multiple(alvo, **nomes); m.start(); self.addCleanup(m.stop)
        self.tentativa('1')

    def tentativa(self, n):
        m = mock.patch.dict(os.environ, {'GITHUB_RUN_ID': '99', 'GITHUB_RUN_ATTEMPT': n}); m.start(); self.addCleanup(m.stop)

    def rodar(self, *a):
        with contextlib.redirect_stdout(io.StringIO()):
            P.main([*a, '--saida', str(self.saida)])

    def reservar(self):
        self.rodar('reservar', ID); self.assertNotIn('tentativa', self.reg()[ID])

    def reg(self):
        return json.loads(git(self.d / 'o.git', 'show', f'main:{REG}').stdout)['videos']

    def na_main(self, arquivo, muda):
        git(self.outro, 'pull', '-q', '--rebase', 'origin', 'main'); p = self.outro / arquivo; x = json.loads(p.read_text(encoding='utf-8')); muda(x); P.gravar(p, x)
        git(self.outro, 'commit', '-qam', 'muda'); git(self.outro, 'push', '-q', 'origin', 'main')

    def recusa(self, acao='enviar'):
        with self.assertRaises(P.Recusado) as e:
            self.rodar(acao, ID)
        self.envio.assert_not_called(); self.assertNotIn(ID, self.reg())
        return str(e.exception)

    def test_caminho_certo_envia_uma_vez_e_grava_recibo(self):
        self.reservar(); self.rodar('enviar', ID); self.assertEqual(self.envio.call_args.kwargs['sha256'], self.hom['sha256'])
        with self.assertRaises(SystemExit):
            self.rodar('enviar', ID)
        self.assertEqual(self.envio.call_count, 1); self.assertEqual((self.reg()[ID]['estado'], self.reg()[ID]['video_id']), ('enviado', 'vid'))
        self.assertIn('vid', git(self.d / 'o.git', 'show', f'main:dados/fichas/{ID}.json').stdout)
        self.assertEqual(git(self.job, 'status', '--porcelain').stdout, '')      # o diretório de trabalho não muda

    def test_dois_processos_da_mesma_execucao_so_um_envia(self):
        """Contraprova do QA (26/12): mesma RUN_ID e tentativa, os dois conferem a mesma reserva antes do push."""
        for rodada in range(5):
            with self.subTest(rodada):
                self.setUp(); self.reservar(); juntos = threading.Barrier(2); real = P.liberado; vez = threading.local()

                def liberado(m, i):
                    r = real(m, i)
                    if not getattr(vez, 'foi', False):
                        vez.foi = True; juntos.wait(timeout=30)
                    return r

                def tentar(_):
                    try:
                        P.enviar(ID, self.saida); return 'ok'
                    except (P.Recusado, SystemExit) as e:
                        return type(e).__name__
                with mock.patch.object(P, 'liberado', liberado), contextlib.redirect_stdout(io.StringIO()), ThreadPoolExecutor(2) as ex:
                    r = sorted(ex.map(tentar, range(2)))
                self.assertEqual(r, ['Recusado', 'ok']); self.assertEqual(self.envio.call_count, 1); self.assertEqual(self.reg()[ID]['video_id'], 'vid')

    def test_morte_antes_da_reivindicacao_nao_envia_e_solta_depois(self):
        self.reservar()
        with mock.patch.object(P, 'reivindicar', side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.rodar('enviar', ID)
        self.envio.assert_not_called(); reg = {'videos': self.reg()}; self.assertNotIn('tentativa', reg['videos'][ID])
        agora = datetime.now(timezone.utc); P.soltar_velhas(reg, agora); self.assertIn(ID, reg['videos'])
        P.soltar_velhas(reg, agora + timedelta(hours=3)); self.assertNotIn(ID, reg['videos'])

    def test_morte_ou_queda_depois_da_reivindicacao_fica_incerto(self):
        for erro in (KeyboardInterrupt, TimeoutError, RuntimeError):
            with self.subTest(erro):
                self.setUp(); self.reservar(); self.envio.side_effect = erro
                with self.assertRaises(erro):
                    self.rodar('enviar', ID)
                e = self.reg()[ID]; self.assertIn('tentativa', e); self.assertEqual(P.situacao(e, datetime.now(timezone.utc)), 'INCERTO')
                reg = {'videos': self.reg()}; P.soltar_velhas(reg, datetime.now(timezone.utc) + timedelta(days=9)); self.assertEqual(P.conciliar(reg, []), [ID])
                with self.assertRaises(SystemExit):
                    self.rodar('enviar', ID)
                self.assertEqual(self.envio.call_count, 1)

    def test_leitura_da_main_nao_mexe_em_referencia_comum(self):
        """Causa da falha do QA R02: o fetch também atualizava refs/remotes/origin/main, disputada entre processos."""
        self.na_main('dados/estoque.json', lambda x: x.update(outro={})); ref = lambda: git(self.job, 'rev-parse', 'refs/remotes/origin/main').stdout
        antes = ref(); nova = R.Main().sha; self.assertEqual(ref(), antes); self.assertNotEqual(nova, antes.strip())
        self.assertEqual(git(self.job, 'for-each-ref', 'refs/ei').stdout, '')

    def test_fetch_com_trava_passageira_tenta_de_novo_e_falha_fixa_aparece(self):
        real = R._git; vezes = []

        def git_(*a, **k):
            if a[0] == 'fetch':
                vezes.append(1)
                if len(vezes) <= ate:
                    raise subprocess.CalledProcessError(1, a, stderr=b"error: cannot lock ref")
            return real(*a, **k)
        with mock.patch.object(R, '_git', git_), mock.patch.object(R, 'PAUSA', 0):
            ate = 2; self.assertTrue(R.Main().sha); vezes.clear(); ate = 99
            with self.assertRaises(subprocess.CalledProcessError):
                R.Main()

    def test_falha_ao_soltar_nao_esconde_o_motivo(self):
        self.reservar(); self.mp4.write_bytes(b'outro'); log = io.StringIO()
        with mock.patch.object(P, 'soltar', side_effect=RuntimeError('trava')), contextlib.redirect_stdout(log), self.assertRaises(P.Recusado) as e:
            P.enviar(ID, self.saida)
        self.assertIn('sha256 em disco', str(e.exception)); self.assertIn('RuntimeError', log.getvalue()); self.envio.assert_not_called()

    def test_revogacao_depois_da_reivindicacao_e_antes_do_primeiro_byte_cancela(self):
        real = P.reivindicar
        for arq, muda in (('config/canal.json', lambda x: x['publicacao'].update(ligada=False)), ('dados/homologacoes.json', lambda x: x[ID].update(revogada=True)),
                          ('config/canal.json', lambda x: x['publicacao'].update(hora_utc=1))):
            self.setUp(); self.reservar()

            def reivindica(*a):
                real(*a); self.na_main(arq, muda)
            with mock.patch.object(P, 'reivindicar', reivindica):
                self.recusa()

    def registro_muda(self, muda):
        R.transacao('conciliação concorrente', lambda m: (lambda reg: (muda(reg['videos'][ID]), {REG: R.texto(reg)})[1])(m.json(REG)))

    def test_registro_conciliado_entre_a_reivindicacao_e_o_envio_nao_e_atropelado(self):
        """Contraprova do QA R03: outra rotina acha o vídeo no canal depois da reivindicação."""
        real = P.reivindicar
        for nome, muda in {'recibo': lambda e: e.update(estado='enviado', video_id='EXISTENTE'), 'só o ID': lambda e: e.update(video_id='EXISTENTE'),
                           'outra tentativa': lambda e: e.update(tentativa='outra'), 'horário': lambda e: e.update(publicar_em='2099-01-01T22:00:00Z')}.items():
            with self.subTest(nome):
                self.setUp(); self.reservar()

                def reivindica(*a):
                    real(*a); self.registro_muda(muda)
                with mock.patch.object(P, 'reivindicar', reivindica), self.assertRaises(P.Recusado):
                    self.rodar('enviar', ID)
                self.envio.assert_not_called(); antes = self.reg()[ID]; muda(copia := dict(antes)); self.assertEqual(copia, antes)      # ficou como a outra rotina deixou

    def test_recibo_nao_sobrescreve_id_que_ja_existe(self):
        self.reservar()

        def envia(*a, **k):
            self.registro_muda(lambda e: e.update(estado='enviado', video_id='EXISTENTE')); return 'NOVO'
        self.envio.side_effect = envia
        with self.assertRaises(P.ReciboDivergente):
            self.rodar('enviar', ID)
        reg = json.loads(git(self.d / 'o.git', 'show', f'main:{REG}').stdout); self.assertEqual(reg['videos'][ID]['video_id'], 'EXISTENTE')
        self.assertEqual([(d['id'], d['video_id']) for d in reg['divergencias']], [(ID, 'NOVO')])      # o segundo ID não se perde
        self.na_main(REG, lambda x: x['videos'].clear())
        with self.assertRaises(P.Recusado) as e:      # com divergência aberta, nada mais sai
            self.rodar('reservar', ID)
        self.assertIn('divergência', str(e.exception))

    def test_conciliacao_com_o_mesmo_id_fecha_o_recibo(self):
        self.reservar()

        def envia(*a, **k):
            self.registro_muda(lambda e: e.update(estado='enviado', video_id='vid')); return 'vid'
        self.envio.side_effect = envia; self.rodar('enviar', ID)
        self.assertEqual(self.reg()[ID]['video_id'], 'vid'); self.assertIn('vid', git(self.d / 'o.git', 'show', f'main:dados/fichas/{ID}.json').stdout)

    def test_recusa_do_youtube_nao_apaga_recibo_de_outra_rotina(self):
        self.reservar()

        def envia(*a, **k):
            self.registro_muda(lambda e: e.update(estado='enviado', video_id='EXISTENTE')); raise Y.EnvioRecusado('400')
        self.envio.side_effect = envia
        with self.assertRaises(Y.EnvioRecusado):
            self.rodar('enviar', ID)
        self.assertEqual(self.reg()[ID]['video_id'], 'EXISTENTE')

    def test_bloqueio_explicito_vale_mais_que_ligada(self):
        self.na_main('config/canal.json', lambda x: x['publicacao'].update(bloqueio='QA pendente')); self.assertIn('desligada', self.recusa('reservar'))

    def test_recusa_certa_do_youtube_solta_a_vaga(self):
        self.reservar(); self.envio.side_effect = Y.EnvioRecusado('400')
        with self.assertRaises(Y.EnvioRecusado):
            self.rodar('enviar', ID)
        self.assertNotIn(ID, self.reg())

    def test_resposta_perdida_do_push_nao_duplica(self):
        self.reservar(); real = R._git; perdeu = []

        def git_(*a, **k):
            r = real(*a, **k)
            if a[0] == 'push' and not perdeu:
                perdeu.append(1); r.returncode = 1      # o push entrou, a resposta não chegou
            return r
        with mock.patch.object(R, '_git', git_):
            self.rodar('enviar', ID)
        self.assertEqual(self.envio.call_count, 1); self.assertEqual(self.reg()[ID]['video_id'], 'vid')

    def test_main_anda_com_outra_coisa_e_o_envio_segue(self):
        self.reservar(); real = P.liberado; foi = []

        def liberado(m, i):
            r = real(m, i)
            if not foi:
                foi.append(1); self.na_main('dados/estoque.json', lambda x: x.update(outro={'aprovado': False}))
            return r
        with mock.patch.object(P, 'liberado', liberado):
            self.rodar('enviar', ID)
        self.assertEqual(self.envio.call_count, 1)

    def test_mudanca_na_main_cancela_antes_e_depois_da_reserva(self):
        casos = {'desligada': ('config/canal.json', lambda x: x['publicacao'].update(ligada=False)),
                 'fila': ('config/canal.json', lambda x: x['fila'].clear()),
                 'revogada': ('dados/homologacoes.json', lambda x: x[ID].update(revogada=True)),
                 'homologação': ('dados/homologacoes.json', lambda x: x.clear()),
                 'roteiro': (f'roteiros/{ID}.json', lambda x: x.update(titulo='Outro')),
                 'vencido': ('dados/estoque.json', lambda x: x[ID].pop('em'))}
        for motivo, (arq, muda) in casos.items():
            for acao in ('reservar', 'enviar'):
                with self.subTest(motivo=motivo, acao=acao):
                    self.setUp()
                    if acao == 'enviar':
                        self.reservar()
                    self.na_main(arq, muda); self.assertIn(motivo, self.recusa(acao))

    def test_aprovacao_horario_e_canal_ficam_presos_a_reserva(self):
        for arq, muda in (('config/canal.json', lambda x: x['publicacao'].update(hora_utc=1)), ('config/canal.json', lambda x: x['publicacao'].update(aprovacao='outra')),
                          ('config/canal.json', lambda x: x['publicacao'].update(por_dia=2)), (REG, lambda x: x.update(canal_id='OUTRO')),
                          ('dados/homologacoes.json', lambda x: x[ID].update(em=P.iso(datetime.now(timezone.utc)), nota='x'))):
            self.setUp(); self.reservar(); self.na_main(arq, muda); self.assertIn('depois da reserva', self.recusa())

    def test_parecer_precisa_existir_e_citar_o_mp4(self):
        for corpo in (None, b'outro texto'):
            self.setUp(); p = self.outro / f'dados/pareceres/{ID}.md'
            p.unlink() if corpo is None else p.write_bytes(corpo)
            git(self.outro, 'add', '-A'); git(self.outro, 'commit', '-qm', 'parecer'); self.na_main('dados/homologacoes.json', lambda x: x[ID].update(parecer_sha256=P.sha(corpo or b'')))
            self.assertIn('parecer', self.recusa('reservar'))

    def test_arquivo_trocado_depois_da_reserva_cancela(self):
        self.reservar(); self.mp4.write_bytes(b'outro video'); self.assertIn('sha256 em disco', self.recusa())

    def test_reexecucao_e_envio_direto_nao_enviam(self):
        with self.assertRaises(SystemExit):
            self.rodar('enviar', ID)
        self.reservar(); self.tentativa('2')
        with self.assertRaises(SystemExit):
            self.rodar('enviar', ID)
        self.envio.assert_not_called()

    def test_horario_vencido_cancela(self):
        self.reservar(); self.na_main(REG, lambda x: x['videos'][ID].update(publicar_em=P.iso(datetime.now(timezone.utc) - timedelta(hours=1))))
        self.assertIn('horário', self.recusa())


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestHomologacaoVideo(unittest.TestCase):
    X = {k: P.sha(k.encode()) for k in ('sha256', 'roteiro_sha256', 'relatorio_sha256')} if TEM else {}
    M = {**X, 'aprovado': True, 'em': '2026-12-26T05:00:00Z', 'execucao': '7', 'artefato': 'estoque-7'}
    CORPO = f"MP4 {X.get('sha256')}".encode()
    H = {**X, 'revisor': 'dot', 'em': '2026-12-26T12:00:00Z', 'parecer': 'dados/pareceres/a.md', 'parecer_sha256': P.sha(CORPO) if TEM else '', 'itens': ITENS}
    AGORA = datetime(2026, 12, 27, tzinfo=timezone.utc)

    def motivos(self, h, m=None, agora=None):
        return Hm.motivos(h, self.M if m is None else m, ['dot', Hm.PRODUTOR], lambda p: self.CORPO, agora or self.AGORA)

    def test_cada_falha_reprova(self):
        self.assertEqual(self.motivos(self.H), [])
        for k, v in {'revisor': Hm.PRODUTOR, 'em': '2026-12-26T04:00:00Z', 'parecer_sha256': 'a' * 64, 'itens': [], 'sha256': '9' * 64, 'revogada': None,
                     'roteiro_sha256': 5, 'parecer': '../../etc/passwd'}.items():
            self.assertTrue(self.motivos({**self.H, k: v}), k)
        for k in ('em', 'execucao', 'artefato', 'aprovado'):
            self.assertTrue(self.motivos(self.H, {**self.M, k: None}), k)
        self.assertTrue(self.motivos(None)); self.assertTrue(self.motivos(self.H, agora=self.AGORA + timedelta(days=81)))
        self.assertTrue(Hm.motivos(self.H, self.M, ['dot'], None, self.AGORA))

    def test_video_de_outro_canal_para_tudo_e_privado_depois_de_publico_aparece(self):
        v = {'id': 'v', 'snippet': {'title': 'T', 'tags': ['ei-003-x'], 'channelId': 'C', 'publishedAt': 'x'}, 'status': {'privacyStatus': 'public'}}
        r = {'videos': {'ei-003-x': {'estado': 'enviado', 'video_id': 'v', 'publicar_em': '2026-12-26T22:00:00Z'}}}
        with self.assertRaises(P.ReciboDivergente):
            P.conciliar(r, [v], {}, 'OUTRO')
        P.conciliar(r, [v], {}, 'C'); self.assertEqual(P.situacao(r['videos']['ei-003-x'], self.AGORA), 'PUBLICADO')
        v['status']['privacyStatus'] = 'private'; P.conciliar(r, [v], {}, 'C'); e = r['videos']['ei-003-x']
        self.assertEqual(P.situacao(e, self.AGORA), 'SAIU_DO_AR'); self.assertEqual(e['publico_em'], 'x')

    def test_credencial_unica_entra_inteira_ou_nao_entra(self):
        tres = {k: 'x' for k in Y.CHAVES}
        self.assertTrue(Y.configurado({'YT_OAUTH': '\ufeff' + json.dumps(tres) + '\r\n'})); self.assertTrue(Y.configurado(tres))
        self.assertFalse(Y.configurado({**tres, 'YT_OAUTH': '{"YT_CLIENT_ID": "x"}'})); self.assertFalse(Y.configurado({**tres, 'YT_OAUTH': 'lixo'}))
        self.assertFalse(Y.configurado({'YT_CLIENT_ID': 'x', 'YT_CLIENT_SECRET': 'y'}))

    def test_script_do_windows_nao_apaga_segredo(self):
        s = (RAIZ / 'scripts/autorizar_youtube.ps1').read_text(encoding='utf-8')
        self.assertNotIn('secret delete', s); self.assertEqual(s.count('gh secret set'), 1)

    def test_recibo_manual_exige_titulo_e_etiqueta_coerentes(self):
        def v(titulo, tags=()):
            return [{'id': 'v', 'snippet': {'title': titulo, 'tags': list(tags), 'publishedAt': 'x'}, 'status': {'privacyStatus': 'public'}}]
        def reg():
            return {'videos': {'ei-003-x': {'estado': 'enviado', 'video_id': 'v', 'publicar_em': '2026-12-26T22:00:00Z'}}}
        r = reg(); P.conciliar(r, v('Certo'), {'ei-003-x': 'certo'}); self.assertIn('publico_em', r['videos']['ei-003-x'])
        r = reg(); P.conciliar(r, v('Outro'), {'ei-003-x': 'certo'}); self.assertNotIn('publico_em', r['videos']['ei-003-x'])
        with self.assertRaises(P.ReciboDivergente):
            P.conciliar(reg(), v('Certo', ['ei-009-y']), {'ei-003-x': 'certo'})

    def test_pronto_exige_data_e_homologado_fica_congelado(self):
        m = {**self.M, 'versao': 'velha', 'em': None, 'roteiro_sha256': P.sha(P.RAIZ / 'roteiros' / f'{ID}.json')}; h = {**self.H, 'roteiro_sha256': m['roteiro_sha256']}
        agora = self.AGORA
        s = lambda m, h: E.situacao([ID], {'videos': {}}, {ID: m}, homs=h, revisores=['dot'], agora=agora, ler_parecer=lambda p: self.CORPO)
        self.assertEqual(s({**m, 'versao': E.versao(ID)}, {})['prontos'], [])
        self.assertEqual(s({**m, 'em': '2026-12-26T05:00:00Z'}, {})['renderizar'], [ID])
        self.assertEqual(s({**m, 'em': '2026-12-26T05:00:00Z'}, {ID: h})['homologados'], [ID])


if __name__ == '__main__':
    unittest.main()
