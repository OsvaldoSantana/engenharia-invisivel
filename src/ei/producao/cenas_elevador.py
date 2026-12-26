"""Elevador de cabo e contrapeso. Modos: poco, gangorra. `carga` = pessoas na cabine; `sobe` = para onde a cabine tende a ir."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, seta, texto

CX = W / 2
XC, XP, POLIA = 380, 780, 590


def elevador(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'poco'); rx = v.get('raiox'); lin = cor('raiox_linha') if rx else (.08, .07, .16)
    raiox_fundo(ctx, W, H, t) if rx else fundo(ctx, W, H, 'noite1', '#1E5AA8' if m == 'poco' else 'roxo', t=t, bolinhas=m != 'poco')
    n = v.get('carga', 0); cores = ['ciano', 'rosa', 'laranja', 'verde', 'amarelo']
    if m == 'poco':
        ctx.rectangle(170, 360, 760, 860); preencher(ctx, cor('ciano', .08) if rx else '#2A2E45', lw=10, stroke=lin)
        d = {'cima': -1, 'baixo': 1}.get(v.get('sobe'), 0); a = 70 * d * ease_in_out(clamp(t / max(1, dur * .8))) if d else 130 * math.sin(t * .9) * (not v.get('parado'))
        yc, yp = 930 + a * .55, 930 - a * .55
        for x, y in ((XC, yc - 130), (XP, yp - 130)):
            ctx.move_to(x, POLIA); ctx.line_to(x, y); preencher(ctx, None, lw=12, stroke=cor('cinza'))
        ctx.new_path(); ctx.arc(CX + 40, POLIA, 200, math.pi, 2 * math.pi); preencher(ctx, None, lw=12, stroke=cor('cinza'))
        ctx.new_path(); ctx.arc(CX + 40, POLIA, 190, 0, 2 * math.pi); preencher(ctx, '#8D93A8', lw=10); g = a / 190
        for i in range(3):
            ctx.move_to(CX + 40, POLIA); ctx.line_to(CX + 40 + 170 * math.cos(g + i * 2.09), POLIA + 170 * math.sin(g + i * 2.09)); preencher(ctx, None, lw=9)
        ctx.rectangle(XC - 150, yc - 130, 300, 260); preencher(ctx, cor('ciano', .3) if rx else '#E8E2C8', lw=10, stroke=lin)
        for i in range(n):
            boneco(ctx, XC - 105 + (i % 4) * 70, yc + (45 if i < 4 and n > 4 else 124), 170 if n > 4 else 220, 'feliz', None, t + i, cor_corpo=cores[i % 5])
        for i in range(4):
            ctx.rectangle(XP - 85, yp - 130 + i * 68, 170, 64); preencher(ctx, cor('laranja', .55) if rx else '#6B7086', lw=8, stroke=lin)
        texto(ctx, v.get('cabine', 'CABINE'), XC, yc + 180, 62, 'ciano', contorno=12, largura_max=340); texto(ctx, v.get('contra', 'CONTRAPESO'), XP, yp + 190, 62, 'laranja', contorno=12, largura_max=270)
        if d:
            seta(ctx, 215, yc + 40 * -d, 215, yc + 130 * d, 'verde', lw=20); seta(ctx, 900, yp + 40 * d, 900, yp - 130 * d, 'verde', lw=20)
    else:      # gangorra: compara os dois pesos
        dif = v.get('_pende', 0) * ease_out_cubic(clamp(t / .9)) * .16; ctx.move_to(CX, 860); ctx.line_to(CX - 80, 1120); ctx.line_to(CX + 80, 1120); ctx.close_path(); preencher(ctx, 'amarelo', lw=9)
        ctx.save(); ctx.translate(CX, 850); ctx.rotate(dif); ctx.rectangle(-400, -18, 800, 36); preencher(ctx, 'cinza', lw=9)
        ctx.rectangle(-390, -258, 240, 240); preencher(ctx, '#E8E2C8', lw=9)
        for i in range(n):
            boneco(ctx, -350 + (i % 4) * 53, -26 - (90 if i > 3 else 0), 130, 'feliz', None, t + i, cor_corpo=cores[i % 5])
        for i in range(4):
            ctx.rectangle(190, -76 - i * 60, 180, 58); preencher(ctx, '#6B7086', lw=8)
        ctx.restore()
        texto(ctx, v.get('cabine', ''), 270, 1180, 72, 'ciano', contorno=14, largura_max=420); texto(ctx, v.get('contra', ''), 810, 1180, 72, 'laranja', contorno=14, largura_max=420)
        if v.get('valor') and t > .5:
            texto(ctx, v['valor'], CX, 430, 130 * pop(t - .5, .3), 'verde', contorno=22); texto(ctx, v.get('rotulo', ''), CX, 520, 52, 'branco', contorno=11)
    _tela(ctx, v, t, y=270)
