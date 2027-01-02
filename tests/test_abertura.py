"""Abertura limpa, estilos no painel e fila do E11 (docs/DESEMPENHO_2027-01-01.md)."""
import copy
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))
from ei.producao import abertura as A, metricas as M, montagem, publicacao as P  # noqa: E402
from ei.producao.roteiro import RoteiroInvalido  # noqa: E402


def ler(i):
    return json.loads(next((RAIZ / 'roteiros').glob(f'ei-{i}-*.json')).read_text('utf-8'))


class VozFalsa:
    def falar(self, fala, cena=None):
        ps = fala.split(); return b'\1\0' * (4000 * len(ps)), ([(p, k * .25, (k + 1) * .25) for k, p in enumerate(ps)], False)


class TestRegra(unittest.TestCase):
    def test_roteiros_novos_passam_e_antigos_ficam_de_fora(self):
        for arq in (RAIZ / 'roteiros').glob('ei-*.json'):
            A.validar(json.loads(arq.read_text('utf-8')))
        nova = dict(ler('010'), id='ei-010-macaneta-nova'); nova['cenas'] = [dict(nova['cenas'][0], fala='Olha só essa porta.')]
        self.assertEqual(A.validar(nova), [])
        with self.assertRaises(RoteiroInvalido):
            A.validar(nova, variante=True)
        self.assertFalse(A.obrigatorio(ler('053'))); self.assertTrue(A.obrigatorio(ler('054')))

    def test_reprova_bordao_frase_longa_e_papel(self):
        casos = {'bordão': lambda r: r['cenas'][0].update(fala='Bora fazer a conta! Isso aguenta?'),
                 'oxe': lambda r: r['cenas'][0].update(fala='Oxe, bora fazer a conta! Isso aguenta?'),
                 'longa': lambda r: r['cenas'][0].update(fala='Você já parou para pensar quanto peso uma cadeira branca de plástico aguenta numa festa?'),
                 'bordão no meio': lambda r: r['cenas'][0].update(fala='Isso aguenta? Bora fazer a conta!'),
                 'sem pergunta nem número': lambda r: r['cenas'][0].update(fala='Hoje vamos falar de cadeira.'),
                 'papel': lambda r: r['cenas'][0]['visual'].pop('abertura'),
                 'sem título': lambda r: r['cenas'][0]['visual'].pop('titulo_abertura')}
        for nome, estraga in casos.items():
            r = copy.deepcopy(ler('054')); estraga(r)
            with self.subTest(nome), self.assertRaises(RoteiroInvalido):
                A.validar(r)

    def test_estilo_do_que_foi_ao_ar(self):
        for i, e in {'002': 'antiga', '010': 'antiga', '048': 'capitao', '049': 'capitao', '005': 'papel', '029': 'papel',
                     '032': 'papel', '050': 'papel', '053': 'papel', '054': 'limpa', '057': 'limpa', '041': 'antiga'}.items():
            self.assertEqual(A.estilo(ler(i)), e, i)


class TestSomDaAbertura(unittest.TestCase):
    def test_pergunta_sem_espera_na_limpa_e_legado_igual(self):
        for i, atraso in (('054', 0.0), ('053', .55), ('041', 0.0)):
            cenas, _ = montagem.planejar(ler(i), VozFalsa())
            self.assertAlmostEqual(cenas[0]['palavras'][0][1], atraso, msg=i)


class TestDesenho(unittest.TestCase):
    def quadro(self, i, t):
        import cairocffi as cairo
        from ei.producao import H, W
        from ei.producao.cenas import CENAS
        v = ler(i)['cenas'][0]['visual']; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        CENAS[v['tipo']](cairo.Context(s), t, 2.3, v); s.flush(); return bytes(s.get_data())

    def test_fundo_escuro_rodape_vazio_e_movimento(self):
        for i in ('054', '055', '056', '057'):
            a, b = self.quadro(i, .1), self.quadro(i, .6)
            self.assertNotEqual(a, b, i)
            topo = a[4 * (1080 * 60 + 540):][:3]
            self.assertLess(sum(topo), 250, f'{i}: topo claro')
            base = [a[4 * 1080 * y + 4 * x:][:3] for y in range(1560, 1900, 40) for x in range(40, 1080, 100)]
            self.assertEqual(len(set(base)), 1, f'{i}: algo no lugar da faixa')


class TestPainel(unittest.TestCase):
    def linhas(self, skips, estilo='papel', idade=24):
        t = datetime(2026, 12, 30, tzinfo=timezone.utc)
        return [{'episodio': f'e{k}', 'estilo': estilo, 'ig': {'publicado_em': (t + timedelta(hours=3 * k)).isoformat()},
                 'obs': {'views': 120, 'idade_h': idade, 'reels_skip_rate_pct': s, 'average_watch_time_s': 9}} for k, s in enumerate(skips)]

    def test_avisa_com_tres_seguidos_e_so_com_leitura_madura(self):
        f = lambda *a, **k: '\n'.join(M.secao_aberturas(self.linhas(*a, **k)))
        self.assertIn('PARE A ABERTURA "papel"', f([30, 50, 56, 66]))
        self.assertNotIn('PARE', f([50, 56, 30])); self.assertNotIn('PARE', f([50, 56]))
        self.assertEqual(f([50, 56, 66], idade=3), ''); self.assertNotIn('PARE', f([50, 56, 66], estilo=None))


class TestFila(unittest.TestCase):
    def test_antigas_cobrem_o_e11_e_a_leitura_dele(self):
        cfg = P.ler(P.CONFIG); reg = P.ler(P.REGISTRO)
        # Vale enquanto posts vão saindo: a primeira abertura limpa só vem depois de 16 antigas contadas do EI-053.
        self.assertEqual(len(cfg['fila']), len(set(cfg['fila'])))
        depois = cfg['fila'][cfg['fila'].index('ei-053-itaipu-vertedouro') + 1:]
        self.assertEqual({A.estilo(ler(i[3:6])) for i in depois[:16]}, {'antiga'})
        self.assertIn('ei-053-itaipu-vertedouro', reg['plataformas'])


if __name__ == '__main__':
    unittest.main()
