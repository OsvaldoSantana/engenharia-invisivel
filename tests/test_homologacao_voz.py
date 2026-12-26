import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from ei.homologacao_voz import avaliar, direitos, main

RAIZ = Path(__file__).resolve().parents[1]
FONTE = {'nome': 'Locutor contratado', 'tipo': 'consentida', 'licenca': 'cessão assinada', 'evidencia': 'termo 01', 'sha256': 'b' * 64,
         'autoriza_voz_sintetica_comercial': True, 'falante_adulto': True}
BOM = {'direitos': {'fontes': [FONTE]}, 'frases': 60, 'frases_ineditas': True, 'termos_tecnicos': 25, 'cer': 0.04, 'cer_faber': 0.04, 'doadores': 2,
       'semelhanca_por_doador': {'a': 0.8, 'b': 0.7}, 'falantes_separados': True, 'vetores_individuais_no_modelo': False, 'teste_cego': True, 'sha256': 'a' * 64}


class TestHomologacao(unittest.TestCase):
    def test_completa_passa_e_vazio_reprova_em_tudo(self):
        self.assertEqual(avaliar(BOM), []); self.assertEqual(len(avaliar({})), 10); self.assertTrue(avaliar(None))

    def test_cada_falha_reprova(self):
        nan, inf = float('nan'), float('inf')
        for k, vs in {'direitos': ['CC0', True, {}, {'fontes': [{**FONTE, 'autoriza_voz_sintetica_comercial': 'sim'}]}], 'frases': [5, 60.0, True, nan, '60'],
                      'frases_ineditas': [False, 1], 'termos_tecnicos': [3, inf], 'cer': [0.2, nan, -1, -inf, None], 'cer_faber': [nan, inf, 5],
                      'semelhanca_por_doador': [{'a': .925, 'b': .1}, {'a': .1}, {'a': nan, 'b': .1}, {}, .8], 'doadores': [0, 3, None],
                      'falantes_separados': [None], 'vetores_individuais_no_modelo': [True, None], 'teste_cego': [False, 'sim'],
                      'sha256': ['', 'z' * 64, 'A' * 64, 64]}.items():
            for v in vs:
                with self.subTest(k=k, v=v):
                    self.assertTrue(avaliar({**BOM, k: v}))

    def test_direitos_por_fonte(self):
        self.assertEqual(direitos({'fontes': [FONTE]}), [])
        for k in FONTE:
            self.assertTrue(direitos({'fontes': [FONTE, {**FONTE, k: None}]}), k)

    def test_treino_e_negado_por_padrao(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            for pasta in (d, RAIZ / 'kaggle/voz-propria', RAIZ / 'kaggle/treino-voz', RAIZ / 'kaggle/voz-propria/../treino-voz'):
                with self.assertRaises(SystemExit) as e:
                    main(['treino', str(pasta)])
                self.assertEqual(e.exception.code, 1)

    def test_nenhum_workflow_envia_treino_sem_passar_pelo_portao(self):
        for p in (RAIZ / '.github/workflows').glob('*.yml'):
            s = p.read_text(encoding='utf-8')
            if 'kernels push' in s:
                self.assertIn('ei.homologacao_voz treino kaggle/voz-propria', s, p.name)
                self.assertLess(s.index('ei.homologacao_voz treino'), s.index('kernels push'), p.name)
                self.assertEqual(s.count('kernels push -p kaggle/voz-propria'), s.count('kernels push'), p.name)


if __name__ == '__main__':
    unittest.main()
