"""Ventilador e pele. Modos: quarto, termo, perto, dupla, pele, gota, copinho, litro, planta, motor, hora, vazio, noite, forte. Sem escala; laranja = calor, ciano = ar fresco."""
import math
import random

from . import W, H
from .desenho import boneco, clamp, copo, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, set_cor, seta, texto

CX, CHAO = W / 2, 1160


def _vent(ctx, x, y, r, t, vira=1, raio=False, base=None):
    """Ventilador de lado, soprando para a direita (vira=1). (x, y) = centro da grade; base = y do pé."""
    base = y + r * 1.75 if base is None else base; pe = 'ciano' if raio else '#4A5170'
    ctx.save(); ctx.translate(x, 0); ctx.scale(vira, 1)
    ctx.rectangle(-.42 * r, y, .16 * r, base - y - .1 * r); preencher(ctx, '#7A81A0' if not raio else '#0E4A6B', lw=8)
    ret_arredondado(ctx, -.95 * r, base - .2 * r, 1.25 * r, .2 * r, .09 * r); preencher(ctx, pe if not raio else '#0E4A6B', lw=8)
    ret_arredondado(ctx, -.78 * r, y - .24 * r, .72 * r, .48 * r, .16 * r); preencher(ctx, 'laranja' if raio else '#5B6385', lw=9)
    ctx.save(); ctx.translate(0, y); ctx.scale(.42, 1)
    ctx.arc(0, 0, r, 0, 2 * math.pi); preencher(ctx, (.85, .93, 1, .30), lw=0)
    for i in range(3):
        ctx.save(); ctx.rotate(t * 17 + i * 2 * math.pi / 3); ctx.move_to(0, 0); ctx.curve_to(.15 * r, -.5 * r, .5 * r, -.95 * r, .72 * r, -.5 * r); ctx.curve_to(.7 * r, -.2 * r, .3 * r, 0, 0, 0); preencher(ctx, 'ciano', lw=7); ctx.restore()
    for k in (.45, .72, 1):
        ctx.arc(0, 0, k * r, 0, 2 * math.pi); preencher(ctx, None, lw=11 if k == 1 else 5, stroke=cor('branco') if k == 1 else (1, 1, 1, .75))
    for i in range(12):
        a = i * math.pi / 6; ctx.move_to(.16 * r * math.cos(a), .16 * r * math.sin(a)); ctx.line_to(r * math.cos(a), r * math.sin(a)); preencher(ctx, None, lw=4, stroke=(1, 1, 1, .65))
    ctx.arc(0, 0, .17 * r, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=8); ctx.restore(); ctx.restore()


def _vento(ctx, x0, x1, ys, t, c='branco', lw=11, vel=620, comp=150):
    """Fios de vento andando de x0 para x1 (somem nas pontas)."""
    s = 1 if x1 > x0 else -1; larg = abs(x1 - x0)
    for i, y in enumerate(ys):
        for j in range(2):
            p = (t * vel + i * 137 + j * larg / 2) % larg; a = min(1, p / 90, (larg - p) / 90)
            if a <= .02:
                continue
            for k in range(13):
                q = p - comp * (12 - k) / 12
                if q < 0:
                    continue
                X, Y = x0 + s * q, y + 11 * math.sin(q / 34 + i)
                ctx.line_to(X, Y) if ctx.has_current_point() else ctx.move_to(X, Y)
            preencher(ctx, None, lw=lw, stroke=cor(c, .85 * a)); ctx.new_path()


def _termo(ctx, x, y, h, f, lw=9):
    """Termômetro de tubo: (x, y) = centro do bulbo; h = altura do tubo; f = nível de 0 a 1."""
    r = h * .115; w = r * .95
    ret_arredondado(ctx, x - w / 2 - 6, y - h, w + 12, h, w / 2 + 6); preencher(ctx, 'branco', lw=lw)
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=lw)
    ctx.rectangle(x - w * .28, y - r * .6 - (h - r * 2) * f, w * .56, (h - r * 2) * f); set_cor(ctx, 'vermelho'); ctx.fill()
    for i in range(1, 8):
        ctx.move_to(x + w / 2 + 2, y - r - (h - r * 2.4) * i / 8); ctx.line_to(x + w / 2 - w * .28, y - r - (h - r * 2.4) * i / 8); preencher(ctx, None, lw=max(3, h * .009))


