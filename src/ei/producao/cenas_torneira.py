"""Torneira pingando. Modos: pinga, gota (raio-x), balde, caixas."""
import math

from . import W, H
from .desenho import boneco, caixa_agua, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2


def _gota(ctx, x, y, r, c='ciano', lw=7):
    ctx.move_to(x, y - r * 1.9); ctx.curve_to(x + r * .3, y - r, x + r, y - r * .5, x + r, y)
    ctx.arc(x, y, r, 0, math.pi); ctx.curve_to(x - r, y - r * .5, x - r * .3, y - r, x, y - r * 1.9); ctx.close_path(); preencher(ctx, c, lw=lw)


def _torneira(ctx, x, y):
    ctx.rectangle(x - 460, y - 60, 330, 70); preencher(ctx, 'cinza', lw=9)
    ret_arredondado(ctx, x - 200, y - 90, 250, 110, 50); preencher(ctx, 'cinza', lw=9)
    ctx.rectangle(x - 45, y - 10, 90, 90); preencher(ctx, 'cinza', lw=9)
    ctx.rectangle(x - 118, y - 150, 36, 66); preencher(ctx, '#8D93A8', lw=8); ret_arredondado(ctx, x - 190, y - 186, 180, 42, 20); preencher(ctx, 'vermelho', lw=8)


def _balde(ctx, t, dur):
    k = ease_out_cubic(clamp(t / max(.8, dur * .45))); x0, x1, y0, y1 = CX - 230, CX + 230, 640, 1130
    ctx.move_to(x0, y0); ctx.line_to(x1, y0); ctx.line_to(x1 - 60, y1); ctx.line_to(x0 + 60, y1); ctx.close_path(); preencher(ctx, '#5A6078', lw=10)
    yy = y1 - 12 - (y1 - y0 - 40) * k; q = (yy - y0) / (y1 - y0) * 60 + 14
    ctx.move_to(x0 + q, yy); ctx.line_to(x1 - q, yy); ctx.line_to(x1 - 72, y1 - 12); ctx.line_to(x0 + 72, y1 - 12); ctx.close_path(); preencher(ctx, 'ciano', lw=0)
    ctx.new_path(); ctx.arc(CX, y0, 230, math.pi, 2 * math.pi); preencher(ctx, None, lw=12, stroke=cor('cinza')); _gota(ctx, CX, 560 + 60 * ((t * 1.5) % 1), 20)


def torneira(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'pinga')
    raiox_fundo(ctx, W, H, t) if m == 'gota' else fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    if m == 'pinga':
        _torneira(ctx, CX + 40, 560); f = (t * v.get('ritmo', 1.0)) % 1
        if f < .45:
            _gota(ctx, CX + 40, 660 + 14 * f, 26 * (.3 + f))
        else:
            _gota(ctx, CX + 40, 672 + 440 * ((f - .45) / .55) ** 2, 26)
        ctx.move_to(CX - 130, 1020); ctx.line_to(CX + 210, 1020); ctx.line_to(CX + 170, 1190); ctx.line_to(CX - 90, 1190); ctx.close_path(); preencher(ctx, '#5A6078', lw=9)
        if v.get('valor'):
            texto(ctx, v['valor'], 830, 800, 96 * pop(t - .2, .3) if t > .2 else 1, 'amarelo', contorno=16, largura_max=340); texto(ctx, v.get('rotulo', ''), 830, 880, 46, 'branco', contorno=10, largura_max=340)
        boneco(ctx, 180, 1190, 380, v.get('cara', 'surpreso'), None, t)
    elif m == 'gota':
        k = .55 + .45 * ease_out_cubic(clamp(t / max(1, dur * .6))) if not v.get('cai') else 1; y = 515 + 285 * k      # o topo da gota fica preso na boca
        if v.get('cai'):
            y += 1500 * max(0.0, (t - .45 * dur) / max(.3, .3 * dur)) ** 2
        ctx.rectangle(CX - 150, 420, 300, 130); preencher(ctx, cor('raiox_linha', .3), lw=9, stroke=cor('raiox_linha'))
        _gota(ctx, CX, y, 150 * k, cor('ciano', .6))
        if v.get('cai') and t > .66 * dur:      # "e já começa outra"
            q = .14 + .42 * ease_out_cubic(clamp((t - .66 * dur) / max(.3, .34 * dur))); _gota(ctx, CX, 515 + 285 * q, 150 * q, cor('ciano', .6))
        if not v.get('cai'):
            for s in (-1, 1):
                seta(ctx, CX + s * 215, 780, CX + s * 175, 600, 'verde', lw=16)
            texto(ctx, 'A PELE SEGURA', CX, 1100, 66, 'verde', contorno=12)
        seta(ctx, CX, y - 10, CX, y + 120 * k, 'vermelho', lw=18)
        if v.get('cai'):
            texto(ctx, 'O PESO GANHA', CX, 1130, 74, 'vermelho', contorno=14)
    elif m == 'balde' and v.get('_dois'):
        for i, dx in enumerate((-250, 250)):
            ctx.save(); ctx.translate(CX + dx, 1010); ctx.scale(.8, .8); ctx.translate(-CX, -950); _balde(ctx, t, dur); ctx.restore()
        texto(ctx, v.get('valor', ''), CX, 440, 120, 'amarelo', contorno=22); texto(ctx, v.get('rotulo', ''), CX, 550, 62, 'branco', contorno=12)
    elif m == 'balde':
        _balde(ctx, t, dur); texto(ctx, v.get('valor', ''), CX, 880, 130, 'amarelo', contorno=22); texto(ctx, v.get('rotulo', ''), CX, 1200, 62, 'branco', contorno=12)
    elif m == 'caixas':
        n = v.get('n', 8)
        for i in range(n):
            l, c = divmod(i, 4)
            if t > .15 + i * .09:
                caixa_agua(ctx, 180 + c * 240, 760 + l * 280, 190 * pop(t - .15 - i * .09, .3))
        texto(ctx, v.get('valor', ''), CX, 430, 120, 'amarelo', contorno=20); texto(ctx, v.get('rotulo', ''), CX, 1160, 58, 'branco', contorno=12)
    _tela(ctx, v, t, y=270)
