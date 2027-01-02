"""Cena do túnel cavado embaixo da rua, em corte ao comprido (formato "obra que dá errado").

A máquina anda da esquerda para a direita. Modos: gancho, cavar, desaba, volta, casca, frente, papa, rosca, aneis, folga,
argamassa, macacos, empurra, remonta, estreito, pronto. Diâmetros fora de escala: a folga entre casca e anel está exagerada.
"""
import math
import random

import cairocffi as cairo

from . import H, W
from .cenas_junta import carro
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, pop, preencher, ret_arredondado, seta, set_cor, texto

CX = W / 2
RUA, T0, T1 = 560, 800, 1090            # asfalto, teto e piso do túnel
TM = (T0 + T1) / 2
_cache = {}


CURSO, EMPURRA = 92, ('macacos', 'empurra', 'remonta')     # um empurrão avança um anel


def _ceu(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, RUA)
    g.add_color_stop_rgb(0, *cor('#0F2A4F')); g.add_color_stop_rgb(.6, *cor('#2F6F9F')); g.add_color_stop_rgb(1, *cor('#FFC46B'))
    ctx.set_source(g); ctx.paint(); ctx.rectangle(0, RUA - 24, W, H); set_cor(ctx, '#4A3A44'); ctx.fill()
    ctx.arc(860, 420, 74, 0, 2 * math.pi); set_cor(ctx, cor('#FFE7A8', .9)); ctx.fill()
    rnd = random.Random(8); x = -30
    while x < W + 60:
        w, h = rnd.uniform(60, 130), rnd.uniform(60, 150); ctx.rectangle(x, RUA - h, w, h); set_cor(ctx, cor('#1E4A73', .75)); ctx.fill(); x += w + 8


def _textura():
    if 's' in _cache:
        return _cache['s']
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 80, H); c = cairo.Context(s); rnd = random.Random(21)
    for y0, tom in ((RUA, '#6B5B4B'), (RUA + 110, '#8C6A48'), (RUA + 300, '#7A5540'), (RUA + 560, '#573C34')):
        c.move_to(0, H); c.line_to(0, y0)
        for i in range(0, W + 120, 40):
            c.line_to(i, y0 + (11 * math.sin(i / 100 + y0) if y0 > RUA else 0))
        c.line_to(W + 80, H); c.close_path(); set_cor(c, tom); c.fill()
    for _ in range(430):
        x, y, r = rnd.uniform(0, W + 80), rnd.uniform(RUA + 60, H), rnd.uniform(2, 9)
        c.save(); c.translate(x, y); c.rotate(rnd.uniform(0, 3)); c.scale(1.6, 1); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        set_cor(c, cor(rnd.choice(['#C2A078', '#3B2A26', '#A98258', '#46332C']), rnd.uniform(.3, .75))); c.fill()
    _cache['s'] = s
    return s


def _afunda(x, k, larg=170):
    """Bacia de afundamento da rua: quanto o chão desce em x."""
    return 250 * k * math.exp(-((x - CX) / larg) ** 2)


def _chao(ctx, k=0.0, larg=170):
    """Terra com a superfície podendo afundar."""
    def topo():
        ctx.move_to(-40, RUA)
        for i in range(-40, W + 60, 20):
            ctx.line_to(i, RUA + _afunda(i, k, larg))
    ctx.save(); topo(); ctx.line_to(W + 40, H); ctx.line_to(-40, H); ctx.close_path(); ctx.clip()
    ctx.set_source_surface(_textura(), -40, 0); ctx.paint(); ctx.restore()
    topo(); preencher(ctx, None, lw=44, stroke=cor('#2F3142'))
    ctx.set_dash([46, 40]); topo(); preencher(ctx, None, lw=6, stroke=cor('#FFE08A')); ctx.set_dash([])


