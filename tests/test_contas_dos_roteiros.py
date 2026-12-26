"""Confere os resultados dos roteiros com valores calculados à parte, no parecer independente de 26/12/2026."""
import json
import unittest
from pathlib import Path

R = Path(__file__).resolve().parents[1] / 'roteiros'
PARECER = {'001': {'pum': 50.357, 'lado': 73.86, 'ar': 4.2917e18, 'metano': 307.604e6},
           '002': {'massa': 1000, 'area': 1.05683, 'cheia': 1016.7, 'pessoas': 13.556},
           '004': {'diametro': 33.851375, 'inercia_q': 67500, 'inercia_r': 64457.75, 'vantagem': 4.719755, 'forca_agua': .6770275},
           '005': {'alonga': 3, 'tensao_mpa': 7.5, 'tensao': 76.48}, '006': {'pressao': 5},
           '007': {'flecha_deitada': 2.824315, 'flecha_em_pe': 3.138128, 'rigidez': 9, 'resistencia': 3}}


class TestContas(unittest.TestCase):
    def test_batem_com_o_parecer(self):
        for n, esperado in PARECER.items():
            res = json.loads(next(R.glob(f'ei-{n}-*.json')).read_text(encoding='utf-8'))['calculos']['resultados']
            for k, v in esperado.items():
                with self.subTest(n=n, k=k):
                    self.assertAlmostEqual(res[k]['valor'] / v, 1, delta=.001)


if __name__ == '__main__':
    unittest.main()
