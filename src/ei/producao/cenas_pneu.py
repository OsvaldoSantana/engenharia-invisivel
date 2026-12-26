"""Riscos (sulcos) do pneu. Modos: roda, pegada, chuva, faixa, moeda, litros, garrafas, sulcos, corte, lado, esquia, veloc, twi, longe. Moeda e lâmina: 70 px por mm; o resto sem escala. Água = ciano, borracha no chão = verde."""
import math
import random

from . import W, H
from .desenho import clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
BOR, BOR2, SUL, ASF = '#3A3E52', '#565C76', '#14162A', '#5C6176'
RX = (-.27, 0, .27)              # sulcos que dão a volta no pneu, em fração da largura


def _pneu(ctx, x, y, w, h, giro=0.0, liso=False, molhado=False):
    """Pneu visto de frente: a banda de rodagem virada pra gente. (x, y) = chão no meio."""
    ctx.save(); ret_arredondado(ctx, x - w / 2, y - h, w, h, w * .2); preencher(ctx, BOR, lw=14); ret_arredondado(ctx, x - w / 2 + 6, y - h + 6, w - 12, h - 12, w * .18); ctx.clip()
    for sx in (-1, 1):
        ctx.rectangle(x + sx * w * .47 - w * .05, y - h, w * .1, h); preencher(ctx, '#2A2D3E', lw=0)
    if not liso:
        for q in RX:
            ctx.rectangle(x + q * w - w * .032, y - h, w * .064, h); preencher(ctx, cor('ciano') if molhado else SUL, lw=0)
        for i in range(-1, 9):      # riscos atravessados: descem girando
            u = ((i / 8 + giro) % 1.125) - .06; yy = y - h / 2 - h * .5 * math.cos(math.pi * clamp(u)) ; g = 18 * abs(math.sin(math.pi * clamp(u))) + 3
            for a, b in ((-.44, -.27), (-.27, 0), (0, .27), (.27, .44)):
                s = -1 if a < -.01 else 1; ctx.move_to(x + a * w, yy - s * w * .03); ctx.line_to(x + b * w, yy + s * w * .03); preencher(ctx, None, lw=g, stroke=cor('ciano') if molhado else cor(SUL))
    else:
        for i in range(-1, 5):      # só um brilho, pra ver que gira
            u = (i / 4 + giro) % 1.25; ctx.rectangle(x - w * .36, y - h / 2 - h * .5 * math.cos(math.pi * clamp(u)), w * .72, 9); preencher(ctx, cor(BOR2, .8), lw=0)
    ctx.restore()


def _roda(ctx, x, y, r, giro=0.0, liso=False):
    """Roda de lado; (x, y) = centro."""
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, BOR, lw=11)
    if not liso:
        for i in range(24):
            a = giro + i * math.pi / 12; ctx.move_to(x + r * math.cos(a), y + r * math.sin(a)); ctx.line_to(x + r * .9 * math.cos(a), y + r * .9 * math.sin(a)); preencher(ctx, None, lw=r * .05, stroke=cor(SUL))
    ctx.arc(x, y, r * .62, 0, 2 * math.pi); preencher(ctx, 'cinza', lw=8)
    for i in range(5):
        a = giro + i * 2 * math.pi / 5; ctx.arc(x + r * .38 * math.cos(a), y + r * .38 * math.sin(a), r * .13, 0, 2 * math.pi); preencher(ctx, '#4A4F66', lw=5)
    ctx.arc(x, y, r * .1, 0, 2 * math.pi); preencher(ctx, '#4A4F66', lw=5)


def _carro(ctx, x, y, s, t=0.0, c='vermelho', gira=9.0):
    """Carro de lado, andando pra direita. (x, y) = chão no meio; s = comprimento."""
    ctx.move_to(x - .5 * s, y - .09 * s); ctx.line_to(x - .5 * s, y - .26 * s); ctx.curve_to(x - .47 * s, y - .31 * s, x - .38 * s, y - .31 * s, x - .32 * s, y - .31 * s)
    ctx.line_to(x - .2 * s, y - .46 * s); ctx.line_to(x + .12 * s, y - .46 * s); ctx.line_to(x + .27 * s, y - .3 * s); ctx.line_to(x + .47 * s, y - .25 * s); ctx.line_to(x + .5 * s, y - .09 * s); ctx.close_path(); preencher(ctx, c, lw=9)
    for a, b, d, e in ((-.25, -.17, -.05, -.05), (-.02, -.02, .1, .2)):
        ctx.move_to(x + a * s, y - .3 * s); ctx.line_to(x + b * s, y - .42 * s); ctx.line_to(x + d * s, y - .42 * s); ctx.line_to(x + e * s, y - .3 * s); ctx.close_path(); preencher(ctx, '#BFE9FF', lw=6)
    for d in (-.3, .3):
        _roda(ctx, x + d * s, y - .095 * s, .095 * s, t * gira)


