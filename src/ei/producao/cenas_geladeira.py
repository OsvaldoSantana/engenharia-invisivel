"""Geladeira aberta. Modos: frente, perfil, sol (cozinha esquenta), carrega, lado (raio-x em corte), blocos, saldo (raio-x), lampadas, ciclo, estrago, aparelho, ar (raio-x). Laranja = calor, amarelo = energia da tomada; grossura da seta e altura do bloco proporcionais aos watts."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
LINHA = 'raiox_linha'


def _comida(ctx, x, y, s, triste=False, t=0.0):
    """Leite, tomate e melancia numa prateleira; (x, y) = base à esquerda; s = altura do leite."""
    ctx.rectangle(x, y - s * .75, s * .42, s * .75); preencher(ctx, 'branco', lw=6); ctx.move_to(x, y - s * .75); ctx.line_to(x + s * .21, y - s); ctx.line_to(x + s * .42, y - s * .75); ctx.close_path(); preencher(ctx, 'azul', lw=6)
    ctx.arc(x + s * .78, y - s * .24, s * .24, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=6); ctx.move_to(x + s * 1.1, y); ctx.arc(x + s * 1.5, y - s * .02, s * .4, math.pi, 2 * math.pi); ctx.close_path(); preencher(ctx, 'verde_escuro', lw=6)
    if triste:
        for k, dx in enumerate((.2, .78, 1.5)):
            f = (t * .9 + k * .3) % 1; ctx.arc(x + dx * s, y - s * .1 + f * 34, 9, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=4)


def _frente(ctx, x, y, w, h, t):
    """Geladeira aberta vista de frente; (x, y) = canto inferior esquerdo; a porta abre para a esquerda."""
    ctx.move_to(x, y - h); ctx.line_to(x - w * .52, y - h - 40); ctx.line_to(x - w * .52, y + 40); ctx.line_to(x, y); ctx.close_path(); preencher(ctx, '#DDE3EF', lw=11)
    for k in (.3, .58, .84):
        ctx.move_to(x - w * .06, y - h * (1 - k)); ctx.line_to(x - w * .44, y - h * (1 - k) + 6); preencher(ctx, None, lw=16, stroke=cor('cinza'))
    ret_arredondado(ctx, x, y - h, w, h, 22); preencher(ctx, '#C9D1E3', lw=12); ctx.rectangle(x + 34, y - h + 34, w - 68, h - 90); preencher(ctx, '#EAFBFF', lw=8)
    for k in range(1, 4):
        yy = y - h + 34 + (h - 90) * k / 3 - (8 if k == 3 else 0)
        if k < 3:
            ctx.rectangle(x + 34, yy, w - 68, 12); preencher(ctx, 'cinza', lw=5)
        _comida(ctx, x + 60 + 18 * (k % 2), yy, 132)


def _bafo(ctx, x, y, larg, t, n=9):
    """Ar gelado que escorre da geladeira: bolas claras sem contorno."""
    for i in range(n):
        f = (t * .4 + i / n) % 1; xx = x + larg * ((i * .37) % 1); yy = y + 170 * f
        for dx, dy, q in ((-30, 6, .8), (0, -10, 1), (32, 8, .75)):
            ctx.new_path(); ctx.arc(xx + dx * (1 + f), yy + dy, (26 + 22 * f) * q, 0, 2 * math.pi); preencher(ctx, cor('#E4FAFF', .5 * (1 - f) * min(1, f * 6)), lw=0)


def _perfil(ctx, t):
    """Geladeira de lado, em corte, com a boca para a esquerda; o ar frio sai pela frente."""
    ctx.rectangle(150, 430, 400, 700); preencher(ctx, '#DDE3EF', lw=11)      # porta aberta, atrás do boneco
    for y in (640, 850):
        ctx.rectangle(180, y, 340, 14); preencher(ctx, 'cinza', lw=5)
    ctx.rectangle(550, 400, 430, 760); preencher(ctx, '#C9D1E3', lw=12); ctx.rectangle(544, 440, 376, 560); preencher(ctx, '#EAFBFF', lw=8)
    for i, y in enumerate((625, 810, 1000)):
        if i < 2:
            ctx.rectangle(600, y, 320, 12); preencher(ctx, 'cinza', lw=5)
        _comida(ctx, 625 + 14 * (i % 2), y, 140)
    boneco(ctx, 300, 1185, 580, 'feliz', None, t)
    for i in range(5):
        yy = 560 + i * 95; f = (t * .9 + i * .23) % 1; x = 640 - 270 * f; ctx.move_to(x + 80, yy)
        ctx.curve_to(x + 55, yy - 26, x + 25, yy + 26, x, yy); preencher(ctx, None, lw=16, stroke=cor('ciano', math.sin(math.pi * f)))


def _termometro(ctx, x, y, h, k):
    """k = 0..1; (x, y) = centro do bulbo."""
    ret_arredondado(ctx, x - 34, y - h, 68, h, 34); preencher(ctx, 'branco', lw=10); ctx.arc(x, y, 62, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=10); a = (h - 110) * clamp(k); ctx.rectangle(x - 17, y - 50 - a, 34, a + 30); preencher(ctx, 'vermelho', lw=0)
    for i in range(6 if h > 300 else 0):
        ctx.rectangle(x + 8, y - 90 - i * (h - 160) / 5, 24, 6); preencher(ctx, '#2A2F45', lw=0)


def _calor(ctx, x, y, r, t):
    for i in range(8):
        a = i * math.pi / 4 + t * .8; ctx.move_to(x + r * 1.15 * math.cos(a), y + r * 1.15 * math.sin(a)); ctx.line_to(x + r * 1.45 * math.cos(a), y + r * 1.45 * math.sin(a)); preencher(ctx, None, lw=r * .16, stroke=cor('laranja'))
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=max(4, r * .12))


def _corte(ctx, t, aberta, gas):
    """Corte de lado: frente à esquerda, costas à direita, motor embaixo."""
    ctx.rectangle(-400, 1130, W + 900, 10); preencher(ctx, cor(LINHA), lw=0); ctx.rectangle(400, 470, 330, 660); preencher(ctx, cor(LINHA, .10), lw=0)
    for a in (((400, 470), (730, 470)), ((730, 470), (730, 1130)), ((400, 985), (730, 985))):
        ctx.move_to(*a[0]); ctx.line_to(*a[1]); preencher(ctx, None, lw=16, stroke=cor(LINHA))
    ctx.move_to(400, 985); ctx.line_to(400, 1130); preencher(ctx, None, lw=16, stroke=cor(LINHA)); ctx.move_to(400, 470); ctx.line_to(*((215, 520) if aberta else (400, 985))); preencher(ctx, None, lw=22, stroke=cor('branco'))
    if aberta:
        ctx.move_to(215, 520); ctx.line_to(215, 1000); ctx.line_to(400, 985); preencher(ctx, cor('branco', .08), lw=8, stroke=cor('branco', .55))
    for y in (640, 810):
        ctx.rectangle(420, y, 210, 8); preencher(ctx, cor(LINHA, .5), lw=0)
    pts = [(690, 520), (650, 560), (690, 600), (650, 640), (690, 680), (650, 720), (690, 760), (690, 1060), (800, 1060), (800, 940), (770, 890), (830, 840), (770, 790), (830, 740), (770, 690), (830, 640), (770, 590), (800, 530), (690, 520)]
    for lw, c in ((18, '#0B1B30'), (10, 'ciano')):
        ctx.new_path(); [ctx.line_to(*p) for p in pts[:8]]; preencher(ctx, None, lw=lw, stroke=cor(c))
    for lw, c in ((18, '#0B1B30'), (10, 'laranja')):
        ctx.new_path(); [ctx.line_to(*p) for p in pts[7:-1]]; preencher(ctx, None, lw=lw, stroke=cor(c))
    for lw, c in ((18, '#0B1B30'), (10, 'cinza')):
        ctx.move_to(800, 530); ctx.line_to(690, 520); preencher(ctx, None, lw=lw, stroke=cor(c))
    tr = 3 * math.sin(t * 50); ret_arredondado(ctx, 640 + tr, 1015, 130, 95, 34); preencher(ctx, 'cinza', lw=9)
    if gas:
        L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L)
        for i in range(12):
            d = (t * 330 + i * tot / 12) % tot; j = 0
            while d > L[j]:
                d -= L[j]; j += 1
            (xa, ya), (xb, yb) = pts[j], pts[j + 1]; ctx.arc(xa + (xb - xa) * d / L[j], ya + (yb - ya) * d / L[j], 12, 0, 2 * math.pi); preencher(ctx, 'branco', lw=5)


def _tomada(ctx, x, y):
    ret_arredondado(ctx, x - 48, y - 62, 96, 124, 16); preencher(ctx, 'branco', lw=9)
    for dx in (-18, 18):
        ctx.arc(x + dx, y, 9, 0, 2 * math.pi); preencher(ctx, '#2A2F45', lw=0)


def _ar(ctx, t, dentro):
    """Quarto em corte à esquerda, parede, rua à direita. dentro=True põe o aparelho inteiro no quarto."""
    ctx.rectangle(-20, 1130, W + 40, 12); preencher(ctx, cor(LINHA), lw=0); ctx.rectangle(-20, 400, 700, 24); preencher(ctx, cor(LINHA), lw=0)
    for a, b in (((400, 610), (790, 1130)) if not dentro else ((400, 1130),)):
        ctx.rectangle(660, a, 36, b - a); preencher(ctx, cor(LINHA, .7), lw=6)
    x = 520 if not dentro else 140; ret_arredondado(ctx, x, 620, 330, 165, 20); preencher(ctx, '#DDE3EF', lw=10); ctx.rectangle(x + 156, 620, 10, 165); preencher(ctx, '#2A2F45', lw=0)
    for i in range(4):
        ctx.rectangle(x + 22, 648 + i * 30, 112, 10); preencher(ctx, 'ciano', lw=0); ctx.rectangle(x + 192, 648 + i * 30, 112, 10); preencher(ctx, 'laranja', lw=0)
    p = 10 * math.sin(t * 7); seta(ctx, x - 150 + p, 702, x - 14 + p, 702, 'laranja', lw=28); seta(ctx, x + 344 - p * .5, 702, x + 540 + p if not dentro else x + 500 + p, 702, 'laranja', lw=49)
    texto(ctx, 'QUARTO', 200, 480, 62, 'branco', contorno=12); texto(ctx, 'RUA', 880, 480, 62, 'branco', contorno=12)
    boneco(ctx, 250, 1130, 300, 'derrota' if dentro else 'feliz', 'derrota' if dentro else 'comemora', t)
    if dentro:
        for i in range(3):
            _calor(ctx, 420 + i * 95, 960 + 26 * math.sin(t * 3 + i), 26, t)


def geladeira(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'frente'); k = ease_out_cubic(t / .7); val, rot = v.get('valor', ''), v.get('rotulo', '')
    raiox_fundo(ctx, W, H, t) if m in ('lado', 'saldo', 'ar') else fundo(ctx, W, H, *{'frente': ('#2A3F8F', '#7A3A6B'), 'perfil': ('#1E5AA8', '#2A3F8F'), 'aparelho': ('#1E5AA8', '#0E6E7A'), 'sol': ('#8A2A2A', '#E0702A'), 'carrega': ('noite1', '#1E5AA8')}.get(m, ('noite1', 'roxo')), t=t, bolinhas=m not in ('frente', 'sol', 'perfil', 'aparelho'))
    if m == 'frente':
        ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, '#4A3560', lw=9); _frente(ctx, 290, 1170, 400, 770, t); _bafo(ctx, 350, 1020, 290, t)
        boneco(ctx, 885, 1185, 500, v.get('cara', 'feliz'), v.get('acao'), t, vira=-1)
    elif m == 'perfil':
        ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, '#4A3560', lw=9); _perfil(ctx, t)
    elif m == 'sol':
        ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, '#4A3560', lw=9); q = .15 + .8 * ease_in_out(clamp((t - .1) / max(1.2, dur * .7))); _termometro(ctx, 230, 1080, 660, q); boneco(ctx, 700, 1180, 640, 'triste', 'derrota', t, cor_corpo='rosa')
        for i in range(5):
            f = (t * .8 + i * .21) % 1; ctx.arc(700 + (-1) ** i * (150 + 12 * i), 620 + 230 * f, 15, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=5)
    elif m == 'carrega':
        ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, '#33406B', lw=9); ctx.rectangle(110, 440, 400, 680); preencher(ctx, '#C9D1E3', lw=12); ctx.rectangle(145, 475, 365, 645); preencher(ctx, '#EAFBFF', lw=8)
        for i in range(3):
            _calor(ctx, 230 + i * 95, 600 + 14 * math.sin(t * 4 + i), 34, t)
        f = (t / 1.9) % 1; vai = f < .55; x = 330 + 350 * (ease_in_out(f / .55) if vai else 1 - ease_in_out((f - .55) / .45)); feitas = 2 + int(t / 1.9) + (0 if vai else 1)
        for i in range(min(feitas, 6)):      # calor já largado na cozinha
            _calor(ctx, 885 + (i % 2) * 105, 1070 - (i // 2) * 110, 34, t + i)
        boneco(ctx, x, 1140, 400, 'falando' if vai else 'feliz', 'comemora' if vai else None, t * 1.6, epi=True)
        if vai:
            _calor(ctx, x, 690 + 6 * math.sin(t * 10), 48, t)
        texto(ctx, 'DENTRO', 310, 400, 60, 'ciano', contorno=12); texto(ctx, 'COZINHA', 830, 400, 60, 'laranja', contorno=12)
    elif m == 'lado':
        ab = v.get('aberta'); p = 9 * math.sin(t * 7); zx, zy, z = v.get('_zoom', (CX, 700, 1)); ctx.save(); ctx.translate(CX, 740 if z > 1 else 700); ctx.scale(z, z); ctx.translate(-zx, -zy); _corte(ctx, t, ab, v.get('gas'))
        if v.get('puxa') is not None:
            x0 = 260 if ab else 425; seta(ctx, x0 + p, 735, x0 + 200 * k + p, 735, 'laranja', lw=28); texto(ctx, v['puxa'], *((190, 650, 84) if ab else (525, 580, 66)), 'laranja', contorno=14)
        if v.get('tomada') is not None:
            _tomada(ctx, 110, 1050); seta(ctx, 175, 1062, 175 + 445 * k, 1062, 'amarelo', lw=21); texto(ctx, v['tomada'], 200, 925, 84, 'amarelo', contorno=14)
        if v.get('atras') is not None:
            seta(ctx, 845, 720, 845 + 185 * k + p, 720, 'laranja', lw=49); texto(ctx, v['atras'], 948, 850, 62, 'laranja', contorno=14)
        ctx.restore()
        if rot:
            ctx.rectangle(-20, 1172, W + 40, 66); preencher(ctx, cor('raiox1', .85), lw=0); texto(ctx, rot, CX, 1205, 56, 'branco', contorno=12)
    elif m == 'blocos':
        a, b, c = v['partes']; e = 1.55; base = 1080      # px por watt
        for i, (x, w, n, cc) in enumerate(((210, a, 'DE DENTRO', 'laranja'), (510, b, 'DA TOMADA', 'amarelo'))):
            hh = w * e * ease_out_cubic((t - .15 * i) / .6); ret_arredondado(ctx, x - 110, base - hh, 220, max(2, hh), 14); preencher(ctx, cc, lw=10); texto(ctx, f'{w} W', x, base - w * e / 2, 56, 'branco', contorno=16); texto(ctx, n, x, base + 55, 44, 'branco', contorno=10)
        texto(ctx, '+', 360, 960, 110, 'branco', contorno=16)
        texto(ctx, '=', 670, 960, 110, 'branco', contorno=16); q = ease_in_out(clamp((t - .9) / .9)); ha, hb = a * e, b * e
        if q > 0:
            ret_arredondado(ctx, 750, base - ha * q, 230, max(2, ha * q), 14); preencher(ctx, 'laranja', lw=10); ret_arredondado(ctx, 750, base - ha * q - hb * q, 230, max(2, hb * q), 14); g = ease_in_out(clamp((t - 2.0) / 1.0)); A, B = cor('amarelo'), cor('laranja'); preencher(ctx, tuple(p + (q_ - p) * g for p, q_ in zip(A, B)), lw=10)
            texto(ctx, f'{c} W', 865, base - (ha + hb) * q - 70, 100 * pop(t - .9, .4), 'laranja', contorno=18); texto(ctx, 'SAI ATRÁS', 865, base + 55, 44, 'branco', contorno=10)
    elif m == 'saldo':
        ls = v.get('linhas', [])
        for i, (s, d, c) in enumerate(ls):
            if t > .1 + i * .4:
                texto(ctx, s, CX, 470 + i * 210, 140 * pop(t - .1 - i * .4, .3), c, contorno=20); texto(ctx, d, CX, 570 + i * 210, 56, 'branco', contorno=12)
        ctx.rectangle(180, 850, 720, 12); preencher(ctx, 'branco', lw=6)
        if t > 1.0:
            texto(ctx, val, CX, 960, 170 * pop(t - 1.0, .35), 'vermelho', contorno=24); texto(ctx, rot, CX, 1085, 60, 'branco', contorno=12)
    elif m == 'lampadas':
        for i, x in enumerate((300, 780)):
            y = 760; br = 1 + .05 * math.sin(t * 9 + i)
            for q, al in ((250, .12), (200, .2), (155, .3)):
                ctx.arc(x, y, q * br * k + 1, 0, 2 * math.pi); preencher(ctx, cor('amarelo', al), lw=0)
            ctx.rectangle(x - 8, 380, 16, 190); preencher(ctx, '#2A2F45', lw=5); ctx.rectangle(x - 46, 560, 92, 90); preencher(ctx, 'cinza', lw=9); ctx.arc(x, y, 122, -.36 * math.pi, 1.36 * math.pi); ctx.close_path(); preencher(ctx, '#FFF0A8', lw=10)
            ctx.move_to(x - 40, 650)
            for j in range(6):
                ctx.line_to(x - 40 + j * 16, 780 if j % 2 else 735)
            ctx.line_to(x + 40, 650); preencher(ctx, None, lw=8, stroke=cor('laranja')); texto(ctx, v.get('cada', ''), x, 985, 96, 'amarelo', contorno=16)
        texto(ctx, rot, CX, 1130, 64, 'branco', contorno=12)
    elif m == 'ciclo':
        q = clamp((t + .3) / max(1.2, dur * .8)); so = v.get('so')
        for i, (n, c, seg) in enumerate((('FECHADA', 'ciano', [(.0, .22), (.42, .64), (.84, 1.0)]), ('ABERTA', 'vermelho', [(0, .46), (.49, 1.0)]))):
            y = 500 + i * 330
            if so and i == 1:
                continue
            texto(ctx, n, 110, y, 84, c, ancora='esquerda', contorno=16); ctx.rectangle(110, y + 65, 860, 110); preencher(ctx, '#121A3E', lw=9)
            for a, b in seg:
                if q > a:
                    ctx.rectangle(116 + 848 * a, y + 71, 848 * (min(b, q) - a), 98); preencher(ctx, c, lw=0)
            ctx.rectangle(110 + 860 * q - 5, y + 52, 10, 136); preencher(ctx, 'branco', lw=4)
        texto(ctx, 'MOTOR LIGADO = COLORIDO', CX, 760 if so else 1085, 52, 'branco', contorno=10); texto(ctx, 'desenho ilustrativo', CX, 1190 if not so else 830, 42, 'branco', contorno=8)
        if so:
            on = any(a <= q <= b for a, b in ((.0, .22), (.42, .64), (.84, 1.0))); tr = 4 * math.sin(t * 50) if on else 0; x = CX - 110 + tr
            ret_arredondado(ctx, x, 870, 220, 320, 20); preencher(ctx, '#DDE3EF', lw=11); ctx.move_to(x, 975); ctx.line_to(x + 220, 975); preencher(ctx, None, lw=9)
            for y in (905, 1000):
                ret_arredondado(ctx, x + 24, y, 16, 48, 8); preencher(ctx, 'cinza', lw=6)
            for i in range(0 if on else 3):
                f = (t * .6 + i / 3) % 1; texto(ctx, 'z', CX + 170 + 90 * f, 1000 - 150 * f, 60 + 40 * f, 'ciano', contorno=10)
            if on:
                texto(ctx, 'VRUM', CX + 260, 1040, 72, 'amarelo', contorno=14)
    elif m == 'estrago':
        for i, (n, c) in enumerate((('COMIDA ESQUENTA', 'ciano'), ('CONTA SOBE', 'amarelo'), ('COZINHA ESQUENTA', 'laranja'))):
            if t < .1 + i * .7:
                continue
            y = 480 + i * 270; e = pop(t - .1 - i * .7, .3); ctx.save(); ctx.translate(215, y + 20); ctx.scale(e, e)
            if i == 0:
                _comida(ctx, -125, 60, 130, True, t)
            elif i == 1:
                ctx.rectangle(-80, -95, 160, 190); preencher(ctx, 'branco', lw=9); [(ctx.rectangle(-55, -65 + j * 30, 110 - 30 * (j % 2), 10), preencher(ctx, 'cinza', lw=0)) for j in range(3)]; seta(ctx, 0, 80, 0, 10 - 12 * math.sin(t * 6), 'vermelho', lw=18)
            else:
                _termometro(ctx, 0, 60, 190, .3 + .6 * clamp((t - 1.5) / 1.2))
            ctx.restore(); texto(ctx, n, 370, y + 15, 76, c, ancora='esquerda', contorno=14, largura_max=620)
    elif m == 'aparelho':
        ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, '#33406B', lw=9); ret_arredondado(ctx, 200, 420, 680, 250, 26); preencher(ctx, '#EEF1F8', lw=12); ret_arredondado(ctx, 245, 590, 590, 48, 20); preencher(ctx, '#2A2F45', lw=8); ctx.arc(815, 480, 13, 0, 2 * math.pi); preencher(ctx, 'verde', lw=5)
        for i in range(6):
            f = (t * .9 + i * .29) % 1; x = 290 + i * 100; yy = 660 + 260 * f; ctx.move_to(x, yy); ctx.curve_to(x - 26, yy + 25, x + 26, yy + 55, x, yy + 80); preencher(ctx, None, lw=16, stroke=cor('ciano', math.sin(math.pi * f)))
        boneco(ctx, CX, 1190, 430, 'surpreso', None, t)
    elif m == 'ar':
        _ar(ctx, t, v.get('dentro'))
    _tela(ctx, v, t, y=290)
