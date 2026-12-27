"""Chuveiro elétrico. Modos: banho, dentro, calor, ritmo, reparte, pizza, potencia, jato, inverno, escala, desliga, luz, economia. Cor da água: azul = fria, laranja = morna, vermelha = quente. Sem escala; só o termômetro tem régua (4 a 56 °C)."""
import math

from . import W, H
from .desenho import boneco, chama, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, set_cor, seta, texto

CX = W / 2
FRIA, MORNA, QUENTE = (.24, .62, 1), (1, .62, .2), (1, .23, .2)


def _tom(q):
    """0 = fria, .5 = morna, 1 = quente."""
    q = clamp(q); a, b, u = (FRIA, MORNA, clamp((q - .15) / .35)) if q < .5 else (MORNA, QUENTE, q * 2 - 1); return tuple(x + (y - x) * u for x, y in zip(a, b))


def _gota(ctx, x, y, r, c, lw=7):
    ctx.move_to(x, y - r * 1.9); ctx.curve_to(x + r * .3, y - r, x + r, y - r * .5, x + r, y); ctx.arc(x, y, r, 0, math.pi); ctx.curve_to(x - r, y - r * .5, x - r * .3, y - r, x, y - r * 1.9); ctx.close_path(); preencher(ctx, c, lw=lw)


def _agua(ctx, x, y0, y1, larg, abre, q, t):
    """Fios de água; `abre` (0 a 1) = quanto o registro deixa passar."""
    n = max(1, round(9 * abre))
    for i in range(n):
        xx = x + (i - (n - 1) / 2) * larg / n; esp = (i - (n - 1) / 2) * 60 / n; g = 8 + 8 * abre
        for j in range(6):
            f = (t * 1.9 + j / 6 + (i * .37) % 1) % 1; f2 = min(1, f + .13)
            ctx.move_to(xx + esp * f, y0 + (y1 - y0) * f); ctx.line_to(xx + esp * f2, y0 + (y1 - y0) * f2); preencher(ctx, None, lw=g + 8); ctx.move_to(xx + esp * f, y0 + (y1 - y0) * f); ctx.line_to(xx + esp * f2, y0 + (y1 - y0) * f2); preencher(ctx, None, lw=g, stroke=_tom(q))


def _corpo(ctx, x, y, s, vidro=False):
    """Chuveiro; (x, y) = centro da saída de água; s = largura. O cano entra por cima."""
    a = .16 if vidro else 1; tr = cor('raiox_linha') if vidro else (.08, .07, .16)
    ctx.rectangle(x - .09 * s, y - 1.06 * s, .18 * s, .3 * s); preencher(ctx, cor('cinza', a), lw=9, stroke=tr)
    ctx.move_to(x - .3 * s, y - .8 * s); ctx.line_to(x + .3 * s, y - .8 * s); ctx.curve_to(x + .42 * s, y - .5 * s, x + .4 * s, y - .3 * s, x + .5 * s, y - .16 * s); ctx.line_to(x - .5 * s, y - .16 * s); ctx.curve_to(x - .4 * s, y - .3 * s, x - .42 * s, y - .5 * s, x - .3 * s, y - .8 * s); ctx.close_path(); preencher(ctx, cor('branco', a), lw=11, stroke=tr)
    ret_arredondado(ctx, x - .54 * s, y - .17 * s, 1.08 * s, .15 * s, .06 * s); preencher(ctx, cor('cinza', a), lw=10, stroke=tr)


def _mola(ctx, x, y, larg, t, acesa=True):
    c = (1, .5 + .15 * math.sin(t * 7), .1) if acesa else cor('#7C829A')
    for esp, cc in ((26, (.08, .07, .16)), (15, c)):
        ctx.new_path(); ctx.move_to(x - larg / 2, y)
        for i in range(1, 91):
            ctx.line_to(x - larg / 2 + larg * i / 90, y + 42 * math.sin(i / 90 * math.pi * 12))
        preencher(ctx, None, lw=esp, stroke=cc)
    if acesa:
        for i in range(5):
            f = (t * .9 + i * .23) % 1; xx = x + (i - 2) * larg / 5; set_cor(ctx, (1, .6, .15, .5 * (1 - f))); ctx.new_path(); ctx.arc(xx, y, 34 + 46 * f, 0, 2 * math.pi); ctx.fill()


