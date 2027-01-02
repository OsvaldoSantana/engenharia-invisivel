"""O rio em corte: água, lama, areia, rocha e a obra do pilar. Tudo é função do estado `s` e do tempo `t`.

Escala: 60 px = 1 m. y = 0 é a superfície da água; o leito fica em y = 600 (10 m). x = 0 é o eixo do pilar.
"""
import math
import random

import cairocffi as cairo

from ..producao.desenho import boneco, clamp, cor, ease_in_out, preencher, ret_arredondado, seta, set_cor

LEITO, AREIA, ROCHA, FIM = 600, 1020, 1440, 2300
LX = 330                     # meia largura da caixa (11 m)
TOPO, PONTA = -66, 1080      # topo e ponta das chapas
TAMPA = 780                  # base da tampa (3 m abaixo do leito)
ESTACAS = (-246, -82, 82, 246)
QUADROS = (90, 270, 410)
DECK = -430
X0, X1 = -3400, 3400
_tex = {}


def _rgba(c, a):
    return cor(c, a)


def _solo():
    """Camadas do fundo desenhadas uma vez. Metade da resolução: a câmera quase nunca passa de 1,9."""
    if 'solo' in _tex:
        return _tex['solo']
    e = .5; w, h = int((X1 - X0) * e), int((FIM - LEITO + 120) * e)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); c.scale(e, e); c.translate(-X0, -(LEITO - 60)); rnd = random.Random(21)
    camadas = [(LEITO, '#6B4A3A', 9), (AREIA, '#C79A5B', 14), (ROCHA, '#5A5F78', 26)]
    for (y0, tom, amp) in camadas:
        c.move_to(X0, FIM + 60)
        for i in range(0, (X1 - X0) // 40 + 2):
            x = X0 + i * 40
            c.line_to(x, y0 + amp * math.sin(x / 170 + y0) + amp * .5 * math.sin(x / 61))
        c.line_to(X1, FIM + 60); c.close_path(); set_cor(c, tom); c.fill_preserve(); set_cor(c, (.08, .07, .16)); c.set_line_width(7); c.stroke()
    for _ in range(1500):
        x, y = rnd.uniform(X0, X1), rnd.uniform(LEITO + 26, AREIA - 20); r = rnd.uniform(3, 15)
        c.save(); c.translate(x, y); c.scale(2.2, .7); c.arc(0, 0, r, 0, 7); c.restore(); set_cor(c, _rgba(rnd.choice(['#54382C', '#7F5A46', '#493026']), .6)); c.fill()
    for _ in range(3600):
        x, y = rnd.uniform(X0, X1), rnd.uniform(AREIA + 26, ROCHA - 30)
        c.arc(x, y, rnd.uniform(2, 7), 0, 7); set_cor(c, _rgba(rnd.choice(['#E4BE84', '#A67B42', '#8C6636']), .7)); c.fill()
    for _ in range(230):
        x, y = rnd.uniform(X0, X1), rnd.uniform(ROCHA + 50, FIM)
        c.move_to(x, y)
        for _ in range(4):
            x += rnd.uniform(30, 120); y += rnd.uniform(-46, 46); c.line_to(x, y)
        set_cor(c, _rgba(rnd.choice(['#41455B', '#737A98']), .8)); c.set_line_width(rnd.uniform(4, 9)); c.stroke()
    _tex['solo'] = s
    return s


def onda(x, t, forca=1.0):
    return forca * (7 * math.sin(x / 95 + t * 1.5) + 4 * math.sin(x / 41 - t * 2.1))


def ceu(ctx, t, s):
    f = s['enchente']
    g = cairo.LinearGradient(0, -1700, 0, 60)
    def mix(a, b):
        a, b = cor(a), cor(b); return tuple(u + (v - u) * f for u, v in zip(a, b))
    g.add_color_stop_rgb(0, *mix('#2A5FC9', '#2B2F45')); g.add_color_stop_rgb(.6, *mix('#7CC4F5', '#4B536B')); g.add_color_stop_rgb(1, *mix('#FFE3B3', '#77809A'))
    ctx.rectangle(X0, -2600, X1 - X0, 2700); ctx.set_source(g); ctx.fill()
    if f < .9:
        ctx.arc(-760, -560, 92, 0, 7); set_cor(ctx, _rgba('#FFF3C4', 1 - f)); ctx.fill()
        ctx.arc(-760, -560, 140, 0, 7); set_cor(ctx, _rgba('#FFF3C4', .25 * (1 - f))); ctx.fill()
    rnd = random.Random(5)
    for i in range(12):
        x = X0 + (rnd.uniform(0, X1 - X0) + t * rnd.uniform(5, 14)) % (X1 - X0); y = rnd.uniform(-1150, -330); r = rnd.uniform(50, 110)
        for dx, dy, q in ((-1, .1, .62), (0, -.25, .9), (1, .05, .66), (.45, .2, .7), (-.5, .22, .7)):
            ctx.arc(x + dx * r, y + dy * r, r * q, 0, 7); ctx.new_sub_path()
        set_cor(ctx, mix('#FFFFFF', '#5C647C') + (.85,)); ctx.fill()
    for base, tom, amp, seed in ((-150, '#8FB7C9', 90, 1), (-70, '#5E9A78', 60, 2), (-14, '#3E7D58', 34, 3)):      # margem ao longe
        ctx.move_to(X0, 40)
        for i in range(0, 175):
            x = X0 + i * 40; ctx.line_to(x, base - amp * (.5 + .5 * math.sin(x / (210 + 60 * seed) + seed * 2)) - amp * .25 * math.sin(x / 77 + seed))
        ctx.line_to(X1, 40); ctx.close_path(); set_cor(ctx, mix(tom, '#39415A')); ctx.fill()
    if f > .05:
        for i in range(160):
            x = X0 + (i * 137.5 * 3 + t * 260) % (X1 - X0); y = -1300 + (i * 97.3 + t * 1500) % 1320
            ctx.move_to(x, y); ctx.line_to(x - 12, y + 62)
        set_cor(ctx, (1, 1, 1, .35 * f)); ctx.set_line_width(4); ctx.stroke()


def agua(ctx, t, s):
    f = s['enchente']; c1 = cor('#3FA9E8'); c2 = cor('#7C6A4A'); d1 = cor('#123A6B'); d2 = cor('#3E3426')
    g = cairo.LinearGradient(0, 0, 0, LEITO + 60)
    g.add_color_stop_rgb(0, *[u + (v - u) * f for u, v in zip(c1, c2)]); g.add_color_stop_rgb(1, *[u + (v - u) * f for u, v in zip(d1, d2)])
    amp = 1 + 1.6 * f + .4 * s['corrente']
    ctx.move_to(X0, FIM)
    for i in range(0, 341):
        x = X0 + i * 20; ctx.line_to(x, onda(x, t, amp))
    ctx.line_to(X1, LEITO + 60); ctx.close_path(); ctx.set_source(g); ctx.fill()
    for i in range(7):       # luz entrando
        x = -2400 + i * 760 + 60 * math.sin(t * .4 + i); ctx.move_to(x, 14); ctx.line_to(x + 90, 14); ctx.line_to(x + 330, LEITO); ctx.line_to(x + 130, LEITO); ctx.close_path(); set_cor(ctx, (1, 1, 1, .055 * (1 - f))); ctx.fill()
    rnd = random.Random(9); v = s['corrente']
    for i in range(70):      # fios da correnteza
        y = rnd.uniform(40, LEITO - 30); L = rnd.uniform(50, 130) * (.6 + .6 * v); x = X0 + (rnd.uniform(0, X1 - X0) + t * 120 * v * rnd.uniform(.7, 1.3)) % (X1 - X0)
        ctx.move_to(x, y); ctx.line_to(x + L, y + 5 * math.sin(t * 2 + i)); set_cor(ctx, (1, 1, 1, .10 + .05 * v)); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    for i in range(9):       # peixes, longe da obra
        k = (1 if i % 2 else -1); x = (-1900 + i * 470 + t * 46 * k + 2400) % 4800 - 2400
        if abs(x) < 520:
            continue
        y = 170 + (i * 97) % 330 + 14 * math.sin(t * 1.7 + i); r = 20 + (i * 7) % 16
        ctx.save(); ctx.translate(x, y); ctx.scale(k, 1)
        ctx.move_to(-r * 1.1, 0); ctx.line_to(-r * 2, -r * .7 + 5 * math.sin(t * 9 + i)); ctx.line_to(-r * 2, r * .7); ctx.close_path(); preencher(ctx, '#F2A541', lw=5)
        ctx.save(); ctx.scale(1.5, .8); ctx.arc(0, 0, r, 0, 7); ctx.restore(); preencher(ctx, '#FFB84D' if i % 3 else '#7BE0C3', lw=5)
        ctx.arc(r * .8, -r * .15, r * .16, 0, 7); set_cor(ctx, (.08, .07, .16)); ctx.fill(); ctx.restore()


def superficie(ctx, t, s, x0=None, x1=None):
    amp = 1 + 1.6 * s['enchente'] + .4 * s['corrente']; x0 = X0 if x0 is None else x0; x1 = X1 if x1 is None else x1; n = max(2, int((x1 - x0) / 20))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; (ctx.line_to if i else ctx.move_to)(x, onda(x, t, amp))
    set_cor(ctx, (1, 1, 1, .8)); ctx.set_line_width(7); ctx.stroke()


def fundo(ctx, s):
    ctx.save(); ctx.translate(X0, LEITO - 60); ctx.scale(2, 2); ctx.set_source_surface(_solo(), 0, 0); ctx.paint(); ctx.restore()


def cova(ctx, t, s):
    """A cova que a correnteza abre no pé do pilar."""
    k = s['cova']
    if k < .02:
        return
    fundo_y = LEITO + 300 * k
    ctx.move_to(-620, LEITO - 14)
    ctx.curve_to(-420, LEITO, -330, fundo_y, -60, fundo_y); ctx.curve_to(330, fundo_y, 560, LEITO + 90 * k, 900, LEITO - 14); ctx.close_path()
    g = cairo.LinearGradient(0, LEITO - 20, 0, fundo_y); f = s['enchente']
    a, b = cor('#123A6B'), cor('#3E3426'); m = [u + (v - u) * f for u, v in zip(a, b)]
    g.add_color_stop_rgb(0, *m); g.add_color_stop_rgb(1, *[q * .7 for q in m]); ctx.set_source(g); ctx.fill_preserve()
    set_cor(ctx, (.08, .07, .16, .6)); ctx.set_line_width(6); ctx.stroke()


def redemoinho(ctx, t, s):
    k = s['redemoinho']
    if k < .02:
        return
    for j, (cx, sinal) in enumerate(((-210, 1), (235, -1))):
        cy = LEITO + 130 * s['cova'] - 20
        for q in range(3):
            ctx.new_path()
            for i in range(46):
                a = i / 45 * 5.2 * math.pi; r = 12 + i * 2.5; x = cx + sinal * r * math.cos(a + sinal * 0 - t * 6 + q * 2.1) * 1.15; y = cy + r * .72 * math.sin(a - t * 6 + q * 2.1)
                (ctx.line_to if i else ctx.move_to)(x, y)
            set_cor(ctx, (1, 1, 1, .34 * k)); ctx.set_line_width(7 - q); ctx.stroke()
        for i in range(16):      # areia indo embora
            f = (t * .8 + i / 16 + j * .3) % 1; x = cx + 60 * sinal * math.sin(i) + 520 * f * f + 40 * f; y = cy + 60 - 210 * math.sin(math.pi * f * .8) + 20 * math.sin(i * 3)
            ctx.arc(x, y, 9 - 5 * f, 0, 7); set_cor(ctx, _rgba('#C79A5B', .9 * k * (1 - f))); ctx.fill()
    for i in range(3):           # a água que mergulha na frente do pilar
        d = (t * 1.5 + i / 3) % 1; seta(ctx, -330 + i * 26, 240 + 120 * d, -190 + i * 20, 400 + 90 * d, 'ciano', lw=12)


def pedras(ctx, s):
    k = s['pedras']
    if k < .02:
        return
    rnd = random.Random(8)
    for i in range(46):
        x = rnd.uniform(-560, 620)
        if clamp(k * 1.5 - i / 92) <= 0:
            continue
        q = ease_in_out(clamp(k * 1.6 - i / 78)); y = LEITO + 250 * s['cova'] * math.exp(-(x / 330) ** 2) + rnd.uniform(-34, 14) - (1 - q) * 700; r = rnd.uniform(30, 52)
        ctx.save(); ctx.translate(x, y); ctx.rotate(rnd.uniform(0, 6)); n = 7
        for j in range(n):
            a = j / n * 2 * math.pi; rr = r * rnd.uniform(.8, 1.1); (ctx.line_to if j else ctx.move_to)(rr * math.cos(a), rr * .8 * math.sin(a))
        ctx.close_path(); preencher(ctx, rnd.choice(['#8D93A8', '#A3A9BD', '#767C92']), lw=7); ctx.restore()


# --- caixa de aço ---------------------------------------------------------------------------------------------------

def _flecha(s, y):
    """Quanto a chapa entorta para dentro na altura y."""
    f = clamp((y - TOPO) / (PONTA - TOPO)); return s['amassa'] * 235 * math.sin(math.pi * clamp(f * 1.35)) ** 1.3 if f < .74 else 0


def chao(s):
    """Nível do fundo dentro da caixa."""
    return LEITO + (TAMPA - LEITO) * s['escavado']


def piso(s):
    """Onde se pisa: o fundo, ou o topo da tampa quando ela já existe."""
    return min(chao(s), TAMPA - (TAMPA - LEITO) * s['tampao']) if s['tampao'] > .02 else chao(s)


def caixa_fundo(ctx, t, s):
    """Interior da caixa: parede de trás, água que sobrou e o fundo."""
    k = s['chapas']
    if k < .02:
        return
    yc = chao(s); a = ease_in_out(k)
    ctx.save(); ys = [TOPO + (yc + 2 - TOPO) * i / 20 for i in range(21)]; [(ctx.line_to if i else ctx.move_to)(-LX + _flecha(s, y), y) for i, y in enumerate(ys)]; [ctx.line_to(LX - _flecha(s, y), y) for y in reversed(ys)]; ctx.close_path(); ctx.clip()
    ctx.rectangle(-LX, TOPO, 2 * LX, yc - TOPO + 4); set_cor(ctx, _rgba('#3B3F5C', a)); ctx.fill()
    for i in range(17):
        x = -LX + i * 41.25; ctx.rectangle(x, TOPO, 20, yc - TOPO); set_cor(ctx, _rgba('#4D5276' if i % 2 else '#454A6B', a)); ctx.fill()
        ctx.move_to(x, TOPO); ctx.line_to(x, yc); set_cor(ctx, _rgba('#2A2D44', a)); ctx.set_line_width(3); ctx.stroke()
    nv = 600 * s['nivel']; y0 = nv + onda(0, t, .5) if s['nivel'] < .995 else 9999
    if y0 < yc:               # água de dentro
        ctx.move_to(-LX, yc + 4); [ctx.line_to(-LX + i * 22, nv + onda(i * 40, t, .6)) for i in range(31)]; ctx.line_to(LX, yc + 4); ctx.close_path()
        g = cairo.LinearGradient(0, 0, 0, LEITO + 60); g.add_color_stop_rgba(0, *cor('#3FA9E8', .93 if k > .5 else .5)); g.add_color_stop_rgba(1, *cor('#123A6B', .97 if k > .5 else .5)); ctx.set_source(g); ctx.fill()
        [(ctx.line_to if i else ctx.move_to)(-LX + i * 22, nv + onda(i * 40, t, .6)) for i in range(31)]; set_cor(ctx, (1, 1, 1, .7)); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()
    if s['escavado'] > .02:
        ctx.move_to(-LX, LEITO); ctx.line_to(-LX, yc); ctx.line_to(LX, yc); ctx.line_to(LX, LEITO); set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(7); ctx.stroke()


def quadros(ctx, t, s, frente=False):
    for i, y in enumerate(QUADROS):
        q = ease_in_out(clamp(s['escoras'] - i))
        if q <= 0:
            continue
        a = -260 * (1 - q)
        if not frente:
            ctx.rectangle(-LX + 8, y - 17 + a, 2 * LX - 16, 34); preencher(ctx, '#E07B39', lw=6)
            ctx.move_to(-LX + 10, y + a); ctx.line_to(LX - 10, y + a); set_cor(ctx, _rgba('#8E4517', .8)); ctx.set_line_width(5); ctx.stroke()
        for sx in (-1, 1):
            ctx.rectangle(sx * (LX - 26) - 22, y - 27 + a, 44, 54); preencher(ctx, '#FFA25E', lw=6)


def chapas(ctx, t, s):
    """As duas paredes cortadas. `chapa_e` crava a primeira; `chapas` fecha a volta."""
    for lado in (-1, 1):
        k = max(s['chapas'], s['chapa_e'] if lado < 0 else 0)
        if k < .02:
            continue
        sobe = (1 - ease_in_out(k)) * (PONTA - TOPO + 300); v = 3 * math.sin(t * 70) * (1 if .05 < k < .97 else 0)
        ctx.save(); ctx.translate(v, -sobe)
        n = 26; ys = [TOPO + (PONTA - TOPO) * i / n for i in range(n + 1)]
        ctx.move_to(lado * LX - lado * _flecha(s, ys[0]), ys[0])
        for y in ys[1:]:
            ctx.line_to(lado * LX - lado * _flecha(s, y), y)
        for y in reversed(ys):
            ctx.line_to(lado * (LX + 24) - lado * _flecha(s, y), y)
        ctx.close_path(); preencher(ctx, '#9FB2C8', lw=7)
        for y in ys[1:-1:2]:
            x = lado * (LX + 12) - lado * _flecha(s, y); ctx.arc(x, y, 4, 0, 7); set_cor(ctx, _rgba('#4C5A70', .9)); ctx.fill()
        if .05 < k < .97:       # martelo vibratório agarrado na cabeça da chapa
            ctx.rectangle(lado * (LX + 12) - 46, TOPO - 92, 92, 92); preencher(ctx, 'amarelo', lw=7)
            ctx.move_to(lado * (LX + 12), TOPO - 92); ctx.line_to(lado * (LX + 12), TOPO - 620); set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(7); ctx.stroke()
        ctx.restore()


def bomba(ctx, t, s):
    k = s['bomba']
    if k < .05:
        return
    nv = min(600 * s['nivel'] + 60, piso(s) - 56 - 34 * s['flutua'])
    ctx.move_to(LX - 90, nv); ctx.line_to(LX - 90, TOPO - 40); ctx.curve_to(LX - 90, TOPO - 120, LX + 120, TOPO - 120, LX + 130, TOPO - 20); set_cor(ctx, _rgba((.08, .07, .16), 1) if False else (.08, .07, .16)); ctx.set_line_width(32); ctx.stroke_preserve(); set_cor(ctx, cor('verde_escuro')); ctx.set_line_width(20); ctx.stroke()
    ret_arredondado(ctx, LX - 126, nv - 8, 72, 62, 12); preencher(ctx, 'vermelho', lw=7)
    for i in range(18):
        f = (t * 1.5 + i / 18) % 1; x = LX + 134 + 150 * f; y = TOPO - 12 + 210 * f * f
        if y < 6:
            ctx.arc(x, y, 17 - 7 * f, 0, 7); set_cor(ctx, _rgba('#BFE9FF', .9 * k)); ctx.fill()


def empurrao(ctx, t, s):
    """A água de fora empurra a parede: a seta cresce com a fundura."""
    k = s['setas']
    if k < .03:
        return
    for lado in (-1, 1):
        for i in range(6):
            y = 70 + i * 98; L = (26 + i * 34) * min(k, 1.5); d = 10 * math.sin(t * 6 + i); xa = lado * (LX + 32) - lado * _flecha(s, y)
            if L > 24:
                seta(ctx, xa + lado * (L + 24 + d), y, xa + lado * 6, y, 'vermelho', lw=15 + 3 * (k > 1.1))


def percola(ctx, t, s):
    """O caminho da água: desce por fora, contorna a ponta e sobe dentro."""
    k = s['percola']
    if k < .03:
        return
    yc = chao(s)
    for lado in (-1, 1):
        for j, off in enumerate((46, 110, 180)):
            P = [(lado * (LX + off + 20), LEITO - 90)]; n = 40
            for i in range(n + 1):
                f = i / n
                if f < .4:
                    x = LX + off + 20; y = LEITO - 90 + (PONTA - LEITO + 90) * f / .4
                elif f < .62:
                    a = (f - .4) / .22 * math.pi; r = (off + 20 + off * .8) / 2; cx = LX + off + 20 - r; x = cx + r * math.cos(a); y = PONTA + r * .8 * math.sin(a)
                else:
                    x = LX - off * .8; y = PONTA - (PONTA - yc - 10) * (f - .62) / .38
                P.append((lado * x, y))
            P = P[1:]
            for i, (x, y) in enumerate(P):
                (ctx.line_to if i else ctx.move_to)(x, y)
            set_cor(ctx, _rgba('ciano', .28 * min(k, 1))); ctx.set_line_width(13); ctx.stroke()
            for q in range(5):
                f = (t * .24 * k + q / 5 + j * .07) % 1; i = min(int(f * n), n - 1); x, y = P[i]; x2, y2 = P[min(i + 1, n)]
                ctx.save(); ctx.translate(x, y); ctx.rotate(math.atan2(y2 - y, x2 - x)); ctx.move_to(17, 0); ctx.line_to(-12, -13); ctx.line_to(-12, 13); ctx.close_path(); preencher(ctx, _rgba('#BFF3FF', min(k, 1)), lw=4); ctx.restore()


def ferve(ctx, t, s):
    k = s['ferve']
    if k < .03:
        return
    yc = chao(s); ctx.save(); ctx.rectangle(-LX + 4, TOPO, 2 * LX - 8, yc + 60 - TOPO); ctx.clip()
    for c in (-190, 20, 205):
        h = 46 * k * (1 + .12 * math.sin(t * 7 + c)); ctx.move_to(c - 130, yc + 12); ctx.curve_to(c - 50, yc + 4, c - 40, yc - h, c, yc - h); ctx.curve_to(c + 40, yc - h, c + 50, yc + 4, c + 130, yc + 12); ctx.close_path(); preencher(ctx, '#7F5A46', lw=6)
        for i in range(15):
            f = (t * 1.25 + i / 15 + c * .01) % 1; x = c + 74 * math.sin(i * 2.4) * f; y = yc - h - min(150 * k, max(16, yc - h - 600 * s['nivel'] - 18)) * math.sin(math.pi * f * .9)
            ctx.arc(x, y, 13 * (1 - f) + 4, 0, 7); preencher(ctx, '#C79A5B' if i % 2 else '#BFE9FF', lw=3)
    ctx.restore()


# --- concreto -------------------------------------------------------------------------------------------------------

def tampao(ctx, t, s):
    k = s['tampao']
    if k < .01:
        return
    dy = -34 * s['flutua'] * (1 + .15 * math.sin(t * 5)); h = (TAMPA - LEITO) * k
    if s['flutua'] > .03:          # água que entrou embaixo
        ctx.rectangle(-LX, TAMPA + dy - 4, 2 * LX, -dy + 8); set_cor(ctx, cor('#3FA9E8')); ctx.fill()
    ctx.rectangle(-LX + 3, TAMPA - h + dy, 2 * LX - 6, h); preencher(ctx, '#D3D7E2', lw=7)
    rnd = random.Random(2); ctx.save(); ctx.rectangle(-LX + 6, TAMPA - h + dy, 2 * LX - 12, h); ctx.clip()
    for _ in range(90):
        x, y, r = rnd.uniform(-LX, LX), TAMPA - rnd.uniform(0, TAMPA - LEITO) + dy, rnd.uniform(4, 12); ctx.arc(x, y, r, 0, 7); set_cor(ctx, _rgba(rnd.choice(['#A9AFC0', '#BCC1CF', '#8D93A8']), .8)); ctx.fill()
    ctx.restore()


def sub(ctx, t, s):
    k = s['sub']
    if k > .03:
        for i in range(7):
            x = -276 + i * 92; d = 12 * math.sin(t * 6 + i); seta(ctx, x, TAMPA + 190 + d, x, TAMPA + 14, 'vermelho', lw=17 * min(1, k + .3))
    p = s['puxa']
    if p > .03:
        for x in ESTACAS:
            for i in range(3):
                f = (t * .5 + i / 3) % 1; y = TAMPA + 60 + (ROCHA - TAMPA + 20) * f; ctx.move_to(x - 20, y); ctx.line_to(x, y + 24); ctx.line_to(x + 20, y); set_cor(ctx, _rgba('verde', p * math.sin(math.pi * f))); ctx.set_line_width(12); ctx.stroke()


def estacas(ctx, t, s):
    base = ROCHA + 130; topo = LEITO - 26
    for i, x in enumerate(ESTACAS):
        k = s['estacas']; cam = s['camisa'] if i == 1 else 0; g = s['gaiola'] if i == 1 else 0; e = s['enche'] if i == 1 else 0
        q = ease_in_out(clamp(k * 1.6 - (.2 * abs(i - 1) if i != 1 else 0)))
        if q > .01:
            y1 = topo + (base - topo) * q; ctx.rectangle(x - 43, topo, 86, y1 - topo); preencher(ctx, '#C3C8D6', lw=7)
            ctx.rectangle(x - 43, topo, 14, y1 - topo); set_cor(ctx, _rgba('#8D93A8', .7)); ctx.fill()
            for sx in (-20, 8):
                ctx.move_to(x + sx + 6, topo + 10); ctx.line_to(x + sx + 6, y1 - 20); set_cor(ctx, _rgba('#E07B39', .55)); ctx.set_line_width(5); ctx.stroke()
        elif cam > .01:
            y1 = -330 + (base + 330) * ease_in_out(cam); alto = y1 - 1900 if cam < .98 else topo
            yt = max(alto, -1500) if cam < .98 else topo
            ctx.rectangle(x - 43, yt, 86, y1 - yt); preencher(ctx, '#7C8AA3' if g < .02 else '#2C2F48', lw=7)
            if g > .01:
                dy = -(1 - ease_in_out(clamp(g * 2))) * 1700; ctx.save(); ctx.rectangle(x - 40, -1500, 80, base + 1490); ctx.clip()
                for sx in (-26, -9, 9, 26):
                    ctx.move_to(x + sx, topo + dy); ctx.line_to(x + sx, base - 16 + dy); set_cor(ctx, cor('#E07B39')); ctx.set_line_width(7); ctx.stroke()
                for j in range(20):
                    y = topo + 10 + j * 48 + dy; ctx.move_to(x - 30, y); ctx.line_to(x + 30, y); set_cor(ctx, cor('#E07B39')); ctx.set_line_width(5); ctx.stroke()
                ctx.restore()
                q = ease_in_out(clamp(e * 2 - 1)); h = (base - topo) * q
                if h > 4:
                    ctx.rectangle(x - 39, base - h, 78, h); set_cor(ctx, _rgba('#C3C8D6', .93)); ctx.fill()


def tremonha(ctx, t, s):
    k = s['tubo']
    if k < .02:
        return
    dentro = s['chapas'] > .5; topo_c = (TAMPA - (TAMPA - LEITO) * s['tampao']) if dentro else LEITO - 90 * s['monte']
    fundo_y = (chao(s) if dentro else LEITO) - 16; ponta = min(fundo_y, topo_c + 44 if (s['monte'] > .1 or s['tampao'] > .1) else fundo_y); y1 = -140 + (ponta + 140) * ease_in_out(k)
    ctx.rectangle(-21, -150, 42, y1 + 150); preencher(ctx, '#8FA0B8', lw=7)
    if s['fluxo'] > .1:
        for i in range(12):
            f = (t * 1.1 + i / 12) % 1; y = -140 + (y1 + 120) * f; ret_arredondado(ctx, -12, y, 24, 40, 9); set_cor(ctx, _rgba('#E6E9F1', .95)); ctx.fill()
    ctx.move_to(-100, -262); ctx.line_to(100, -262); ctx.line_to(28, -150); ctx.line_to(-28, -150); ctx.close_path(); preencher(ctx, 'amarelo', lw=8)
    ctx.move_to(0, -262); ctx.line_to(0, -900); set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(6); ctx.stroke()


def monte(ctx, t, s):
    k = s['monte']
    if k > .02:
        h, w = 96 * k, 360 * (k ** .6); ctx.move_to(-w, LEITO + 8); ctx.curve_to(-w * .6, LEITO - h * .55, -w * .34, LEITO - h, 0, LEITO - h); ctx.curve_to(w * .34, LEITO - h, w * .6, LEITO - h * .55, w, LEITO + 8); ctx.close_path(); preencher(ctx, '#D3D7E2', lw=7)
        ctx.move_to(-w * .9, LEITO - 2); ctx.curve_to(-w * .58, LEITO - h * .6, -w * .34, LEITO - h - 3, 0, LEITO - h - 3); ctx.curve_to(w * .34, LEITO - h - 3, w * .58, LEITO - h * .6, w * .9, LEITO - 2); set_cor(ctx, _rgba('laranja', .9)); ctx.set_line_width(9); ctx.stroke()
        if s['fluxo'] > .1:
            for i in range(10):
                f = (t * .5 + i / 10) % 1; lado = 1 if i % 2 else -1; x = lado * (20 + w * .6 * f); y = LEITO - 14 - h * .5 * (1 - f) * f * 2; ctx.move_to(x, y); ctx.line_to(x - lado * 20, y - 9); ctx.line_to(x - lado * 20, y + 9); ctx.close_path(); set_cor(ctx, _rgba('#8D93A8', .9)); ctx.fill()
    k = s['lavado']
    if k > .02:
        rnd = random.Random(6)
        for i in range(int(230 * k)):
            x = rnd.gauss(0, 150); y = LEITO - 4 - max(0, 62 * (1 - abs(x) / 330)) * rnd.random(); r = rnd.uniform(5, 15)
            ctx.arc(x, y, r, 0, 7); preencher(ctx, rnd.choice(['#8D93A8', '#A3A9BD', '#C79A5B', '#767C92']), lw=3)


def despejo(ctx, t, s):
    k = s['despejo']
    if k < .03:
        return
    ctx.move_to(-96, -250); ctx.line_to(96, -250); ctx.line_to(60, -140); ctx.line_to(-60, -140); ctx.close_path(); preencher(ctx, 'laranja', lw=8)
    ctx.move_to(0, -250); ctx.line_to(0, -900); set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(6); ctx.stroke()
    ctx.rectangle(-30, -142, 60, 150); set_cor(ctx, _rgba('#C3C8D6', k)); ctx.fill()
    rnd = random.Random(12)
    for i in range(34):         # nuvem de cimento que a água leva
        f = (t * .32 + rnd.random()) % 1; x = rnd.uniform(-60, 60) * (1 + 2 * f) + (60 + 300 * s['corrente']) * f * f + 90 * f; y = 20 + 470 * f ** .8 + rnd.uniform(-40, 40); r = 26 + 105 * f
        g = cairo.RadialGradient(x, y, 0, x, y, r); a = .5 * k * math.sin(math.pi * min(1, f * 1.05)); g.add_color_stop_rgba(0, .88, .9, .94, a); g.add_color_stop_rgba(1, .88, .9, .94, 0); ctx.set_source(g); ctx.arc(x, y, r, 0, 7); ctx.fill()
    for i in range(54):         # brita e areia caindo
        f = (t * .8 + rnd.random()) % 1; x = rnd.gauss(0, 26 + 96 * f); y = 10 + (LEITO - 40) * f; ctx.arc(x, y, rnd.uniform(5, 13), 0, 7); preencher(ctx, rnd.choice(['#8D93A8', '#C79A5B', '#767C92']), lw=3)


# --- o que fica em cima ---------------------------------------------------------------------------------------------

def balsa(ctx, t, s):
    k = s['balsa']
    if k < .01:
        return
    x = -2900 + 2160 * ease_in_out(min(1, k)) + (0 if k <= 1 else 0); b = 7 * math.sin(t * 1.3)
    ctx.save(); ctx.translate(x, b + 4); ctx.rotate(.006 * math.sin(t * 1.1))
    ctx.move_to(-470, -52); ctx.line_to(330, -52); ctx.line_to(296, 44); ctx.line_to(-430, 44); ctx.close_path(); preencher(ctx, '#B5483A', lw=9)
    ctx.rectangle(-470, -66, 800, 18); preencher(ctx, '#7A2E28', lw=6)
    ret_arredondado(ctx, -170, -130, 260, 66, 30); preencher(ctx, '#33334A', lw=8)
    for i in range(5):
        ctx.arc(-136 + i * 48, -97, 16, 0, 7); preencher(ctx, '#8D93A8', lw=5)
    ret_arredondado(ctx, -190, -262, 290, 140, 16); preencher(ctx, 'amarelo', lw=9); ret_arredondado(ctx, 6, -248, 82, 84, 10); preencher(ctx, '#BFE9FF', lw=7)
    px, py = 740, -930           # ponta da lança: cai em x = 0 do mundo
    for o in (-15, 15):
        ctx.move_to(70, -250 + o); ctx.line_to(px, py + o * .5); set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(13); ctx.stroke_preserve(); set_cor(ctx, cor('laranja')); ctx.set_line_width(7); ctx.stroke()
    for i in range(14):
        a, c = i / 14, (i + 1) / 14; sg = 1 if i % 2 else -1
        ctx.move_to(70 + (px - 70) * a, -250 + (py + 250) * a + 15 * sg); ctx.line_to(70 + (px - 70) * c, -250 + (py + 250) * c - 15 * sg)
    set_cor(ctx, cor('laranja')); ctx.set_line_width(6); ctx.stroke()
    ctx.move_to(-150, -262); ctx.line_to(-110, -430); ctx.line_to(px, py); set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(5); ctx.stroke()
    boneco(ctx, -330, -64, 104, 'feliz', None, t, 'laranja', epi=True); ctx.restore()


def navio(ctx, t, s):
    k = s['navio']
    if not .001 < k < 1.15:
        return
    x = -3300 + 6000 * k
    ctx.save(); ctx.translate(x, 8 * math.sin(t * 1.1)); ctx.move_to(-230, -66); ctx.line_to(260, -66); ctx.line_to(190, 40); ctx.line_to(-190, 40); ctx.close_path(); preencher(ctx, '#2F5FA8', lw=8)
    ret_arredondado(ctx, -170, -150, 150, 86, 10); preencher(ctx, 'branco', lw=7)
    for i in range(3):
        ctx.rectangle(-154 + i * 44, -132, 30, 28); preencher(ctx, '#BFE9FF', lw=4)
    for i, c in enumerate(('vermelho', 'amarelo', 'verde')):
        ctx.rectangle(20 + i * 62, -110, 56, 44); preencher(ctx, c, lw=6)
    ctx.restore()


def _pilar(ctx, x, topo, pe, forma=0.0, c='#C9CEDB'):
    ctx.rectangle(x - 76, topo, 152, pe - topo); preencher(ctx, c, lw=8); ctx.rectangle(x - 76, topo + 4, 30, pe - topo - 8); set_cor(ctx, _rgba('#9AA1B5', .7)); ctx.fill()
    for y in range(int(topo) + 110, int(pe), 110):
        ctx.move_to(x - 72, y); ctx.line_to(x + 72, y); set_cor(ctx, _rgba('#8D93A8', .5)); ctx.set_line_width(3); ctx.stroke()
    if forma > .03:
        ctx.rectangle(x - 96, topo - 30, 192, 150); preencher(ctx, _rgba('#D9953F', min(1, forma * 1.5)), lw=8)
        for i in range(5):
            ctx.move_to(x - 60 + i * 30, topo - 30); ctx.line_to(x - 60 + i * 30, topo - 108); set_cor(ctx, cor('#B0531F')); ctx.set_line_width(6); ctx.stroke()


def vizinhos(ctx, t, s):
    """Pilares vizinhos e tabuleiro. `ponte` faz o tabuleiro avançar sobre o rio."""
    k = s['ponte']
    if k < .01:
        return
    for x in (-3000, -1500, 1500, 3000):
        _pilar(ctx, x, DECK + 60 + (1 - ease_in_out(k)) * 1200, LEITO + 30, c='#AEB5C8')
    x1 = X0 + (X1 - X0) * ease_in_out(k)
    ctx.rectangle(X0, DECK, x1 - X0, 64); preencher(ctx, '#D3D7E2', lw=8); ctx.rectangle(X0, DECK - 12, x1 - X0, 16); preencher(ctx, '#4A4F68', lw=5)
    for x in range(X0, int(x1), 90):
        ctx.move_to(x, DECK - 12); ctx.line_to(x, DECK - 58)
    ctx.move_to(X0, DECK - 56); ctx.line_to(x1, DECK - 56); set_cor(ctx, cor('#8D93A8')); ctx.set_line_width(6); ctx.stroke()


def transito(ctx, t, s):
    from ..producao.cenas_junta import carro
    if s['ponte'] < .9:
        return
    for i, c in enumerate(('vermelho', 'amarelo', 'verde', 'rosa', 'ciano', 'laranja')):
        x = X0 + (i * 1130 + t * (190 + 24 * (i % 3))) % (X1 - X0); carro(ctx, x, DECK - 12, 150, c)


def pilar(ctx, t, s):
    k = s['pilar']; b = s['bloco']
    if b > .01:
        h = 120 * ease_in_out(b); ctx.rectangle(-286, LEITO - h, 572, h); preencher(ctx, '#B9C0D2', lw=8)
    if k > .01:
        pe = LEITO - 120; topo = pe - (pe - DECK - 62) * k; _pilar(ctx, 0, topo, pe + 4, s['forma'])


def gente(ctx, t, s):
    k = s['gente']
    if k < .05:
        return
    y = LEITO - (120 * s['bloco']) - 2
    if s['bloco'] > .5 and s['pilar'] > .1:
        pos = ((-225, 'feliz', 'laranja', 1), (225, 'falando', 'verde', -1))
    else:
        pos = ((-215, 'feliz', 'laranja', 1), (-30, 'falando', 'ciano', -1), (190, 'surpreso', 'verde', -1))
    for i, (x, e, c, v) in enumerate(pos):
        boneco(ctx, x, y - (1 - ease_in_out(k)) * 560, 104, e, None, t + i, c, vira=v, epi=True)


def sonda(ctx, t, s):
    """O furo fino que vem antes de tudo: desce em pancadas e, na rocha, traz um cilindro de pedra."""
    k = s['sonda']
    if k < .02 or s['chapas'] > .25:
        return
    y1 = -60 + (ROCHA + 190 + 60) * k; x = -20; bate = abs(math.sin(t * 5)) if k < .98 else 1
    ctx.rectangle(x - 10, -330, 20, y1 + 330); preencher(ctx, '#E6E9F1', lw=6)
    for y in range(-280, int(y1), 90):
        ctx.move_to(x - 10, y); ctx.line_to(x + 10, y)
    set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(x - 15, y1 - 20); ctx.line_to(x + 15, y1 - 20); ctx.line_to(x, y1 + 24); ctx.close_path(); preencher(ctx, 'vermelho', lw=6)
    ctx.move_to(x - 120, -40); ctx.line_to(x, -560); ctx.line_to(x + 120, -40); set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(20); ctx.stroke_preserve(); set_cor(ctx, cor('laranja')); ctx.set_line_width(11); ctx.stroke()
    ctx.move_to(-190, -42); ctx.line_to(150, -42); ctx.line_to(130, 20); ctx.line_to(-170, 20); ctx.close_path(); preencher(ctx, '#2F5FA8', lw=8)
    ret_arredondado(ctx, x - 34, -396 - 90 * bate, 68, 62, 8); preencher(ctx, '#8D93A8', lw=7)
    q = s['testemunho']
    if q > .03:            # a amostra sobe por dentro do tubo
        y = ROCHA + 130 - (ROCHA + 130 - 690) * ease_in_out(q); ret_arredondado(ctx, x + 60, y, 62, 190, 16); preencher(ctx, '#737A98', lw=7)
        for i in range(4):
            ctx.move_to(x + 64, y + 34 + i * 40); ctx.line_to(x + 118, y + 22 + i * 40); set_cor(ctx, _rgba('#41455B', .8)); ctx.set_line_width(5); ctx.stroke()


def fantasma(ctx, t, s):
    """O contorno do buraco que ainda não existe."""
    k = s['fantasma']
    if k < .03:
        return
    ctx.rectangle(-LX, -60, 2 * LX, LEITO + 50); set_cor(ctx, _rgba('#1B1340', .45 * k)); ctx.fill_preserve(); ctx.set_dash([44, 26], t * 60); set_cor(ctx, _rgba('amarelo', k)); ctx.set_line_width(12); ctx.stroke(); ctx.set_dash([])
    boneco(ctx, 0, LEITO - 12, 104, 'surpreso', None, t, 'laranja', epi=True)


def desenhar(ctx, t, s):
    ceu(ctx, t, s); vizinhos(ctx, t, s); navio(ctx, t, s); agua(ctx, t, s); fundo(ctx, s); cova(ctx, t, s)
    caixa_fundo(ctx, t, s); lavada = s['chapas'] > .5
    percola(ctx, t, s); estacas(ctx, t, s); ferve(ctx, t, s)
    if lavada or s['tampao']:
        tampao(ctx, t, s)
        if s['estacas'] > .5 and s['tampao'] > .3:         # a estaca aparece dentro da tampa
            for x in ESTACAS:
                ctx.rectangle(x - 43, LEITO - 26, 86, TAMPA - LEITO + 26); set_cor(ctx, _rgba('#AEB5C8', .75)); ctx.fill_preserve(); set_cor(ctx, _rgba('#5A6078', .7)); ctx.set_line_width(5); ctx.stroke()
    sub(ctx, t, s); quadros(ctx, t, s); despejo(ctx, t, s); monte(ctx, t, s); tremonha(ctx, t, s)
    pilar(ctx, t, s); gente(ctx, t, s); quadros(ctx, t, s, frente=True); bomba(ctx, t, s); chapas(ctx, t, s); empurrao(ctx, t, s)
    sonda(ctx, t, s); fantasma(ctx, t, s); pedras(ctx, s); redemoinho(ctx, t, s); balsa(ctx, t, s); transito(ctx, t, s)
    superficie(ctx, t, s, X0, -LX - 26) if lavada else None
    superficie(ctx, t, s, LX + 26, X1) if lavada else superficie(ctx, t, s)
