import contextlib
import hashlib
import importlib.util
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ei.homologacao_voz import SemAutorizacao, avaliar, conferir_entrada, direitos, main, resumo

RAIZ = Path(__file__).resolve().parents[1]
WF = RAIZ / '.github/workflows'
MATERIAL = b'gravacoes'


def h(x):
    return hashlib.sha256(x if isinstance(x, bytes) else x.encode()).hexdigest()


def fonte(i, **k):
    return {'id': i, 'tipo': 'consentida', 'licenca': 'cessão assinada', 'origem': f'privado/{i}', 'sha256': h(MATERIAL), 'evidencia_sha256': h(f'termo {i}'),
            'autoriza_voz_sintetica_comercial': True, 'falante_adulto': True, **k}


TERMOS = [f'termo{i:02d}' for i in range(20)]
BOM = {'direitos': {'fontes': [fonte('p01'), fonte('p02')]}, 'frases': [f'frase número {i} com {TERMOS[i % 20]}' for i in range(60)], 'termos_tecnicos': TERMOS,
       'cer': 0.04, 'cer_faber': 0.04, 'semelhanca_por_doador': {'p01': 0.8, 'p02': 0.7}, 'falantes_treino': ['p01'], 'falantes_teste': ['p02'],
       'vetores_individuais_no_modelo': False, 'teste_cego_sha256': h('cego'), 'sha256': h(b'modelo')}


class TestHomologacao(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name); self.modelo = self.d / 'm.onnx'; self.modelo.write_bytes(b'modelo')

    def test_completa_passa_e_vazio_reprova_em_tudo(self):
        self.assertEqual(avaliar(BOM, self.modelo), []); self.assertTrue(len(avaliar({})) >= 7)
        for x in (None, [], 'x', 3):
            self.assertTrue(avaliar(x, self.modelo))

    def test_cada_falha_reprova_sem_estourar(self):
        nan, inf = float('nan'), float('inf'); d = BOM['direitos']['fontes']
        for k, vs in {'direitos': ['CC0', True, [], {'fontes': [{**d[0], 'tipo': ['consentida']}, d[1]]}, {'fontes': [d[0], d[0]]}, {'fontes': [None]}],
                      'frases': [60, BOM['frases'][:59], BOM['frases'][:30] * 2, [1] * 60], 'termos_tecnicos': [25, TERMOS[:19], [f'fora{i}' for i in range(30)]],
                      'cer': [0.2, nan, -1, inf, None, True, 10 ** 400], 'cer_faber': [nan, 5, '0'],
                      'semelhanca_por_doador': [{'p01': .8}, {'p01': .8, 'p02': .925}, {'p01': .8, '': .1}, {'p01': nan, 'p02': .1}, {'NE': .5}, {}, .8],
                      'falantes_treino': [['p01', 'p02'], [], None], 'falantes_teste': [[], ['p03'], [['p02']]], 'vetores_individuais_no_modelo': [True, None],
                      'teste_cego_sha256': [True, '0' * 64], 'sha256': ['', '0' * 64, h('outro')]}.items():
            for v in vs:
                with self.subTest(k=k, v=str(v)[:40]):
                    self.assertTrue(avaliar({**BOM, k: v}, self.modelo))
        self.assertTrue(avaliar(BOM)); self.assertTrue(avaliar(BOM, self.d / 'nao-existe'))

    def test_contraprovas_do_qa_reprovam(self):
        falsa = {'nome': 'xxx', 'tipo': 'sintetica', 'licenca': 'xxx', 'evidencia': 'xxx', 'sha256': '0' * 64, 'autoriza_voz_sintetica_comercial': True}
        self.assertTrue(direitos({'fontes': [falsa]}))
        self.assertTrue(avaliar({'direitos': {'fontes': [falsa]}, 'frases': 60, 'termos_tecnicos': 20, 'doadores': 1, 'semelhanca_por_doador': {'inventado': .1}, 'sha256': '0' * 64}, self.modelo))
        for k in fonte('x'):
            self.assertTrue(direitos({'fontes': [{**fonte('p01'), k: None}]}), k)

    def test_entrada_tem_que_ser_a_registrada(self):
        d = BOM['direitos']; bom = self.d / 'b'; bom.write_bytes(MATERIAL); ruim = self.d / 'r'; ruim.write_bytes(b'common voice')
        self.assertEqual(conferir_entrada(d, 'privado/p01', bom)['id'], 'p01')
        for args in ((d, 'https://huggingface.co/datasets/fsicoli/common_voice_22_0'), (d, 'privado/p01', ruim), (None, 'privado/p01')):
            with self.assertRaises(SemAutorizacao):
                conferir_entrada(*args)

    def test_caderno_para_antes_de_baixar(self):
        spec = importlib.util.spec_from_file_location('tv', RAIZ / 'kaggle/voz-propria/treino.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        with mock.patch('subprocess.run') as r, mock.patch('os.makedirs') as mk, self.assertRaises(SystemExit) as e:
            m.main()
        r.assert_not_called(); mk.assert_not_called(); self.assertIn('suspenso', str(e.exception))

    def test_resumo_publico_so_tem_numero_conhecido(self):
        r = {'dados': {'frases': 10, 'horas': 1.5, 'arquivo': '/kaggle/x.wav', 'vozes_no_modelo': 'B00'}, 'treino': {'epoca': float('nan')}, 'erro': 'Traceback /kaggle/segredo', 'novo': {'x': 1}}
        s = resumo(r); self.assertEqual(s['dados'], {'frases': 10, 'horas': 1.5}); self.assertEqual(s['treino'], {}); self.assertTrue(s['terminou_com_erro'])
        self.assertNotIn('kaggle', json.dumps(s)); self.assertTrue(resumo(None)['terminou_com_erro'])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(main(['resumo', str(self.d / 'x')]))
            for a in ([], ['voz'], ['treino', 'x']):
                with self.assertRaises(SystemExit):
                    main(a)

    def test_nenhum_workflow_leva_ou_traz_voz(self):
        """Lista fechada: quem fala com o Kaggle só consulta; ninguém envia caderno, base ou checkpoint, nem publica saída."""
        kaggle = {p.name for p in WF.glob('*.y*ml') if re.search('kaggle', p.read_text(encoding='utf-8'), re.I)}
        self.assertLessEqual(kaggle, {'voz-propria.yml', 'kaggle-conexao.yml'})
        for p in WF.glob('*.y*ml'):
            s = p.read_text(encoding='utf-8')
            for ruim in ('kernels push', 'datasets create', 'datasets version', 'datasets download', 'models ', 'kagglehub.dataset', 'kagglehub.model',
                         'scripts/voz/', 'last.ckpt', 'amostras', 'run_id', 'run-id', '.wav', '.onnx'):
                self.assertNotIn(ruim, s, f'{p.name}: {ruim}')
            if p.name in kaggle:
                self.assertNotIn('upload-artifact', s); self.assertNotIn('inputs', s)
        self.assertEqual((WF / 'voz-propria.yml').read_text(encoding='utf-8').count('kernels output'), 1)


if __name__ == '__main__':
    unittest.main()
