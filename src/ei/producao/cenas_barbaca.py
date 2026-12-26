"""Muro de arrimo e barbacã. Modos: frente, corte, carros, dobra, placar, cano, entupido, alerta. Escala do corte: 213 px por metro (muro de 3 m)."""
import math
import random

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, set_cor, texto

CX = W / 2
XM, LM, TOPO, BASE = 690, 110, 480, 1120      # face de trás do muro, espessura, topo e base
TERRA, MURO, AGUA, MATO = '#A8703F', '#B9BED1', '#2F9BFF', '#3A9A4A'


def _gota(ctx, x, y, s, c=AGUA, lw=5):
    ctx.move_to(x, y - s * 1.5); ctx.curve_to(x + s * .5, y - s * .6, x + s, y - s * .2, x + s, y + s * .2); ctx.arc(x, y + s * .2, s, 0, math.pi)
    ctx.curve_to(x - s, y - s * .2, x - s * .5, y - s * .6, x, y - s * 1.5); ctx.close_path(); preencher(ctx, c, lw=lw)


def _chuva(ctx, t, x0, x1, y0, y1, n=26, forca=1.0):
    rnd = random.Random(5)
    for _ in range(n):
        x, f, v = rnd.uniform(x0, x1), rnd.random(), rnd.uniform(900, 1300); y = y0 + (f * (y1 - y0) + t * v) % (y1 - y0)
        ctx.move_to(x, y); ctx.line_to(x - 8, min(y + 46, y1)); preencher(ctx, None, lw=7, stroke=cor('ciano', .75 * forca))


def _grama(ctx, x0, x1, y):
    ctx.rectangle(x0, y - 16, x1 - x0, 32); preencher(ctx, MATO, lw=7)


def _pedrinhas(ctx, x0, x1, y0, y1, n=46, alfa=.35):
    rnd = random.Random(9)
    for _ in range(n):
        ctx.new_path(); ctx.arc(rnd.uniform(x0 + 15, x1 - 15), rnd.uniform(y0 + 30, y1 - 15), rnd.uniform(5, 12), 0, 2 * math.pi); set_cor(ctx, (.25, .14, .06, alfa)); ctx.fill()


def _jato(ctx, x, y, y1, t, larg=16):
    """Água saindo do cano e caindo em curva até y1."""
    ctx.move_to(x, y); ctx.curve_to(x + 40, y, x + 60, y + 30, x + 66, y1); preencher(ctx, None, lw=larg + 8); ctx.move_to(x, y); ctx.curve_to(x + 40, y, x + 60, y + 30, x + 66, y1); preencher(ctx, None, lw=larg, stroke=cor(AGUA))
    for i in range(3):
        f = (t * 1.7 + i / 3) % 1; ctx.arc(x + 66 + (i - 1) * 46 * f, y1 - 60 * f * (1 - f) * 2, 8, 0, 2 * math.pi); preencher(ctx, AGUA, lw=4)


def _corte(ctx, t, nivel=0.0, rx=False, cano=False, seco=False):
    ctx.rectangle(-60, BASE, W + 120, H); preencher(ctx, cor('ciano', .12) if rx else '#6B4527', lw=8)
    ctx.rectangle(-60, TOPO, XM + 60, BASE - TOPO); preencher(ctx, cor('laranja', .22) if rx else TERRA, lw=8)
    if nivel > .01:
        y = BASE - (BASE - TOPO) * nivel; ctx.move_to(-60, BASE); ctx.line_to(-60, y)
        for i in range(39):
            ctx.line_to(-60 + (XM + 60) * i / 38, y + 6 * math.sin(i * .7 + t * 3))
        ctx.line_to(XM, BASE); ctx.close_path(); preencher(ctx, cor(AGUA, .55), lw=6)
    _pedrinhas(ctx, 0, XM, TOPO, BASE, 70, .45)
    ctx.rectangle(XM - 60, BASE, LM + 130, 46); preencher(ctx, MURO, lw=8); ctx.rectangle(XM, TOPO - 34, LM, BASE - TOPO + 34); preencher(ctx, MURO, lw=9)
    _grama(ctx, -60, XM, TOPO)
    if cano:
        for y in (BASE - 90, BASE - 330):
            ctx.save(); ctx.translate(XM, y); ctx.rotate(.05); ctx.rectangle(-24, -17, LM + 62, 34); preencher(ctx, 'laranja', lw=7); ctx.rectangle(-24, -8, LM + 62, 16); preencher(ctx, AGUA if nivel * (BASE - TOPO) > BASE - y - 20 else '#33261C', lw=0); ctx.restore()


