import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('voz_propria', Path(__file__).resolve().parents[1] / 'kaggle/voz-propria/treino.py')
V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)


class Vetor(list):
    clone = lambda self: Vetor(self)


def linha(path, quem, acc='', var='Portuguese (Brasil)', g='male_masculine'):
    return {'path': path, 'client_id': quem, 'accents': acc, 'variant': var, 'gender': g, 'sentence': f'frase {path}'}


class TestVozPropria(unittest.TestCase):
    def test_grupos(self):
        self.assertEqual(V.grupo(linha('a', 'x', 'Nordestino,Recifense')), 'NE')
        self.assertEqual(V.grupo(linha('a', 'x', 'Paranaense, pais nordestinos')), 'BR')
        self.assertIsNone(V.grupo(linha('a', 'x', '', 'Portuguese (Portugal)')))
        self.assertIsNone(V.grupo(linha('a', 'x', 'Nordestino', g='female_feminine')))

    def test_escolha_limita_e_nao_leva_codigo_de_falante(self):
        ls = [(linha(f'a{i}', 'SEGREDO1'), True) for i in range(300)] + [(linha(f'b{i}', 'SEGREDO2'), True) for i in range(10)]
        ls += [(linha(f'n{i}', f'S{i}', 'Cearense'), False) for i in range(5)] + [(linha('o', 'SEGREDO1'), False)]
        dur = {r['path']: 6.0 for r, _ in ls}; s = V.escolher(ls, dur)
        self.assertEqual({x[1] for x in s}, {'NE', 'B00'}); self.assertEqual(sum(x[1] == 'B00' for x in s), 200)
        self.assertNotIn('o', [x[0] for x in s]); self.assertNotIn('SEGREDO', str(s))

    def test_mistura_nao_e_nenhum_doador(self):
        emb = Vetor([1.0, 2.0, 10.0]); m = V.misturar(emb, {'B00': 0, 'B01': 1, 'NE': 2}, .6)
        self.assertAlmostEqual(m[0], 6.6); self.assertEqual(emb[0], 1.0); self.assertEqual(m[1:], [2.0, 10.0])

    def test_cer(self):
        self.assertEqual(V.cer('Bora de raio-x.', 'bora de raio x'), 0); self.assertAlmostEqual(V.cer('viga', 'figa'), .25)


if __name__ == '__main__':
    unittest.main()
