"""Preparo de voz em CPU: corte em frases e detecção de alucinação (sem rede, sem modelos)."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('preparo_cpu', ROOT / 'scripts' / 'voz' / 'preparo_cpu.py')
pc = importlib.util.module_from_spec(spec); spec.loader.exec_module(pc)


class P:
    def __init__(self, w, a, b):
        self.word, self.start, self.end = w, a, b


class TestPreparoCPU(unittest.TestCase):
    def test_frases_cortam_em_pontuacao_e_respeitam_maximo(self):
        ps = [P(f' p{k}', k * .4, k * .4 + .35) for k in range(60)]
        ps[9].word = ' fim.'
        gs = list(pc.frases(ps))
        self.assertEqual(gs[0][-1].word, ' fim.')
        for g in gs[:-1]:
            self.assertLessEqual(g[-1].end - g[0].start, pc.MAX_S + .5)

    def test_alucinacao(self):
        self.assertTrue(pc.alucinacao('obrigado obrigado obrigado obrigado obrigado obrigado obrigado', 3))
        self.assertTrue(pc.alucinacao('palavra', 6))
        self.assertFalse(pc.alucinacao('a placa de concreto pesa meia tonelada por metro quadrado', 4))


if __name__ == '__main__':
    unittest.main()