def _empurra(ctx, qual, k, t, fator=1.0, n=5):
    """Setas crescem com a fundura e encostam na face de trás do muro. Terra: laranja; água: azul-claro."""
    for q, c, dy, mx in (('terra', 'laranja', 0, 250), ('agua', 'ciano', 0, 400)):
        if q in qual:
            for i in range(1, n + 1):
                y = TOPO + (BASE - TOPO) * (1 - fator) + (BASE - TOPO) * fator * (i - .35) / n; L = mx * fator * (i - .35) / n * k * (1 + .06 * math.sin(t * 6 + i))
                if L > 26:
                    seta(ctx, XM - L - 8, y + dy, XM - 8, y + dy, c, lw=20)


def _carro(ctx, x, y, s, c):
    ctx.move_to(x - .5 * s, y - .1 * s); ctx.line_to(x - .5 * s, y - .27 * s); ctx.line_to(x - .3 * s, y - .3 * s); ctx.line_to(x - .18 * s, y - .46 * s); ctx.line_to(x + .18 * s, y - .46 * s); ctx.line_to(x + .34 * s, y - .29 * s)
    ctx.line_to(x + .5 * s, y - .25 * s); ctx.line_to(x + .5 * s, y - .1 * s); ctx.close_path(); preencher(ctx, c, lw=8)
    for a, b in ((-.16, -.02), (.02, .18)):
        ctx.rectangle(x + a * s, y - .42 * s, (b - a) * s, .12 * s); preencher(ctx, 'branco', lw=5)
    for dx in (-.29, .29):
        ctx.new_path(); ctx.arc(x + dx * s, y - .1 * s, .1 * s, 0, 2 * math.pi); preencher(ctx, '#2A2636', lw=6); ctx.arc(x + dx * s, y - .1 * s, .04 * s, 0, 2 * math.pi); preencher(ctx, 'cinza', lw=0)


def _parede(ctx, x0, y0, w, h):
    ctx.rectangle(x0, y0, w, h); preencher(ctx, MURO, lw=11)
    for i in range(1, 4):
        ctx.move_to(x0, y0 + h * i / 4); ctx.line_to(x0 + w, y0 + h * i / 4); preencher(ctx, None, lw=4, stroke=(.08, .07, .16, .22))


def _boca(ctx, x, y, r, dentro='#241A2E'):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=9); ctx.new_path(); ctx.arc(x, y, r * .7, 0, 2 * math.pi); preencher(ctx, dentro, lw=6)