def _registro(ctx, x, y, r, abre):
    """Registro de parede; `abre` de 0 (fechado) a 1 (aberto) gira o volante."""
    ctx.arc(x, y, r * .62, 0, 2 * math.pi); preencher(ctx, 'cinza', lw=9); ctx.save(); ctx.translate(x, y); ctx.rotate(-abre * math.pi * 1.2)
    for i in range(4):
        ctx.save(); ctx.rotate(i * math.pi / 2); ret_arredondado(ctx, -r * .17, -r, r * .34, r, r * .16); preencher(ctx, 'verde' if i == 0 else '#8D93A8', lw=8); ctx.restore()
    ctx.arc(0, 0, r * .28, 0, 2 * math.pi); preencher(ctx, 'branco', lw=8); ctx.restore()


def _termo(ctx, x, y0, y1, nivel, q, larg=62):
    ret_arredondado(ctx, x - larg / 2, y0, larg, y1 - y0, larg / 2); preencher(ctx, 'branco', lw=10); h = (y1 - y0 - 50) * clamp(nivel)
    ret_arredondado(ctx, x - larg * .22, y1 - 10 - h, larg * .44, h + 20, larg * .2); preencher(ctx, _tom(q), lw=0); ctx.arc(x, y1 + 18, larg * .82, 0, 2 * math.pi); preencher(ctx, _tom(q), lw=10)


def _azulejo(ctx, c1='#1C6E8C', c2='#0F3B57'):
    fundo(ctx, W, H, c1, c2, bolinhas=False); set_cor(ctx, (1, 1, 1, .1)); ctx.set_line_width(5)
    for i in range(1, 7):
        ctx.move_to(i * 155, 0); ctx.line_to(i * 155, H); ctx.stroke()
    for i in range(1, 13):
        ctx.move_to(0, i * 155); ctx.line_to(W, i * 155); ctx.stroke()


def _pizza(ctx, x, y, r, n, solta):
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n - math.pi / 2, 2 * math.pi * (i + 1) / n - math.pi / 2; am = (a0 + a1) / 2; ctx.save(); ctx.translate(x + solta * math.cos(am), y + solta * math.sin(am))
        ctx.move_to(0, 0); ctx.arc(0, 0, r, a0, a1); ctx.close_path(); preencher(ctx, '#D98B3A', lw=9); ctx.move_to(0, 0); ctx.arc(0, 0, r * .84, a0 + .03, a1 - .03); ctx.close_path(); preencher(ctx, 'amarelo', lw=0)
        ctx.new_path(); ctx.arc(r * .55 * math.cos(am), r * .55 * math.sin(am), r * .12, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=5); ctx.restore()


