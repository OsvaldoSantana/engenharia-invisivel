"""Capa 1280×720 do vídeo longo: o mundo do vídeo num instante escolhido, com duas ou três palavras enormes.

Uso: PYTHONPATH=src python -m ei.longo.capa longos/el-001-….json capa.png
"""
import json
import sys
from pathlib import Path

import cairocffi as cairo

from ..producao.desenho import boneco, seta, texto
from . import rio
from .motor import ZERO


def capa(r, destino):
    v = r['capa']; W, H = 1280, 720; sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sf); s = {**ZERO, **v['set']}; cx, cy, z = v['cam']
    c.save(); c.translate(W * v.get('eixo', .5), H / 2); c.scale(z, z); c.translate(-cx, -cy); rio.desenhar(c, 3.2, s)
    for x, y, tam, cara, tom, vira in v.get('gente', []):
        boneco(c, x, y, tam, cara, None, 1.0, tom, vira=vira, epi=True)
    c.restore()
    for x1, y1, x2, y2 in v.get('setas', []):
        seta(c, x1, y1, x2, y2, 'vermelho', lw=30)
    for t, x, y, tam, tom in v['textos']:
        texto(c, t, x, y, tam, tom, contorno=tam * .2)
    sf.write_to_png(str(destino)); return destino


if __name__ == '__main__':
    print(capa(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')), sys.argv[2]))