def _casas(ctx, k=0.0, larg=170, t=0.0):
    for x, w, h, c in ((60, 170, 190, '#E8637A'), (250, 130, 250, '#F2C14E'), (740, 150, 230, '#57B5A5'), (910, 180, 170, '#C07BE0')):
        m = x + w / 2; d = _afunda(m, k, larg); inc = (_afunda(x + w, k, larg) - _afunda(x, k, larg)) / w
        ctx.save(); ctx.translate(m, RUA - 20 + d); ctx.rotate(math.atan(inc)); ctx.translate(-m, -(RUA - 20))
        ctx.rectangle(x, RUA - 20 - h, w, h); preencher(ctx, c, lw=8)
        ctx.move_to(x - 14, RUA - 20 - h); ctx.line_to(m, RUA - 74 - h); ctx.line_to(x + w + 14, RUA - 20 - h); ctx.close_path(); preencher(ctx, '#33334A', lw=8)
        for i in range(int(h // 80)):
            for j in range(2):
                ret_arredondado(ctx, x + 20 + j * (w - 82), RUA - h + 6 + i * 76, 42, 44, 6); preencher(ctx, '#FFF2B0' if (i + j) % 3 else '#3B4A7A', lw=6)
        ctx.restore()


def _transito(ctx, t, k=0.0, larg=170):
    for i, c in enumerate(('vermelho', 'verde')):
        x = (-160 + t * 190 + i * 620) % (W + 320) - 160
        carro(ctx, x, RUA - 14 + _afunda(x, k, larg), 120, c)


def _vao(ctx, x0, x1, c0='#3A3350', c1='#221C38'):
    """Túnel aberto, de x0 a x1."""
    if x1 <= x0:
        return
    g = cairo.LinearGradient(0, T0, 0, T1); g.add_color_stop_rgb(0, *cor(c0)); g.add_color_stop_rgb(1, *cor(c1))
    ctx.rectangle(x0, T0, x1 - x0, T1 - T0); ctx.set_source(g); ctx.fill_preserve(); preencher(ctx, None, lw=9)


def _aneis(ctx, x1, t, folga=22, argamassa=0.0, larg=92, brilho=None, encolhe=0.0):
    """Anéis de concreto já montados, do começo da tela até x1. Em volta, o vão que a casca deixou."""
    ctx.rectangle(-40, T0, x1 + 40, folga); set_cor(ctx, '#1A1430'); ctx.fill(); ctx.rectangle(-40, T1 - folga, x1 + 40, folga); set_cor(ctx, '#1A1430'); ctx.fill()
    if argamassa > 0:
        L = (x1 + 40) * argamassa
        for y in (T0, T1 - folga):
            ctx.rectangle(x1 - L, y, L, folga); set_cor(ctx, cor('ciano')); ctx.fill()
    n = 0; x = x1
    while x > -40:
        a = x - larg
        for y in (T0 + folga, T1 - folga - 40):
            ctx.rectangle(a, y, larg - 5, 40); preencher(ctx, 'amarelo' if brilho is not None and n == brilho else '#D9DCE6', lw=7)
        ctx.rectangle(a, T0 + folga + 40, larg - 5, T1 - T0 - 2 * folga - 80); set_cor(ctx, cor('#8D93A8', .32)); ctx.fill()
        ctx.move_to(a, T0 + folga + 40); ctx.line_to(a, T1 - folga - 40); preencher(ctx, None, lw=4, stroke=(.08, .07, .16, .5)); x -= larg; n += 1


def _maquina(ctx, xf, t, comp=400, papa=True, rosca=False, aberta=False, gira=True, alfa=1.0):
    """Casca de aço com a cabeça em xf. aberta = sem cabeça, a frente fica exposta."""
    xt = xf - comp
    ctx.rectangle(xt, T0 - 4, comp, T1 - T0 + 8); set_cor(ctx, cor('#39415F', .96)); ctx.fill()
    for y in (T0 - 8, T1 - 18):
        ctx.rectangle(xt, y, comp, 26); preencher(ctx, '#FFB33B', lw=8)
    if aberta:
        return xt
    xb = xf - 96                                    # parede atrás da câmara
    ctx.rectangle(xb, T0 + 18, 78, T1 - T0 - 36); preencher(ctx, '#8A5A3A' if papa else '#221C38', lw=7)
    if papa:
        rnd = random.Random(2)
        for _ in range(22):
            ctx.arc(xb + 8 + (rnd.uniform(0, 62)), T0 + 30 + (rnd.uniform(0, 230) + t * 60) % 232, rnd.uniform(5, 12), 0, 2 * math.pi); set_cor(ctx, cor(rnd.choice(['#C2A078', '#5E3A30']))); ctx.fill()
    ret_arredondado(ctx, xf - 22, T0 - 12, 34, T1 - T0 + 24, 12); preencher(ctx, '#C8CCDA', lw=8)      # cabeça de corte
    for i in range(7):
        y = T0 + ((i * 46 + (t * 190 if gira else 0)) % (T1 - T0)); ctx.move_to(xf + 8, y - 15); ctx.line_to(xf + 38, y); ctx.line_to(xf + 8, y + 15); ctx.close_path(); preencher(ctx, '#FF8C42', lw=6)
    if rosca:
        ctx.save(); ctx.translate(xb + 10, T1 - 60); ctx.rotate(math.radians(-158)); L = 290
        ret_arredondado(ctx, 0, -24, L, 48, 16); preencher(ctx, '#8D93A8', lw=7)
        for i in range(8):
            u = (i * L / 8 + t * 80) % L; ctx.move_to(u, -20); ctx.line_to(min(L, u + 18), 20); preencher(ctx, None, lw=8, stroke=cor('#33334A'))
        ctx.restore()
        for i in range(5):
            f = (t * 1.3 + i / 5) % 1; ctx.arc(xb - 262 - 12 * f, T1 - 168 + 110 * f, 13, 0, 2 * math.pi); preencher(ctx, '#8A5A3A', lw=5)
    return xt


def _macacos(ctx, x0, x1, t, forca=0.0):
    for y in (T0 + 62, TM, T1 - 62):
        ctx.rectangle(x0, y - 13, x1 - x0, 26); preencher(ctx, '#C8CCDA', lw=7)
        ctx.rectangle(x1 - 78, y - 24, 84, 48); preencher(ctx, '#FF8C42', lw=7); ctx.rectangle(x0 - 4, y - 28, 16, 56); preencher(ctx, '#33334A', lw=6)
        if forca:
            d = 12 * math.sin(t * 9); seta(ctx, x0 - 20, y, x0 - 130 - d, y, 'vermelho', lw=15)


def _poeira(ctx, x, y, k, n=18):
    rnd = random.Random(9)
    for _ in range(n):
        a, v = rnd.uniform(0, 2 * math.pi), rnd.uniform(40, 230); ctx.arc(x + math.cos(a) * v * k, y + math.sin(a) * v * k * .5, rnd.uniform(18, 60) * (.4 + k), 0, 2 * math.pi)
        set_cor(ctx, cor('#CBB08A', .5 * (1 - k))); ctx.fill()


def _queda(ctx, k, t):
    _ceu(ctx, t); _chao(ctx, k); _casas(ctx, k, t=t); _vao(ctx, -40, 660)
    if k > .02:      # a terra do teto entope o túnel
        ctx.save(); ctx.rectangle(-40, T0 - 30, 700, T1 - T0 + 26); ctx.clip()
        ctx.move_to(CX - 330 * k, T1 + 10)
        for i in range(-10, 11):
            ctx.line_to(CX + i * 33 * k, T1 + 8 - (T1 - T0 + 60) * min(1, k * 1.3) * math.exp(-(i / 6.5) ** 4))
        ctx.close_path(); preencher(ctx, '#8C6A48', lw=8); ctx.restore()
        ctx.move_to(CX - 130 * k, T0 + 2)
        ctx.line_to(CX - 60 * k, RUA + 70 + 240 * k); ctx.line_to(CX + 60 * k, RUA + 70 + 240 * k); ctx.line_to(CX + 130 * k, T0 + 2); ctx.close_path(); set_cor(ctx, '#8C6A48'); ctx.fill()
    ctx.save(); ctx.translate(CX, RUA - 14 + _afunda(CX, k)); ctx.rotate(.5 * k); carro(ctx, 0, 0, 130, 'vermelho'); ctx.restore()


def tunel(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'gancho'); k = clamp(t / max(.7, dur * .8)); e = ease_in_out(k); tit = 215
    if m == 'desaba':
        q = clamp((t - .2) / max(.7, dur * .45)) ** 2; ctx.save(); ctx.translate(11 * math.sin(t * 51) * (0 < q < 1), 7 * math.cos(t * 44) * (0 < q < 1)); _queda(ctx, q, t); ctx.restore()
        if q > .6:
            _poeira(ctx, CX, RUA + 180, clamp((t - dur * .4) / 1.1))
        return _tela(ctx, v, t, y=tit)
    if m == 'volta':
        _queda(ctx, (1 - ease_in_out(clamp(t / (dur * .75)))) ** 1.2, 9 - t)
        for i in range(7):
            ctx.rectangle(0, (i * 290 - t * 900) % H, W, 12 + 8 * (i % 3)); set_cor(ctx, (1, 1, 1, .22)); ctx.fill()
        for i in range(2):
            x = 460 + i * 120 - 14 * math.sin(t * 8); ctx.move_to(x, TM); ctx.line_to(x + 110, TM - 80); ctx.line_to(x + 110, TM + 80); ctx.close_path(); preencher(ctx, 'branco', lw=12)
        return _tela(ctx, v, t, y=tit)
    bacia = {'folga': .2 * e, 'argamassa': .2 * (1 - .0 * e)}.get(m, 0)
    if m == 'argamassa':
        bacia = .2 * (1 - ease_out_cubic(k))
    tremor = .02 + .012 * math.sin(t * 11) if m == 'gancho' else 0
    _ceu(ctx, t); _chao(ctx, bacia + tremor, 260); _casas(ctx, bacia + tremor, 260, t); _transito(ctx, t, bacia + tremor, 260)
    if m == 'cavar':
        x1 = 260 + 380 * e; _vao(ctx, -40, x1)
        boneco(ctx, x1 - 110, T1 - 6, 205, 'feliz', 'aponta', t * 2, 'laranja', epi=True)
        a = math.sin(t * 9) * .6; ctx.save(); ctx.translate(x1 - 38, TM + 10); ctx.rotate(a); ctx.move_to(0, 60); ctx.line_to(0, -50); preencher(ctx, None, lw=14, stroke=cor('#B9763E')); ctx.move_to(-42, -40); ctx.curve_to(-16, -66, 16, -66, 42, -40); preencher(ctx, None, lw=15, stroke=cor('cinza')); ctx.restore()
        for i in range(6):      # o teto avisa antes
            f = (t * .9 + i / 6) % 1; ctx.arc(120 + i * 84, T0 + 8 + 240 * f * f, 11, 0, 2 * math.pi); preencher(ctx, '#8C6A48', lw=5)
    elif m == 'casca':
        xf = 430 + 330 * e; _vao(ctx, -40, xf - 20); _maquina(ctx, xf, t, 420, aberta=True)
        for i in range(4):
            x = xf - 380 + i * 100; seta(ctx, x, T0 - 130 - 8 * math.sin(t * 6 + i), x, T0 - 22, 'vermelho', lw=14)
        boneco(ctx, xf - 210, T1 - 20, 195, 'feliz', 'comemora', t, 'laranja', epi=True)
    elif m == 'frente':
        xf = 700; _vao(ctx, -40, xf - 20); _maquina(ctx, xf, t, 420, aberta=True)
        L = 330 * ease_out_cubic(k); ctx.move_to(xf + 4, T0 + 18)
        ctx.curve_to(xf - L * .3, T0 + 60, xf - L * .6, T1 - 120, xf - L, T1 - 18); ctx.line_to(xf + 4, T1 - 18); ctx.close_path(); preencher(ctx, '#8C6A48', lw=8)
        for i in range(6):
            f = (t * 1.4 + i / 6) % 1; ctx.arc(xf - 30 - 230 * f, T0 + 60 + i * 12 + 190 * f * f, 15 - i, 0, 2 * math.pi); preencher(ctx, '#7A5540', lw=5)
        boneco(ctx, 250, T1 - 20, 195, 'surpreso', 'derrota', t, 'laranja', epi=True, vira=-1)
    elif m in ('gancho', 'papa', 'rosca', 'aneis', 'folga', 'argamassa', 'macacos', 'empurra', 'remonta', 'estreito', 'pronto'):
        # Curso de um anel por empurrão. A casca cobre sempre o último anel: nada fica sem escora.
        p1, troca, p2 = ease_in_out(clamp(k / .36)), ease_in_out(clamp((k - .38) / .24)), ease_in_out(clamp((k - .64) / .36))
        anda = {'gancho': 50 * t, 'papa': 40 * t, 'rosca': 40 * t, 'empurra': CURSO * e, 'remonta': CURSO * (p1 + p2), 'folga': 220 * e, 'estreito': 0}.get(m, 0)
        xf = {'gancho': 700, 'papa': 690, 'rosca': 760, 'aneis': 860, 'folga': 740, 'argamassa': 960, 'macacos': 800, 'empurra': 800, 'remonta': 800, 'estreito': 900, 'pronto': 1500}.get(m, 760) + anda
        comp = 480 if m in EMPURRA else 400; xt = xf - comp
        fim = {'aneis': xt + 110, 'macacos': 500, 'empurra': 500, 'remonta': 500}.get(m, xt + 60)
        _vao(ctx, -40, max(xt + 10, fim)); so = m in ('folga', 'argamassa')
        _aneis(ctx, fim - (92 * (1 - ease_out_cubic(k)) if m == 'aneis' and k < 1 else 0), t, folga=30 if so else 22,
               argamassa=ease_in_out(k) if m == 'argamassa' else (0 if m == 'folga' else 1), brilho=0 if m in (*EMPURRA, 'aneis') else None)
        if m != 'pronto':
            _maquina(ctx, xf, t, comp, rosca=m in ('rosca', 'gancho'), gira=m not in ('aneis', 'estreito'))
        if m in EMPURRA:         # os anéis que a casca ainda cobre, e o novo que entra por dentro dela
            for n in range(1, int((fim - xt) // 92) + 1):
                for y in (T0 + 22, T1 - 62):
                    ctx.rectangle(fim - n * 92 - 87, y, 87, 40); preencher(ctx, '#D9DCE6', lw=7)
            if m == 'remonta' and troca > 0:
                for y, s in ((T0 + 22, 1), (T1 - 62, -1)):
                    ctx.rectangle(fim + 5, y + s * 70 * (1 - troca), 87, 40); preencher(ctx, 'verde', lw=7)
        if m in ('aneis', *EMPURRA, 'folga', 'argamassa', 'estreito'):      # o anel aparece por dentro da casca
            for y in (T0 + 22, T1 - 62):
                ctx.rectangle(fim - 87, y, 87, 40); preencher(ctx, 'amarelo' if m in ('macacos', 'empurra', 'aneis') or (m == 'remonta' and troca <= 0) else '#D9DCE6', lw=7)
        if m == 'papa':
            for i in range(4):
                y = T0 + 40 + i * 70; d = 10 * math.sin(t * 7 + i); seta(ctx, xf + 250 + d, y, xf + 62, y, 'vermelho', lw=17); seta(ctx, xf - 80, y + 26, xf + 20 + d, y + 26, 'branco', lw=15)
        if m == 'folga':
            for x in (130, 300):
                seta(ctx, x, T0 - 120 + 10 * math.sin(t * 6), x, T0 + 4, 'vermelho', lw=15)
        if m == 'argamassa':
            for i in range(4):
                f = (t * 1.5 + i / 4) % 1; ctx.arc(fim - 40 - 300 * f, T0 + 15, 9, 0, 2 * math.pi); set_cor(ctx, 'branco'); ctx.fill()
        if m in EMPURRA:
            apoio = fim + 4 + (CURSO * clamp(troca * 1.6) if m == 'remonta' else 0)      # o macaco recolhe, o anel entra, ele apoia no novo
            _macacos(ctx, apoio, xf - 110, t, forca=1 if (k > .15 and m != 'remonta') or (m == 'remonta' and (k < .36 or k > .64)) else 0)
            if m == 'empurra' or (m == 'remonta' and (k < .36 or k > .64)):
                seta(ctx, xf - 300, T0 - 90, xf - 40 + 10 * math.sin(t * 8), T0 - 90, 'verde', lw=26)
        if m == 'estreito':      # o túnel pronto é mais apertado que a máquina
            for x, a, b, c in ((170, T0 + 62, T1 - 62, 'amarelo'), (700, T0 - 6, T1 + 6, 'vermelho')):
                seta(ctx, x, TM, x, a, c, lw=15); seta(ctx, x, TM, x, b, c, lw=15)
            d = 24 * abs(math.sin(t * 5)); seta(ctx, xt - 30, TM, xt - 190 + d, TM, 'branco', lw=18); q = pop(t - .5, .35) if t > .5 else 0
            if q > .01:
                for s in (-1, 1):
                    ctx.move_to(xt - 110 - 62 * q * s, TM - 62 * q); ctx.line_to(xt - 110 + 62 * q * s, TM + 62 * q); preencher(ctx, None, lw=34); ctx.move_to(xt - 110 - 62 * q * s, TM - 62 * q); ctx.line_to(xt - 110 + 62 * q * s, TM + 62 * q); preencher(ctx, None, lw=20, stroke=cor('vermelho'))
        if m == 'pronto':      # o metrô passa
            x = -760 + 1500 * ease_in_out(clamp(t / max(1, dur)))
            for i in range(3):
                ret_arredondado(ctx, x + i * 300, T0 + 84, 288, 130, 24); preencher(ctx, '#3EC6FF', lw=8)
                for j in range(4):
                    ret_arredondado(ctx, x + i * 300 + 22 + j * 64, T0 + 106, 46, 44, 8); preencher(ctx, '#FFF2B0', lw=5)
            ctx.move_to(-40, T1 - 64); ctx.line_to(W + 40, T1 - 64); preencher(ctx, None, lw=10, stroke=cor('#33334A'))
    if v.get('valor'):
        q = pop(t - .35, .4) if t > .35 else 0
        if q > .01:
            texto(ctx, v['valor'], CX, 130, 150 * q, 'amarelo', contorno=24); texto(ctx, v.get('rotulo', ''), CX, 228, 50, 'branco', contorno=12, largura_max=900)
    _tela(ctx, v, t, y=tit)
