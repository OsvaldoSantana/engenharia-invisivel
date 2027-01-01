"""O que a auditoria de 01/01/2027 achou e não pode voltar. Ver docs/AUDITORIA_2027-01-01.md."""
import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))
from ei.producao import estoque as E, homologacao as H, metricas as M, publicacao as P, registro  # noqa: E402

PROD = RAIZ / 'src/ei/producao'


def ler(p):
    return json.loads((RAIZ / p).read_text(encoding='utf-8'))


class TestVersaoDoEstoque(unittest.TestCase):
    def test_desenho_novo_de_um_video_nao_refaz_os_outros(self):
        antes = E.versao('ei-006-pilar-dentro-do-rio'); novo = PROD / 'rigor_999_teste.py'
        try:
            novo.write_text('X = 1\n', encoding='utf-8')
            self.assertEqual(E.versao('ei-006-pilar-dentro-do-rio'), antes)
        finally:
            novo.unlink(missing_ok=True)

    def test_todo_arquivo_comum_do_hash_participa_do_render(self):
        """Arquivo novo que não desenha precisa ir para FORA; senão, editá-lo refaz o estoque inteiro."""
        def importa(m):
            nos = [n for n in ast.walk(ast.parse((PROD / f'{m}.py').read_text(encoding='utf-8'))) if isinstance(n, ast.ImportFrom) and n.level == 1]
            return {x for n in nos for x in ([n.module.split('.')[0]] if n.module else [a.name for a in n.names]) if (PROD / f'{x}.py').exists()}
        vistos, fila = set(), ['montagem']
        while fila:
            m = fila.pop()
            if m not in vistos:
                vistos.add(m); fila += importa(m)
        opcionais = {'componentes', 'cetico', 'reciprocidade', 'vulnerabilidade', '__init__'}      # entram só no hash de quem usa
        sobra = [p.name for p in PROD.glob('*.py') if p.name not in E.FORA and p.stem not in vistos | opcionais and not p.stem.startswith(('cenas_', 'rigor'))]
        self.assertEqual(sobra, [])


class TestRegistrarNaMain(unittest.TestCase):
    def test_duas_execucoes_do_mesmo_video_nao_perdem_render(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)

            def git(*a, em=d):
                return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=em, check=True, capture_output=True, text=True).stdout
            git('init', '-q', '--bare', '-b', 'main', 'o.git'); git('clone', '-q', 'o.git', 'a'); a = d / 'a'; git('checkout', '-q', '-B', 'main', em=a)
            (a / 'dados').mkdir(); (a / 'dados/estoque.json').write_text(registro.texto({'ei-1': {'sha256': 'velho'}, 'ei-2': {'sha256': 'velho'}}))
            git('add', '.', em=a); git('commit', '-qm', '1', em=a); git('push', '-q', 'origin', 'main', em=a); git('clone', '-q', 'o.git', 'b')
            with mock.patch.object(registro, 'RAIZ', a):
                E.gravar_na_main({'ei-1': {'sha256': 'A'}, 'ei-2': {'sha256': 'A'}})
            with mock.patch.object(registro, 'RAIZ', d / 'b'):      # clone anterior à gravação de A
                E.gravar_na_main({'ei-1': {'sha256': 'B'}})
                E.gravar_na_main({})
            man = json.loads(git('show', 'main:dados/estoque.json', em=d / 'o.git'))
            self.assertEqual({k: v['sha256'] for k, v in man.items()}, {'ei-1': 'B', 'ei-2': 'A'})

    def test_homologado_na_main_nao_e_trocado(self):
        class Falsa:
            def json(self, c):
                return {'dados/estoque.json': {'ei-1': {'sha256': 'revisado'}}}.get(c, {})
            bytes = staticmethod(lambda c: None)
        with mock.patch.object(registro, 'transacao', lambda msg, muda: muda(Falsa())), mock.patch.object(H, 'motivos', lambda *a, **k: []):
            self.assertEqual(json.loads(E.gravar_na_main({'ei-1': {'sha256': 'novo'}})['dados/estoque.json'])['ei-1']['sha256'], 'revisado')


    def test_o_actions_manda_so_o_que_renderizou(self):
        self.assertIn('registrar --saida saida --na-main', (RAIZ / '.github/workflows/estoque.yml').read_text(encoding='utf-8'))
        i = ler('config/canal.json')['fila'][0]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(E.P, 'gravar'), mock.patch.object(E, 'gravar_na_main') as g:
            (Path(d) / i).mkdir(); (Path(d) / i / f'{i}.mp4').write_bytes(b'x')
            (Path(d) / i / 'relatorio.json').write_text(json.dumps({'aprovado': True, 'rascunho': False, 'qa': {}, 'medicoes': {}, 'duracao_s': 1, 'segundos_de_render': 1}))
            E.main(['registrar', '--saida', d]); g.assert_not_called()
            E.main(['registrar', '--saida', d, '--na-main']); self.assertEqual(list(g.call_args.args[0]), [i])


