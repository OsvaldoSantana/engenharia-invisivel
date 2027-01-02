"""O vídeo ensina que nada fica sem escora: a casca da máquina precisa cobrir o último anel durante todo o empurrão."""
import unittest
from unittest import mock

import cairocffi as cairo

from ei.producao import H, W, cenas_tunel
from ei.producao.cenas import CENAS


class TestTunelEscorado(unittest.TestCase):
    def test_casca_cobre_o_ultimo_anel_em_todo_instante(self):
        for modo in cenas_tunel.EMPURRA:
            for i in range(31):
                visto = {}
                maquina, macacos = cenas_tunel._maquina, cenas_tunel._macacos
                with mock.patch.object(cenas_tunel, '_maquina', side_effect=lambda ctx, xf, t, comp, **k: (visto.update(cauda=xf - comp), maquina(ctx, xf, t, comp, **k))[1]), \
                     mock.patch.object(cenas_tunel, '_macacos', side_effect=lambda ctx, a, b, t, **k: (visto.update(apoio=a), macacos(ctx, a, b, t, **k))[1]):
                    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 8, H // 8); c = cairo.Context(s); c.scale(.125, .125)
                    CENAS['tunel'](c, i / 10, 3.0, {'tipo': 'tunel', 'modo': modo})
                self.assertLess(visto['cauda'] + 10, visto['apoio'], (modo, i))


if __name__ == '__main__':
    unittest.main()