def _bolas(ctx, x0, y0, x1, y1, n, t, c='laranja', r=13, dx=0, seed=3, alfa=1):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, f = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0, 6)
        ctx.arc(x + 14 * math.sin(t * 2.4 + f) + dx, y + 12 * math.cos(t * 2 + f), r, 0, 2 * math.pi); preencher(ctx, cor(c, alfa), lw=5, stroke=(.08, .07, .16, alfa))


def _sala(ctx, t, c1='#2B4C9B', c2='#6E8FE0', chao='#7A4E3A'):
    fundo(ctx, W, H, c1, c2, t=t, bolinhas=False); ctx.rectangle(-20, CHAO, W + 40, H); preencher(ctx, chao, lw=8)


def _janela(ctx, x, y, w, h, noite=False, t=0):
    ctx.rectangle(x, y, w, h); preencher(ctx, '#0D1238' if noite else '#8FD8FF', lw=14, stroke=cor('branco'))
    if noite:
        ctx.arc(x + w * .3, y + h * .25, w * .13, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=0)
        ctx.arc(x + w * .24, y + h * .22, w * .115, 0, 2 * math.pi); preencher(ctx, '#0D1238', lw=0)
        for i, (a, b) in enumerate(((.62, .4), (.35, .5), (.8, .62), (.15, .75), (.5, .12))):
            ctx.arc(x + a * w, y + b * h, 5 + 2 * math.sin(t * 4 + i), 0, 2 * math.pi); preencher(ctx, 'branco', lw=0)


def _copo_suor(ctx, x, y, s, k=.8):
    copo(ctx, x, y, s, k, 'ciano')


def _coberta(ctx, x, y, s):
    """Cobertor nas costas do boneco (pés em x, y; altura s)."""
    ctx.move_to(x - .22 * s, y - .6 * s); ctx.curve_to(x - .1 * s, y - .68 * s, x + .1 * s, y - .68 * s, x + .22 * s, y - .6 * s); ctx.line_to(x + .3 * s, y - .08 * s); ctx.line_to(x - .3 * s, y - .08 * s); ctx.close_path(); preencher(ctx, 'rosa', lw=10)
    for k in (.2, .36, .5):
        ctx.move_to(x - (.33 - .16 * k) * s + 8, y - k * s); ctx.line_to(x + (.33 - .16 * k) * s - 8, y - k * s); preencher(ctx, None, lw=9, stroke=cor('amarelo'))