def _chuva(ctx, t, n=60, y1=1180):
    rnd = random.Random(5)
    for _ in range(n):
        x, v0 = rnd.uniform(0, W + 200), rnd.uniform(.9, 1.4); y = (rnd.uniform(0, y1) + t * 1500 * v0) % y1; ctx.move_to(x - y * .08, y); ctx.line_to(x - y * .08 - 5, y + 54); preencher(ctx, None, lw=6, stroke=cor('ciano', .6))


def _pista(ctx, y, molhada=True, t=0.0):
    ctx.rectangle(-20, y, W + 40, H); preencher(ctx, ASF, lw=9)
    for i in range(-1, 6):      # a faixa pintada corre pra trás
        ctx.rectangle(i * 260 - (t * 620) % 260, y + 96, 140, 20); preencher(ctx, 'branco', lw=0)
    if molhada:
        ctx.rectangle(-20, y - 14, W + 40, 26); preencher(ctx, cor('ciano', .85), lw=0)


def _respingo(ctx, x, y, s, t, lado):
    for i in range(9):
        u = (t * 1.9 + i / 9) % 1; ctx.arc(x + lado * s * u * (.5 + .08 * i), y - s * (1.5 + .1 * (i % 4)) * u * (1 - u) * 1.6, 17 * (1 - u) + 5, 0, 2 * math.pi); preencher(ctx, cor('ciano', 1 - .6 * u), lw=5)


def _pegada(ctx, x, y, w, h, liso, k=1.0, agua=0.0, t=0.0):
    """Marca de borracha no chão, vista por baixo de um piso de vidro. Verde = encosta. O carro anda pra cima."""
    ret_arredondado(ctx, x - w / 2, y - h / 2, w, h, w * .22); preencher(ctx, cor('ciano') if agua else SUL, lw=10)
    ctx.save(); ret_arredondado(ctx, x - w / 2 + 5, y - h / 2 + 5, w - 10, h - 10, w * .2); ctx.clip()
    if liso:
        ctx.rectangle(x - w / 2, y - h / 2, w, h * k); preencher(ctx, 'verde', lw=0)
    else:
        xs = (-.5, -.29, -.02, .25, .5); n = 5
        for i in range(4):
            a, b = xs[i] * w + w * .025, xs[i + 1] * w - w * .025
            for j in range(n):
                y0 = y - h / 2 + h * j / n + h * .02; sk = (w * .05) * (1 if i < 2 else -1)
                ctx.move_to(x + a, y0 + sk * .5); ctx.line_to(x + b, y0 - sk * .5); ctx.line_to(x + b, y0 + h / n - h * .04 - sk * .5); ctx.line_to(x + a, y0 + h / n - h * .04 + sk * .5); ctx.close_path(); preencher(ctx, cor('verde', k), lw=0)
    ctx.restore(); ret_arredondado(ctx, x - w / 2, y - h / 2, w, h, w * .22); preencher(ctx, None, lw=10)


def _garrafa(ctx, x, y, h, nivel):
    """Garrafa de dois litros, sem rótulo; (x, y) = base."""
    w = h * .34
    def forma():
        ctx.move_to(x - w / 2, y); ctx.line_to(x - w / 2, y - h * .62); ctx.curve_to(x - w / 2, y - h * .8, x - w * .17, y - h * .8, x - w * .17, y - h * .92); ctx.line_to(x + w * .17, y - h * .92)
        ctx.curve_to(x + w * .17, y - h * .8, x + w / 2, y - h * .8, x + w / 2, y - h * .62); ctx.line_to(x + w / 2, y); ctx.close_path()
    forma(); preencher(ctx, (1, 1, 1, .16), lw=0); ctx.save(); forma(); ctx.clip(); ctx.rectangle(x - w, y - h * .9 * nivel, 2 * w, h); preencher(ctx, 'ciano', lw=0); ctx.restore(); forma(); preencher(ctx, None, lw=9)
    ctx.rectangle(x - w * .22, y - h, w * .44, h * .085); preencher(ctx, 'vermelho', lw=7)


