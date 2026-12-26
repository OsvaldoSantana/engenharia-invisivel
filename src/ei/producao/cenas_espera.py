"""Ferro de espera na laje. Modos: laje, bloco, gaiola, aco, pilar, emenda, abraco, ferrugem, avalia. Escala da emenda: 10 px por cm; o resto é esquemático."""
import math
import random

from . import W, H
from .desenho import boneco, caixa_agua, clamp, cor, ease_in_out, ease_out_cubic, fundo, nuvem, pop, preencher, raiox_fundo, ret_arredondado, seta, set_cor, texto

CX = W / 2
CONC, ACO, FERRUGEM = '#B9BED1', '#D8DEEA', '#B4501E'
JUNTA, TRASP = 780, 380      # y da emenda e comprimento do traspasse na tela (38 cm)


def _mistura(a, b, f):
    a, b = cor(a), cor(b); return tuple(x + (y - x) * f for x, y in zip(a, b))


def _ferro(ctx, x, y0, y1, c=ACO, larg=26, passo=26):
    """Barra nervurada em pé, de y0 (cima) a y1 (baixo)."""
    if y1 - y0 < 8:
        return
    ret_arredondado(ctx, x - larg / 2, y0, larg, y1 - y0, larg * .3); preencher(ctx, c, lw=max(5, larg * .26))
    y = y0 + passo * .7
    while y < y1 - passo * .4:
        ctx.move_to(x - larg * .4, y + larg * .16); ctx.line_to(x + larg * .4, y - larg * .16); preencher(ctx, None, lw=max(2.5, larg * .13), stroke=(.08, .07, .16, .55)); y += passo


def _bloco(ctx, x, y, w, h, c=CONC, lw=11, semente=3):
    ctx.rectangle(x, y, w, h); preencher(ctx, c, lw=lw); rnd = random.Random(semente)
    for _ in range(int(w * h / 5200)):
        ctx.new_path(); ctx.arc(rnd.uniform(x + 16, x + w - 16), rnd.uniform(y + 16, y + h - 16), rnd.uniform(4, 11), 0, 2 * math.pi); set_cor(ctx, (.3, .3, .4, .35)); ctx.fill()


def _casa(ctx, t, ferrugem=0.0, tampas=0.0, sombra=0.0, cresce=1.0):
    ctx.rectangle(-300, 1120, W + 600, H); preencher(ctx, '#4A4E63', lw=9)
    ctx.rectangle(190, 760, 700, 360); preencher(ctx, '#F0A35E', lw=11)
    ctx.rectangle(290, 860, 140, 260); preencher(ctx, '#7A4A8C', lw=9); ctx.rectangle(560, 860, 220, 150); preencher(ctx, '#8FE0FF', lw=9); ctx.move_to(670, 860); ctx.line_to(670, 1010); preencher(ctx, None, lw=7)
    ctx.new_path(); ctx.arc(405, 1000, 9, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=5)
    if sombra > .01:      # o pilar que um dia pode vir
        for x in (250, 540, 830):
            ctx.rectangle(x - 48, 712 - 300 * sombra, 96, 300 * sombra); preencher(ctx, cor('ciano', .28), lw=6, stroke=cor('ciano', .9))
    caixa_agua(ctx, 690, 716, 116); c = _mistura(ACO, FERRUGEM, ferrugem)
    for x in (250, 540, 830):
        for dx in (-30, 0, 30):
            h = 132 * cresce; _ferro(ctx, x + dx, 716 - h, 726, c, 13, 15)
            if tampas > .05:
                s = tampas; ret_arredondado(ctx, x + dx - 14 * s, 716 - h - 12 * s, 28 * s, 34 * s, 9); preencher(ctx, 'vermelho', lw=5)
    ctx.rectangle(150, 716, 780, 50); preencher(ctx, CONC, lw=11)


def _pipa(ctx, x, y, s, c):
    ctx.move_to(x, y - s); ctx.line_to(x + s * .7, y); ctx.line_to(x, y + s); ctx.line_to(x - s * .7, y); ctx.close_path(); preencher(ctx, c, lw=6)
    ctx.move_to(x, y + s); ctx.curve_to(x + 14, y + s * 1.6, x - 14, y + s * 2.1, x + 6, y + s * 2.7); preencher(ctx, None, lw=5, stroke=cor('branco'))


