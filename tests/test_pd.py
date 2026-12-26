"""Ferramentas de pesquisa, com dado inventado."""
import importlib.util
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None


def carregar(n):
    s = importlib.util.spec_from_file_location(n, Path(__file__).resolve().parents[1] / 'scripts/pd' / f'{n}.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


@unittest.skipUnless(np, 'numpy não instalado')
class TestCalibracao(unittest.TestCase):
    def mundo(self, comum=.3, A=24, C=100, T=200, falas=10, dim=64, candidata='nova', semente=1):
        """Vozes inventadas. `comum` é o quanto todas se parecem no espaço do modelo (canal, língua, sexo)."""
        r = np.random.default_rng(semente); u = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True); base = u(r.normal(size=dim)); n = iter(range(10 ** 5))
        gente = lambda q: u(comum * base + (1 - comum) * u(r.normal(size=(q, dim)))); fala = lambda v: u(v + .25 * u(r.normal(size=dim))); cod = lambda: f'U{next(n):05d}'
        al = gente(A); nomes = [f'A{i:02d}' for i in range(A)]; cent = [u(np.mean([fala(v) for _ in range(15)], 0)) for v in al]; notas = lambda x: {a: float(np.clip(x @ c, -1, 1)) for a, c in zip(nomes, cent)}
        imp = lambda q, l: [{'falante': f'{l}{i:02d}', 'fala': cod(), 'notas': notas(fala(v))} for i, v in enumerate(gente(q)) for _ in range(falas)]
        voz = {'mistura': u(al.mean(0)), 'copia': al[3], 'nova': gente(1)[0]}[candidata]
        return {'referencia': {'versao': 'v1', 'modelo': 'inventado', 'duracao_s': 5, 'codec': 'nenhum', 'semente': semente}, 'alvos': nomes, 'calibracao': {'impostores': imp(C, 'C')},
                'teste': {'impostores': imp(T, 'T'), 'genuinos': [{'falante': a, 'fala': cod(), 'nota': float(fala(v) @ c)} for a, v, c in zip(nomes, al, cent) for _ in range(falas)]},
                'candidatas': {'voz': [{'fala': cod(), 'notas': notas(fala(voz))} for _ in range(60)]}}

    def res(self, d):
        return carregar('calibrar_similaridade').analisar(d)['candidatas']['voz']

    def test_copia_e_voz_nova(self):
        self.assertEqual(self.res(self.mundo(candidata='copia'))['resultado'], 'semelhanca_sistematica')
        self.assertEqual(self.res(self.mundo(candidata='nova'))['resultado'], 'sem_evidencia_de_semelhanca_sistematica_neste_painel')

    def test_mistura_tambem_e_apontada(self):
        # limite do método: voz média de um painel fica perto de todos. Apontar semelhança não é o mesmo que provar cópia
        self.assertEqual(self.res(self.mundo(candidata='mistura'))['resultado'], 'semelhanca_sistematica'); self.assertEqual(self.res(self.mundo(candidata='copia'))['concentracao_no_mesmo_alvo'], 1)

    def test_nota_alta_sozinha_nao_quer_dizer_nada(self):
        v = self.res(self.mundo(.8)); self.assertGreater(v['mediana'], .85); self.assertNotEqual(v['resultado'], 'semelhanca_sistematica')

    def test_correspondencia_isolada_vai_para_revisao(self):
        d = self.mundo()
        for l in d['candidatas']['voz']:
            l['notas'] = {a: -.9 for a in l['notas']}
        d['candidatas']['voz'][7]['notas']['A05'] = .999; v = self.res(d)
        self.assertEqual(v['resultado'], 'correspondencia_isolada_revisar'); self.assertEqual([(x['alvo'], x['fala']) for x in v['correspondencias_a_revisar']], [('A05', d['candidatas']['voz'][7]['fala'])])

    def test_poucos_dados_ou_medida_ruim_e_inconclusivo(self):
        for k in ({'A': 6}, {'C': 6}, {'T': 20}, {'falas': 1}, {'comum': .97}):      # 20 pessoas sem erro ainda permitem 14%
            with self.subTest(k=k):
                self.assertEqual(self.res(self.mundo(**k))['resultado'], 'inconclusivo')

    def test_experimento_malformado_nao_tem_resultado(self):
        C = carregar('calibrar_similaridade'); import copy; bom = self.mundo(T=20)

        def nota(x):
            return lambda d: d['teste']['genuinos'][0].update(nota=x)
        ruins = {'bool': nota(True), 'texto': nota('0.95'), 'nan': nota(float('nan')), 'acima': nota(1.5), 'nulo': nota(None),
                 'alvo no lugar do falante': lambda d: [l.update(falante='A01') for l in d['teste']['impostores']], 'calibração no teste': lambda d: d['teste']['impostores'][0].update(falante='C00'),
                 'genuínos de outra gente': lambda d: [l.update(falante='X' + l['falante'][1:]) for l in d['teste']['genuinos']], 'fala repetida': lambda d: d['calibracao']['impostores'].append(d['calibracao']['impostores'][0]),
                 'alvo faltando': lambda d: d['calibracao']['impostores'][0]['notas'].pop('A00'), 'alvo a mais': lambda d: d['candidatas']['voz'][0]['notas'].update(Z99=.1), 'alvo repetido': lambda d: d['alvos'].append('A00'),
                 'nome de gente': lambda d: d['calibracao']['impostores'][0].update(falante='Maria'), 'campo a mais': lambda d: d['calibracao']['impostores'][0].update(cidade='x'), 'sem referência': lambda d: d['referencia'].update(modelo=None),
                 'nota bool na matriz': lambda d: d['candidatas']['voz'][0]['notas'].update(A00=True), 'sem candidata': lambda d: d['candidatas'].clear()}
        C.ler(bom)
        for n, f in ruins.items():
            d = copy.deepcopy(bom); f(d)
            with self.subTest(n=n), self.assertRaises(C.Invalido):
                C.analisar(d)

    def test_erro_e_medido_fora_da_calibracao(self):
        C = carregar('calibrar_similaridade'); x = np.arange(1000) / 1000; self.assertAlmostEqual(float(np.mean(x >= C.limiar(x))), .01)
        r = C.analisar(self.mundo())['medido_no_teste']; self.assertLessEqual(r['far_ic95'][0], r['far']); self.assertGreaterEqual(r['far_ic95'][1], r['far']); self.assertGreater(r['teto_95_por_pessoa'], r['far'])
        self.assertAlmostEqual(C.teto_por_pessoa(0, 20), 1 - .05 ** (1 / 20), places=6); self.assertAlmostEqual(C.teto_por_pessoa(0, 300), .00994, places=4); self.assertEqual(C.teto_por_pessoa(5, 5), 1)

    def test_eer_diz_que_e_interpolado(self):
        r = carregar('calibrar_similaridade').eer(np.array([.1, .1, .2, .2]), np.array([.2, .2, .3, .3])); self.assertAlmostEqual(r['eer_interpolado'], .75); self.assertEqual(r['entre_limiares'], [.2, .3])
        self.assertAlmostEqual(carregar('calibrar_similaridade').eer(np.array([.8, .9]), np.array([.1, .2]))['eer_interpolado'], 0)


