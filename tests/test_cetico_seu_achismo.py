"""Seu Achismo, o cético recorrente (docs/CETICO_SEU_ACHISMO.md).

Confere as 5 expressões desenhando e distintas, a silhueta em preto
diferente da do Capitão, expressão inválida recusada e o opt-in no
hash de estoque (quem não usa o cético não refaz vídeo pronto).
"""
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, cetico as C, mascote as M  # noqa: E402


def _render(desenha, t=1.0):
    import cairocffi as cairo
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
    ctx = cairo.Context(sup)
    ctx.scale(.5, .5)
    desenha(ctx, t)
    return bytes(sup.get_data())


class TestCetico(unittest.TestCase):
    def test_nome_e_expressoes(self):
        self.assertEqual(C.NOME, 'Seu Achismo')
        self.assertEqual(C.EXPRESSOES,
                         ('duvida', 'aposta', 'trava', 'espanto',
                          'convertido'))

    def test_expressoes_desenham_e_sao_distintas(self):
        imagens = set()
        for expr in C.EXPRESSOES:
            for t in (0.0, 0.5, 1.6):
                img = _render(lambda ctx, tt, e=expr:
                              C.cetico(ctx, 540, 1250, 700, tt, expressao=e),
                              t=t)
                self.assertTrue(any(img), f'{expr} t={t} vazio')
            imagens.add(_render(lambda ctx, tt, e=expr:
                                C.cetico(ctx, 540, 1250, 700, tt,
                                         expressao=e)))
        self.assertEqual(len(imagens), len(C.EXPRESSOES))

    def test_silhueta_preta_diferente_do_capitao(self):
        achismo = _render(lambda ctx, t: C.cetico(
            ctx, 540, 1250, 700, t, expressao='duvida', silhueta=True))
        capitao = _render(lambda ctx, t: M.mascote(
            ctx, 540, 1250, 700, t, expressao='neutro'))
        self.assertTrue(any(achismo))
        self.assertNotEqual(achismo, capitao)

    def test_expressao_invalida_recusada_e_opt_in(self):
        with self.assertRaises(ValueError):
            _render(lambda ctx, t: C.cetico(ctx, 540, 1250, 700, t,
                                            expressao='bravo'))
        estoque = (RAIZ / 'src/ei/producao/estoque.py').read_text(
            encoding='utf-8')
        self.assertIn("'cetico'", estoque)


if __name__ == '__main__':
    unittest.main()
