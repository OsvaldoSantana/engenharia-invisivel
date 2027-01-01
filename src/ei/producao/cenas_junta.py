"""Cena da fresta entre dois trechos de ponte (junta de dilatação). Modos: carro, sol, frio, regua, trava, forca, dentes."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX, Y, E = W / 2, 760, 84


def carro(ctx, x, y, s, c='vermelho'):
    ret_arredondado(ctx, x - s * .5, y - s * .36, s, s * .26, s * .08); preencher(ctx, c, lw=8)
    ctx.move_to(x - s * .3, y - s * .35); ctx.line_to(x - s * .18, y - s * .58); ctx.line_to(x + s * .16, y - s * .58)
    ctx.line_to(x + s * .32, y - s * .35); ctx.close_path(); preencher(ctx, '#BFE9FF', lw=8)
    for dx in (-.28, .28):
        ctx.arc(x + dx * s, y - s * .1, s * .1, 0, 2 * math.pi); preencher(ctx, '#22222E', lw=6)


def _tabuleiro(ctx, folga, raiox=False, arco=0.0):
    c = cor('ciano', .25) if raiox else '#B9BED1'; borda = cor('raiox_linha') if raiox else (.08, .07, .16)
    for lado in (-1, 1):
        x0, x1 = (-60, CX - folga / 2) if lado < 0 else (CX + folga / 2, W + 60)
        n = 20; pts = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        def dy(x):
            return -arco * math.exp(-((x - CX) / 210) ** 2)
        ctx.move_to(pts[0], Y + dy(pts[0]))
        for x in pts[1:]:
            ctx.line_to(x, Y + dy(x))
        for x in reversed(pts):
            ctx.line_to(x, Y + E + dy(x))
        ctx.close_path(); preencher(ctx, c, lw=9, stroke=borda)
    for x in (190, CX, W - 190):
        ctx.rectangle(x - 44, Y + E + 34, 88, 1180 - Y - E - 34); preencher(ctx, c if raiox else '#8D93A8', lw=9, stroke=borda)
        ctx.rectangle(x - 74, Y + E, 148, 34); preencher(ctx, cor('raiox_linha', .4) if raiox else '#2B2B38', lw=7, stroke=borda)


def _sol(ctx, x, y, r, t):
    for i in range(12):
        a = i * math.pi / 6 + t * .4
        ctx.move_to(x + math.cos(a) * r * 1.25, y + math.sin(a) * r * 1.25); ctx.line_to(x + math.cos(a) * r * 1.6, y + math.sin(a) * r * 1.6)
    preencher(ctx, None, lw=14, stroke=cor('amarelo'))
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=8)


def junta(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'carro'); k = ease_in_out(clamp(t / max(.8, dur * .7)))
    if m == 'dentes':
        fundo(ctx, W, H, '#3A3A48', '#55566A', t=t, bolinhas=False)
        texto(ctx, 'VISTO DE CIMA', CX, 450, 58, 'branco', contorno=12)
        ab, h, prof = 60 + 34 * math.sin(t * 1.6), 92, 190      # abertura e comprimento do dente
        for lado, c in ((-1, 'cinza'), (1, '#8D93A8')):
            # contorno do pente: o dente de um lado entra no vão do outro
            raiz = CX + lado * (ab / 2 + prof / 2); ponta = raiz - lado * prof; fora = CX + lado * 600
            ctx.move_to(fora, 530); ctx.line_to(raiz, 530)
            for i in range(8):
                y0, y1 = 530 + i * h + 7, 530 + (i + 1) * h - 7
                if (i % 2 == 0) == (lado < 0):
                    ctx.line_to(raiz, y0); ctx.line_to(ponta, y0); ctx.line_to(ponta, y1); ctx.line_to(raiz, y1)
            ctx.line_to(raiz, 530 + 8 * h); ctx.line_to(fora, 530 + 8 * h); ctx.close_path(); preencher(ctx, c, lw=9)
        return _tela(ctx, v, t, y=290)
    if m in ('regua', 'forca'):
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, *{'sol': ('#1E7FD0', '#8AD4FF'), 'trava': ('#7A2A12', '#E8803A'), 'frio': ('#0E1B3F', '#29457F')}.get(m, ('noite1', '#1E5AA8')),
              t=t, bolinhas=False)
    folga, arco = {'carro': 70, 'sol': 96 - 66 * k, 'frio': 30 + 90 * k, 'regua': 96 - 66 * k}.get(m, 0), 0
    if v.get('_larga'):
        folga = 170
    if m == 'trava':
        arco = 150 * k + 4 * math.sin(t * 22)
    _tabuleiro(ctx, folga, m in ('regua', 'forca'), arco)
    if v.get('_larga'):      # borda gasta
        for lado in (-1, 1):
            b = CX + lado * folga / 2
            for i in range(3):
                ctx.move_to(b, Y + 8 + i * 26); ctx.line_to(b + lado * (34 - i * 8), Y + 4 + i * 26); ctx.line_to(b + lado * 8, Y + 26 + i * 26); preencher(ctx, '#2B2B38', lw=5)
    if m == 'carro':
        x = -200 + (t * 620) % (W + 400); pulo = 26 * math.exp(-((x - CX) / 60) ** 2)
        carro(ctx, x, Y - pulo, 300)
        if abs(x - CX) < 190:
            texto(ctx, 'TUM-TUM', CX, 480, 110, 'branco', contorno=18)
        if abs(x - CX) > 240:
            seta(ctx, CX, 600, CX, Y - 14, 'amarelo', lw=18)
    elif m == 'sol':
        _sol(ctx, 860, 480, 90, t)
        for s_ in (-1, 1):
            seta(ctx, CX + s_ * 330, Y + E / 2, CX + s_ * (330 - 190 * k - 30), Y + E / 2, 'vermelho', lw=20)
    elif m == 'frio':
        ctx.arc(860, 470, 80, 0, 2 * math.pi); preencher(ctx, '#F4F1D0', lw=8)
        for s_ in (-1, 1):
            seta(ctx, CX + s_ * 130, Y + E / 2, CX + s_ * (160 + 190 * k), Y + E / 2, 'ciano', lw=20)
    elif m == 'regua':
        seta(ctx, 260, 620, 40, 620, 'raiox_linha', lw=10); seta(ctx, 260, 620, CX - 50, 620, 'raiox_linha', lw=10)
        texto(ctx, v.get('trecho', '100 m'), 265, 550, 84, 'branco', contorno=14)
        texto(ctx, f"+{v.get('cm', 3) * k:.0f} cm", CX, 960, 190, 'amarelo', contorno=26)
    elif m == 'trava':
        for i, dx in enumerate((-70, -20, 34, 80)):
            if t > .5 + i * .12:
                x = CX + dx; y = Y - arco * math.exp(-(dx / 210) ** 2)
                ctx.move_to(x, y); ctx.line_to(x + 14, y + 30); ctx.line_to(x - 8, y + 56); ctx.line_to(x + 10, y + E); preencher(ctx, None, lw=8, stroke=cor('vermelho'))
        for s_ in (-1, 1):
            seta(ctx, CX + s_ * 480, Y - 50, CX + s_ * 250, Y - 50, 'vermelho', lw=22)
        boneco(ctx, 365, 1180, 250, 'surpreso', None, t)
    elif m == 'forca':
        for i in range(3):
            y = Y + 16 + i * 26; d = 26 * math.sin(t * 6 + i)
            for s_ in (-1, 1):
                seta(ctx, CX + s_ * (430 + d), y, CX + s_ * 40, y, 'vermelho', lw=11)
        q = pop(t - .2, .4)
        if q > 0:
            texto(ctx, v.get('valor', '75 kg'), CX, 480, 170 * q, 'amarelo', contorno=24)
            texto(ctx, v.get('rotulo', 'EM CADA CENTÍMETRO QUADRADO'), CX, 610, 58, 'branco', contorno=12, largura_max=W - 120)
    _tela(ctx, v, t, y=270)
