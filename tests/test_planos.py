"""QA de planos (docs/QA_PLANOS.md): lote 5 anotado passa; roteiro
ruim reprova item a item."""
import copy
import json
import unittest
from pathlib import Path

from ei.producao import planos
from ei.producao.roteiro import RoteiroInvalido

R = Path(__file__).resolve().parents[1] / 'roteiros'


def carregar(n):
    return json.loads(next(R.glob(f'ei-{n}-*.json'))
                      .read_text(encoding='utf-8'))


class TestPlanosLote5(unittest.TestCase):
    def test_ei049_a_ei057_passam(self):
        for n in range(49, 58):
            with self.subTest(n=n):
                r = carregar(f'{n:03d}')
                self.assertEqual(planos.validar(r), [])
                distintos = {c['plano'] for c in r['cenas']}
                self.assertGreaterEqual(len(distintos), 4)

    def test_legado_sem_declaracao_silencia(self):
        r = carregar('048')
        for c in r['cenas']:
            c.pop('plano', None)
        self.assertEqual(planos.validar(r), [])

    def test_sem_declaracao_no_lote5_reprova(self):
        r = carregar('049')
        for c in r['cenas']:
            c.pop('plano', None)
        with self.assertRaises(RoteiroInvalido):
            planos.validar(r)


class TestPlanosRoteiroRuim(unittest.TestCase):
    def setUp(self):
        self.r = carregar('049')

    def reprova(self, mutacao):
        r = copy.deepcopy(self.r)
        mutacao(r)
        with self.assertRaises(RoteiroInvalido):
            planos.validar(r)

    def test_plano_repetido_consecutivo(self):
        self.reprova(lambda r: r['cenas'][1].update(
            plano=r['cenas'][0]['plano']))

    def test_poucos_planos_distintos(self):
        def mut(r):
            for i, c in enumerate(r['cenas']):
                c['plano'] = 'geral' if i % 2 else 'diagrama'
        self.reprova(mut)

    def test_conta_sem_recurso(self):
        conta = next(i for i, c in enumerate(self.r['cenas'])
                     if c['visual'].get('valores'))
        self.reprova(lambda r: r['cenas'][conta].update(
            recurso_didatico=[]))

    def test_sem_estimulo_por_mais_de_3s(self):
        self.reprova(lambda r: r['cenas'][19].update(
            estimulo_em_s=[0]))

    def test_payoff_sem_comparacao(self):
        p = self.r['humor']['cena_payoff']
        self.reprova(lambda r: r['cenas'][p].update(
            plano='geral', recurso_didatico=['contagem']))

    def test_payoff_sem_reacao_capitao(self):
        p = self.r['humor']['cena_payoff']
        self.reprova(lambda r: r['cenas'][p].pop('reacao_capitao'))

    def test_sem_mini_revelacao(self):
        self.reprova(lambda r: r['cenas'][1].update(
            fala='Vamos ver essa conta com calma agora.'))

    def test_fala_repetida_eco(self):
        self.reprova(lambda r: r['cenas'][18].update(
            fala=r['cenas'][17]['fala']))


if __name__ == '__main__':
    unittest.main()
