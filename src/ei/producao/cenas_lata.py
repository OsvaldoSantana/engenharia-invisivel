"""Lata de bebida. Modos: frente, embaixo, parede, pressao (raio-x), plano, arco."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, seta, texto

CX = W / 2


def _lata(ctx, x, topo, base, r, dom, c='#D9DCE6', stroke=(.08, .07, .16), corte=False):
    """Corte ou vista lateral. `dom` > 0: fundo para dentro; < 0: barriga para fora."""
    ctx.move_to(x - r * .8, topo); ctx.line_to(x + r * .8, topo); ctx.line_to(x + r, topo + 50); ctx.line_to(x + r, base - 46); ctx.line_to(x + r * .78, base)
    if corte or dom < 0:
        ctx.curve_to(x + r * .4, base - dom * 1.33, x - r * .4, base - dom * 1.33, x - r * .78, base)
    else:
        ctx.line_to(x - r * .78, base)
    ctx.line_to(x - r, base - 46); ctx.line_to(x - r, topo + 50); ctx.close_path(); preencher(ctx, c, lw=10, stroke=stroke)


def lata(ctx, t, dur, v):
    if v.get('_perto'):      # mesma cena, câmera mais perto
        ctx.save(); ctx.translate(0, 1000); ctx.scale(1.18, 1.18); ctx.translate(0, -1000)
        lata(ctx, t, dur, {**v, '_perto': None}); ctx.restore(); return
    from .cenas import _tela
    m = v.get('modo', 'frente'); k = ease_out_cubic(clamp(t / .8)); lin = cor('raiox_linha')
    raiox_fundo(ctx, W, H, t) if m == 'pressao' else fundo(ctx, W, H, 'noite1', '#1E5AA8' if m == 'frente' else 'roxo', t=t)
    if m == 'frente':
        g = .5 * ease_in_out(clamp((t - .4) / .9)) if v.get('vira') else 0
        ctx.save(); ctx.translate(CX + 60, 800); ctx.rotate(g); _lata(ctx, 0, -330, 330, 190, 0, '#FF5D8F'); ctx.rectangle(-190, -110, 380, 190); preencher(ctx, 'branco', lw=8); texto(ctx, 'LATA', 1, -15, 110, 'rosa', contorno=0); ctx.restore()
        boneco(ctx, 180, 1190, 400, 'surpreso', 'aponta', t)
    elif m == 'embaixo':
        for r, c in ((330, '#B9BED1'), (270, '#8D93A8'), (225, '#C7CBD8')):
            ctx.new_path(); ctx.arc(CX, 770, r * k + 1, 0, 2 * math.pi); preencher(ctx, c, lw=9)
        ctx.new_path(); ctx.arc(CX - 50, 720, 90 * k + 1, math.pi, 1.6 * math.pi); preencher(ctx, None, lw=16, stroke=cor('branco')); texto(ctx, 'O FUNDO, VISTO DE BAIXO', CX, 1170, 58, 'branco', contorno=12)
    elif m == 'parede':
        for x, c, s in ((330, 'cinza', v.get('valor', '')), (760, 'laranja', '')):
            ctx.rectangle(x - (9 if s else 14), 480, 18 if s else 28, 520); preencher(ctx, c, lw=6)
        texto(ctx, v.get('valor', ''), 330, 1080, 92, 'amarelo', contorno=16); texto(ctx, 'PAREDE DA LATA', 330, 1160, 48, 'branco', contorno=10); texto(ctx, 'folha de papel', 760, 1080, 60, 'laranja', contorno=12); texto(ctx, 'parecida', 760, 1160, 48, 'branco', contorno=10)
    elif m == 'pressao':
        _lata(ctx, CX, 480, 1120, 220, 100, cor('ciano', .25), lin, corte=True); p = 8 * math.sin(t * 7)
        for i in range(4):
            for s in (-1, 1):
                seta(ctx, CX + s * 60, 600 + i * 110, CX + s * (185 + p), 600 + i * 110, 'vermelho', lw=14)
        for dx in (-100, 0, 100):
            seta(ctx, CX + dx, 880, CX + dx, (1010 if dx == 0 else 1030) + p, 'vermelho', lw=18); seta(ctx, CX + dx, 620, CX + dx, 510 - p, 'vermelho', lw=12)
        if v.get('valor') and t > .3:
            texto(ctx, v['valor'], CX, 315, 130 * pop(t - .3, .3), 'amarelo', contorno=22); texto(ctx, v.get('rotulo', ''), CX, 432, 50, 'branco', contorno=11)
    elif m == 'plano':
        ctx.rectangle(0, 1130, W, H); preencher(ctx, '#4A3560', lw=8); b = 0 if v.get('_reto') else 60 * k
        ctx.save(); ctx.translate(CX, 1130); ctx.rotate(.09 * math.sin(t * 5) * k * (b > 0)); _lata(ctx, 0, -640, -b * .9, 200, -b, '#D9DCE6'); ctx.restore()
        for dx in (-90, 0, 90):
            seta(ctx, CX + dx, 860, CX + dx, 1010, 'vermelho', lw=16)
    elif m == 'arco':
        for y, nome, c in ((640, 'FUNDO DA LATA', 'cinza'), (1060, 'PONTE EM ARCO', '#C98B4E')):
            ctx.move_to(CX - 330, y + 90); ctx.curve_to(CX - 170, y - 90, CX + 170, y - 90, CX + 330, y + 90); preencher(ctx, None, lw=52); ctx.move_to(CX - 330, y + 90); ctx.curve_to(CX - 170, y - 90, CX + 170, y - 90, CX + 330, y + 90); preencher(ctx, None, lw=34, stroke=cor(c))
            for dx in (-170, 0, 170):
                topo = y - 45 + abs(dx) * .22; seta(ctx, CX + dx, topo - 130, CX + dx, topo - 28, 'vermelho', lw=14)
            for s in (-1, 1):
                seta(ctx, CX + s * 345, y + 70, CX + s * 420, y + 118, 'verde', lw=16)
            texto(ctx, nome, CX, y + 105, 54, 'branco', contorno=12)
    if v.get('aviso'):
        texto(ctx, v['aviso'], CX, 165, 46, 'branco', contorno=10)
    _tela(ctx, v, t, y=270)
