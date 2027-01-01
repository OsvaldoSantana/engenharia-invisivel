"""Pressão no chão: elefante contra salto fino. Modos: duelo, marcas, afunda, espalha."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2


def _elefante(ctx, x, y, s, t=0.0):
    """(x, y) = chão; s = comprimento do corpo."""
    c = '#8D93A8'
    for dx in (-.3, -.12, .14, .32):
        ret_arredondado(ctx, x + dx * s - .075 * s, y - .36 * s, .15 * s, .36 * s, .03 * s); preencher(ctx, c, lw=8)
    ctx.save(); ctx.translate(x, y - .52 * s); ctx.scale(1.5, 1); ctx.new_path(); ctx.arc(0, 0, .3 * s, 0, 2 * math.pi); ctx.restore(); preencher(ctx, c, lw=9)
    hx, hy = x + .5 * s, y - .62 * s; b = .03 * s * math.sin(t * 3)
    ctx.move_to(hx + .1 * s, hy); ctx.curve_to(hx + .3 * s, hy + .1 * s, hx + .22 * s + b, hy + .4 * s, hx + .3 * s + b, hy + .46 * s); preencher(ctx, None, lw=.13 * s); ctx.move_to(hx + .1 * s, hy); ctx.curve_to(hx + .3 * s, hy + .1 * s, hx + .22 * s + b, hy + .4 * s, hx + .3 * s + b, hy + .46 * s); preencher(ctx, None, lw=.1 * s, stroke=cor(c))
    ctx.new_path(); ctx.arc(hx, hy, .19 * s, 0, 2 * math.pi); preencher(ctx, c, lw=9)
    ctx.save(); ctx.translate(hx - .13 * s, hy); ctx.scale(.75, 1); ctx.new_path(); ctx.arc(0, 0, .17 * s, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#B9BED1', lw=8)
    ctx.new_path(); ctx.arc(hx + .08 * s, hy - .05 * s, .035 * s, 0, 2 * math.pi); preencher(ctx, 'branco', lw=5); ctx.new_path(); ctx.arc(hx + .09 * s, hy - .05 * s, .015 * s, 0, 2 * math.pi); preencher(ctx, '#14122A', lw=0)


def _salto(ctx, x, y, s, c='vermelho'):
    """Sapato de salto fino; (x, y) = ponta do salto."""
    ctx.move_to(x - .02 * s, y); ctx.line_to(x + .03 * s, y); ctx.line_to(x + .1 * s, y - .42 * s); ctx.curve_to(x + .4 * s, y - .3 * s, x + .55 * s, y - .08 * s, x + .7 * s, y - .06 * s)
    ctx.line_to(x + .98 * s, y - .03 * s); ctx.curve_to(x + 1.0 * s, y - .16 * s, x + .8 * s, y - .2 * s, x + .7 * s, y - .22 * s); ctx.curve_to(x + .5 * s, y - .3 * s, x + .3 * s, y - .56 * s, x + .16 * s, y - .72 * s)
    ctx.line_to(x - .06 * s, y - .7 * s); ctx.curve_to(x - .1 * s, y - .5 * s, x - .02 * s, y - .3 * s, x - .02 * s, y); ctx.close_path(); preencher(ctx, c, lw=9)


def pisada(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'duelo'); k = ease_out_cubic(clamp(t / .9))
    raiox_fundo(ctx, W, H, t) if m == 'afunda' and v.get('raiox') else fundo(ctx, W, H, 'noite1', '#1E5AA8' if m != 'marcas' else 'roxo', t=t, bolinhas=m == 'marcas')
    if m == 'duelo':
        ctx.rectangle(0, 1130, W, H); preencher(ctx, '#7A5230', lw=8); _elefante(ctx, 330, 1130, 520, t); _salto(ctx, 790, 1130, 210)
        texto(ctx, v.get('lado_a', 'ELEFANTE'), 330, 560, 66, 'cinza', contorno=12, largura_max=560); texto(ctx, v.get('lado_b', 'SALTO FINO'), 885, 850, 60, 'vermelho', contorno=12, largura_max=262)
        if v.get('lado_b'):
            texto(ctx, 'UMA PESSOA DE', 885, 780, 44, 'branco', contorno=10, largura_max=300)
    elif m == 'marcas':
        texto(ctx, 'A MARCA NO CHÃO', CX, 440, 58, 'branco', contorno=12)
        ctx.new_path(); ctx.arc(330, 780, 230 * k + 1, 0, 2 * math.pi); preencher(ctx, '#8D93A8', lw=9)
        a = 230 * 2 / v.get('diametro_cm', 40); ctx.rectangle(860 - a / 2, 780 - a / 2, a, a); preencher(ctx, 'vermelho', lw=3)
        ctx.new_path(); ctx.arc(860, 780, 60 + 6 * math.sin(t * 5), 0, 2 * math.pi); preencher(ctx, None, lw=7, stroke=cor('amarelo'))
        texto(ctx, v.get('lado_a', ''), 330, 1090, 78, 'cinza', contorno=14, largura_max=480); texto(ctx, v.get('lado_b', ''), 850, 1090, 78, 'vermelho', contorno=14, largura_max=380); texto(ctx, 'uma pata', 330, 1170, 48, 'branco', contorno=10); texto(ctx, 'a ponta do salto', 845, 1170, 48, 'branco', contorno=10, largura_max=350)
    elif m == 'afunda':
        rx = v.get('raiox'); ctx.rectangle(0, 900, W, H); preencher(ctx, cor('laranja', .15) if rx else '#7A5230', lw=8, stroke=cor('raiox_linha') if rx else (.08, .07, .16))
        for i in range(-2, 3):
            seta(ctx, 300 + i * 70, 915, 300 + i * 70, 915 + 60 * k, 'vermelho', lw=12)
        seta(ctx, 800, 915, 800, 915 + 250 * k, 'vermelho', lw=26); ret_arredondado(ctx, 120, 560, 360, 336, 60); preencher(ctx, '#8D93A8', lw=9)
        for i in range(3):
            ctx.new_path(); ctx.arc(190 + i * 110, 896, 42, math.pi, 2 * math.pi); preencher(ctx, '#E8E2C8', lw=7)
        _salto(ctx, 798, 897, 240)
        if v.get('lado_a') and t > .3:
            texto(ctx, v['lado_a'], 300, 440, 84 * pop(t - .3, .3), 'cinza', contorno=14, largura_max=420); texto(ctx, v['lado_b'], 820, 440, 84 * pop(t - .3, .3), 'vermelho', contorno=14, largura_max=420); [texto(ctx, v.get('rotulo', ''), x, 515, 46, 'branco', contorno=10) for x in ((300, 820) if v['lado_b'] else (300,))]
    elif m == 'espalha':
        ctx.rectangle(0, 900, W, H); preencher(ctx, '#7A5230', lw=8)
        for x, larg, c, L in ((290, 90, 'vermelho', 190), (770, 380, 'verde', 60)):
            ctx.rectangle(x - 45, 520, 90, 420); preencher(ctx, 'cinza', lw=9)
            if larg > 90:
                ctx.rectangle(x - larg / 2, 930, larg, 80); preencher(ctx, 'cinza', lw=9)
            y = 1015 if larg > 90 else 945; n = 5 if larg > 90 else 1
            for i in range(n):
                xx = x + (i - (n - 1) / 2) * 80; seta(ctx, xx, y, xx, y + L * k, c, lw=14 if n > 1 else 28)
            texto(ctx, 'COM SAPATA' if larg > 90 else 'SEM', x, 470, 60, c, contorno=12)
    if v.get('aviso'):
        texto(ctx, v['aviso'], CX, 165, 46, 'branco', contorno=10)
    _tela(ctx, v, t, y=270)
