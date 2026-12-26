import unittest
from ei.homologacao_voz import avaliar

BOM = {'direitos': 'base sintética original', 'frases': 60, 'frases_ineditas': True, 'termos_tecnicos': 25, 'cer': 0.04, 'cer_faber': 0.04,
       'semelhanca_max': 0.80, 'semelhanca_faber_entre_si': 0.96, 'teste_cego': True, 'sha256': 'a' * 64}


class TestHomologacao(unittest.TestCase):
    def test_completa_passa(self):
        self.assertEqual(avaliar(BOM), [])

    def test_vazio_reprova_em_tudo(self):
        self.assertEqual(len(avaliar({})), 8)

    def test_cada_falha_reprova(self):
        for k, v in {'direitos': '', 'frases': 5, 'frases_ineditas': False, 'termos_tecnicos': 3, 'cer': 0.2,
                     'semelhanca_max': 0.925, 'teste_cego': False, 'sha256': ''}.items():
            self.assertEqual(len(avaliar({**BOM, k: v})), 1, k)


if __name__ == '__main__':
    unittest.main()
