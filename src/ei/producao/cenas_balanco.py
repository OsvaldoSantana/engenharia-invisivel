"""Prédio alto no vento. Modos: vento, medida, duro, pendulo (raio-x), cama. Balanço exagerado no desenho."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_out_cubic, fundo, pop, preencher, raiox_fundo, seta, texto

CX, CHAO = W / 2, 1180


def _torre(ctx, x, w, h, top, c='#5A6E9E', rx=False, bola=None):
    n = 26; pts = [(x + top * (i / n) ** 1.6, CHAO - h * i / n) for i in range(n + 1)]; lin = cor('raiox_linha') if rx else (.08, .07, .16)
    ctx.move_to(pts[0][0] - w / 2, pts[0][1])
    for a, b in pts[1:]:
        ctx.line_to(a - w / 2, b)
    for a, b in reversed(pts):
        ctx.line_to(a + w / 2, b)
    ctx.close_path(); preencher(ctx, cor('ciano', .2) if rx else c, lw=10, stroke=lin)
    for i in range(2, n - (7 if bola is not None else 0), 2):
        a, b = pts[i]
        for j in (-1, 0, 1):
            ctx.rectangle(a + j * w * .28 - w * .08, b, w * .16, h / n * .9); preencher(ctx, cor('raiox_linha', .25) if rx else ('amarelo' if (i + j) % 5 else '#2A2E45'), lw=0)
    if bola is not None:
        a, b = pts[-1]; xb, yb = a + bola, b + 150; ctx.move_to(a, b + 14); ctx.line_to(xb, yb); preencher(ctx, None, lw=8, stroke=cor('amarelo')); ctx.new_path(); ctx.arc(xb, yb, 40, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=8)
    return pts[-1]


def _aviso(ctx):
    texto(ctx, 'MOVIMENTO AMPLIADO · SEM ESCALA', CX, 165, 46, 'branco', contorno=10)


def balanco(ctx, t, dur, v):
    if v.get('_perto'):      # mesma cena, câmera mais perto
        ctx.save(); ctx.translate(0, 1000); ctx.scale(1.18, 1.18); ctx.translate(0, -1000)
        balanco(ctx, t, dur, {**v, '_perto': None, '_sem_aviso': True}); ctx.restore(); _aviso(ctx); return
    from .cenas import _tela
    m = v.get('modo', 'vento'); rx = m == 'pendulo'; s = math.sin(t * 2.1)
    raiox_fundo(ctx, W, H, t) if rx else fundo(ctx, W, H, '#16305E', '#4C8AD0', t=t, bolinhas=False)
    ctx.rectangle(0, CHAO, W, H); preencher(ctx, cor('laranja', .12) if rx else '#3A9A4A', lw=8)
    if m in ('vento', 'medida', 'pendulo'):
        amp = v.get('_amp', 70); top = amp * (s if rx else .5 + .5 * s) if m != 'medida' else 90 * ease_out_cubic(clamp(t / .9)); x, y = _torre(ctx, CX + 60, 190, 700, top, rx=rx, bola=-34 * math.sin(t * 2.1 - .5) * (amp / 40) if rx else None)
        for i in range(4):
            q = (t * .8 + i * .27) % 1; seta(ctx, 40 + 200 * q, 560 + i * 130, 160 + 200 * q, 560 + i * 130, 'branco', lw=10)
        if m == 'medida':
            for xx in (CX + 60, CX + 150):
                ctx.move_to(xx, 420); ctx.line_to(xx, 480); preencher(ctx, None, lw=8, stroke=cor('amarelo'))
            seta(ctx, CX + 60, 450, CX + 60 + top, 450, 'amarelo', lw=12); texto(ctx, v.get('regra', ''), CX, 235, 46, 'ciano', contorno=10); texto(ctx, v.get('valor', ''), CX + 60, 340, 110, 'amarelo', contorno=18); texto(ctx, v.get('altura', ''), 905, 850, 66, 'ciano', contorno=14, largura_max=220)
        elif rx:
            texto(ctx, v.get('valor', ''), CX, 340, 110, 'amarelo', contorno=18); texto(ctx, v.get('nome', ''), CX, 425, 50, 'branco', contorno=11)
        else:
            boneco(ctx, 200, CHAO, 250, 'surpreso', 'aponta', t)
    elif m == 'duro':
        for x, a, nome, c in ((290, 14, 'DURO DEMAIS', 'vermelho'), (790, 60, 'COM MOLEJO', 'verde')):
            _torre(ctx, x, 150, 560, a * s, '#7A7F92' if a < 20 else '#5A6E9E'); texto(ctx, nome, x, 500, 56, c, contorno=12, largura_max=460)
    elif m == 'cama':
        x = 40 * s; ctx.save(); ctx.translate(x, 0); ctx.rectangle(160, 480, 760, 640); preencher(ctx, '#E8E2C8', lw=10); ctx.rectangle(250, 560, 240, 200); preencher(ctx, '#9ADCFF', lw=8)
        ctx.move_to(700, 480); ctx.line_to(700 - x * 1.6, 640); preencher(ctx, None, lw=7); ctx.new_path(); ctx.arc(700 - x * 1.6, 670, 44, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=8); boneco(ctx, 480, 1110, 330, v.get('cara', 'surpreso'), None, t); ctx.restore()
    if m != 'cama' and not v.get('_sem_aviso'):      # 40 cm em 200 m seriam 1,4 px neste desenho
        _aviso(ctx)
    _tela(ctx, v, t, y=270)
