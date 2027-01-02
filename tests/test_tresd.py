import json
import unittest
from pathlib import Path

from ei.tresd import FPS
from ei.tresd.plano import planejar, validar

RAIZ = Path(__file__).resolve().parents[1]


class TestTresD(unittest.TestCase):
    def setUp(self):
        self.r = json.loads((RAIZ / 'testes3d/t3d-001-meio-metro.json').read_text(encoding='utf-8'))

    def test_roteiro_valido_e_conta_da_area(self):
        self.assertEqual(validar(self.r), [])
        e = self.r['calculos']['entradas']; self.assertEqual((e['corredor_certo'] - e['corredor_errado']) * e['casa_comprimento'], 6)
        self.assertEqual(e['corredor_certo'], 1.5)      # Código Civil, art. 1.301

    def test_planos_cobrem_todos_os_quadros_e_o_estado_segue(self):
        q, p = planejar(self.r, [3.0] * len(self.r['cenas'])); self.assertEqual(len(q), round(3 * FPS * len(self.r['cenas'])))
        self.assertEqual((p[0]['q0'], p[-1]['q1']), (0, len(q)))
        self.assertTrue(all(a['q1'] == b['q0'] for a, b in zip(p, p[1:])))
        self.assertAlmostEqual(q[-1]['e']['s'], .5); self.assertTrue(all(0 <= x['e']['j'] <= 1 for x in q))

    def test_erro_de_roteiro_aparece(self):
        self.r['cenas'][0]['planos'][0]['set']['voa'] = 1; self.r['cenas'][1]['planos'][1]['ate'] = .9
        self.assertEqual(len(validar(self.r)), 2)


if __name__ == '__main__':
    unittest.main()
