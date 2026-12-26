"""Empuxo da água na barragem. Modos: duelo, perfil, soma, palmo, forma, dobra. A seta cresce em linha reta com a fundura."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_out_cubic, fundo, pop, preencher, raiox_fundo, seta, texto

CX = W / 2
AGUA, MURO = '#1B6FB3', '#B9BED1'


def _agua(ctx, x0, x1, topo, base, t, c=AGUA, lw=8):
    ctx.move_to(x0, base); ctx.line_to(x0, topo); n = max(2, int((x1 - x0) / 20))
    for i in range(n + 1):
        ctx.line_to(x0 + (x1 - x0) * i / n, topo + 5 * math.sin(i * .6 + t * 3))
    ctx.line_to(x1, base); ctx.close_path(); preencher(ctx, c, lw=lw)


def _empurrao(ctx, x, topo, base, maximo, k, c='vermelho', n=5):
    for i in range(1, n + 1):
        y = topo + (base - topo) * (i - .4) / n; L = maximo * (y - topo) / (base - topo) * k
        if L > 12:
            seta(ctx, x - L - 14, y, x - 14, y, c, lw=14)


def represa(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'duelo'); k = ease_out_cubic(t / .8)
    raiox_fundo(ctx, W, H, t) if v.get('raiox') else fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False)
    if m == 'duelo':
        for base, nome, x0, c in ((760, 'LAGO GIGANTE', -20, 'laranja'), (1200, 'SÓ UMA PISCINA', 560, 'ciano')):
            ctx.rectangle(0, base, W, 60); preencher(ctx, '#7A5230', lw=6)
            _agua(ctx, x0, 780, base - 230, base, t)
            if x0 > 0:
                ctx.rectangle(x0 - 30, base - 260, 30, 260); preencher(ctx, MURO, lw=8)
            ctx.rectangle(780, base - 270, 80, 270); preencher(ctx, MURO, lw=8)
            texto(ctx, nome, 60, base - 300, 58, c, ancora='esquerda', contorno=12)
            if v.get('setas'):
                _empurrao(ctx, 780, base - 230, base, 190, k, n=4)
        boneco(ctx, 970, 760, 210, 'surpreso', None, t); boneco(ctx, 970, 1200, 210, 'surpreso', None, t + 1, cor_corpo='rosa')
    elif m in ('perfil', 'soma'):
        ctx.rectangle(0, 1120, W, H); preencher(ctx, '#7A5230' if not v.get('raiox') else cor('ciano', .15), lw=8)
        _agua(ctx, -20, 700, 480, 1120, t, AGUA if not v.get('raiox') else cor('ciano', .3)); ctx.rectangle(700, 430, 110, 690); preencher(ctx, MURO, lw=9)
        _empurrao(ctx, 700, 480, 1120, 430, k)
        seta(ctx, 865, 800, 865, 490, 'amarelo', lw=10); seta(ctx, 865, 800, 865, 1110, 'amarelo', lw=10); texto(ctx, '10 m', 955, 800, 58, 'amarelo', contorno=12)
        if v.get('valor') and t > .4:
            texto(ctx, v['valor'], CX - 170, 640, 120 * pop(t - .4, .3), 'vermelho', contorno=20); texto(ctx, v.get('rotulo', ''), CX - 170, 735, 58, 'branco', contorno=10, largura_max=640)
    elif m == 'palmo':
        ctx.rectangle(0, 1120, W, H); preencher(ctx, '#7A5230', lw=8); x0 = 610
        ctx.rectangle(x0 - 40, 430, 40, 690); preencher(ctx, MURO, lw=9); _agua(ctx, x0, 700, 480, 1120, t); ctx.rectangle(700, 430, 110, 690); preencher(ctx, MURO, lw=9)
        for i in range(1, 6):      # o mesmo empurrão, desenhado do lado de fora para caber
            y = 480 + 640 * (i - .4) / 5; seta(ctx, 830, y, 830 + 220 * (i - .4) / 5 * k + 12, y, 'vermelho', lw=14)
        texto(ctx, 'LAGO CURTINHO', 300, 640, 58, 'ciano', contorno=12, largura_max=500); seta(ctx, 420, 700, 640, 780, 'ciano', lw=12)
        texto(ctx, 'EMPURRÃO', 945, 420, 40, 'vermelho', contorno=12); texto(ctx, 'DA ÁGUA', 945, 465, 40, 'vermelho', contorno=12)
        boneco(ctx, 230, 1120, 330, 'surpreso', 'aponta', t)
    elif m == 'forma':
        ctx.rectangle(0, 1120, W, H); preencher(ctx, '#7A5230', lw=8); _agua(ctx, -20, 480, 480, 1120, t)
        ctx.move_to(480, 430); ctx.line_to(560, 430); ctx.line_to(560 + 390 * k, 1120); ctx.line_to(480, 1120); ctx.close_path(); preencher(ctx, MURO, lw=10)
        _empurrao(ctx, 480, 480, 1120, 330, 1)
        texto(ctx, 'fina', 700, 460, 62, 'amarelo', contorno=12); texto(ctx, 'GORDA', 660, 1040, 92, 'laranja', contorno=16)
    elif m == 'dobra':
        ctx.rectangle(0, 1160, W, H); preencher(ctx, '#7A5230', lw=8)
        for x, h, val, n, c, L in ((360, 300, '1×', 3, 'ciano', 130), (900, 600, '4×', 6, 'laranja', 260)):
            _agua(ctx, x - 330, x, 1160 - h, 1160, t); ctx.rectangle(x, 1160 - h - 40, 60, h + 40); preencher(ctx, MURO, lw=8)
            _empurrao(ctx, x, 1160 - h, 1160, L, k, n=n); texto(ctx, val, x - 170, 1160 - h - 90, 130 * pop(t - .2, .3) if t > .2 else 1, c, contorno=20)
    if m != 'duelo' or v.get('setas'):
        texto(ctx, {'duelo': 'mesma fundura, mesma largura de parede', 'palmo': 'mesma fundura e largura · desenho sem escala'}.get(m, 'água parada, de um lado só · sem escala'),
              CX, 1245 if m != 'duelo' else 395, 42, 'branco', contorno=9)
    _tela(ctx, v, t, y=270)
