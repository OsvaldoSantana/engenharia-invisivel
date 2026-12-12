"""Fotos reais: só licença livre (PD, CC0, CC BY). Sem rede."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('fotos_commons', ROOT / 'scripts' / 'fotos_commons.py')
fc = importlib.util.module_from_spec(spec); spec.loader.exec_module(fc)


class TestLicenca(unittest.TestCase):
    def test_aceita_livres(self):
        for c in ('pd', 'cc0', 'cc-by-3.0-br', 'cc-by-4.0', 'CC-BY-2.0', 'pd-old'):
            self.assertTrue(fc.licenca_livre(c), c)

    def test_recusa_sa_nc_nd_e_vazio(self):
        for c in ('cc-by-sa-4.0', 'cc-by-nc-2.0', 'cc-by-nd-3.0', 'cc-by-nc-sa-2.0', '', None, 'fair use', 'gfdl'):
            self.assertFalse(fc.licenca_livre(c), c)

    def test_ficha_limpa_html(self):
        f = fc.ficha({'url': 'u', 'extmetadata': {'Artist': {'value': '<a href="x">Tomaz Silva</a>/ABr'},
                                                  'License': {'value': 'cc-by-3.0-br'}}})
        self.assertEqual(f['autor'], 'Tomaz Silva/ABr')
        self.assertEqual(f['licenca'], 'cc-by-3.0-br')

    def test_nome_local_seguro(self):
        self.assertEqual(fc.nome_local('File:Ciclovia Tim Maia (2016).jpg'), 'Ciclovia_Tim_Maia_2016_.jpg')


if __name__ == '__main__':
    unittest.main()