def ventilador(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'quarto'); k = ease_out_cubic(t / .7)
    if m in ('dupla', 'pele', 'gota', 'motor'):
        raiox_fundo(ctx, W, H, t)
    elif m in ('copinho', 'litro', 'hora', 'planta'):
        fundo(ctx, W, H, 'noite1', '#1E6A8A', t=t)
    if m == 'quarto':
        frio = v.get('final'); _sala(ctx, t, *(('#16234F', '#3C5AA0') if frio else ('#2B4C9B', '#6E8FE0')))
        if frio:
            _janela(ctx, 420, 420, 260, 300, True, t)
        else:
            _termo(ctx, 545, 735, 280, .62, 8)
        _vento(ctx, 330, 700, (720, 800, 880, 950), t); _vent(ctx, 230, 800, 190, t, base=CHAO + 30)
        boneco(ctx, 850, CHAO + 40, 560, 'desdem' if frio else 'feliz', None if frio else 'comemora', t)
        if frio:
            _coberta(ctx, 850, CHAO + 40 + math.sin(t * 5) * 6.7, 560)
    elif m == 'termo':
        _sala(ctx, t, '#A8472E', '#E08A4A'); up = v.get('sobe'); _termo(ctx, 400, 1010, 600, .62 + (.035 * ease_in_out(clamp((t - .5) / 1.2)) if up else .004 * math.sin(t * 3)), 12)
        _vento(ctx, 60, 1000, (520, 640, 860, 980), t, lw=9)
        if v.get('valor'):
            texto(ctx, v['valor'], 730, 700, 170 * pop(t, .35), 'branco', contorno=24, largura_max=440)
            texto(ctx, 'DE EXEMPLO', 730, 820, 50, 'branco', contorno=10)
        if up:
            seta(ctx, 640, 860, 640, 860 - 210 * k, 'laranja', lw=34); texto(ctx, 'exagerado no desenho', 750, 950, 46, 'branco', contorno=10)
    elif m == 'perto':
        _sala(ctx, t, '#1C6E8C', '#5CC4C9'); _vento(ctx, 300, 640, (600, 700, 800, 900, 1000), t, lw=14); _vent(ctx, 170, 770, 300, t, base=CHAO + 90); boneco(ctx, 800, CHAO + 90, 780, 'feliz', None, t)
        for i in range(3):
            y = 560 - i * 22 + 8 * math.sin(t * 9 + i); ctx.move_to(810, 470 + i * 4); ctx.curve_to(850, 440 - i * 16, 900, y - 90, 950 + 10 * math.sin(t * 11 + i), y - 60 - i * 22); preencher(ctx, None, lw=12)
    elif m == 'dupla':
        for x, c in ((60, 'laranja'), (560, 'ciano')):
            ret_arredondado(ctx, x, 430, 460, 740, 36); preencher(ctx, cor(c, .13), lw=10, stroke=cor(c))
        texto(ctx, 'O QUARTO', 290, 510, 72, 'laranja', contorno=14); texto(ctx, 'VOCÊ', 790, 510, 72, 'ciano', contorno=14)
        _termo(ctx, 290, 960, 380, .62, 10); texto(ctx, 'IGUAL', 290, 1090, 80 * pop(t - .3, .35) if t > .3 else 1, 'laranja', contorno=14)
        boneco(ctx, 790, 1060, 440, 'feliz', None, t)
        for i, (a, b, dx, dy) in enumerate(((655, 770, -1, -.15), (925, 770, 1, -.15), (670, 640, -1, -.6), (910, 640, 1, -.6))):
            q = 24 * math.sin(t * 5 + i); seta(ctx, a, b, a + dx * (52 + q * .3), b + dy * (60 + q * .3), 'laranja', lw=20)
        texto(ctx, 'PERDE CALOR', 790, 1115, 56, 'laranja', contorno=12)
    elif m == 'pele':
        f = v.get('fase', 'quente'); ye = 940
        if f == 'quente':
            _bolas(ctx, 90, 700, 990, 880, int(6 + 26 * clamp(t / 1.4)), t)
            for i in range(4):
                x = 190 + i * 235; q = (t * .9 + i * .23) % 1; seta(ctx, x, ye + 10, x, ye - 60 - 90 * ease_out_cubic(q), 'laranja', lw=22)
        elif f == 'cobertor':
            a = 14 * math.sin(t * 2.2); ctx.move_to(40, 660 + a)
            for i in range(1, 11):
                ctx.line_to(40 + i * 100, 660 + a + 16 * math.sin(i * 1.3 + t * 2))
            ctx.line_to(1040, ye - 8); ctx.line_to(40, ye - 8); ctx.close_path(); preencher(ctx, cor('laranja', .42), lw=12, stroke=cor('laranja'))
            _bolas(ctx, 90, 710, 990, 890, 26, t * .6); texto(ctx, 'AR QUENTE E ÚMIDO', CX, 800, 84 * pop(t, .35), 'branco', contorno=18)
        else:
            q = ease_in_out(clamp((t - .15) / 1.5)); _bolas(ctx, 90, 700, 990, 880, 26, t, dx=1150 * q); _bolas(ctx, 90, 660, 990, 880, 20, t, 'ciano', dx=-1100 * (1 - q), seed=8)
            _vento(ctx, -60, 1140, (610, 700, 790, 880), t, 'ciano', lw=13, vel=900)
        ctx.rectangle(-40, ye, W + 80, 700); preencher(ctx, 'pele', lw=14); ctx.rectangle(-40, ye + 130, W + 80, 1000); preencher(ctx, '#8E3A44', lw=0); texto(ctx, 'SUA PELE', CX, ye + 70, 76, 'branco', contorno=16)
        for x in (150, 910):      # pelinhos dobrados pelo vento
            d = 60 if f == 'vento' else 8 * math.sin(t * 2); ctx.move_to(x, ye + 6); ctx.curve_to(x, ye - 40, x + d * .4, ye - 80, x + d, ye - 110 + abs(d) * .3); preencher(ctx, None, lw=10)
    elif m == 'gota':
        ye = 960; q = clamp(t / dur); s = 1 - .35 * q
        for i in range(5):
            p = (t * .55 + i * .2) % 1; x = 390 + i * 75; Y = ye - 240 * s - 260 * p
            ctx.move_to(x + 120 * p, Y); ctx.curve_to(x + 40 + 120 * p, Y - 30, x - 40 + 160 * p, Y - 60, x + 10 + 180 * p, Y - 95); preencher(ctx, None, lw=15, stroke=cor('branco', .9 * (1 - p)))
        _vento(ctx, -40, 1120, (520, 640, 780), t, 'ciano', lw=10, vel=800)
        ctx.rectangle(-40, ye, W + 80, 700); preencher(ctx, 'pele', lw=14); ctx.rectangle(-40, ye + 140, W + 80, 1000); preencher(ctx, '#8E3A44', lw=0)
        ctx.save(); ctx.translate(CX, ye + 4); ctx.scale(s, s); ctx.move_to(-250, 0); ctx.curve_to(-250, -190, -130, -260, 0, -260); ctx.curve_to(130, -260, 250, -190, 250, 0); ctx.close_path(); preencher(ctx, 'ciano', lw=14)
        ctx.arc(-95, -150, 34, 0, 2 * math.pi); preencher(ctx, (1, 1, 1, .7), lw=0); ctx.restore(); texto(ctx, 'SUOR', CX + 6, ye - 90 * s, 84, 'branco', contorno=16)
        if v.get('puxa'):
            for i, x in enumerate((330, 540, 750)):
                p = (t * 1.1 + i * .3) % 1; seta(ctx, x + (x - CX) * .35, ye + 190, x - (x - CX) * .15 * p, ye + 105 - 70 * p, 'laranja', lw=30)
            texto(ctx, 'CALOR DA PELE', CX, ye + 238, 70, 'laranja', contorno=16)
        else:
            texto(ctx, 'vapor', 850, 560, 66, 'branco', contorno=12); texto(ctx, 'PELE', 160, ye + 80, 66, 'branco', contorno=14)
    elif m == 'copinho':
        n = .8 * ease_in_out(clamp(t / 1.3)); _copo_suor(ctx, 330, 800, 430, max(n, .02))
        if t < 1.5:
            for i in range(3):
                p = (t * 1.6 + i * .33) % 1; ctx.arc(330, 380 + 330 * p, 20, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=7)
        texto(ctx, v.get('valor', ''), 780, 740, 150 * pop(t - .2, .35) if t > .2 else 1, 'ciano', contorno=22, largura_max=430); texto(ctx, 'DE SUOR', 780, 870, 80, 'branco', contorno=14)
    elif m == 'litro':
        q = ease_in_out(clamp((t - .4) / 1.6)); _copo_suor(ctx, 185, 880, 190, .8 * (1 - q) + .02); texto(ctx, 'suor que seca', 190, 1035, 50, 'ciano', contorno=10)
        seta(ctx, 310, 860, 310 + 120 * k + 10 * math.sin(t * 6), 860, 'laranja', lw=30)
        ctx.move_to(500, 560); ctx.line_to(540, 1060); ctx.line_to(810, 1060); ctx.line_to(850, 560); preencher(ctx, (1, 1, 1, .16), lw=12, stroke=cor('branco'))
        a, b = cor('ciano'), cor('laranja'); mix = tuple(a[i] + (b[i] - a[i]) * q for i in range(3)); ctx.move_to(509, 670); ctx.line_to(539, 1052); ctx.line_to(811, 1052); ctx.line_to(841, 670); ctx.close_path(); preencher(ctx, (*mix, .92), lw=0)
        for i in range(4):
            p = (t * .7 + i * .25) % 1; ctx.arc(590 + i * 55, 1030 - 330 * p, 9 * q + 1, 0, 2 * math.pi); preencher(ctx, (1, 1, 1, .7), lw=0)
        texto(ctx, '1 LITRO', 675, 860, 70, 'branco', contorno=16); texto(ctx, 'DE ÁGUA', 675, 940, 54, 'branco', contorno=12); _termo(ctx, 950, 1010, 420, .12 + .62 * q, 9)
        texto(ctx, v.get('valor', ''), 720, 460, 150 * pop(t - .8, .4) if t > .8 else 1, 'laranja', contorno=22)
    elif m == 'planta':
        tr = v.get('troca'); x0, y0, x1, y1 = 170, 440, 910, 1130; ctx.rectangle(x0, y0, x1 - x0, y1 - y0); preencher(ctx, '#B9744F' if not tr else '#5C7FA8', lw=34, stroke=cor('cinza'))
        ret_arredondado(ctx, 590, 860, 270, 220, 22); preencher(ctx, 'branco', lw=8); ret_arredondado(ctx, 760, 880, 84, 180, 18); preencher(ctx, 'rosa', lw=7)
        ctx.move_to(x0, 520); ctx.line_to(x0, 740); preencher(ctx, None, lw=40 if tr else 30, stroke=cor('noite1' if tr else 'ciano'))
        if tr:
            ctx.move_to(x1, 510); ctx.line_to(x1, 700); preencher(ctx, None, lw=40, stroke=cor('noite1')); ctx.move_to(x1, 510); ctx.line_to(x1 - 130, 440 + 190); preencher(ctx, None, lw=22, stroke=cor('#C98B4E')); texto(ctx, 'PORTA', 800, 760, 54, 'laranja', contorno=12)
            q = 26 * math.sin(t * 6)
            for y in (570, 640, 710):
                seta(ctx, 45 + q * .4, y - 10, 205 + q * .4, y - 10, 'ciano', lw=20)
            seta(ctx, 830 + q * .5, 665, 1010 + q * .5, 665, 'laranja', lw=30); _vento(ctx, 330, 760, (580, 640, 700), t, 'ciano', lw=12); p = ease_in_out(clamp(t / 2))
            _bolas(ctx, 230, 850, 540, 1070, 11, t, r=17, dx=200 * p, alfa=max(.02, 1 - p)); _bolas(ctx, 230, 850, 540, 1070, 11, t, 'ciano', r=17, seed=9, alfa=max(.02, p))
        else:
            for i in range(26):
                a = t * 1.5 + i * 2 * math.pi / 26; e = 1 + .1 * math.sin(i * 5); X, Y = CX + 285 * e * math.cos(a), 770 + 245 * e * math.sin(a); ctx.arc(X, Y, 15, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=6)
            for a0 in (0, math.pi):
                a = t * 1.5 + a0; ctx.new_path(); ctx.arc(CX, 770, 185, a - 1.5, a); preencher(ctx, None, lw=26, stroke=cor('branco')); X, Y = CX + 185 * math.cos(a), 770 + 185 * math.sin(a); dx, dy = -math.sin(a), math.cos(a)
                ctx.move_to(X + dx * 62, Y + dy * 62); ctx.line_to(X + 42 * math.cos(a), Y + 42 * math.sin(a)); ctx.line_to(X - 42 * math.cos(a), Y - 42 * math.sin(a)); ctx.close_path(); preencher(ctx, 'branco', lw=6)
        ctx.save(); ctx.translate(265, 630); ctx.rectangle(-42, -30, 44, 60); preencher(ctx, '#5B6385', lw=7); ret_arredondado(ctx, 2, -78, 26, 156, 12); preencher(ctx, 'branco', lw=8); ctx.restore()
        texto(ctx, 'JANELA' if tr else 'TUDO FECHADO', 330 if tr else CX, 1190 if not tr else 790, 54, 'ciano' if tr else 'branco', contorno=12)
    elif m == 'motor':
        for i in range(3):
            p = (t * .8 + i / 3) % 1; ctx.new_path(); ctx.arc(385, 740, 70 + 250 * p, 0, 2 * math.pi); preencher(ctx, None, lw=16, stroke=cor('laranja', .8 * (1 - p)))
        _vent(ctx, 520, 740, 300, t, raio=True, base=1160); texto(ctx, 'MOTOR', 385, 740, 62, 'branco', contorno=14); texto(ctx, 'solta calor', 210, 1010, 62, 'laranja', contorno=12)
        texto(ctx, v.get('valor', ''), 830, 740, 150 * pop(t - .3, .35) if t > .3 else 1, 'amarelo', contorno=22, largura_max=340); texto(ctx, 'DE EXEMPLO', 840, 850, 50, 'branco', contorno=10)
    elif m == 'hora':
        _vent(ctx, 270, 580, 145, t, base=815); ctx.arc(800, 640, 150, 0, 2 * math.pi); preencher(ctx, 'branco', lw=14)
        for i in range(12):
            a = i * math.pi / 6; ctx.move_to(800 + 120 * math.cos(a), 640 + 120 * math.sin(a)); ctx.line_to(800 + 136 * math.cos(a), 640 + 136 * math.sin(a)); preencher(ctx, None, lw=8)
        a = -math.pi / 2 + 2 * math.pi * ease_in_out(clamp(t / 1.6)); ctx.new_path(); ctx.move_to(800, 640); ctx.arc(800, 640, 112, -math.pi / 2, a); ctx.close_path(); preencher(ctx, cor('laranja', .55), lw=0)
        ctx.move_to(800, 640); ctx.line_to(800 + 104 * math.cos(a), 640 + 104 * math.sin(a)); preencher(ctx, None, lw=16); texto(ctx, v.get('valor', ''), 535, 640, 110, 'amarelo', contorno=18); texto(ctx, 'MESMO CALOR QUE', CX, 888, 64, 'laranja', contorno=14)
        for i in range(3):
            if t > .5 + i * .35:
                _copo_suor(ctx, 300 + i * 240, 1040, 190 * pop(t - .5 - i * .35, .3), .8)
        texto(ctx, 'de suor secando', CX, 1185, 54, 'ciano', contorno=12)
    elif m == 'vazio':
        _sala(ctx, t, '#4A3A6E', '#8A6FB8'); ret_arredondado(ctx, 560, 930, 470, 190, 26); preencher(ctx, 'branco', lw=10); ret_arredondado(ctx, 900, 880, 130, 90, 26); preencher(ctx, 'rosa', lw=8); ctx.rectangle(1010, 830, 30, 340); preencher(ctx, '#C98B4E', lw=8); ret_arredondado(ctx, 560, 990, 330, 140, 20); preencher(ctx, 'azul', lw=9)
        _vento(ctx, 330, 1000, (720, 790, 860), t); _vent(ctx, 230, 800, 190, t, base=CHAO + 30)
        ret_arredondado(ctx, 640, 420, 260, 230, 24); preencher(ctx, 'cinza', lw=10); ctx.arc(770, 540, 72, 0, 2 * math.pi); preencher(ctx, 'branco', lw=8); a = t * 5
        ctx.move_to(770, 540); ctx.line_to(770 + 58 * math.cos(a), 540 + 58 * math.sin(a)); preencher(ctx, None, lw=12, stroke=cor('vermelho')); texto(ctx, 'LUZ', 770, 446, 40, 'branco', contorno=10)
    elif m == 'noite':
        _sala(ctx, t, '#1A1F52', '#3E4C9A'); _janela(ctx, 70, 470, 420, 520, True, t)
        _vento(ctx, 90, 760, (600, 690, 780, 870), t, 'ciano', lw=13); _vent(ctx, 400, 760, 180, t, base=CHAO + 30); boneco(ctx, 850, CHAO + 40, 540, 'feliz', 'comemora', t); texto(ctx, 'ar fresco', 195, 1060, 54, 'ciano', contorno=12)
    elif m == 'forte':
        _sala(ctx, t, '#B02A1E', '#F07A32', '#8A4A2A'); s = 1 + .06 * math.sin(t * 5)
        for i in range(12):
            a = i * math.pi / 6 + t * .4; ctx.move_to(200 + 120 * math.cos(a), 620 + 120 * math.sin(a)); ctx.line_to(200 + 165 * s * math.cos(a), 620 + 165 * s * math.sin(a)); preencher(ctx, None, lw=18, stroke=cor('amarelo'))
        ctx.arc(200, 620, 100, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=10); _termo(ctx, 480, 1040, 520, .8 + .08 * k, 11); texto(ctx, v.get('valor', ''), 260, 900, 110, 'branco', contorno=18, largura_max=330)
        boneco(ctx, 810, CHAO + 40, 600, 'triste', 'segura_copo', t); copo(ctx, 990, CHAO + 40 - 402 + math.sin(t * 5) * 7.2, 120, .95, 'ciano')
        for i in range(4):
            p = (t * .8 + i * .25) % 1; ctx.arc(810 + (-150, 150, -185, 180)[i], 640 + 160 * p, 13, 0, 2 * math.pi); preencher(ctx, cor('ciano', 1 - p), lw=5, stroke=(.08, .07, .16, 1 - p))
    _tela(ctx, v, t, y=290)
