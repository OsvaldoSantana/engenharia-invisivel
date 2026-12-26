"""Refaz as contas ditas nos roteiros EI-005 a EI-007 a partir das entradas declaradas."""
import json
import math
import unittest
from pathlib import Path

R = Path(__file__).resolve().parents[1] / 'roteiros'


def ler(i):
    d = json.loads(next(R.glob(f'ei-{i}-*.json')).read_text(encoding='utf-8'))
    return d['calculos']['entradas'], d['calculos']['resultados'], ' '.join(c['fala'] for c in d['cenas'])


class TestContas(unittest.TestCase):
    def test_005_dilatacao(self):
        e, r, f = ler('005'); dl = e['coef_dilatacao_por_C'] * e['trecho_m'] * e['variacao_C'] * 100
        s = e['modulo_concreto_GPa'] * 1e9 * e['coef_dilatacao_por_C'] * e['variacao_C'] / 98066.5
        self.assertAlmostEqual(dl, r['alongamento_cm']); self.assertAlmostEqual(dl, 3)
        self.assertAlmostEqual(s, r['tensao_impedida_kgf_cm2'], 1); self.assertGreater(s, 70)
        self.assertIn('três centímetros', f); self.assertIn('mais dão uns três', f); self.assertIn('passa de setenta quilos', f)

    def test_006_pressao(self):
        e, r, f = ler('006'); self.assertAlmostEqual(e['profundidade_m'] * e['peso_agua_t_m3'], r['pressao_no_fundo_t_m2'])
        self.assertIn('cinco metros de água', f); self.assertIn('cinco toneladas', f)

    def test_007_tabua(self):
        e, r, f = ler('007'); a, b = (x / 100 for x in e['secao_cm']); P = e['pessoa_kg'] * 9.80665
        i1, i2 = b * a ** 3 / 12, a * b ** 3 / 12; d = lambda i: P * e['vao_m'] ** 3 / 48 / (e['modulo_madeira_GPa'] * 1e9) / i
        self.assertTrue(math.isclose(i2 / i1, 9)); self.assertTrue(math.isclose((a * b ** 2) / (b * a ** 2), 3))
        self.assertAlmostEqual(d(i1) * 100, r['flecha_deitada_cm'], 2); self.assertAlmostEqual(d(i2) * 1000, r['flecha_em_pe_mm'], 2)
        self.assertIn('quase três centímetros', f); self.assertIn('três milímetros', f)


if __name__ == '__main__':
    unittest.main()