def barbaca(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'frente'); k = ease_out_cubic(t / .8); rx = bool(v.get('raiox'))
    raiox_fundo(ctx, W, H, t) if rx else fundo(ctx, W, H, 'noite1', '#1E5AA8' if m in ('frente', 'corte', 'alerta') else 'roxo', t=t, bolinhas=m not in ('frente', 'corte', 'alerta'))
    ctx.save()
    if v.get('_zoom'):
        z, zx, zy = v['_zoom']; ctx.translate(CX, 700); ctx.scale(z, z); ctx.translate(-zx, -zy)
    if m == 'frente':
        ctx.move_to(0, 470); ctx.curve_to(300, 380, 700, 400, W, 460); ctx.line_to(W, 620); ctx.line_to(0, 620); ctx.close_path(); preencher(ctx, MATO, lw=9)
        _parede(ctx, -30, 520, W + 60, 620); ctx.rectangle(0, 1140, W, H); preencher(ctx, '#4A4E63', lw=9)
        for i in range(5):
            ctx.rectangle(-60 + i * 260, 1420, 150, 18); preencher(ctx, 'amarelo', lw=0)
        for j, y in enumerate((650, 830, 1010)):
            for i in range(4):
                x = 130 + i * 250 + (60 if j % 2 else 0); h = (60 + 90 * ((i * 7 + j * 3) % 4) / 3) * k
                ctx.move_to(x, y + 18); ctx.line_to(x, y + 26 + h); preencher(ctx, None, lw=17, stroke=cor(AGUA)); _boca(ctx, x, y, 34, AGUA)
                f = (t * 1.3 + i * .37 + j * .21) % 1; _gota(ctx, x, y + 40 + h + (1130 - y - 40 - h) * f * f, 11)
        _chuva(ctx, t, 0, W + 40, -40, 1140, n=30, forca=.7)
        if v.get('final'):
            boneco(ctx, 900, 1210, 330, 'surpreso', None, t)
    elif m == 'corte':
        a, b = v.get('_agua', (0, 0)); p = ease_in_out(clamp((t - .15) / min(1.6, max(.6, dur * .6)))); nv = a + (b - a) * p; cano = bool(v.get('_cano')); qual = v.get('_setas', '')
        if v.get('_chuva'):
            _chuva(ctx, t, -40, W + 40, -40, TOPO - 16)
        _corte(ctx, t, nv, rx, cano)
        if v.get('_chuva'):
            for i in range(9):
                f = (t * .5 + i * .29) % 1; _gota(ctx, 60 + i * 70, TOPO + 50 + f * (BASE - TOPO - 90), 15)
        if cano:
            for y in (BASE - 90, BASE - 330):
                if nv * (BASE - TOPO) > BASE - y - 20:
                    _jato(ctx, XM + LM + 40, y + 6, BASE - 8, t)
        if qual:
            if 'terra' in qual:
                _empurra(ctx, 'terra', k, t)
            if 'agua' in qual and nv > .05:
                _empurra(ctx, 'agua', k, t, nv, 5 if nv > .7 else 4 if nv > .45 else 3 if nv > .25 else 2)
        if v.get('medida'):
            for y in (TOPO, BASE):
                seta(ctx, 848, (TOPO + BASE) / 2, 848, 800 + (y - 800) * max(.1, k) + (6 if y == TOPO else -6), 'amarelo', lw=12)
            texto(ctx, v['medida'], 960, 800, 92, 'amarelo', contorno=14)
        if v.get('nome'):
            texto(ctx, v['nome'], 330, v.get('_ny', 860), 80, 'branco', contorno=16, largura_max=560)
        if v.get('gente'):
            boneco(ctx, 940, BASE, 330, 'surpreso', None, t)
        if v.get('valor') and t > .35:
            texto(ctx, v['valor'], 262, 640, 140 * pop(t - .35, .3), v.get('cor', 'laranja'), contorno=24); texto(ctx, v.get('rotulo', ''), 262, 745, 54, 'branco', contorno=12, largura_max=430)
    elif m == 'carros':
        n = 4; ctx.rectangle(150, 1110, 780, 50); preencher(ctx, MURO, lw=9); ret_arredondado(ctx, 340, 1160, 400, 84, 16); preencher(ctx, '#241A2E', lw=9)
        for i in range(n):
            q = clamp((t - .12 * i) / .32); y = 1110 - i * 160
            if q > 0:
                _carro(ctx, CX + (8 if i % 2 else -8), y - 700 * (1 - ease_out_cubic(q)), 350, ('vermelho', 'amarelo', 'verde', 'ciano')[i])
        texto(ctx, v.get('valor', ''), CX, 1200, 68, 'ciano', contorno=8)
    elif m == 'dobra':
        # triângulo de pressão: com o dobro da altura cabem quatro iguais ao primeiro
        for x, nn, base in ((250, 1, 1080), (640, 2, 1080)):
            a = 270; ctx.rectangle(x, base - 2 * a - 30, 44, 2 * a + 30); preencher(ctx, MURO, lw=8); ctx.rectangle(x - 60, base, 440, 26); preencher(ctx, '#6B4527', lw=7)
            q = 0
            for j in range(nn):
                for i in range(2 * j + 1):
                    b = 165; y0 = base - (nn - j) * a; y1 = y0 + a; x0 = x + 44 + (i // 2) * b
                    pts = [(x0, y0), (x0, y1), (x0 + b, y1)] if i % 2 == 0 else [(x0, y0), (x0 + b, y0), (x0 + b, y1)]
                    s = pop(t - .25 - .22 * q, .3) if t > .25 + .22 * q else 0; q += 1
                    if s > 0:
                        gx, gy = sum(p[0] for p in pts) / 3, sum(p[1] for p in pts) / 3; ctx.move_to(*[(p - g) * s + g for p, g in zip(pts[0], (gx, gy))])
                        for px, py in pts[1:]:
                            ctx.line_to(gx + (px - gx) * s, gy + (py - gy) * s)
                        ctx.close_path(); preencher(ctx, cor(AGUA) if (i + j) % 2 == 0 else cor('ciano'), lw=8)
        for x, s_, y in ((370, v['valores'][0], 740), (790, v['valores'][1], 470)):
            texto(ctx, s_, x, y, 120, 'ciano', contorno=20)
        texto(ctx, 'cada triângulo é o mesmo empurrão', CX, 1235, 50, 'branco', contorno=12, largura_max=900); texto(ctx, 'ÁGUA BAIXA', 330, 1155, 54, 'branco', contorno=12); texto(ctx, 'DOBRO DA ALTURA', 790, 1155, 54, 'branco', contorno=12, largura_max=440)
    elif m == 'placar':
        for x, h, nome, val, c in ((290, 230, 'ESCORRIDA', v['valores'][0], 'laranja'), (760, 505, 'ENCHARCADA', v['valores'][1], 'vermelho')):
            hh = h * ease_out_cubic(t / .9); ctx.rectangle(x - 130, 1090 - hh, 260, hh)
            if c == 'laranja':
                preencher(ctx, 'laranja', lw=10)
            else:
                preencher(ctx, AGUA, lw=10); ctx.rectangle(x - 130, 1090 - hh * .257, 260, hh * .257); preencher(ctx, 'laranja', lw=10)
                if t > .7:
                    texto(ctx, 'ÁGUA', x, 1090 - hh * .63, 66, 'branco', contorno=14); texto(ctx, 'TERRA', x, 1090 - hh * .128, 60, 'branco', contorno=14)
            if c == 'laranja' and t > .7:
                texto(ctx, 'TERRA', x, 1090 - hh * .5, 66, 'branco', contorno=14)
            texto(ctx, val, x, 1090 - hh - 75, 112, c if c == 'laranja' else 'amarelo', contorno=20); texto(ctx, nome, x, 1150, 58, 'branco', contorno=12, largura_max=440)
        ctx.rectangle(80, 1090, 920, 14); preencher(ctx, 'branco', lw=6)
    elif m == 'cano':
        ctx.rectangle(-20, 380, 420, H); preencher(ctx, TERRA if not rx else cor('laranja', .3), lw=8); _pedrinhas(ctx, 0, 390, 380, H, 60); _grama(ctx, -20, 400, 380); ctx.rectangle(400, 340, 290, H); preencher(ctx, MURO if not rx else cor('cinza', .35), lw=10)
        ctx.save(); ctx.translate(400, 760); ctx.rotate(.06); ctx.rectangle(-60, -62, 440, 124); preencher(ctx, 'laranja', lw=10); ctx.rectangle(-60, -38, 440, 76); preencher(ctx, '#1E3E66', lw=6); ctx.rectangle(-60, 4, 440, 34); preencher(ctx, AGUA, lw=0)
        for i in range(5):
            f = (t * .9 + i / 5) % 1; ctx.arc(-50 + 420 * f, 16 + 5 * math.sin(i + t * 5), 9, 0, 2 * math.pi); preencher(ctx, 'branco', lw=0)
        ctx.restore()
        for i in range(12):      # a água da terra corre para a boca do cano
            f = (t * .55 + i * .083) % 1; ang = math.pi * (.55 + .9 * ((i * 5) % 12) / 11); R = 330 * (1 - f) + 40; x, y = 340 + R * math.cos(ang), 760 + R * math.sin(ang)
            if x > 14:
                _gota(ctx, x, y, 15)
        _jato(ctx, 776, 796, 1180, t, 34); ctx.rectangle(690, 1180, 420, H); preencher(ctx, '#4A4E63', lw=8)
        if v.get('nome'):
            texto(ctx, v['nome'], CX, 560, 128 * pop(t - .2, .35) if t > .2 else 1, 'amarelo', contorno=22)
    elif m == 'entupido':
        _parede(ctx, -30, 380, W + 60, H)
        for i, (x, nome) in enumerate(((210, 'TERRA'), (540, 'MATO'), (870, 'CIMENTO'))):
            y = 740; _boca(ctx, x, y, 128); q = pop(t - .15 - .3 * i, .35) if t > .15 + .3 * i else 0
            if q > 0:
                ctx.save(); ctx.translate(x, y); ctx.scale(q, q)
                if i != 1:
                    ctx.new_path(); ctx.arc(0, 0, 88, 0, 2 * math.pi); preencher(ctx, TERRA if i == 0 else '#8D93A8', lw=7); ctx.save(); ctx.arc(0, 0, 80, 0, 2 * math.pi); ctx.clip(); _pedrinhas(ctx, -90, 90, -110, 95, 16, .5 if i == 0 else .22); ctx.restore()
                else:
                    for j in range(7):
                        a = -math.pi / 2 + (j - 3) * .42 + .05 * math.sin(t * 3 + j); L = 150 - 12 * abs(j - 3); ctx.move_to(0, 60); ctx.curve_to(L * .3 * math.cos(a), 60 + L * .3 * math.sin(a), L * .8 * math.cos(a) - 10, 40 + L * .8 * math.sin(a), L * math.cos(a), 40 + L * math.sin(a)); preencher(ctx, None, lw=26); ctx.move_to(0, 60)
                        ctx.curve_to(L * .3 * math.cos(a), 60 + L * .3 * math.sin(a), L * .8 * math.cos(a) - 10, 40 + L * .8 * math.sin(a), L * math.cos(a), 40 + L * math.sin(a)); preencher(ctx, None, lw=16, stroke=cor(MATO))
                ctx.restore()
            texto(ctx, nome, x, 960, 66, 'branco', contorno=14, largura_max=300)
    elif m == 'alerta':
        p = ease_in_out(clamp(t / 1.0)); ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, '#4A4E63', lw=9); d = 120 * p
        ctx.move_to(-20, 440); ctx.line_to(330, 440); ctx.curve_to(330 + d * .3, 630, 330 + d * 1.6, 850, 330, 1120); ctx.line_to(-20, 1120); ctx.close_path(); preencher(ctx, TERRA, lw=8); _pedrinhas(ctx, 0, 330, 440, 1120, 34); _grama(ctx, -20, 330, 440)
        ctx.move_to(330, 410); ctx.curve_to(330 + d * .3, 620, 330 + d * 1.6, 850, 330, 1120); ctx.line_to(440, 1120); ctx.curve_to(440 + d * 1.6, 850, 440 + d * .3, 620, 440, 410); ctx.close_path(); preencher(ctx, MURO, lw=10)
        if p > .3:
            x, y = 440 + d * .78, 800; ctx.move_to(x + 4, y)
            for i, (dx, dy) in enumerate(((-26, 24), (-44, -10), (-72, 20), (-96, 2))):
                ctx.line_to(x + dx * p, y + dy)
            preencher(ctx, None, lw=10, stroke=cor('#2A2030'))
        boneco(ctx, 830, 1120, 440, 'surpreso', 'aponta', t, vira=-1, epi=True); texto(ctx, 'ESTUFOU', 740, 520, 84, 'vermelho', contorno=16); texto(ctx, v.get('aviso', ''), CX, 1210, 58, 'branco', contorno=12, largura_max=940)
    ctx.restore()
    _tela(ctx, v, t, y=290)