def pneu(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'roda'); k = ease_out_cubic(clamp(t / .8)); raio = m in ('sulcos', 'lado')
    if raio:
        raiox_fundo(ctx, W, H, t)
    else:
        c2 = '#C9702B' if v.get('seco') else {'chuva': '#2B4C7E', 'esquia': '#2B4C7E', 'longe': '#2B4C7E', 'roda': '#1E5AA8'}.get(m, 'roxo'); fundo(ctx, W, H, 'noite1', c2, t=t, bolinhas=m not in ('chuva', 'esquia', 'longe', 'roda'))
    if m == 'roda':      # a banda de rodagem girando, bem na cara
        seco, liso = v.get('seco'), v.get('liso'); q = 7 * math.sin(t * 17)
        if not seco:
            _chuva(ctx, t)
        _pista(ctx, 1080, False, t); ctx.rectangle(CX - 700, 1170, 1400, 0)
        if not seco:
            ctx.rectangle(-20, 1062, W + 40, 60); preencher(ctx, cor('ciano', .85), lw=7)
        _pneu(ctx, CX, 1100 + q * .3, 430 * (.92 + .08 * k), 690, t * .75, liso)
        if not seco:
            for s_ in (-1, 1):
                _respingo(ctx, CX + s_ * 230, 1080, 330, t, s_)
        else:
            for s_ in (-1, 1):
                for i in range(3):
                    x = CX + s_ * (300 + i * 60); y = 560 + i * 90 + 30 * math.sin(t * 9 + i); ctx.move_to(x, y); ctx.line_to(x, y + 200); preencher(ctx, None, lw=12, stroke=cor('amarelo', .8 - .2 * i))
    elif m == 'pegada':
        for x, liso, nome in ((290, False, 'COM RISCO'), (790, True, 'LISO')):
            _pegada(ctx, x, 770, 330, 520, liso, ease_in_out(clamp((t - .1) / .8))); texto(ctx, nome, x, 1090, 70, 'branco', contorno=14)
        texto(ctx, 'o que encosta no chão', CX, 450, 62, 'verde', contorno=13)
    elif m == 'chuva':
        for i, (x, y) in enumerate(((200, 330), (520, 270), (860, 330))):
            for dx, r in ((-90, 70), (0, 100), (90, 70)):
                ctx.arc(x + dx + 10 * math.sin(t + i), y, r, 0, 2 * math.pi); preencher(ctx, '#5B6B8C', lw=0)
        _chuva(ctx, t, 90); _pista(ctx, 1080, True, t); x = CX + 60 + 30 * math.sin(t * 2)
        for d in (0, .3, .6):
            _respingo(ctx, x - 230, 1080, 330, t + d, -1)
        _carro(ctx, x, 1086 + 3 * math.sin(t * 20), 620, t)
    elif m == 'faixa':      # o pneu deixa uma faixa: largura
        _pista(ctx, 1000, False, 0); w = 470; q = 7 * math.sin(t * 15)
        ctx.move_to(CX - w / 2, 1010); ctx.line_to(CX + w / 2, 1010); ctx.line_to(CX + w / 2 + 130, 1185); ctx.line_to(CX - w / 2 - 130, 1185); ctx.close_path(); preencher(ctx, 'ciano', lw=8)
        _pneu(ctx, CX, 1020 + q * .3, w, 440, t * .6); y = 510
        for s_ in (-1, 1):
            seta(ctx, CX, y, CX + s_ * w / 2 * max(k, .2), y, 'amarelo', lw=16)
            ctx.move_to(CX + s_ * w / 2, y - 40); ctx.line_to(CX + s_ * w / 2, y + 60); preencher(ctx, None, lw=8, stroke=cor('amarelo'))
        texto(ctx, v['valor'], CX, 410, 120 * pop(t - .3, .35) if t > .3 else 1, 'amarelo', contorno=18)
    elif m == 'moeda':      # lado a lado, deitada na pista, na mesma escala
        y, mm = 960, 70; ctx.rectangle(-20, y, W + 40, H); preencher(ctx, ASF, lw=10); rnd = random.Random(2)
        for _ in range(60):
            ctx.arc(rnd.uniform(0, W), rnd.uniform(y + 26, 1250), rnd.uniform(4, 11), 0, 2 * math.pi); preencher(ctx, cor('#8D93A8', .7), lw=0)
        alt = 2 * mm * k; ctx.rectangle(-20, y - alt, 540, alt); preencher(ctx, 'ciano', lw=10)
        for i in range(4):
            u = (t * .5 + i / 4) % 1; ctx.move_to(40 + i * 120 + 40 * u, y - alt * .55); ctx.rel_line_to(56, 0); preencher(ctx, None, lw=8, stroke=(1, 1, 1, .5))
        d = (1 - ease_out_cubic(clamp((t - .4) / .5))) * -520; ret_arredondado(ctx, 610, y - 1.95 * mm + d, 640, 1.95 * mm, 16); preencher(ctx, 'amarelo', lw=10)
        for i in range(14):
            ctx.move_to(650 + i * 34, y - 1.95 * mm + 22 + d); ctx.rel_line_to(0, 1.95 * mm - 44); preencher(ctx, None, lw=8, stroke=cor('#B98A12'))
        texto(ctx, 'água', 270, y - 215, 80, 'ciano', contorno=15); texto(ctx, 'moeda', 815, y - 215, 80, 'amarelo', contorno=15); texto(ctx, 'vista de lado, bem de perto', CX, 1100, 56, 'branco', contorno=12)
    elif m == 'garrafas':
        q = clamp((t % 1.6) / 1.0) * v['_n']      # enche tudo em 1 s, depois repete
        for i in range(4):
            _garrafa(ctx, 165 + i * 250, 1110, 560, clamp(q - i))
        ctx.rectangle(40, 1112, W - 80, 26); preencher(ctx, '#C98B4E', lw=8)
        if v.get('rotulo'):
            texto(ctx, v['rotulo'], CX, 470, 64, 'branco', contorno=13)
    elif m == 'litros':      # de cima da pista: a água que está na frente do pneu
        _pista(ctx, 1000, False, t); ctx.rectangle(400, 935, W, 65); preencher(ctx, 'ciano', lw=9); _roda(ctx, 330, 790, 212, t * 9); _respingo(ctx, 480, 940, 330, t, 1); _respingo(ctx, 520, 940, 230, t + .3, 1)
        texto(ctx, v['valor'], 740, 500, 150 * pop(t - .3, .35) if t > .3 else 1, 'ciano', contorno=22, largura_max=520); texto(ctx, v['rotulo'], 740, 625, 72, 'branco', contorno=13); texto(ctx, v['vel'], 740, 370, 84, 'amarelo', contorno=15)
    elif m == 'sulcos':      # por baixo, num piso de vidro
        x, y, w, h = CX, 740, 470, 700; _pegada(ctx, x, y, w, h, False, .9, 1, t)
        for i, q in enumerate((-.29, -.02, .25)):      # corre pra trás pelos sulcos
            for j in range(4):
                u = (t * 1.1 + j / 4 + i * .13) % 1; yy = y - h / 2 + h * u; ctx.arc(x + q * w, yy, 15, 0, 2 * math.pi); preencher(ctx, 'branco', lw=5)
            seta(ctx, x + q * w, y + h / 2 + 6, x + q * w, y + h / 2 + 90, 'ciano', lw=20)
        for s_ in (-1, 1):
            for j in range(3):
                d = 14 * math.sin(t * 8 + j); seta(ctx, x + s_ * (w / 2 - 20), y - 190 + j * 190, x + s_ * (w / 2 + 120 + d), y - 160 + j * 190, 'ciano', lw=20)
        texto(ctx, 'FRENTE', 165, 420, 60, 'branco', contorno=12); seta(ctx, 165, 560, 165, 462, 'branco', lw=14)
    elif m == 'corte':      # de frente, cortado: borracha, sulco, água, asfalto
        car = v.get('careca'); y = 960; g = ease_in_out(clamp((t - .2) / .8)); alt = 60; sob = alt * g if car else 0
        ctx.rectangle(-20, y, W + 40, H); preencher(ctx, ASF, lw=10); ctx.rectangle(-20, y - alt, W + 40, alt); preencher(ctx, 'ciano', lw=0)
        if car:
            ctx.rectangle(150, 560 - sob, 780, y - 560); preencher(ctx, BOR, lw=12)
            ctx.rectangle(-20, y - alt * g, W + 40, alt * g); preencher(ctx, 'ciano', lw=0) if g > .02 else ctx.new_path()
            for i in range(5):
                q = 8 * math.sin(t * 7 + i); xx = 230 + i * 155; seta(ctx, xx, y - 6, xx, y - alt - 70 + q, 'ciano', lw=16)
            texto(ctx, 'SEM SAÍDA', CX, 1070, 88, 'ciano', contorno=16)
        else:
            ctx.rectangle(150, 560, 780, 190); preencher(ctx, BOR, lw=12)
            for i in range(4):
                a = 150 + i * 205; ctx.rectangle(a, 740, 165, y - 740); preencher(ctx, BOR, lw=12); ctx.rectangle(a + 6, 700, 153, 60); preencher(ctx, BOR, lw=0)
                ctx.rectangle(a, y - 12, 165, 18); preencher(ctx, cor('verde', .5 + .5 * abs(math.sin(t * 5))), lw=0)
                if i < 3:
                    q = 70 + 100 * g + 6 * math.sin(t * 9 + i); ctx.rectangle(a + 171, y - q, 28, q); preencher(ctx, 'ciano', lw=0)
            texto(ctx, 'ENCOSTOU', CX, 1070, 88, 'verde', contorno=16); texto(ctx, 'água no sulco', 540, 500, 62, 'ciano', contorno=13); seta(ctx, 540, 540, 540, 790, 'ciano', lw=14)
    elif m == 'lado':      # a cunha de água levanta o pneu careca
        s = ease_in_out(clamp((t - .4) / 1.0)); r = 250; y = 1040; alt = 58; cy = y - r - 4 - alt * s; ctx.rectangle(-20, y, W + 40, H); preencher(ctx, ASF, lw=9, stroke=cor('raiox_linha'))
        ctx.move_to(W + 20, y); ctx.line_to(W + 20, y - alt); ctx.line_to(800, y - alt); ctx.curve_to(720, y - alt - 20, 690, y - alt - 110, 620, y - 60 - 40 * s); ctx.line_to(420, y - alt * s - 1); ctx.line_to(-20, y - alt * .45 * s - 1); ctx.line_to(-20, y); ctx.close_path(); preencher(ctx, cor('ciano', .8), lw=0)
        _roda(ctx, 430, cy, r, t * 7, True)
        for i, x in enumerate((470, 560, 645)):
            q = 10 * math.sin(t * 7 + i); y0 = y - 12 - 14 * i; seta(ctx, x, y0, x, y0 - 150 - q, 'amarelo', lw=20)      # a água empurra o pneu
        seta(ctx, 760, 560, 930, 560, 'branco', lw=16); texto(ctx, 'o carro vai', 830, 500, 56, 'branco', contorno=12); texto(ctx, 'ÁGUA', 890, 880, 76, 'ciano', contorno=14)
    elif m == 'esquia':
        ctx.rectangle(-20, 1000, W + 40, H); preencher(ctx, '#2F80ED', lw=9)
        for j in range(4):      # ondinhas passando
            for i in range(-1, 6):
                ctx.arc(i * 240 - (t * 700 + j * 90) % 240 + 60, 1050 + j * 46, 34, math.pi * 1.1, math.pi * 1.9); preencher(ctx, None, lw=7, stroke=(1, 1, 1, .55)); ctx.new_path()
        _chuva(ctx, t, 50, 1000); a = .07 * math.sin(t * 4.2); ctx.save(); ctx.translate(CX + 60 * math.sin(t * 2.1), 960 + 10 * math.sin(t * 5)); ctx.rotate(a); _carro(ctx, 0, 0, 640, 0)
        for d in (-.3, .3):
            x = d * 640; ctx.move_to(x - 150, 22); ctx.line_to(x + 110, 22); ctx.curve_to(x + 150, 22, x + 165, 4, x + 172, -26); preencher(ctx, None, lw=34); ctx.move_to(x - 150, 22); ctx.line_to(x + 110, 22); ctx.curve_to(x + 150, 22, x + 165, 4, x + 172, -26); preencher(ctx, None, lw=18, stroke=cor('amarelo'))
        ctx.restore()
        for s_ in (-1, 1):
            _respingo(ctx, CX - 260, 1000, 260, t + .4 * s_, -1)
    elif m == 'veloc':
        for x, vel, lit, h, c in ((290, v['valores'][0], v['valores'][1], 460, 'laranja'), (790, v['valores'][2], v['valores'][3], 230, 'amarelo')):
            ret_arredondado(ctx, x - 150, 1130 - 500, 300, 500, 24); preencher(ctx, (1, 1, 1, .12), lw=10); hh = h * ease_in_out(clamp(t / 1.0)); ctx.rectangle(x - 143, 1123 - hh, 286, hh); preencher(ctx, 'ciano', lw=0)
            for i in range(4):
                ctx.arc(x - 100 + i * 66, 1123 - hh + 4 * math.sin(t * 7 + i), 20, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=0)
            texto(ctx, vel, x, 560, 78, c, contorno=15, largura_max=400); texto(ctx, lit, x, 1123 - h * .5, 92, 'branco', contorno=15, largura_max=270)
        texto(ctx, 'água por segundo', CX, 1200, 54, 'ciano', contorno=12)
    elif m == 'twi':      # o sulco de perto; a borracha gasta até encostar no calombo
        g = (0 if not v.get('gasta') else ease_in_out(clamp((t - .5) / max(1.0, dur * .5)))); fun = 1010; cal = 110; topo = fun - 420 + (420 - cal) * g
        if v.get('valor'):
            topo = fun - cal
        for a, b in ((-20, 290), (790, W + 20)):
            ctx.rectangle(a, topo, b - a, 1180 - topo); preencher(ctx, BOR, lw=12)
        ctx.rectangle(-20, fun, W + 40, 180); preencher(ctx, BOR, lw=0); ctx.move_to(290, fun); ctx.line_to(790, fun); preencher(ctx, None, lw=12)
        if v.get('gasta'):
            ctx.move_to(420, fun); ctx.line_to(445, fun - cal); ctx.line_to(635, fun - cal); ctx.line_to(660, fun); ctx.close_path(); preencher(ctx, 'amarelo', lw=12); ctx.set_dash([20, 14]); ctx.move_to(60, fun - cal); ctx.line_to(1020, fun - cal); preencher(ctx, None, lw=7, stroke=cor('amarelo')); ctx.set_dash([])
            texto(ctx, 'calombo', CX, fun + 80, 70, 'amarelo', contorno=14)
            if g > .97:
                texto(ctx, 'TROCA!', CX, 640, 130, 'vermelho', contorno=20)
        else:
            d = (1 - ease_out_cubic(clamp((t - .3) / .7))) * -330; e = 1.95 * 70; ret_arredondado(ctx, 400, fun - 8 - e + d, 370, e, 14); preencher(ctx, 'amarelo', lw=10)      # deitada no sulco, passa um pouco da borda
            for i in range(9):
                ctx.move_to(432 + i * 38, fun - 8 - e + 24 + d); ctx.rel_line_to(0, e - 48); preencher(ctx, None, lw=8, stroke=cor('#B98A12'))
            for a, b in ((fun - 55, fun - 4), (fun - 55, fun - cal)):
                seta(ctx, 345, a, 345, b, 'ciano', lw=12)
            if t > .8:
                texto(ctx, v['valor'], 345, 790, 110 * pop(t - .8, .3), 'ciano', contorno=17); texto(ctx, 'moeda', 720, 800, 70 * pop(t - .8, .3), 'amarelo', contorno=14)
            texto(ctx, 'sulco no limite, bem de perto', CX, fun + 90, 58, 'branco', contorno=13)
    elif m == 'longe':
        _chuva(ctx, t, 80); _pista(ctx, 1080, True, t * .35); u = ease_in_out(clamp(t / 1.2)); xa, xb = 230 - 40 * u, 800 + 70 * u; _carro(ctx, xa, 1084, 330, t, 'verde', 4); _carro(ctx, xb, 1084, 330, t, 'azul', 4)
        for d in (-1, 1):
            m_ = (xa + xb) / 2; seta(ctx, m_, 850, m_ + d * ((xb - xa) / 2 - 175), 850, 'amarelo', lw=20)
        texto(ctx, 'DISTÂNCIA', CX, 760, 84, 'amarelo', contorno=16); ctx.new_path()
    _tela(ctx, v, t, y=290)
