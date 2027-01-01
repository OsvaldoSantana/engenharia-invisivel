"""Mini-série 01 — o prédio de 20 andares (EI-058–061).

Cobre: os quatro roteiros passam nos portões (fatos, planos, direção
de arte, opinião, humor com callback entre partes, reciprocidade,
entonação sem aviso), a estrutura da série (selo PARTE n/4 em toda
cena, cena numerada, spoiler na cena 1, cliffhanger antes do
fechamento, fora da fila), as contas centrais conferidas à mão e a
cena `predio` renderizando todos os modos usados, distintos e vivos.
"""
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import (H, W, direcao_arte, entonacao, fatos, humor,  # noqa: E402
                         opiniao, planos, reciprocidade)
from ei.producao.roteiro import carregar  # noqa: E402

IDS = ['ei-058-predio-pesa-quantos-carros', 'ei-059-pilar-do-terreo',
       'ei-060-pressao-da-caixa', 'ei-061-vento-na-fachada']


def _roteiros():
    return [carregar(RAIZ / 'roteiros' / f'{i}.json') for i in IDS]


class TestMiniSeriePredio(unittest.TestCase):
    def test_portoes_verdes_nas_quatro_partes(self):
        for r in _roteiros():
            self.assertEqual(fatos.conferir(r), [], r['id'])
            self.assertEqual(planos.validar(r), [], r['id'])
            self.assertEqual(direcao_arte.validar(r), [], r['id'])
            self.assertEqual(opiniao.validar(r), [], r['id'])
            self.assertEqual(humor.validar(r, set(IDS)), [], r['id'])
            self.assertEqual(reciprocidade.validar(r), [], r['id'])
            self.assertEqual(entonacao.validar(r), [], r['id'])

    def test_estrutura_da_serie(self):
        for parte, r in enumerate(_roteiros(), 1):
            for i, c in enumerate(r['cenas']):
                v = c['visual']
                self.assertEqual(v['tipo'], 'predio')
                self.assertEqual(v['_parte'], parte, f"{r['id']} cena {i}")
                self.assertEqual(v['_n'], f'{i + 1:02d}')
            self.assertIn('spoiler', r['cenas'][1]['fala'].lower())
            # cliffhanger de cálculo na penúltima cena (a última fecha
            # com o pedido de pauta); parte 4 fecha a série
            penultima = r['cenas'][-2]['visual']['modo']
            self.assertEqual(penultima,
                             'cliffhanger' if parte < 4 else 'opiniao')
            self.assertTrue(any('?' in c['fala'] for c in r['cenas'][:4]),
                            'pergunta de decisão na abertura')
        fila = json.loads((RAIZ / 'config/canal.json').read_text(encoding='utf-8'))
        texto_fila = json.dumps(fila)
        for i in IDS:      # fora da fila: entrar é decisão do titular
            self.assertNotIn(i, texto_fila)

    def test_contas_centrais(self):
        esperado = [
            ('carros_total', 2000), ('peso_total', 3000),
            ('carga_pilar_terreo', 195.9), ('carros_pilar', 130.6),
            ('pressao_terreo', 588.6), ('pressao_topo', 29.4),
            ('forca_vento', 67.5), ('razao_tombamento', 11.1),
        ]
        grandezas = {}
        for r in _roteiros():
            g, erros = fatos.grandezas(r['calculos'])
            self.assertEqual(erros, [])
            grandezas.update(g)
        for nome, valor in esperado:
            self.assertAlmostEqual(grandezas[nome][0], valor, places=1,
                                   msg=nome)

    def test_cena_predio_renderiza_todos_os_modos(self):
        import cairocffi as cairo
        from ei.producao.cenas import CENAS
        modos = {}
        for r in _roteiros():
            for c in r['cenas']:
                modos.setdefault(c['visual']['modo'], c['visual'])
        self.assertGreaterEqual(len(modos), 15)
        imagens = {}
        for modo, v in modos.items():
            quadros = []
            for t in (0.05, 1.0, 2.2):
                sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
                ctx = cairo.Context(sup)
                ctx.scale(.5, .5)
                CENAS['predio'](ctx, t, 3.5, v)
                quadros.append(bytes(sup.get_data()))
            self.assertTrue(any(quadros[1]), f'{modo} vazio')
            self.assertNotEqual(quadros[1], quadros[2], f'{modo} congelou')
            imagens[modo] = quadros[1]
        self.assertEqual(len(set(imagens.values())), len(modos),
                         'cada modo precisa ler diferente em miniatura')


if __name__ == '__main__':
    unittest.main()
