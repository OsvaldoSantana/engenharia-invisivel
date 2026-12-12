"""Coleta de voz: equilíbrio entre falantes (sem rede)."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('coleta_camara', ROOT / 'scripts' / 'voz' / 'coleta_camara.py')
cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)


class TestEquilibrio(unittest.TestCase):
    def test_nenhum_falante_domina(self):
        itens = [{'deputado': 'A', 'fala_s': 60, 'video': 'v', 'inicio_s': k} for k in range(50)]
        itens += [{'deputado': n, 'fala_s': 60, 'video': 'v', 'inicio_s': 0} for n in 'BCDEFGHIJ' for _ in range(3)]
        out = cc.equilibrar(itens, teto=.12)
        total = sum(i['fala_s'] for i in itens)
        a = sum(i['fala_s'] for i in out if i['deputado'] == 'A')
        self.assertLessEqual(a, .12 * total)
        self.assertEqual({i['deputado'] for i in out}, set('ABCDEFGHIJ'))

    def test_manifesto_pe_versionado_respeita_teto_e_licenca(self):
        m = json.loads((ROOT / 'dados' / 'voz' / 'manifesto_pe.json').read_text(encoding='utf-8'))
        self.assertIn('CC BY 4.0', m['fonte'])
        total = sum(i['fala_s'] for i in m['itens'])
        por = {}
        for i in m['itens']:
            por[i['deputado']] = por.get(i['deputado'], 0) + i['fala_s']
            self.assertLess(i['inicio_s'], i['fim_s'])
        self.assertGreaterEqual(len(por), 10)
        self.assertLessEqual(max(por.values()), cc.TETO * total * 1.35)  # teto aplicado antes dos cortes
