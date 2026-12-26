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
    def mundo(self, comum, F=24, falas=15, dim=64, semente=1, candidata='mistura'):
        """Falantes inventados. `comum` é o quanto todas as vozes se parecem no espaço do modelo (canal, língua, sexo)."""
        r = np.random.default_rng(semente); u = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
        base = u(r.normal(size=dim)); eu = u(comum * base + (1 - comum) * u(r.normal(size=(F, dim)))); fala = lambda v: u(v + .25 * u(r.normal(size=dim)))
        cent = [u(np.mean([fala(v) for _ in range(falas)], 0)) for v in eu]; g, i = [], []
        for f in range(F):
            for k in range(falas):
                x = fala(eu[f]); g.append([f'F{f}', float(x @ cent[f])]); i += [[f'F{f}', f'F{h}', float(x @ cent[h]), k] for h in range(F) if h != f]
        alvo = {'mistura': u(eu.mean(0)), 'copia': eu[3], 'nova': u(comum * base + (1 - comum) * u(r.normal(size=dim)))}[candidata]
        return {'genuinos': g, 'impostores': i, 'candidatas': {'voz': [[float(x @ c) for c in cent[:F - 1]] for x in (fala(alvo) for _ in range(60))]}}

    def test_copia_e_voz_nova_sao_separadas_quando_a_medida_presta(self):
        C = carregar('calibrar_similaridade')
        self.assertEqual(C.analisar(self.mundo(.3, candidata='copia'))['candidatas']['voz']['resultado'], 'parece_um_falante')
        self.assertEqual(C.analisar(self.mundo(.3, candidata='nova'))['candidatas']['voz']['resultado'], 'nao_parece_nenhum')

    def test_nota_alta_sozinha_nao_quer_dizer_nada(self):
        C = carregar('calibrar_similaridade'); r = C.analisar(self.mundo(.8, candidata='nova')); v = r['candidatas']['voz']
        self.assertGreater(v['mediana'], .85); self.assertNotEqual(v['resultado'], 'parece_um_falante')      # voz inédita com nota de 'cópia'

    def test_poucos_dados_ou_medida_ruim_e_inconclusivo(self):
        C = carregar('calibrar_similaridade')
        for d in (self.mundo(.3, F=6), self.mundo(.3, falas=3), self.mundo(.97)):
            self.assertEqual(C.analisar(d)['candidatas']['voz']['resultado'], 'inconclusivo')
        d = self.mundo(.3); d['candidatas']['voz'] = [l[:5] for l in d['candidatas']['voz']]; self.assertEqual(C.analisar(d)['candidatas']['voz']['resultado'], 'inconclusivo')
        d['genuinos'][0][1] = float('nan')
        with self.assertRaises(ValueError):
            C.analisar(d)

    def test_limiar_respeita_o_far(self):
        C = carregar('calibrar_similaridade'); x = np.arange(1000) / 1000; self.assertAlmostEqual(C.taxas(x, x, C.limiar(x))[1], .01)


@unittest.skipUnless(np, 'numpy não instalado')
class TestRepeticao(unittest.TestCase):
    def test_igual_deslocado_e_diferente(self):
        R = carregar('repeticao_visual'); q = np.zeros((R.A, R.L, 3), np.uint8); q[10:30, 8:20] = 200; d = np.roll(q, 1, 1); o = np.zeros_like(q); o[36:44, 4:32] = 200; f = q.copy(); f[..., 2] = 255
        n = lambda a, b: R.parecido(R.assinatura(a), R.assinatura(b))
        self.assertAlmostEqual(n(q, q), 1, places=3); self.assertGreater(n(q, d), n(q, o)); self.assertLess(n(q, o), .5); self.assertLess(n(q, f), R.PERTO)


if __name__ == '__main__':
    unittest.main()
