"""Direção de arte com rigor (docs/DIRECAO_ARTE_RIGOR.md): EI-050–057
declarados passam; declaração ausente/parcial/fraca reprova item a
item; EI-049 (prova aprovada) e legados sem declaração silenciam."""
import copy
import json
import unittest
from pathlib import Path

from ei.producao import direcao_arte
from ei.producao.estoque import FORA
from ei.producao.roteiro import RoteiroInvalido

R = Path(__file__).resolve().parents[1] / 'roteiros'


def carregar(n):
    return json.loads(next(R.glob(f'ei-{n}-*.json'))
                      .read_text(encoding='utf-8'))


class TestDirecaoArteDeclarada(unittest.TestCase):
    def test_ei050_a_ei057_passam(self):
        for n in range(50, 58):
            with self.subTest(n=n):
                r = carregar(f'{n:03d}')
                self.assertEqual(direcao_arte.validar(r), [])
                obj = r['direcao_arte']['objeto_central']
                self.assertTrue(obj['reconhecivel_sem_etiqueta'])
                self.assertGreaterEqual(len(obj['geometria_real']), 3)
                self.assertEqual(
                    set(r['direcao_arte']['assinatura_marca']),
                    direcao_arte.ASSINATURA)

    def test_ei049_prova_sem_declaracao_silencia(self):
        r = carregar('049')
        r.pop('direcao_arte', None)
        self.assertFalse(direcao_arte.obrigatorio(r))
        self.assertEqual(direcao_arte.validar(r), [])

    def test_legado_sem_declaracao_silencia(self):
        r = carregar('048')
        r.pop('direcao_arte', None)
        self.assertEqual(direcao_arte.validar(r), [])

    def test_portao_fora_do_hash_de_estoque(self):
        # Portão de QA não desenha: mudar a regra não refaz vídeo
        # pronto (mesmo princípio de planos.py).
        self.assertIn('direcao_arte.py', FORA)


class TestDirecaoArteReprova(unittest.TestCase):
    def setUp(self):
        self.r = carregar('050')

    def reprova(self, mutacao):
        r = copy.deepcopy(self.r)
        mutacao(r)
        with self.assertRaises(RoteiroInvalido):
            direcao_arte.validar(r)

    def test_sem_declaracao_no_ei050(self):
        self.reprova(lambda r: r.pop('direcao_arte'))

    def test_objeto_so_pela_etiqueta(self):
        self.reprova(lambda r: r['direcao_arte']['objeto_central']
                     .update(reconhecivel_sem_etiqueta=False))

    def test_geometria_vaga_ou_curta(self):
        self.reprova(lambda r: r['direcao_arte']['objeto_central']
                     .update(geometria_real=['retângulo laranja',
                                             'forma bonita',
                                             'coisa grande']))
        self.reprova(lambda r: r['direcao_arte']['objeto_central']
                     .update(geometria_real=[
                         'raias separadas por cordas flutuantes',
                         'blocos de partida na cabeceira']))

    def test_geometria_repetida(self):
        traco = 'raias separadas por cordas flutuantes com boias'
        self.reprova(lambda r: r['direcao_arte']['objeto_central']
                     .update(geometria_real=[traco, traco, traco]))

    def test_sem_teste_1s(self):
        self.reprova(lambda r: r['direcao_arte']['objeto_central']
                     .pop('teste_1s'))

    def test_assinatura_sem_carimbo(self):
        self.reprova(lambda r: r['direcao_arte'].update(
            assinatura_marca=['faixa_tinta', 'grade_projeto',
                              'capitao_prancheta_viva']))

    def test_assinatura_fora_do_catalogo(self):
        self.reprova(lambda r: r['direcao_arte'].update(
            assinatura_marca=['faixa_tinta', 'grade_projeto',
                              'capitao_prancheta_viva', 'carimbo',
                              'faixa_amarela']))

    def test_elemento_de_cena_nao_declarado(self):
        for elemento in direcao_arte.CENA:
            with self.subTest(elemento=elemento):
                self.reprova(
                    lambda r, e=elemento: r['direcao_arte'].pop(e))

    def test_declaracao_fraca_em_legado_tambem_reprova(self):
        # Opt-in não é declaração pela metade: presente, valida.
        r = carregar('048')
        r['direcao_arte'] = copy.deepcopy(self.r['direcao_arte'])
        r['direcao_arte']['objeto_central'][
            'reconhecivel_sem_etiqueta'] = False
        with self.assertRaises(RoteiroInvalido):
            direcao_arte.validar(r)


if __name__ == '__main__':
    unittest.main()
