"""Corridas de verdade, em repositório Git local: o que sobe é o MP4 homologado, e mudança na main cancela o envio."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

try:
    from ei.producao import estoque as E, homologacao as Hm, publicacao as P, youtube as Y
    TEM = True
except ImportError:
    TEM = False
RAIZ = Path(__file__).resolve().parents[1]
ID = 'ei-006-pilar-dentro-do-rio'
ITENS = {'fatos': 'aprovado', 'audiovisual': 'aprovado', 'direitos': 'aprovado'}


def git(em, *a, ok=True):
    amb = {**os.environ, 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}
    return subprocess.run(['git', *a], cwd=em, env=amb, check=ok, capture_output=True, text=True)


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestCorrida(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = d = Path(t.name)
        git(d, 'init', '-q', '--bare', '-b', 'main', 'o.git'); git(d, 'clone', '-q', 'o.git', 'outro'); o = self.outro = d / 'outro'
        git(o, 'checkout', '-q', '-B', 'main')
        for p in ('config', 'dados', 'roteiros', 'scripts'):
            (o / p).mkdir()
        shutil.copy(RAIZ / 'roteiros' / f'{ID}.json', o / 'roteiros'); shutil.copy(RAIZ / 'scripts/gravar_dados.sh', o / 'scripts')
        self.saida = d / 'saida'; (self.saida / ID).mkdir(parents=True); self.mp4 = self.saida / ID / f'{ID}.mp4'; self.mp4.write_bytes(b'video homologado')
        P.gravar(self.saida / ID / 'relatorio.json', {'id': ID, 'aprovado': True, 'rascunho': False, 'duracao_s': 79, 'segundos_de_render': 1, 'linha_do_tempo': []})
        cfg = json.loads(P.CONFIG.read_text(encoding='utf-8')); cfg['fila'] = [ID]; cfg['publicacao']['ligada'] = True
        h = {'sha256': P.sha(self.mp4), 'relatorio_sha256': P.sha(self.saida / ID / 'relatorio.json'), 'roteiro_sha256': P.sha(o / 'roteiros' / f'{ID}.json')}
        self.hom = {**h, 'revisor': 'dot', 'em': '2026-12-26T12:00:00Z', 'parecer_sha256': 'a' * 64, 'itens': ITENS}
        for nome, x in (('config/canal.json', cfg), ('dados/publicacoes.json', {'canal_id': 'C', 'videos': {}}),
                        ('dados/homologacoes.json', {ID: self.hom}), ('dados/estoque.json', {ID: {**h, 'aprovado': True, 'execucao': '7', 'artefato': 'estoque-7'}})):
            P.gravar(o / nome, x)
        git(o, 'add', '.'); git(o, 'commit', '-qm', '1'); git(o, 'push', '-q', 'origin', 'main')
        git(d, 'clone', '-q', '--depth', '1', f'file://{d}/o.git', 'job'); j = self.job = d / 'job'
        self.envio = mock.Mock(return_value='vid')
        for alvo, nomes in ((P, {'RAIZ': j, 'CONFIG': j / 'config/canal.json', 'REGISTRO': j / 'dados/publicacoes.json', 'FICHAS': j / 'dados/fichas',
                                 'MANIFESTO': j / 'dados/estoque.json', 'HOMOLOGACOES': j / 'dados/homologacoes.json'}),
                            (Y, {'token': lambda: 't', 'conferir_canal': lambda *a, **k: {'id': 'C'}, 'enviar_video': self.envio})):
            m = mock.patch.multiple(alvo, **nomes); m.start(); self.addCleanup(m.stop)
        self.tentativa('1')

    def tentativa(self, n):
        m = mock.patch.dict(os.environ, {'GITHUB_RUN_ID': '99', 'GITHUB_RUN_ATTEMPT': n}); m.start(); self.addCleanup(m.stop)

    def rodar(self, *a):
        with contextlib.redirect_stdout(io.StringIO()):
            P.main([*a, '--saida', str(self.saida)])

    def gravar(self, *a):
        return subprocess.run(['bash', 'scripts/gravar_dados.sh', *a], cwd=self.job, capture_output=True, text=True)

    def reservar(self):
        self.rodar('reservar', ID); r = self.gravar('--exato', 'reserva'); self.assertEqual(r.returncode, 0, r.stderr)

    def na_main(self, arquivo, muda):
        git(self.outro, 'pull', '-q', '--rebase', 'origin', 'main'); p = self.outro / arquivo; x = json.loads(p.read_text(encoding='utf-8')); muda(x); P.gravar(p, x)
        git(self.outro, 'commit', '-qam', 'muda'); git(self.outro, 'push', '-q', 'origin', 'main')

    def recusa(self):
        with self.assertRaises(P.Recusado) as e:
            self.rodar('enviar', ID)
        self.envio.assert_not_called(); self.assertNotIn(ID, P.ler(P.REGISTRO)['videos'])
        return str(e.exception)

    def test_caminho_certo_envia_uma_vez_e_grava_recibo(self):
        self.reservar(); self.rodar('enviar', ID); self.assertEqual(self.gravar('recibo').returncode, 0)
        self.assertEqual(self.envio.call_args.kwargs['sha256'], self.hom['sha256'])
        with self.assertRaises(SystemExit):
            self.rodar('enviar', ID)
        self.assertEqual(self.envio.call_count, 1)
        reg = json.loads(git(self.d / 'o.git', 'show', 'main:dados/publicacoes.json').stdout); self.assertEqual(reg['videos'][ID]['video_id'], 'vid')

    def test_main_andou_antes_da_reserva_nao_troca_nada_no_disco(self):
        self.na_main('config/canal.json', lambda x: x['publicacao'].update(ligada=False))
        self.rodar('reservar', ID); r = self.gravar('--exato', 'reserva')
        self.assertNotEqual(r.returncode, 0); self.assertTrue(P.ler(P.CONFIG)['publicacao']['ligada'])
        with self.assertRaises(SystemExit):
            self.rodar('enviar', ID)
        self.envio.assert_not_called()

    def test_mudanca_na_main_depois_da_reserva_cancela(self):
        casos = {'desligada': ('config/canal.json', lambda x: x['publicacao'].update(ligada=False)),
                 'revogada': ('dados/homologacoes.json', lambda x: x[ID].update(revogada=True)),
                 'homologação': ('dados/homologacoes.json', lambda x: x.clear()),
                 'roteiro mudou': (f'roteiros/{ID}.json', lambda x: x.update(titulo='Outro')),
                 'fila': ('config/canal.json', lambda x: x['fila'].clear()),
                 'canal mudou': ('dados/publicacoes.json', lambda x: x.update(canal_id='OUTRO'))}
        for motivo, (arq, muda) in casos.items():
            with self.subTest(motivo):
                self.setUp(); self.reservar(); self.na_main(arq, muda); self.assertIn(motivo, self.recusa())
                if arq != 'dados/publicacoes.json':      # conflito no próprio registro fica vermelho e segue travado
                    self.assertEqual(self.gravar('libera').returncode, 0)

    def test_arquivo_trocado_depois_da_reserva_cancela(self):
        self.reservar(); self.mp4.write_bytes(b'outro video'); self.assertIn('sha256 em disco', self.recusa())

    def test_reexecucao_e_envio_direto_nao_enviam(self):
        with self.assertRaises(SystemExit):
            self.rodar('enviar', ID)
        self.reservar(); self.tentativa('2')
        with self.assertRaises(SystemExit):
            self.rodar('enviar', ID)
        self.envio.assert_not_called()

    def test_tempo_esgotado_trava_e_nao_reenvia(self):
        self.reservar(); self.envio.side_effect = TimeoutError('caiu')
        with self.assertRaises(TimeoutError):
            self.rodar('enviar', ID)
        self.assertTrue(P.ler(P.REGISTRO)['videos'][ID]['tentado'])
        with self.assertRaises(SystemExit):
            self.rodar('enviar', ID)
        self.assertEqual(self.envio.call_count, 1); self.assertEqual(P.conciliar(P.ler(P.REGISTRO), []), [ID])

    def test_horario_vencido_cancela(self):
        self.reservar(); reg = P.ler(P.REGISTRO); reg['videos'][ID]['publicar_em'] = P.iso(datetime.now(timezone.utc) - timedelta(hours=1)); P.gravar(P.REGISTRO, reg)
        self.assertIn('horário', self.recusa())

    def test_reservar_sem_homologacao_e_barrado(self):
        P.gravar(P.HOMOLOGACOES, {})
        with self.assertRaises(P.Recusado):
            self.rodar('reservar', ID)


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestHomologacaoVideo(unittest.TestCase):
    M = {'aprovado': True, 'sha256': '1' * 64, 'roteiro_sha256': '2' * 64, 'relatorio_sha256': '3' * 64}
    H = {**{k: v for k, v in M.items() if k != 'aprovado'}, 'revisor': 'dot', 'em': '2026-12-26T12:00:00Z', 'parecer_sha256': '4' * 64, 'itens': ITENS}

    def test_cada_falha_reprova(self):
        self.assertEqual(Hm.motivos(self.H, self.M, ['dot']), [])
        for k, v in {'revisor': Hm.PRODUTOR, 'em': None, 'parecer_sha256': 'x', 'itens': {}, 'sha256': '9' * 64, 'revogada': None, 'roteiro_sha256': 5}.items():
            self.assertTrue(Hm.motivos({**self.H, k: v}, self.M, ['dot', Hm.PRODUTOR]), k)
        self.assertTrue(Hm.motivos(None, self.M, ['dot'])); self.assertTrue(Hm.motivos(self.H, {**self.M, 'aprovado': 1}, ['dot']))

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
        m = {**self.M, 'versao': 'velha', 'roteiro_sha256': P.sha(P.RAIZ / 'roteiros' / f'{ID}.json')}; h = {**self.H, 'roteiro_sha256': m['roteiro_sha256']}
        agora = datetime.now(timezone.utc)
        s = lambda m, h: E.situacao([ID], {'videos': {}}, {ID: m}, homs=h, revisores=['dot'], agora=agora)
        self.assertEqual(s({**m, 'versao': E.versao(ID)}, {})['prontos'], [])
        self.assertEqual(s({**m, 'em': P.iso(agora)}, {})['renderizar'], [ID])
        self.assertEqual(s({**m, 'em': P.iso(agora)}, {ID: h})['homologados'], [ID])


if __name__ == '__main__':
    unittest.main()