@unittest.skipUnless(np, 'numpy não instalado')
class TestRepeticao(unittest.TestCase):
    def test_igual_deslocado_e_diferente(self):
        R = carregar('repeticao_visual'); q = np.zeros((R.A, R.L, 3), np.uint8); q[10:30, 8:20] = 200; d = np.roll(q, 1, 1); o = np.zeros_like(q); o[36:44, 4:32] = 200; f = q.copy(); f[..., 2] = 255
        n = lambda a, b: R.parecido(R.assinatura(a), R.assinatura(b))
        self.assertAlmostEqual(n(q, q), 1, places=3); self.assertGreater(n(q, d), n(q, o)); self.assertLess(n(q, o), .5); self.assertLess(n(q, f), R.PERTO)
        l = np.full_like(q, 90); self.assertAlmostEqual(n(l, l), 1, places=5); self.assertEqual(n(l, q), 0); self.assertLess(n(l, np.full_like(q, 220)), .5)

    def test_um_episodio_so_ou_repetido_nao_compara(self):
        from unittest import mock
        R = carregar('repeticao_visual')
        for ids in (['a'], ['a', 'a']):
            with mock.patch.object(R, 'quadros', side_effect=[(i, []) for i in ids]), self.assertRaises(SystemExit):
                R.main(ids)


if __name__ == '__main__':
    unittest.main()
