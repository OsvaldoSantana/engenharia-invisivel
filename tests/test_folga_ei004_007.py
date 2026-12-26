"""EI-007: a ressalva miúda não encosta na legenda. EI-004: a seta não cobre 'setas ilustrativas'."""
import json
import unittest
from pathlib import Path

try:
    import cairocffi as cairo
    from ei.producao import H, W, cenas_tabua, legenda
except (ImportError, OSError):
    cairo = None


def faixa(desenha):
    """(topo, base) da tinta, em pixels."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); desenha(cairo.Context(s)); s.flush()
    b = bytes(s.get_data()); L = s.get_stride(); ys = [y for y in range(H) if any(b[y * L + 3:(y + 1) * L:4])]
    return ys[0], ys[-1]


@unittest.skipUnless(cairo, 'cairo não instalado')
class TestFolga(unittest.TestCase):
    def test_folga(self):
        r = json.loads((Path(__file__).resolve().parents[1] / 'roteiros/ei-007-tabua-deitada-ou-em-pe.json').read_text(encoding='utf-8'))
        ZOOM = 1.06      # maior aproximação da câmera em montagem.py (soco de entrada)

        def aviso(c):
            c.translate(W / 2, H * .42); c.scale(ZOOM, ZOOM); c.translate(-W / 2, -H * .42)
            cenas_tabua.texto(c, r['cenas'][4]['visual']['rodape'], W / 2, cenas_tabua.Y_RODAPE, 44, 'branco', contorno=10)
        _, base = faixa(aviso)
        topo, _ = faixa(lambda c: legenda.desenhar(c, [[('ÁÊÕ', 0, 1), ('Ç', 1, 2)]], .5, W))
        self.assertGreaterEqual(topo - base, 12)      # px, no pior instante

    def test_seta_nao_cobre_o_aviso(self):
        r = json.loads((Path(__file__).resolve().parents[1] / 'roteiros/ei-004-pilar-redondo-ou-quadrado.json').read_text(encoding='utf-8'))
        a, b = r['cenas'][16]['visual']['forcas']; self.assertAlmostEqual(b / a, .68)      # a proporção é a da conta; só o tamanho do desenho mudou
        _, base = faixa(lambda c: cenas_tabua.texto(c, 'setas ilustrativas, sem escala', W / 2, 474, 38, 'cinza', contorno=8))
        self.assertGreater(710 - 230 * a - (8 + 22 * a), base)


if __name__ == '__main__':
    unittest.main()
