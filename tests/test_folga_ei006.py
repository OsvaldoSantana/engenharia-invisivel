"""A ressalva miúda do EI-006 não encosta na legenda, mesmo com acento e palavra em destaque."""
import json
import unittest
from pathlib import Path

try:
    import cairocffi as cairo
    from ei.producao import H, W, cenas_rio, legenda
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
        r = json.loads((Path(__file__).resolve().parents[1] / 'roteiros/ei-006-pilar-dentro-do-rio.json').read_text(encoding='utf-8'))
        _, base = faixa(lambda c: cenas_rio.texto(c, r['cenas'][3]['visual']['rodape'], W / 2, cenas_rio.Y_RODAPE, 44, 'branco', contorno=10))
        topo, _ = faixa(lambda c: legenda.desenhar(c, [[('ÁÊÕ', 0, 1), ('Ç', 1, 2)]], .5, W))
        self.assertGreaterEqual(topo - base, 12)


if __name__ == '__main__':
    unittest.main()
