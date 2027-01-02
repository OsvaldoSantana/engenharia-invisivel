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


def material(i):
    return MATERIAL + i.encode()


def fonte(i, **k):
    return {'id': i, 'tipo': 'consentida', 'licenca': 'cessão assinada', 'origem': f'privado/{i}', 'sha256': h(material(i)), 'evidencia_sha256': h(f'termo {i}'),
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
        d = BOM['direitos']; bom = self.d / 'b'; bom.write_bytes(material('p01')); ruim = self.d / 'r'; ruim.write_bytes(b'common voice')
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
        s = resumo(r); self.assertEqual(s['dados'], {'frases': 10, 'horas': 1.5}); self.assertEqual(s['treino'], {}); self.assertEqual(s['situacao'], 'erro')
        self.assertNotIn('kaggle', json.dumps(s)); self.assertEqual(resumo(None)['situacao'], 'sem_dados')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(main(['resumo', str(self.d / 'x')]))
            for a in ([], ['voz'], ['treino', 'x']):
                with self.assertRaises(SystemExit):
                    main(a)

    def test_resumo_nao_finge_sucesso(self):
        voz = {'cer': .05, 'semelhanca_max': .8, 'semelhanca_mediana': .7}
        bom = {'dados': {'frases': 10, 'horas': 1.5, 'vozes_no_modelo': 3}, 'treino': {'codigo': 0, 'horas': 8.0, 'epoca': 9, 'passo': 99}, 'propria': voz, 'faber': voz}
        self.assertEqual(resumo(bom)['situacao'], 'completo'); self.assertEqual(resumo({'novo': 'sintetico'})['situacao'], 'sem_dados')
        self.assertEqual(resumo({**bom, 'treino': {**bom['treino'], 'codigo': 1}})['situacao'], 'erro'); self.assertEqual(resumo({**bom, 'treino': {}})['situacao'], 'erro')
        r = resumo({**bom, 'dados': {**bom['dados'], 'frases': -2}}); self.assertEqual((r['situacao'], r['campos_ausentes_ou_invalidos']), ('incompleto', 1)); self.assertNotIn('frases', r['dados'])

    def test_contraprovas_formais_r02(self):
        d = BOM['direitos']['fontes']
        for k in ('origem', 'sha256', 'evidencia_sha256'):
            self.assertTrue(direitos({'fontes': [d[0], {**d[1], k: d[0][k]}]}), k)
        for k, v in (('frases', BOM['frases'] + [None]), ('termos_tecnicos', TERMOS + [42]), ('termos_tecnicos', [t[:-1] for t in TERMOS] + TERMOS)):
            self.assertTrue(avaliar({**BOM, k: v}, self.modelo), k)
        self.assertTrue(avaliar({**BOM, 'falantes_treino': [], 'falantes_teste': ['p01', 'p02']}, self.modelo))

    def test_logs_publicos_nao_mostram_conta_nem_cadernos(self):
        s = (WF / 'kaggle-conexao.yml').read_text(encoding='utf-8'); self.assertNotIn('whoami', s); self.assertIn('--page-size 1 >/dev/null 2>&1', s); self.assertIn("refs/heads/main", s)

    def test_nenhum_workflow_leva_ou_traz_voz(self):
        """Lista fechada: quem fala com o Kaggle só consulta; ninguém envia caderno, base ou checkpoint, nem publica saída."""
        # exceção só do ramo voz/pe-timbre-unico: o titular mandou retomar o treino em 26/12/2026. Envia UM caderno privado,
        # não publica base, modelo ou ponto salvo, e o áudio só sai cifrado.
        treino = WF / 'voz-pe-timbre.yml'
        if treino.exists():
            t = treino.read_text(encoding='utf-8')
            for ruim in ('datasets ', 'upload-artifact', 'kagglehub', 'models ', 'workflow_dispatch', 'pull_request', 'refs/heads/main', 'last.ckpt', '.onnx.json'):
                self.assertNotIn(ruim, t)
            self.assertIn('branches: [voz/pe-timbre-unico]', t); self.assertEqual(t.count('kernels push'), 1)
            for d in ('voz-pe-timbre', 'voz-pe-timbre-2'):
                self.assertTrue(json.loads((RAIZ / f'kaggle/{d}/kernel-metadata.json').read_text(encoding='utf-8'))['is_private'])
        kaggle = {p.name for p in WF.glob('*.y*ml') if p != treino and re.search('kaggle', p.read_text(encoding='utf-8'), re.I)}
        self.assertLessEqual(kaggle, {'voz-propria.yml', 'kaggle-conexao.yml'})
        for p in WF.glob('*.y*ml'):
            if p == treino:
                continue
            s = p.read_text(encoding='utf-8')
            for ruim in ('kernels push', 'datasets create', 'datasets version', 'datasets download', 'models ', 'kagglehub.dataset', 'kagglehub.model',
                         'scripts/voz/', 'last.ckpt', 'amostras', 'run_id', 'run-id', '.wav', '.onnx'):
                self.assertNotIn(ruim, s, f'{p.name}: {ruim}')
            if p.name in kaggle:
                self.assertNotIn('upload-artifact', s); self.assertNotIn('inputs', s)
        self.assertEqual((WF / 'voz-propria.yml').read_text(encoding='utf-8').count('kernels output'), 1)


if __name__ == '__main__':
    unittest.main()
