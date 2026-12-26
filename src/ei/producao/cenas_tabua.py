"""Duelo da tábua: deitada ou em pé. Modos: frente, medidas, carga, raiox, corte, tomba, viga_i."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_back, ease_out_cubic, fundo, pop, preencher, raiox_fundo, seta, texto

CX = W / 2
Y_RODAPE = 1198
LINHAS = ((680, 'DEITADA', 'laranja', 26, 30), (1022, 'EM PÉ', 'ciano', 78, 4))    # y, nome, cor, altura em px, flecha em px


def _viga(ctx, y, h, flecha, c, borda=(.08, .07, .16), x0=170, x1=910):
    n = 40; xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    def f(x):
        a = (x - x0) / (x1 - x0); a = min(a, 1 - a); return flecha * (3 * a - 4 * a ** 3)      # carga no meio do vão
    ctx.move_to(xs[0], y)
    for x in xs[1:]:
        ctx.line_to(x, y + f(x))
    for x in reversed(xs):
        ctx.line_to(x, y + h + f(x))
    ctx.close_path(); preencher(ctx, c, lw=8, stroke=borda)


def _apoios(ctx, y, c='#8D93A8', borda=(.08, .07, .16)):
    for x in (190, 890):
        ctx.move_to(x, y); ctx.line_to(x - 40, y + 64); ctx.line_to(x + 40, y + 64); ctx.close_path(); preencher(ctx, c, lw=8, stroke=borda)


def tabua(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'frente'); k = ease_out_cubic(clamp(t / .8))
    if m in ('raiox', 'corte'):
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, 'noite1', '#1E5AA8' if m != 'viga_i' else 'roxo', t=t, bolinhas=m == 'medidas')
    if m in ('frente', 'carga'):
        for y, nome, c, h, fl in LINHAS:
            q = fl * 3.2 * k * (1 + .05 * math.sin(t * 7)); _viga(ctx, y, h, q, '#C98B4E'); _apoios(ctx, y + h)
            ctx.rectangle(CX - 85, y + q - 130, 170, 128); preencher(ctx, '#5A6078', lw=9); texto(ctx, 'PESO', CX, y + q - 66, 54, 'branco', contorno=10)      # carga abstrata: ninguém sobe
            texto(ctx, nome, 175, y - 60, 58, c, ancora='esquerda', contorno=12)
            if m == 'carga' and t > .5:
                texto(ctx, v['valores'][0 if fl > 9 else 1], 905, y - 60, 76 * pop(t - .5, .3), c, ancora='direita', contorno=14)
    elif m == 'medidas':
        texto(ctx, 'A PONTA DA TÁBUA', CX, 450, 58, 'branco', contorno=12)
        for x, (bw, bh), nome, c in ((290, (360, 120), 'DEITADA', 'laranja'), (790, (120, 360), 'EM PÉ', 'ciano')):
            q = ease_out_back(clamp(t / .5)); ctx.rectangle(x - bw * q / 2, 790 - bh * q / 2, bw * q, bh * q); preencher(ctx, '#C98B4E', lw=10)
            texto(ctx, '15 cm' if bw > bh else '5 cm', x, 790 - bh / 2 - 60, 62, 'amarelo', contorno=12)
            texto(ctx, '5 cm' if bw > bh else '15 cm', x + bw / 2 + (0 if bw > bh else 82), 790 + (bh / 2 + 55 if bw > bh else 0), 62, 'amarelo', contorno=12)
            texto(ctx, nome, x, 1080, 66, c, contorno=12)
    elif m == 'raiox':
        fl = 70 * k; _viga(ctx, 760, 170, fl, cor('ciano', .2), cor('raiox_linha')); _apoios(ctx, 930, cor('raiox_linha', .3), cor('raiox_linha'))
        seta(ctx, CX, 560, CX, 750 + fl, 'branco', lw=18); d = 16 * math.sin(t * 6)
        for s_ in (-1, 1):
            seta(ctx, CX + s_ * (250 + d), 795 + fl * .7, CX + s_ * 60, 800 + fl, 'vermelho', lw=20)
            seta(ctx, CX + s_ * 60, 905 + fl, CX + s_ * (250 + d), 890 + fl * .7, 'verde', lw=20)
        texto(ctx, 'PESO', CX, 510, 54, 'branco', contorno=12); texto(ctx, 'ESPREME', 270, 680, 76, 'vermelho', contorno=14); texto(ctx, 'ESTICA', CX, 1110, 84, 'verde', contorno=14)
    elif m == 'corte':
        for x, (bw, bh), nome, c in ((290, (360, 120), 'DEITADA', 'laranja'), (790, (120, 360), 'EM PÉ', 'ciano')):
            for i in range(24):
                a = abs((i + .5) / 12 - 1); y = 760 - bh / 2 + bh * i / 24
                ctx.rectangle(x - bw / 2, y, bw, bh / 24 + 1); ctx.set_source_rgba(1, .72, .12, .12 + .88 * a * bh / 360); ctx.fill()
            ctx.rectangle(x - bw / 2, 760 - bh / 2, bw, bh); preencher(ctx, None, lw=8, stroke=cor('raiox_linha'))
            ctx.move_to(x - 210, 760); ctx.line_to(x + 210, 760); ctx.set_dash([16, 12]); preencher(ctx, None, lw=5, stroke=cor('branco')); ctx.set_dash([])
            seta(ctx, x + bw / 2 + 30, 760, x + bw / 2 + 30, 760 - bh / 2, 'amarelo', lw=12)
            texto(ctx, nome, x, 1040, 66, c, contorno=12)
        texto(ctx, 'mais cor = mais esforço na dobra', CX, 1130, 52, 'branco', contorno=10)
        if v.get('vezes') and t > .3:
            texto(ctx, v['vezes'], CX, 480, 170 * pop(t - .3, .35), 'amarelo', contorno=24)
    elif m == 'tomba':
        ang = 1.35 * ease_in_out(clamp((t - .5) / .9)); ctx.rectangle(0, 1100, W, H); preencher(ctx, '#4A3560', lw=0)
        ctx.save(); ctx.translate(CX + 50, 1100); ctx.rotate(ang); ctx.rectangle(-100, -400, 100, 400); preencher(ctx, '#C98B4E', lw=10); ctx.restore()
        boneco(ctx, 220, 1100, 380, 'surpreso', 'aponta', t)
    elif m == 'viga_i':
        esp = 34      # aparece pronta: nada é retirado de uma viga
        ctx.rectangle(CX - esp, 560, 2 * esp, 480); preencher(ctx, 'cinza', lw=10)
        for y in (540, 1000):
            ctx.rectangle(CX - 200, y, 400, 74); preencher(ctx, 'cinza', lw=10)
        texto(ctx, 'VIGA "I"', CX, 1160, 90, 'amarelo', contorno=16)
    if v.get('rodape'):      # acima da legenda, com folga para acento
        texto(ctx, v['rodape'], CX, Y_RODAPE, 44, 'branco', contorno=10)
    _tela(ctx, {**v, 'rodape': None}, t, y=290)
