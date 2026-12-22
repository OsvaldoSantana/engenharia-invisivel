"""Ícone e capa do canal, desenhados com o mesmo motor dos vídeos. Uso: PYTHONPATH=src python scripts/identidade.py"""
from pathlib import Path

import cairocffi as cairo

from ei.producao import desenho as D

SAIDA = Path(__file__).resolve().parents[1] / 'identidade'


def fundo(ctx, w, h):
    g = cairo.RadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w * .6)
    g.add_color_stop_rgb(0, *D.cor('raiox2')); g.add_color_stop_rgb(1, *D.cor('raiox1'))
    ctx.set_source(g); ctx.paint()
    D.set_cor(ctx, D.cor('raiox_linha', .10)); ctx.set_line_width(2)
    for i in range(0, w, 80):
        ctx.move_to(i, 0); ctx.line_to(i, h)
    for j in range(0, h, 80):
        ctx.move_to(0, j); ctx.line_to(w, j)
    ctx.stroke()


def predio_raiox(ctx, x, base, w, h):
    """Metade de fora, metade em raio-x, com a carga descendo pelo pilar."""
    topo, meio = base - h, x + w / 2
    ctx.rectangle(x, topo, w / 2, h); D.preencher(ctx, 'laranja', 0)
    for i in range(3):
        ctx.rectangle(x + w * .13, topo + h * (.13 + .29 * i), w * .22, h * .16); D.preencher(ctx, 'amarelo', w * .025)
    ctx.rectangle(meio, topo, w / 2, h); D.preencher(ctx, 'raiox2', 0)
    D.set_cor(ctx, 'raiox_linha'); ctx.set_line_width(w * .035)
    for i in range(1, 3):
        ctx.move_to(meio, topo + h * i / 3); ctx.line_to(x + w, topo + h * i / 3)
    ctx.stroke()
    ctx.rectangle(x, topo, w, h); D.preencher(ctx, None, w * .06, D.cor('branco'))
    ctx.move_to(meio, topo); ctx.line_to(meio, base); D.preencher(ctx, None, w * .04, D.cor('branco'))
    D.seta(ctx, x + w * .75, topo + h * .08, x + w * .75, base - h * .06, 'vermelho', w * .11)


def icone(n=800):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s)
    fundo(c, n, n)
    predio_raiox(c, n * .26, n * .82, n * .48, n * .62)
    s.write_to_png(str(SAIDA / 'icone.png'))


def capa(w=2560, h=1440):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    fundo(c, w, h)
    # só o miolo de 1546x423 aparece em todos os aparelhos
    predio_raiox(c, 560, 895, 250, 340)
    D.texto(c, 'ENGENHARIA', 1390, 640, 125, 'branco', largura_max=1020)
    D.texto(c, 'INVISÍVEL', 1390, 775, 125, 'amarelo', largura_max=1020)
    D.texto(c, 'o que segura (e derruba) o mundo', 1390, 880, 50, 'raiox_linha', contorno=8, largura_max=1020)
    s.write_to_png(str(SAIDA / 'capa.png'))


if __name__ == '__main__':
    SAIDA.mkdir(exist_ok=True); icone(); capa()