def espera(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'laje'); k = ease_out_cubic(t / .7); rx = m in ('gaiola', 'abraco') or bool(v.get('raiox'))
    raiox_fundo(ctx, W, H, t) if rx else fundo(ctx, W, H, '#2A4FA8' if m == 'laje' else 'noite1', '#FF9E6B' if m == 'laje' else 'roxo', t=t, bolinhas=m != 'laje')
    ctx.save()
    if v.get('_zoom'):
        z0, zx, zy = v['_zoom']; z = 1 + (z0 - 1) * (ease_in_out(clamp(t / .9)) if v.get('_chega') else 1); ctx.translate(CX, 700); ctx.scale(z, z); ctx.translate(-(CX + (zx - CX) * (z - 1) / max(.001, z0 - 1)), -(700 + (zy - 700) * (z - 1) / max(.001, z0 - 1)))
    if m == 'laje':
        for i, (x, y, r) in enumerate(((70, 545, 44), (1000, 520, 54))):
            nuvem(ctx, x + 26 * math.sin(t * .5 + i), y, r, 'branco', t, seed=i + 4, lw=5, alfa=.85)
        _casa(ctx, t, v.get('_ferrugem', 0), pop(t - .35, .35) if v.get('_tampas') and t > .35 else 0, k if v.get('_sombra') else 0, .25 + .75 * pop(t - .1, .5) if v.get('_cresce') else 1)
        if not v.get('_sem_pipa'):
            _pipa(ctx, 395 + 50 * math.sin(t * 1.6), 555 + 22 * math.cos(t * 2.3), 34, 'rosa')
        if v.get('nome'):
            texto(ctx, v['nome'], 440, 500, 92 * pop(t - .3, .35) if t > .3 else 1, 'amarelo', contorno=18); seta(ctx, 400, 548, 300, 610, 'amarelo', lw=12)
        if v.get('gente'):
            boneco(ctx, 890, 1160, 300, 'surpreso', None, t)
    elif m == 'bloco':
        y0, h, puxa = 560, 380, bool(v.get('_puxa')); f = ease_in_out(clamp((t - .15) / .8)); x0, w = 350, 380
        if not puxa:
            d = 14 * f * (1 + .15 * math.sin(t * 16)); ctx.rectangle(x0 - 70, y0 - 54 + d, w + 140, 50); preencher(ctx, '#6B7086', lw=9); ctx.rectangle(x0 - 70, y0 + h + 4, w + 140, 50); preencher(ctx, '#6B7086', lw=9)
            _bloco(ctx, x0 - d * .3, y0 + d, w + d * .6, h - d); L = 40 + 100 * f; seta(ctx, CX, y0 - 66 - L + d, CX, y0 - 62 + d, 'ciano', lw=30); seta(ctx, CX, y0 + h + 66 + L * .9, CX, y0 + h + 62, 'ciano', lw=30)
        else:
            g = 60 * ease_out_cubic((t - .75) / .3) if t > .75 else 0; meio = y0 + h / 2; zig = [(-.5, 0), (-.3, -22), (-.12, 14), (.1, -18), (.3, 20), (.5, -4)]
            for s in (-1, 1):
                ctx.save(); ctx.translate(0, s * g / 2); ctx.move_to(CX - w / 2, meio + s * h / 2)
                for a, b in zig:
                    ctx.line_to(CX + a * w, meio + b)
                ctx.line_to(CX + w / 2, meio + s * h / 2); ctx.close_path(); preencher(ctx, CONC, lw=11 if g else 0)
                if not g:
                    ctx.move_to(CX - w / 2, meio); ctx.line_to(CX - w / 2, meio + s * h / 2); ctx.line_to(CX + w / 2, meio + s * h / 2); ctx.line_to(CX + w / 2, meio); preencher(ctx, None, lw=11)
                yb = meio + s * h / 2; seta(ctx, CX, yb + s * 14, CX, yb + s * (30 + 110 * f), 'vermelho', lw=30); ctx.restore()
        if v.get('valor') and t > .35:
            texto(ctx, v['valor'], CX, y0 + h / 2 - (0 if not puxa else 105), 116 * pop(t - .35, .3), v.get('cor', 'ciano'), contorno=22, largura_max=360)
            texto(ctx, v.get('rotulo', ''), CX, 1190, 56, 'branco', contorno=12, largura_max=900)
        if v.get('_nome'):
            texto(ctx, v['_nome'], CX, 1190, 84, v.get('cor', 'ciano'), contorno=16)
    elif m == 'gaiola':
        ctx.rectangle(340, 380, 400, 800); preencher(ctx, cor('cinza', .28), lw=9, stroke=cor('raiox_linha'))
        q = ease_out_cubic((t - .1) / .9)
        for i in range(7):
            if q * 7 > i:
                y = 450 + i * 110; ret_arredondado(ctx, 385, y - 9, 310, 18, 8); preencher(ctx, 'laranja', lw=5)
        for x in (405, 540, 675):
            _ferro(ctx, x, 1180 - 860 * q, 1180, 'amarelo', 30, 34)
        texto(ctx, 'AÇO', 165, 760, 92, 'amarelo', contorno=16); seta(ctx, 285, 760, 380, 760, 'amarelo', lw=12)
    elif m == 'aco':
        for x, nome, c, val in ((330, 'CONCRETO', CONC, v['valores'][0]), (850, 'FERRO', ACO, v['valores'][1])):
            f = ease_in_out(clamp((t - .1) / .7)); g = 46 * ease_out_cubic((t - .6) / .25) if c == CONC and t > .6 else 0; L = 40 + (46 if c == CONC else 130) * f
            if c == CONC:
                for y0, y1 in ((560, 750 - g / 2), (750 + g / 2, 940)):
                    ctx.rectangle(x - 24, y0 - (g / 2 if y0 < 700 else 0), 48, y1 - y0 + (g / 2 if y0 < 700 else g / 2)); preencher(ctx, CONC, lw=9)
            else:
                _ferro(ctx, x, 560, 940, ACO, 48, 40)
            lw = 18 if c == CONC else 38; seta(ctx, x, 540 - g / 2, x, 540 - g / 2 - L, 'vermelho', lw=lw); seta(ctx, x, 960 + g / 2, x, 960 + g / 2 + L, 'vermelho', lw=lw)
            texto(ctx, nome, x, 1190, 72, 'branco', contorno=14); texto(ctx, val, x + (-130 if c == CONC else -220), 750, (96 if c == CONC else 132) * (pop(t - .5, .35) if t > .5 else .01), 'amarelo', contorno=20)
    elif m == 'pilar':
        d = 74 * ease_in_out(clamp((t - .15) / .9)) * (1 + .08 * math.sin(t * 5)); ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, '#4A4E63', lw=9)
        def lado(s):
            return [(CX + s * 75 + d * math.sin(math.pi * i / 20), 1120 - 34 * i) for i in range(21)]
        a, b = lado(-1), lado(1); ctx.move_to(*a[0])
        for p in a[1:] + b[::-1]:
            ctx.line_to(*p)
        ctx.close_path(); preencher(ctx, CONC, lw=11)
        ctx.rectangle(330, 396, 420, 46); preencher(ctx, CONC, lw=11); seta(ctx, CX, 300, CX, 388, 'ciano', lw=30)
        for pts, c in ((a, 'ciano'), (b, 'vermelho')):      # a barriga estica do lado de fora e aperta do lado de dentro
            sx = 24 if c == 'ciano' else -24; ctx.move_to(pts[4][0] + sx, pts[4][1])
            for p in pts[5:17]:
                ctx.line_to(p[0] + sx, p[1])
            preencher(ctx, None, lw=22, stroke=cor(c))
        for i in range(3):
            y = 660 + i * 110; f = 24 * math.sin(t * 6 + i); seta(ctx, 90 + f, y, 460 + f, y, 'branco', lw=18)
        texto(ctx, 'VENTO', 220, 575, 70, 'branco', contorno=12); texto(ctx, 'APERTA', 320, 1010, 78, 'ciano', contorno=14); texto(ctx, 'PUXA', 850, 780, 84, 'vermelho', contorno=16); texto(ctx, 'curva exagerada', 820, 1190, 50, 'branco', contorno=10)
    elif m == 'emenda':
        et = v.get('_etapa', 'junta'); g = 0; al = .3 if et in ('espera', 'traspasse') else 1; x0, w = 400, 280
        if et == 'abre':
            g = 58 * ease_out_cubic((t - .5) / .4) if t > .5 else 0
        ctx.rectangle(x0, JUNTA, w, H); preencher(ctx, cor(CONC, .45) if al < 1 else CONC, lw=11); ctx.rectangle(-30, JUNTA, W + 60, 90); preencher(ctx, cor(CONC, .6) if al < 1 else CONC, lw=11)
        desce = 420 * (1 - ease_out_cubic(t / .7)) if et == 'junta' else 0; topo = -60
        ctx.rectangle(x0, topo - desce - g, w, JUNTA - topo); preencher(ctx, cor('#D9C9A8', al), lw=11)
        if et in ('espera', 'traspasse'):
            q = ease_out_cubic((t - .1) / .9) if et == 'espera' else 1; q2 = ease_out_cubic((t - .1) / .9) if v.get('_desce') else 1
            for y in range(JUNTA + 150, H, 130):
                ret_arredondado(ctx, x0 + 26, y, w - 52, 14, 6); preencher(ctx, 'laranja', lw=5)
            for s in (-1, 1):
                _ferro(ctx, CX + s * 92, JUNTA - TRASP * q, H, 'amarelo', 28, 30)
                if et == 'traspasse':
                    _ferro(ctx, CX + s * 60, -60, (JUNTA - 12) - (JUNTA - 200) * (1 - q2), 'verde', 28, 30)
        ctx.move_to(x0 - 40, JUNTA - g / 2); ctx.line_to(x0 + w + 40, JUNTA - g / 2)
        if not g:
            preencher(ctx, None, lw=10 + 3 * math.sin(t * 7), stroke=cor('vermelho'))
        ctx.new_path()
        if et == 'abre':
            L = 60 + 90 * ease_in_out(clamp(t / .6)); seta(ctx, 830, 640 - g, 830, 640 - g - L, 'vermelho', lw=34); seta(ctx, 830, 930, 830, 930 + L, 'vermelho', lw=34)
        if et in ('junta', 'abre'):
            texto(ctx, 'PILAR NOVO', 200, 560 - g, 60, 'branco', contorno=12, largura_max=340); texto(ctx, 'EMENDA', 205, 700, 80, 'vermelho', contorno=16); texto(ctx, 'PILAR DE BAIXO', 200, 960, 60, 'branco', contorno=12, largura_max=350)
        if et == 'espera':
            texto(ctx, 'EMENDA', 205, 700, 80, 'vermelho', contorno=16); texto(ctx, 'FERRO', 860, 560, 80, 'amarelo', contorno=16); texto(ctx, 'DE BAIXO', 860, 640, 66, 'amarelo', contorno=14, largura_max=310)
        if et == 'traspasse':
            if v.get('medida'):
                for y in (JUNTA - TRASP, JUNTA):
                    seta(ctx, 722, JUNTA - TRASP / 2, 722, JUNTA - TRASP / 2 + (y - JUNTA + TRASP / 2) * max(.1, k), 'ciano', lw=14)
                texto(ctx, v['medida'], 888, JUNTA - TRASP / 2, 100, 'ciano', contorno=18, largura_max=250); texto(ctx, v['aviso'][0], 232, 990, 60, 'branco', contorno=12, largura_max=280); [texto(ctx, a, 864, 990 + 68 * i, 60, 'branco', contorno=12, largura_max=300) for i, a in enumerate(v['aviso'][1:])]; texto(ctx, v.get('rotulo', ''), 232, 590, 62, 'branco', contorno=12, largura_max=270)
            else:
                texto(ctx, 'DE CIMA', 860, 330, 70, 'verde', contorno=14, largura_max=310); texto(ctx, 'DE BAIXO', 860, 1000, 70, 'amarelo', contorno=14, largura_max=310)
    elif m == 'abraco':
        ctx.rectangle(330, 330, 420, 810); preencher(ctx, cor('cinza', .28), lw=9, stroke=cor('raiox_linha')); _ferro(ctx, 430, 450, 1140, 'amarelo', 74, 62); _ferro(ctx, 650, 330, 1030, 'verde', 74, 62)
        p = .5 + .5 * math.sin(t * 6)
        for i in range(5):
            y = 560 + i * 100; f = clamp((t - .15 - i * .1) / .3)
            if f > .15:
                seta(ctx, 604, y - 34, 604 - 128 * f, y - 34 + 68 * f, 'branco', lw=12 + 4 * p)
        seta(ctx, 650, 320, 650, 225 - 10 * p, 'vermelho', lw=34); seta(ctx, 430, 1150, 430, 1235 + 8 * p, 'vermelho', lw=34)
        texto(ctx, 'DE CIMA', 902, 560, 70, 'verde', contorno=14, largura_max=250); texto(ctx, 'DE BAIXO', 170, 900, 70, 'amarelo', contorno=14, largura_max=270)
    elif m == 'ferrugem':
        f = ease_in_out(clamp((t - .1) / (dur * .7))) if not v.get('_fino') else 1; chuva = (t * .7) % 1 > .5
        if not chuva:
            ctx.save(); ctx.translate(890, 600); ctx.rotate(t * .6)
            for i in range(10):
                ctx.rotate(math.pi / 5); ctx.rectangle(-9, -150, 18, 50); preencher(ctx, 'amarelo', lw=5)
            ctx.restore(); ctx.new_path(); ctx.arc(890, 600, 78, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=9)
        else:
            nuvem(ctx, 880, 560, 100, 'cinza', t, seed=8)
            for i in range(9):
                yy = 640 + ((t * 900 + i * 97) % 400); ctx.move_to(730 + i * 38, yy); ctx.line_to(724 + i * 38, yy + 40); preencher(ctx, None, lw=8, stroke=cor('ciano'))
        ctx.rectangle(-20, 1080, W + 40, H); preencher(ctx, CONC, lw=11); c = _mistura('#A3A8B4', FERRUGEM, f); rnd = random.Random(4)
        for x in (250, 440, 630):
            _ferro(ctx, x, 480, 1086, c, 76, 58)
            for _ in range(int(16 * f)):
                ctx.new_path(); ctx.arc(x + rnd.uniform(-30, 30), rnd.uniform(510, 1060), rnd.uniform(6, 15), 0, 2 * math.pi); set_cor(ctx, cor('#6E2A0E', .75)); ctx.fill()
    elif m == 'fino':
        q = ease_in_out(clamp((t - .2) / 1.0))
        for x, nome, r, c in ((290, 'NOVO', 165, ACO), (790, 'ENFERRUJADO', 165 - 45 * q, None)):
            if c is None:
                ctx.new_path(); n = 40
                for i in range(n):
                    a = 2 * math.pi * i / n; R = 165 + 9 * math.sin(i * 2.3) + 6 * math.sin(i * 5.1); ctx.line_to(x + R * math.cos(a), 740 + R * math.sin(a))
                ctx.close_path(); preencher(ctx, FERRUGEM, lw=10); rnd = random.Random(6)
                for i in range(8):      # casca soltando
                    a = i * .8 + .3; ff = (t * .5 + i * .13) % 1; ctx.rectangle(x + (170 + 30 * ff) * math.cos(a) - 9, 740 + (170 + 30 * ff) * math.sin(a) + 210 * ff * ff, 20, 13); preencher(ctx, FERRUGEM, lw=4)
            ctx.new_path(); ctx.arc(x, 740, r, 0, 2 * math.pi); preencher(ctx, ACO, lw=10 if c else 6); texto(ctx, nome, x, 1010, 68, 'branco' if c else 'laranja', contorno=14, largura_max=440)
        texto(ctx, 'AÇO BOM', 290, 740, 62, 'branco', contorno=14, largura_max=260); texto(ctx, 'AÇO BOM', 790, 740, 62, 'branco', contorno=12, largura_max=196); texto(ctx, 'o ferro cortado, visto de ponta', CX, 1150, 52, 'branco', contorno=10)
    elif m == 'avalia':
        boneco(ctx, 250, 1180, 640, 'falando', 'aponta', t, epi=True)
        for i, s in enumerate(v.get('_itens', ())):
            q = pop(t - .25 - .4 * i, .35) if t > .25 + .4 * i else 0
            if q > 0:
                y = 560 + i * 190; ctx.save(); ctx.translate(745, y); ctx.scale(q, q); ret_arredondado(ctx, -245, -70, 490, 140, 26); preencher(ctx, '#2A2350', lw=10, stroke=cor('amarelo')); texto(ctx, s, 0, 0, 74, 'branco', contorno=12, largura_max=430); ctx.restore()
    ctx.restore()
    _tela(ctx, v, t, y=290)