class TestNaoRepetir(unittest.TestCase):
    REG = {'videos': {}, 'plataformas': {'ei-1': {'youtube': {'id': 'x', 'url': 'https://youtu.be/x'}}}}
    AGORA = datetime(2027, 1, 1, 13, tzinfo=timezone.utc)

    def test_video_subido_a_mao_sai_da_fila_do_youtube(self):
        self.assertEqual(P.escolher(self.REG, ['ei-1', 'ei-2'], self.AGORA, 22), 'ei-2')
        self.assertEqual(P.candidatos({'fila': ['ei-1', 'ei-2'], 'publicacao': {'revisores_independentes': []}}, self.REG, {}, {})[0], ['ei-2'])

    def test_reserva_recusa_video_subido_a_mao(self):
        class Falsa:
            bytes = staticmethod(lambda c: None)
        with mock.patch.object(P, 'liberado', lambda m, i: ({'publicacao': {}}, self.REG, {})), mock.patch.object(registro, 'transacao', lambda msg, muda: muda(Falsa())):
            with self.assertRaisesRegex(P.Recusado, 'já está no registro'):
                P.reservar('ei-1', 'saida')

    def parecer(self, **k):
        sha = hashlib.sha256(b'mp4').hexdigest(); corpo = f'aprovado {sha}'.encode()
        return {'ei-3': {'revisor': 'r', 'produtor': 'p', 'em': '2026-12-31T12:00:00Z', 'parecer': 'dados/pareceres/ei-3.md', 'sha256': sha,
                         'parecer_sha256': hashlib.sha256(corpo).hexdigest(), 'itens': dict.fromkeys(H.ITENS, 'aprovado'), **k}}, sha, (lambda c: corpo)

    def motivos(self, homs, sha, ler, ep='ei-3', reg=None):
        return P.motivos_para_nao_postar(reg or self.REG, homs, ['r', 'P '], ep, 'instagram', sha, ler, self.AGORA)

    def test_so_posta_o_arquivo_homologado_e_uma_vez(self):
        homs, sha, ler_ = self.parecer()
        self.assertEqual(self.motivos(homs, sha, ler_), [])
        self.assertTrue(self.motivos(homs, hashlib.sha256(b'mp4 ').hexdigest(), ler_))      # um byte a mais
        self.assertTrue(self.motivos({}, sha, ler_))                                        # sem parecer
        ja = {'videos': {}, 'plataformas': {'ei-3': {'instagram': {'id': '1', 'url': 'u'}}}}
        self.assertEqual(self.motivos(homs, sha, ler_, reg=ja), ['já consta publicado em instagram'])

    def test_quem_produziu_nao_aprova(self):
        for k in ({'produtor': 'r'}, {'revisor': 'P ', 'produtor': 'p'}, {'produtor': ''}, {'produtor': 'R (tarefa de render)'}, {'produtor': 'r/a'},
                  {'produtor': 'r/a', 'sessao_revisor': 'r/a'}, {'produtor': 'r/a', 'sessao_revisor': 'x/b'}, {'produtor': 'r', 'sessao_revisor': 'r/b'}, {'produtor': 'r/a', 'sessao_revisor': 'r/B b'}):
            homs, sha, ler_ = self.parecer(**k)
            self.assertIn('produtor não informado ou igual ao revisor', self.motivos(homs, sha, ler_), k)
        homs, sha, ler_ = self.parecer(produtor='r/a', sessao_revisor='r/b')      # mesmo agente, tarefas separadas e nomeadas
        self.assertEqual(self.motivos(homs, sha, ler_), [])
        homs, sha, ler_ = self.parecer(em='2027-01-02T00:00:00Z'); del homs['ei-3']['produtor']
        self.assertIn('produtor não informado ou igual ao revisor', P.motivos_para_nao_postar(self.REG, homs, ['r'], 'ei-3', 'instagram', sha, ler_, self.AGORA + timedelta(days=2)))