def chuveiro(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'banho'); val = v.get('valor', ''); rot = v.get('rotulo', '')
    if m in ('dentro', 'calor', 'ritmo', 'reparte'):
        raiox_fundo(ctx, W, H, t)
    elif m in ('pizza', 'potencia', 'luz', 'economia'):
        fundo(ctx, W, H, 'noite1', 'roxo', t=t)
    elif m == 'inverno':
        fundo(ctx, W, H, '#16324F', '#5B8FB9', t=t)
    else:
        _azulejo(ctx)
    if m == 'banho':
        g = ease_in_out(clamp((t - .2) / 1.5)) if not v.get('final') else .5 - .5 * math.cos(t * 1.9); ab = 1 - .62 * g; q = .5 + .47 * g
        _agua(ctx, 540, 755, 1190, 380, ab, q, t); _corpo(ctx, 540, 760, 360); boneco(ctx, 540, 1190, 330, 'surpreso' if g < .5 else 'feliz', None, t, cor_corpo='rosa')
        _registro(ctx, 180, 760, 115, ab); texto(ctx, 'registro', 180, 930, 56, 'branco', contorno=12); _termo(ctx, 930, 480, 1060, .36 + .46 * g, q)
    elif m == 'dentro':      # bem de perto
        ctx.save(); ctx.translate(CX, 1200); ctx.scale(1.32, 1.32); ctx.translate(-CX, -1200)
        for i in range(3):
            f = (t * 1.1 + i / 3) % 1; _gota(ctx, CX, 440 + 190 * f, 26, FRIA, 5)
        _corpo(ctx, CX, 980, 580, True); _mola(ctx, CX, 720, 380, t); _agua(ctx, CX, 985, 1200, 500, .8, .7, t)
        texto(ctx, 'RESISTÊNCIA', CX, 832, 58, 'laranja', contorno=11); ctx.restore()
    elif m == 'calor':
        ab = 1 if (t % 2.8) < 1.4 else .4; _corpo(ctx, CX, 920, 530, True); _mola(ctx, CX, 690, 350, t); _agua(ctx, CX, 925, 1110, 470, ab, .45 if ab == 1 else .85, t)
        for s in (-1, 1):
            chama(ctx, CX + s * 390, 720, 150, t + s)
        texto(ctx, 'MUITA ÁGUA' if ab == 1 else 'POUCA ÁGUA', CX, 1182, 76, 'ciano', contorno=14)
    elif m == 'ritmo':
        for x, ab, q, l in ((285, 1, .5, 'MUITA ÁGUA'), (795, .4, .97, 'POUCA ÁGUA')):
            _mola(ctx, x, 470, 300, t); ret_arredondado(ctx, x - 215, 560, 430, 220, 40); preencher(ctx, cor('laranja', .15), lw=8, stroke=cor('laranja'))
            for i in range(4):
                z = pop((t - .15 - i * .22), .25) if t > .15 + i * .22 else 0
                if z:
                    chama(ctx, x + (i - 1.5) * 98, 745, 150 * z, t + i)
            _agua(ctx, x, 830, 1040, 340, ab, q, t); texto(ctx, l, x, 1120, 68, 'ciano', contorno=13, largura_max=440)
        texto(ctx, '=', CX, 670, 130, 'verde', contorno=18)
    elif m == 'reparte':
        n = v.get('n', 8); por = 8 // n; col = 4 if n == 8 else 2; _mola(ctx, CX, 460, 520, t); texto(ctx, 'O MESMO CALOR', CX, 345, 74, 'laranja', contorno=14)
        for i in range(n):
            l, c = divmod(i, col); x = CX + (c - (col - 1) / 2) * (225 if n == 8 else 380); y = 745 + l * 285; q = clamp((t - .3 - i * .05) / .5)
            r = 74 if n == 8 else 88; _gota(ctx, x, y, r + 3 * math.sin(t * 4 + i), _tom((.5 if n == 8 else .97) * q), 9)
            for j in range(por):
                f = ease_out_cubic(q); xx = x + (j - (por - 1) / 2) * 66; yf = 560 + (y + 46 - 560) * f; chama(ctx, xx, yf, 84, t + i + j)
        texto(ctx, rot, CX, 1185, 78, 'branco', contorno=14, largura_max=900)
    elif m == 'pizza':
        for x, n, c in ((285, 8, 'ciano'), (795, 4, 'verde')):
            _pizza(ctx, x, 700, 200 * pop(t - (0 if n == 8 else .25), .35) if t > (0 if n == 8 else .25) else 1, n, 16 * ease_in_out(clamp((t - .5) / .5)))
            texto(ctx, 'MUITA GENTE' if n == 8 else 'POUCA GENTE', x, 1000, 66, c, contorno=13, largura_max=450); texto(ctx, 'FATIA PEQUENA' if n == 8 else 'FATIA GRANDE', x, 1085, 58, 'branco', contorno=12, largura_max=450)
    elif m == 'potencia':
        _agua(ctx, CX, 955, 1200, 400, .7, .5, t); _corpo(ctx, CX, 960, 450); k = pop(t, .4); texto(ctx, val, CX, 370, 180 * k, 'laranja', contorno=22, largura_max=920)
    elif m == 'jato':
        ab, q = v.get('a', 1), v.get('px', .45); _agua(ctx, 320, 835, 1200, 400, ab, .1 + (q - .1) * ease_out_cubic(clamp(t / .6)), t); _corpo(ctx, 320, 840, 420); _registro(ctx, 800, 510, 115, ab)
        texto(ctx, val, 800, 760, 100, 'ciano', contorno=17, largura_max=440); texto(ctx, 'por minuto', 800, 845, 58, 'ciano', contorno=12)
        if t > dur * .35:
            z = pop(t - dur * .35, .35); texto(ctx, rot, 800, 1010, 132 * z, 'laranja' if q < .6 else 'vermelho', contorno=20, largura_max=450); texto(ctx, 'mais quente', 800, 1120, 62, 'branco', contorno=12, largura_max=440)
    elif m == 'inverno':
        ctx.rectangle(-20, 620, W + 40, 130); preencher(ctx, 'cinza', lw=11); ctx.rectangle(-20, 648, W + 40, 74); preencher(ctx, FRIA, lw=6)
        for i in range(5):
            f = (t * .45 + i / 5) % 1; seta(ctx, -120 + 1200 * f, 685, -10 + 1200 * f, 685, 'branco', lw=14)
        for i in range(6):      # vento frio
            f = (t * .55 + i * .37) % 1; x, y = -420 + 1700 * f, 400 + (i * 83) % 190
            for esp, c in ((18, (.08, .07, .16)), (9, (1, 1, 1))):
                ctx.new_path(); ctx.move_to(x, y); ctx.curve_to(x + 110, y - 34, x + 190, y + 34, x + 300, y); preencher(ctx, None, lw=esp, stroke=c)
        bx, by = 270 + 7 * math.sin(t * 40), 1190; boneco(ctx, bx, by, 400, 'triste', None, t, cor_corpo='azul'); yc = by - 240      # cachecol
        ctx.new_path(); ctx.move_to(bx + 30, yc + 10); ctx.curve_to(bx + 120, yc + 10 * math.sin(t * 9), bx + 150, yc + 60, bx + 215, yc + 24 + 18 * math.sin(t * 9)); ctx.line_to(bx + 215, yc + 74 + 18 * math.sin(t * 9)); ctx.curve_to(bx + 150, yc + 105, bx + 110, yc + 50, bx + 30, yc + 55); ctx.close_path(); preencher(ctx, 'vermelho', lw=9)
        ret_arredondado(ctx, bx - 88, yc - 22, 176, 54, 26); preencher(ctx, 'vermelho', lw=9)
        texto(ctx, val, 730, 920, 190 * pop(t - .2, .35) if t > .2 else 1, 'ciano', contorno=22); texto(ctx, 'água da rede', 730, 1060, 62, 'branco', contorno=12)
    elif m == 'escala':
        y0, y1 = 420, 1080; T = lambda c: y1 - 30 - (y1 - y0 - 50) * (c - 4) / 52; fim = v['px']; at = 18 + (fim - 18) * ease_out_cubic(clamp((t - .35) / .9)); q = (at - 4) / 52; c = .08 + (at - 18) / 26 * .9; x = 340
        ret_arredondado(ctx, x - 88, T(39), 226, T(36) - T(39), 14); preencher(ctx, cor('verde', .55), lw=7); ret_arredondado(ctx, x - 48, y0, 96, y1 - y0, 48); preencher(ctx, 'branco', lw=12)
        ctx.rectangle(x - 20, T(at), 40, y1 - T(at)); preencher(ctx, _tom(c), lw=0); ctx.arc(x, y1 + 26, 76, 0, 2 * math.pi); preencher(ctx, _tom(c), lw=12); seta(ctx, x + 205, T(at), x + 62, T(at), _hex(c), lw=20)
        texto(ctx, 'BANHO', 135, T(37.5) - 32, 54, 'verde', contorno=11); texto(ctx, 'BOM', 135, T(37.5) + 30, 54, 'verde', contorno=11)
        texto(ctx, val, 800, 600, 170 * pop(t - .2, .35) if t > .2 else 1, _hex(c), contorno=22, largura_max=430); texto(ctx, v.get('vazao', ''), 800, 750, 84, 'ciano', contorno=14, largura_max=420); boneco(ctx, 800, 1190, 330, v.get('cara', 'feliz'), v.get('_acao'), t, cor_corpo='rosa')
    elif m == 'desliga':
        _corpo(ctx, 610, 890, 460); g = ease_in_out(clamp((t - .1) / .9)); _registro(ctx, 170, 600, 110, .4 * (1 - g))
        if g < .8:
            _agua(ctx, 610, 895, 1130, 400, .4 * (1 - g), .85, t)
        else:
            f = (t * 1.1) % 1; _gota(ctx, 610, 930 + 190 * f * f, 26, FRIA)
        _mola(ctx, 610, 700, 290, t, acesa=g < .8); texto(ctx, 'SEM PRESSÃO', 610, 1190, 78, 'branco', contorno=13)
    elif m == 'luz':
        for x, ab, q in ((290, 1, .45), (790, .4, .95)):
            _agua(ctx, x, 620, 780, 210, ab, q, t); _corpo(ctx, x, 625, 210); ret_arredondado(ctx, x - 165, 830, 330, 210, 34); preencher(ctx, '#DDE3F2', lw=11); ret_arredondado(ctx, x - 140, 910, 280, 100, 18); preencher(ctx, '#20304A', lw=9)
            for j in range(3):      # números rodando, iguais nos dois
                ctx.rectangle(x - 126 + j * 50, 922, 44, 76); preencher(ctx, 'branco', lw=5); ctx.save(); ctx.rectangle(x - 124 + j * 50, 924, 40, 72); ctx.clip(); g = t * 1.6 / 10 ** (2 - j) + (0, 4, 2)[j]; f = clamp((g % 1 - .6) / .4) if j == 2 else 0
                texto(ctx, str(int(g) % 10), x - 104 + j * 50, 960 - 72 * f, 58, '#20304A', contorno=0); texto(ctx, str((int(g) + 1) % 10), x - 104 + j * 50, 1032 - 72 * f, 58, '#20304A', contorno=0); ctx.restore()
            texto(ctx, 'kWh', x + 82, 960, 52, 'amarelo', contorno=6, largura_max=104); texto(ctx, 'MEDIDOR', x, 880, 46, 'amarelo', contorno=10); texto(ctx, 'ABERTO' if ab == 1 else 'QUASE FECHADO', x, 1110, 62, 'branco', contorno=12, largura_max=440)
        texto(ctx, 'por minuto de banho', CX, 1215, 56, 'amarelo', contorno=12); texto(ctx, '=', CX, 960, 130, 'verde', contorno=18)
    elif m == 'economia':
        for i, (y, c, a, b) in enumerate(((590, 'amarelo', 'BANHO MAIS CURTO', 'GASTA MENOS LUZ'), (960, 'ciano', 'FECHAR UM POUCO', 'GASTA MENOS ÁGUA'))):
            if t < i * dur * .45:
                continue
            z = pop(t - i * dur * .45, .35); ctx.save(); ctx.translate(CX, y); ctx.scale(z, z); ret_arredondado(ctx, -460, -145, 920, 290, 44); preencher(ctx, '#2A1E5C', lw=11, stroke=cor(c))
            if i == 0:
                ctx.arc(-330, 0, 88, 0, 2 * math.pi); preencher(ctx, 'branco', lw=11); ctx.move_to(-330, 0); ctx.line_to(-330 + 62 * math.sin(t * 2), -62 * math.cos(t * 2)); preencher(ctx, None, lw=12); ctx.move_to(-330, 0); ctx.line_to(-330 + 40, 0); preencher(ctx, None, lw=12)
            else:
                _registro(ctx, -330, 0, 92, .5 + .4 * math.sin(t * 2))
            texto(ctx, a, 105, -48, 62, 'branco', contorno=13, largura_max=640); texto(ctx, b, 105, 48, 66, c, contorno=14, largura_max=640); ctx.restore()
    _tela(ctx, v, t, y=290)


def _hex(q):
    return '#%02X%02X%02X' % tuple(round(255 * x) for x in _tom(q))
