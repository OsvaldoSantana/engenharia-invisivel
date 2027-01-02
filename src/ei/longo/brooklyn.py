"""A Ponte do Brooklyn, 1870: o caixão de madeira com ar comprimido. Proporções esquemáticas."""
import math
import random

import cairocffi as cairo

from ..producao.desenho import boneco, clamp, cor, ease_in_out, preencher, set_cor
from .rio import FIM, LEITO, X0, X1, onda

LARG, ALT = 560, 190         # meia largura do caixão e altura da câmara


def _pedra(ctx, x, y, w, h, tom='#B59B7C'):
    ctx.rectangle(x, y, w, h); preencher(ctx, tom, lw=7)
    n = max(1, int(h / 46))
    for i in range(n + 1):
        yy = y + h * i / n; ctx.move_to(x, yy); ctx.line_to(x + w, yy)
        if i < n:
            for j in range(int(w / 90) + 1):
                xx = x + j * 90 + (45 if i % 2 else 0)
                if x < xx < x + w:
                    ctx.move_to(xx, yy); ctx.line_to(xx, yy + h / n)
    set_cor(ctx, cor('#7E6A52', .8)); ctx.set_line_width(4); ctx.stroke()


def desenhar(ctx, t, s):
    l = s['luto']
    def q(c, a=1.0):
        r, g, b = cor(c); m = .3 * r + .5 * g + .2 * b; return (r + (m * .7 - r) * l, g + (m * .7 - g) * l, b + (m * .75 - b) * l, a)
    g = cairo.LinearGradient(0, -1500, 0, 40)
    for p, c in ((0, '#6E5A8C'), (.55, '#D98E6A'), (1, '#F7D9A0')):
        g.add_color_stop_rgba(p, *q(c))
    ctx.rectangle(X0, -2600, X1 - X0, 2700); ctx.set_source(g); ctx.fill(); rnd = random.Random(31)
    x = X0
    while x < X1:            # cidade baixa do século dezenove
        w, h = rnd.uniform(90, 190), rnd.uniform(110, 260); ctx.rectangle(x, -h, w, h + 40); ctx.set_source_rgba(*q('#5B4A5E')); ctx.fill()
        ctx.rectangle(x + w * .6, -h - 40, 20, 42); ctx.fill()
        for i in range(4):
            f = (t * .09 + i / 4 + rnd.random()) % 1; ctx.arc(x + w * .6 + 10 + 70 * f, -h - 50 - 170 * f, 12 + 32 * f, 0, 7); ctx.set_source_rgba(*q('#C9B7B0', .22 * (1 - f))); ctx.fill()
        for i in range(int(w // 34)):
            for j in range(int(h // 52)):
                if rnd.random() < .5:
                    ctx.rectangle(x + 10 + i * 34, -h + 16 + j * 52, 15, 22); ctx.set_source_rgba(*q('#F5C66B', .8)); ctx.fill()
        x += w + rnd.uniform(-4, 22)
    afunda = ease_in_out(s['afunda']); base = 210 + 640 * afunda      # boca do caixão
    teto = base - ALT; topo_torre = -60 - 980 * s['torre']
    # água
    g = cairo.LinearGradient(0, 0, 0, LEITO); g.add_color_stop_rgba(0, *q('#4F8FA8')); g.add_color_stop_rgba(1, *q('#1D3B57'))
    ctx.move_to(X0, FIM); [ctx.line_to(X0 + i * 24, onda(X0 + i * 24, t, .9)) for i in range(int((X1 - X0) / 24) + 1)]; ctx.line_to(X1, FIM); ctx.close_path(); ctx.set_source(g); ctx.fill()
    # solo
    for y0, tom in ((430, '#7A5B45'), (760, '#A98556'), (1130, '#5A5F78')):
        ctx.move_to(X0, FIM + 40); [ctx.line_to(X0 + i * 50, y0 + 12 * math.sin(i * .7 + y0)) for i in range(int((X1 - X0) / 50) + 2)]; ctx.line_to(X1, FIM + 40); ctx.close_path(); ctx.set_source_rgba(*q(tom)); ctx.fill_preserve(); set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(6); ctx.stroke()
    rnd = random.Random(4)
    for _ in range(420):
        xx, yy = rnd.uniform(-1900, 1900), rnd.uniform(470, 1100); ctx.arc(xx, yy, rnd.uniform(3, 11), 0, 7); ctx.set_source_rgba(*q(rnd.choice(['#5E4535', '#C7A470', '#8A6B4C']), .7)); ctx.fill()
    # poço já descido: o caixão abre caminho
    ctx.rectangle(-LARG, 0, 2 * LARG, base); ctx.set_source_rgba(*q('#2B3A52')); ctx.fill()
    # torre de pedra apoiada no teto
    _pedra(ctx, -470, 20, 940, teto - 90 - 20, '#A98F72') if teto > 120 else None
    alt = -topo_torre
    for xx, w in ((-470, 250), (-125, 250), (220, 250)):
        _pedra(ctx, xx, topo_torre, w, alt + 24, '#B59B7C')
    if s['torre'] > .9:
        _pedra(ctx, -500, topo_torre - 90, 1000, 100, '#C3AA8A')
        for a, b in ((-220, -125), (125, 220)):
            ctx.move_to(a, topo_torre + 200); ctx.curve_to(a, topo_torre + 90, a + 20, topo_torre + 40, (a + b) / 2, topo_torre + 10); ctx.curve_to(b - 20, topo_torre + 40, b, topo_torre + 90, b, topo_torre + 200); ctx.line_to(b, topo_torre); ctx.line_to(a, topo_torre); ctx.close_path(); ctx.set_source_rgba(*q('#B59B7C')); ctx.fill()
    if s['cabos'] > .02:
        k = s['cabos']; yd = -330
        ctx.rectangle(X0, yd, (X1 - X0) * k, 46); preencher(ctx, '#6B4A3A', lw=7)
        for lado in (-1, 1):
            pts = [(lado * (480 + i * 90), topo_torre - 60 + (yd - topo_torre + 10) * (1 - (1 - i / 32) ** 2)) for i in range(33)]
            for i, (xx, yy) in enumerate(pts):
                (ctx.line_to if i else ctx.move_to)(xx, yy)
            set_cor(ctx, (.1, .08, .16, k)); ctx.set_line_width(13); ctx.stroke()
            for xx, yy in pts[1:]:
                ctx.move_to(xx, yy); ctx.line_to(xx, yd)
                ctx.move_to(lado * 470, topo_torre - 50); ctx.line_to(xx, yd)
            set_cor(ctx, (.1, .08, .16, .55 * k)); ctx.set_line_width(4); ctx.stroke()
    # caixão
    ctx.move_to(-LARG - 20, teto - 90); ctx.line_to(LARG + 20, teto - 90); ctx.line_to(LARG + 20, base + 16); ctx.line_to(LARG - 24, teto); ctx.line_to(-LARG + 24, teto); ctx.line_to(-LARG - 20, base + 16); ctx.close_path(); preencher(ctx, '#8A5A33', lw=9)
    for i in range(3):
        ctx.move_to(-LARG - 16, teto - 68 + i * 24); ctx.line_to(LARG + 16, teto - 68 + i * 24)
    set_cor(ctx, cor('#5E3A1E', .9)); ctx.set_line_width(5); ctx.stroke()
    # câmara: água que o ar expulsa
    ar = ease_in_out(s['ar']); ctx.save(); ctx.move_to(-LARG + 24, teto); ctx.line_to(LARG - 24, teto); ctx.line_to(LARG + 14, base + 12); ctx.line_to(-LARG - 14, base + 12); ctx.close_path(); ctx.clip()
    ctx.rectangle(-LARG - 20, teto, 2 * LARG + 40, ALT + 30); ctx.set_source_rgba(*q('#F2D08A')); ctx.fill()
    nivel = teto + 26 + (ALT + 10) * ar if s['afunda'] < .98 or ar > .5 else base + 40
    if l < .2 and s['sobe'] < .5 and nivel < base + 20:
        ctx.move_to(-LARG - 20, FIM); [ctx.line_to(-LARG - 20 + i * 24, nivel + 5 * math.sin(i + t * 4)) for i in range(50)]; ctx.line_to(LARG + 20, FIM); ctx.close_path(); ctx.set_source_rgba(*q('#3F7F9C')); ctx.fill()
    for i in range(5):       # lampiões
        xx = -400 + i * 200; rg = cairo.RadialGradient(xx, teto + 30, 4, xx, teto + 30, 120); rg.add_color_stop_rgba(0, 1, .93, .6, .55); rg.add_color_stop_rgba(1, 1, .9, .5, 0); ctx.set_source(rg); ctx.arc(xx, teto + 30, 120, 0, 7); ctx.fill()
    ctx.restore()
    if ar > .5 or s['sobe'] > .5:
        for i, xx in enumerate((-390, -200, 190, 380)):
            boneco(ctx, xx, base + 10, 128, ('falando', 'triste', 'surpreso', 'triste')[i], None, t * 1.4 + i, ('laranja', 'cinza', 'verde', 'rosa')[i], vira=1 if i % 2 else -1, epi=True)
            a = .5 * math.sin(t * 5 + i); ctx.save(); ctx.translate(xx + (48 if i % 2 else -48), base - 46); ctx.rotate(a); ctx.move_to(0, -34); ctx.line_to(0, 54); set_cor(ctx, cor('#5E3A1E')); ctx.set_line_width(9); ctx.stroke(); ctx.rectangle(-13, 46, 26, 26); preencher(ctx, '#8D93A8', lw=5); ctx.restore()
        for lado in (-1, 1):     # bolhas de ar escapando pela borda
            for i in range(9):
                f = (t * .5 + i / 9) % 1; ctx.arc(lado * (LARG + 46 + 20 * math.sin(i + t * 3)), base - (base - 20) * f, 6 + 9 * f, 0, 7); set_cor(ctx, (1, 1, 1, .6 * (1 - f))); ctx.fill()
    # poço de acesso com a escada
    ctx.rectangle(-46, -40, 92, teto + 40); preencher(ctx, '#3B3550', lw=7)
    for i in range(int((teto + 20) / 34)):
        ctx.move_to(-24, -16 + i * 34); ctx.line_to(24, -16 + i * 34)
    set_cor(ctx, cor('#C9A27A')); ctx.set_line_width(6); ctx.stroke()
    if s['sobe'] > .05:
        y = teto + 20 - (teto + 10) * ((t * .22) % 1); boneco(ctx, 0, y + 50, 116, 'triste', None, t, 'laranja', epi=True)