class TestComandoPodePostar(unittest.TestCase):
    """Repositório de verdade: a resposta tem de vir do GitHub, e não da cópia local."""
    def rodar(self, no_ar_em=None, arquivo=b'mp4', revogada_em=None):
        homs, sha, _ = TestNaoRepetir.parecer(self); corpo = f'aprovado {sha}'
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); a = d / 'a'

            def git(*x, em=a):
                subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *x], cwd=em, check=True, capture_output=True)
            git('init', '-q', '--bare', '-b', 'main', 'o.git', em=d); git('clone', '-q', 'o.git', 'a', em=d); git('checkout', '-q', '-B', 'main')

            def grava(nome, texto):
                (a / nome).parent.mkdir(parents=True, exist_ok=True); (a / nome).write_text(texto)
            grava('dados/publicacoes.json', '{"videos": {}}'); grava('dados/homologacoes.json', json.dumps(homs)); grava('dados/pareceres/ei-3.md', corpo)
            grava('config/canal.json', '{"publicacao": {"revisores_independentes": ["r"]}}')
            git('add', '.'); git('commit', '-qm', '1'); git('push', '-q', 'origin', 'main')
            if no_ar_em:
                git('checkout', '-q', '-B', no_ar_em); grava('dados/publicacoes.json', '{"videos": {}, "plataformas": {"ei-3": {"instagram": {"id": "1", "url": "u"}}}}')
                git('commit', '-qam', '2'); git('push', '-q', 'origin', no_ar_em); git('checkout', '-q', 'main'); git('reset', '-q', '--hard', 'HEAD' if no_ar_em != 'main' else 'HEAD~1')
            if revogada_em:
                git('checkout', '-q', '-B', revogada_em); homs['ei-3']['revogada'] = True; grava('dados/homologacoes.json', json.dumps(homs))
                git('commit', '-qam', '3'); git('push', '-q', 'origin', revogada_em); git('checkout', '-q', 'main')
            (d / 'v.mp4').write_bytes(arquivo)
            with mock.patch.object(registro, 'RAIZ', a), self.assertRaises(SystemExit) as s, mock.patch('builtins.print'):
                P.main(['pode-postar', 'ei-3', '--plataforma', 'instagram', '--arquivo', str(d / 'v.mp4')])
            return s.exception.code

    def test_resposta(self):
        self.assertEqual(self.rodar(), 0)
        self.assertEqual(self.rodar(arquivo=b'outro'), 1)
        self.assertEqual(self.rodar(no_ar_em='main'), 1)                                  # cópia local atrasada
        self.assertEqual(self.rodar(no_ar_em='dados/postagem-ei-3-2027-01-01'), 1)        # postado e ainda fora da main
        self.assertEqual(self.rodar(revogada_em='dados/revoga-ei-3'), 1)


class TestPainel(unittest.TestCase):
    def reg(self, views, variante='lote5'):
        t = datetime(2026, 12, 27, tzinfo=timezone.utc)
        return {'plataformas': {f'ei-{90 - k}': {'instagram': {'publicado_em': (t + timedelta(hours=4 * k)).isoformat(), 'experimento': 'E7', 'variante': variante,
                                                              'observacoes': [{'views': v, 'idade_h': 24}]}} for k, v in enumerate(views)}}

    def texto(self, reg):
        return M.painel(reg, {}, datetime(2027, 1, 1, tzinfo=timezone.utc), [{'id': 'E7', 'amostra_minima': 2, 'variantes': [{'id': 'lote5', 'amostra_minima': 2}]}])

    def test_queda_aparece_e_oscilacao_nao(self):
        self.assertIn('**QUEDA:** mediana de 120', self.texto(self.reg([1400] * 10 + [120] * 5)))
        self.assertNotIn('QUEDA', self.texto(self.reg([1400, 140, 1300] * 5)))
        self.assertNotIn('QUEDA', self.texto(self.reg([1400] * 5 + [120] * 5)))      # poucos posts para comparar

    def test_etiqueta_fora_do_protocolo_e_dita(self):
        self.assertIn('Etiquetas fora do protocolo', self.texto(self.reg([1, 2], 'F2')))
        self.assertNotIn('Etiquetas fora do protocolo', self.texto(self.reg([1, 2])))

    def test_coleta_que_cai_no_meio_guarda_o_que_leu(self):
        reg = self.reg([1, 2, 3]); gravado = {}
        for k, pl in enumerate(reg['plataformas'].values()):
            pl['instagram']['id'] = str(k)

        def coletar(r, agora):
            r['lido'] = True
            raise M.ColetaParada('429')
        with mock.patch.object(P, 'ler', lambda *a: reg), mock.patch.object(P, 'gravar', lambda p, d: gravado.update(d)), mock.patch.object(M, 'coletar', coletar):
            with self.assertRaises(M.ColetaParada):
                M.main([])
        self.assertTrue(gravado['lido'])


class TestDadosReais(unittest.TestCase):
    """A suíte usava só dado inventado: homologação falsa e post repetido passavam."""
    # Postados até 31/12/2026 com arquivo diferente do revisado ou sem revisão. Lista fechada, por post: não crescer.
    FORA_DA_REGRA = {(ep, 'instagram') for ep in ('ei-002-caixa-dagua-laje', 'ei-006-pilar-dentro-do-rio', 'ei-007-tabua-deitada-ou-em-pe', 'ei-008-tampa-de-bueiro-redonda',
                         'ei-009-lago-ou-piscina-na-barragem', 'ei-022-descarga-ao-mesmo-tempo', 'ei-024-ponte-que-balancava', 'ei-025-predios-tortos-de-santos', 'ei-001-pum-mundial')} | {
                         (ep, pl) for ep in ('ei-003-ciclovia-tim-maia', 'ei-014-elefante-ou-salto-fino') for pl in ('instagram', 'facebook', 'tiktok', 'youtube')}

    def test_cada_post_e_unico_e_a_fila_nao_repete(self):
        posts = [(pl, e['id'], e['url']) for ep in ler('dados/publicacoes.json')['plataformas'].values() for pl, e in ep.items()]
        self.assertEqual(len({p[:2] for p in posts}), len(posts)); self.assertEqual(len({p[2] for p in posts}), len(posts))
        fila = ler('config/canal.json')['fila']; self.assertEqual(len(set(fila)), len(fila))

    def test_todo_post_usou_um_arquivo_com_parecer(self):
        """Vale qualquer parecer do próprio episódio: homologar outra versão depois não condena o post antigo."""
        for ep, pls in ler('dados/publicacoes.json')['plataformas'].items():
            pareceres = ''.join(p.read_text(encoding='utf-8') for p in (RAIZ / 'dados/pareceres').glob(f'{ep}*.md'))
            for pl, e in pls.items():
                if (ep, pl) not in self.FORA_DA_REGRA:
                    self.assertTrue(e['mp4_sha256'] and e['mp4_sha256'] in pareceres, f'{ep} em {pl}')

    def test_etiqueta_do_post_e_a_do_experimento(self):
        reg = ler('dados/publicacoes.json')['plataformas']; exps = ler('dados/experimentos.json')['experimentos']
        self.assertEqual(M.etiquetas_erradas({'plataformas': reg}, exps), [])
        for x in exps:
            for q in x.get('posts', []):
                self.assertIn((x['id'], q['variante']), M._etiquetas(reg[q['episodio']][q['plataforma']]), q['episodio'])


if __name__ == '__main__':
    unittest.main()
