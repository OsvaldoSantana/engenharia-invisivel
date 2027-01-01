"""Pedra no trilho (lastro). Modos: roda, trem, contato, moeda, carros, atola, divide, mil, conta, camada, cone, solta, trava, bolinha, lado, chuva, barro. Vista de lado: cerca de 6,6 px por cm; 'mil' na proporção real."""
import math
import random

from . import W, H
from .desenho import CONTORNO, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, set_cor, seta
from .desenho import texto as _texto

CX = W / 2
TONS = ('#A9AFC4', '#C3C8D8', '#8F96AE', '#B4A999')
TERRA, ACO, MADEIRA = '#7A5230', '#8D94AB', '#8A5A3B'


def texto(ctx, s, x, y, tam, *a, **k):
    if tam >= 5:      # antes de surgir, o texto não deixa um pontinho de contorno na tela
        _texto(ctx, s, x, y, tam, *a, **k)


def _pedra(ctx, x, y, r, s=0, c=None, lw=4, giro=0.0, borda=None):
    """Brita: polígono de quinas vivas, sempre igual para a mesma semente."""
    rnd = random.Random(s); n = rnd.choice((5, 6, 6, 7)); a0 = rnd.uniform(0, 6.28) + giro
    for i in range(n):
        a = a0 + (i + rnd.uniform(-.25, .25)) * 2 * math.pi / n; q = r * rnd.uniform(.8, 1.18)
        (ctx.line_to if i else ctx.move_to)(x + q * math.cos(a), y + q * math.sin(a))
    ctx.close_path(); preencher(ctx, c or TONS[s % 4], lw=lw, stroke=borda or CONTORNO)


def _leito(ctx, x0, y0, x1, y1, r=24, dx=0.0, c=None, base='#5D6379', lw=4, pula=None):
    """Camada de brita no retângulo; dx rola as pedras junto com a via."""
    ctx.save(); ctx.rectangle(x0, y0 - r, x1 - x0, y1 - y0 + r); ctx.clip()
    if base:
        ctx.rectangle(x0, y0, x1 - x0, y1 - y0); set_cor(ctx, base); ctx.fill()
    p = r * 1.62; j = 0; y = y0 + r * .55
    while y < y1 + r:
        i0 = math.floor((x0 - dx) / p) - 1
        for i in range(i0, i0 + int((x1 - x0) / p) + 4):
            s = i * 7919 + j * 104729; rnd = random.Random(s)
            _pedra(ctx, i * p + dx + (p / 2 if j % 2 else 0) + rnd.uniform(-.2, .2) * r, y + rnd.uniform(-.18, .18) * r - (pula(i, j) if pula else 0), r * rnd.uniform(.86, 1.08), s, c, lw)
        y += p * .86; j += 1
    ctx.restore()


def _trilho(ctx, y, x0=-20, x1=W + 20, esp=112):
    """Trilho de lado: boleto, alma e patim; y = topo."""
    ctx.rectangle(x0, y + 34, x1 - x0, esp - 56); preencher(ctx, '#6B7188', lw=8)
    ctx.rectangle(x0, y + esp - 24, x1 - x0, 24); preencher(ctx, ACO, lw=8)
    ctx.rectangle(x0, y, x1 - x0, 38); preencher(ctx, '#C9CEDD', lw=8)


def _dormentes(ctx, y, dx=0.0, passo=360, w=152, h=112, destaque=None, afunda=None):
    i0 = math.floor(-dx / passo) - 1
    for i in range(i0, i0 + int(W / passo) + 4):
        x = i * passo + dx; ctx.rectangle(x - w / 2, y + (afunda(x) if afunda else 0), w, h); preencher(ctx, destaque if destaque and abs(x - CX) < 20 else MADEIRA, lw=9)


def _roda(ctx, x, y, r, ang):
    """Roda de trem de lado; (x, y) = ponto de contato."""
    cy = y - r
    ctx.arc(x, cy, r * 1.07, 0, 2 * math.pi); preencher(ctx, '#5C637B', lw=10)
    ctx.arc(x, cy, r, 0, 2 * math.pi); preencher(ctx, '#AEB5C9', lw=8); ctx.arc(x, cy, r * .8, 0, 2 * math.pi); preencher(ctx, '#7F87A0', lw=8)
    for k in range(5):
        a = ang + k * 2 * math.pi / 5; ctx.arc(x + r * .53 * math.cos(a), cy + r * .53 * math.sin(a), r * .12, 0, 2 * math.pi); preencher(ctx, '#3D4358', lw=6)
    ctx.arc(x, cy, r * .24, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=8)


def _ceu(ctx, t):
    fundo(ctx, W, H, '#1E5AA8', '#5FB4F0', t=t, bolinhas=False)
    for i in range(3):
        x = (i * 460 + 120 - t * 26) % 1400 - 160; y = 420 + 90 * (i % 2)
        for d, r in ((-60, 38), (0, 56), (62, 40)):
            ctx.arc(x + d, y, r, 0, 2 * math.pi); set_cor(ctx, (1, 1, 1, .5)); ctx.fill()


def _carro(ctx, x, y, w, c):
    """Carrinho de lado; (x, y) = centro do chão."""
    h = w * .4; ctx.move_to(x - w * .3, y - h * .52); ctx.line_to(x - w * .16, y - h); ctx.line_to(x + w * .15, y - h); ctx.line_to(x + w * .32, y - h * .52); ctx.close_path(); preencher(ctx, '#CDEBFF', lw=5)
    ret_arredondado(ctx, x - w / 2, y - h * .6, w, h * .44, 8); preencher(ctx, c, lw=5)
    for d in (-.28, .28):
        ctx.arc(x + d * w, y - h * .16, h * .17, 0, 2 * math.pi); preencher(ctx, '#2A2F42', lw=4)


def _corte(ctx, t, cor_leito=None, base='#5D6379', y=640, pula=None):
    """Corte da via visto pela frente: dormente comprido, dois trilhos, lastro com ombro e chão."""
    ctx.rectangle(0, 1080, W, H); preencher(ctx, TERRA, lw=9)
    ctx.move_to(130, y + 6); ctx.line_to(950, y + 6); ctx.line_to(1060, 1080); ctx.line_to(20, 1080); ctx.close_path(); set_cor(ctx, base); ctx.fill_preserve(); ctx.save(); ctx.clip()
    _leito(ctx, 0, y + 10, W, 1090, 30, c=cor_leito, base=None, pula=pula); ctx.restore()


def _via_frente(ctx, y=640, dy=0.0):
    ret_arredondado(ctx, 200, y + dy, 680, 92, 10); preencher(ctx, MADEIRA, lw=10)
    for x in (340, 740):
        ctx.rectangle(x - 44, y - 18 + dy, 88, 20); preencher(ctx, ACO, lw=7); ctx.rectangle(x - 11, y - 72 + dy, 22, 56); preencher(ctx, '#6B7188', lw=7); ret_arredondado(ctx, x - 30, y - 102 + dy, 60, 36, 10); preencher(ctx, '#C9CEDD', lw=7)


def brita(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'roda'); k = ease_out_cubic(t / .7); yt = 760      # topo do trilho
    if m in ('divide', 'cone', 'trava', 'conta'):
        raiox_fundo(ctx, W, H, t)
    elif m in ('roda', 'trem', 'atola', 'camada', 'chuva', 'barro', 'solta', 'bolinha'):
        _ceu(ctx, t)
        if m == 'chuva':
            fundo(ctx, W, H, '#22304F', '#4A6A94', t=t, bolinhas=False)
    else:
        fundo(ctx, W, H, 'noite1', 'roxo' if m != 'carros' else '#1E5AA8', t=t)
    if m == 'roda':      # câmera acompanha a roda; a via passa por baixo
        dx = -t * 420; ctx.rectangle(0, 1130, W, H); preencher(ctx, TERRA, lw=0); _leito(ctx, 0, yt + 118, W, 1150, 27, dx); _dormentes(ctx, yt + 112, dx % 360 - 360); _leito(ctx, 0, yt + 206, W, 1150, 27, dx, base=None); _trilho(ctx, yt)
        for i in range(3):      # emendas mostram a velocidade
            x = (dx + i * 540) % 1620 - 200; ctx.rectangle(x, yt + 2, 8, 34); set_cor(ctx, 'raiox1'); ctx.fill()
        tr = 5 * math.sin(t * 26); _roda(ctx, 330, yt + tr * .4, 210, t * 420 / 210); _roda(ctx, 900, yt - tr * .4, 210, t * 420 / 210 + .6)
        ctx.rectangle(-20, 385 + tr, W + 40, 90); preencher(ctx, 'vermelho', lw=10)
        if v.get('final'):
            for x in (300, 780):
                seta(ctx, x, yt + 470 - 16 * math.sin(t * 6), x, yt + 330 - 16 * math.sin(t * 6), 'amarelo', lw=30)
    elif m == 'trem':
        x0 = 900 - 640 * ease_out_cubic(t / 1.4) - t * 14; ctx.save(); ctx.translate(CX, 852); ctx.scale(1.3, 1.3); ctx.translate(-CX, -852); ctx.rectangle(0, 1010, W, H); preencher(ctx, '#3A9A4A', lw=0)
        ctx.move_to(-20, 860); ctx.line_to(W + 20, 860); ctx.line_to(W + 20, 1090); ctx.line_to(-20, 1090); ctx.close_path(); preencher(ctx, '#5D6379', lw=8); _leito(ctx, 0, 872, W, 1090, 19)
        for i in range(12):
            ctx.rectangle(i * 96 + 6, 852, 52, 30); preencher(ctx, MADEIRA, lw=5)
        ctx.rectangle(-20, 832, W + 40, 20); preencher(ctx, '#C9CEDD', lw=6)
        for i in range(5):
            x = x0 + i * 330 - (0 if i else 20); c = 'laranja' if i == 0 else '#8B5CF6' if i % 2 else 'verde_escuro'
            for d in (50, 110, 200, 260):
                ctx.arc(x + d, 806, 25, 0, 2 * math.pi); preencher(ctx, '#3D4358', lw=6)
            if i == 0:
                ctx.move_to(x, 780); ctx.line_to(x, 700); ctx.line_to(x + 40, 610); ctx.line_to(x + 310, 610); ctx.line_to(x + 310, 780); ctx.close_path(); preencher(ctx, c, lw=9); ctx.rectangle(x + 56, 636, 70, 56); preencher(ctx, '#CDEBFF', lw=7)
            else:
                ctx.move_to(x, 650); ctx.line_to(x + 310, 650); ctx.line_to(x + 290, 780); ctx.line_to(x + 20, 780); ctx.close_path(); preencher(ctx, c, lw=9)
        ctx.restore()
        for i in range(3):
            seta(ctx, 230 + i * 310, 1210 - 12 * math.sin(t * 6 + i), 230 + i * 310, 1110 - 12 * math.sin(t * 6 + i), 'amarelo', lw=20)
        _tela(ctx, {'tela': v.get('rotulo', '')}, t, y=360)
    elif m == 'contato':      # perto: a curva da roda encosta no trilho quase num ponto
        z = 1 + .12 * k; ctx.save(); ctx.translate(CX, 800); ctx.scale(z, z); ctx.translate(-CX, -800)
        ctx.rectangle(-60, 800, W + 120, 200); preencher(ctx, '#C9CEDD', lw=12); ctx.rectangle(-60, 1000, W + 120, 400); preencher(ctx, '#6B7188', lw=12)
        ctx.arc(CX, 800 - 1500, 1500, 0, 2 * math.pi); preencher(ctx, '#AEB5C9', lw=12); ctx.arc(CX, 800 - 1500, 1330, 0, 2 * math.pi); preencher(ctx, '#7F87A0', lw=10)
        for i in range(-6, 14):      # marcas no aro mostram a roda girando
            a = math.pi / 2 - i * .1 + (t * .22) % .1 + .35; ctx.move_to(CX + 1345 * math.cos(a), -700 + 1345 * math.sin(a)); ctx.line_to(CX + 1395 * math.cos(a), -700 + 1395 * math.sin(a)); preencher(ctx, None, lw=12, stroke=cor('#7F87A0'))
        ctx.restore()
        p = 1 + .25 * math.sin(t * 8); ctx.save(); ctx.translate(CX, 800); ctx.scale(1, .34); ctx.arc(0, 0, 95 * p, 0, 2 * math.pi); ctx.restore(); preencher(ctx, 'amarelo', lw=9)
        seta(ctx, CX + 260, 1100, CX + 60, 870, 'amarelo', lw=22); texto(ctx, 'SÓ AQUI', 790, 1150, 84, 'amarelo', contorno=16); texto(ctx, 'RODA', 190, 560, 74, 'branco', contorno=14); texto(ctx, 'TRILHO', 210, 930, 74, 'branco', contorno=14)
    elif m == 'moeda':      # topo do trilho visto de cima e, fora dele, a moeda na mesma escala
        ctx.rectangle(-60, 380, 600, 640); preencher(ctx, '#C9CEDD', lw=12); ctx.rectangle(20, 386, 440, 628); set_cor(ctx, (1, 1, 1, .35)); ctx.fill(); e = 1.15; q = (t * 1.4) % 1
        for z, al in ((1 + .5 * q, 1 - q), (1, 0)):
            ctx.save(); ctx.translate(240, 700); ctx.scale(z, z * 1.18); ctx.arc(0, 0, 63 * e, 0, 2 * math.pi); ctx.restore(); preencher(ctx, None if al else 'amarelo', lw=7 if al else 9, stroke=cor('laranja', al) if al else CONTORNO)
        ctx.save(); ctx.translate(800, 700); z = pop(t - .15) if t > .15 else .001; ctx.scale(z, z); ctx.arc(0, 0, 67 * e, 0, 2 * math.pi); preencher(ctx, '#D98B3A', lw=9); ctx.arc(0, 0, 52 * e, 0, 2 * math.pi); preencher(ctx, None, lw=5); texto(ctx, '¢', 0, -2, 84, '#5A2E0C', contorno=0); ctx.restore()
        texto(ctx, 'O CONTATO', 260, 880, 72, 'amarelo', contorno=14, largura_max=430); texto(ctx, 'topo do trilho', 255, 445, 50, 'branco', contorno=11); texto(ctx, 'UMA MOEDINHA', 800, 880, 72, 'laranja', contorno=14, largura_max=440); texto(ctx, 'TAMANHO PARECIDO', CX, 290, 92, 'branco', contorno=17)
    elif m == 'carros':
        n, cx = v.get('n', 16), 680; ctx.rectangle(0, 1150, W, H); preencher(ctx, '#4A3560', lw=9); ret_arredondado(ctx, cx - 42, 1132, 84, 18, 6); preencher(ctx, '#D98B3A', lw=7)
        ctx.save(); ctx.translate(cx, 1132); ctx.rotate(.018 * math.sin(t * 2.6)); ret_arredondado(ctx, -250, -20, 500, 20, 8); preencher(ctx, 'cinza', lw=7)      # bandeja equilibrada na moeda
        for i in range(n):
            q = clamp((t - (i // 2) * .13) / .22)
            if q > 0:
                _carro(ctx, -122 + 244 * (i % 2), -22 - (i // 2) * 93 - 420 * (1 - q) ** 2, 226, ('vermelho', 'ciano', 'amarelo', 'verde', 'rosa', 'laranja')[(i * 2 + i // 2) % 6])
        ctx.restore()
        if t > .5:
            texto(ctx, v.get('valor', ''), 205, 640, 130 * pop(t - .5), 'amarelo', contorno=18, largura_max=370); texto(ctx, v.get('rotulo', ''), 205, 740, 54, 'branco', contorno=12, largura_max=350)
        texto(ctx, 'moedinha', 300, 1200, 60, 'laranja', contorno=12); seta(ctx, 450, 1196, 628, 1148, 'laranja', lw=14)
    elif m == 'atola':
        d = 190 * ease_out_cubic(clamp((t - .15) / 1.2)); _roda(ctx, CX, 860 + d, 270, .5 + d / 270); ctx.move_to(-20, 860)
        ctx.line_to(CX - 300, 860); ctx.curve_to(CX - 250, 860 - d * .42, CX - 230, 860 - d * .2, CX - 215, 862)
        a = math.acos(clamp((290 - d) / 290, -1, 1)); a = min(a, 1.25)
        for i in range(21):
            q = -a + 2 * a * i / 20; ctx.line_to(CX + 290 * math.sin(q), 860 + d - 290 + 290 * math.cos(q) + 6)
        ctx.line_to(CX + 215, 862); ctx.curve_to(CX + 230, 860 - d * .2, CX + 250, 860 - d * .42, CX + 300, 860); ctx.line_to(W + 20, 860); ctx.line_to(W + 20, H); ctx.line_to(-20, H); ctx.close_path(); preencher(ctx, TERRA, lw=11)
        for i in range(8):
            rnd = random.Random(i); ctx.arc(rnd.uniform(60, 1020), rnd.uniform(1130, 1240), rnd.uniform(6, 14), 0, 2 * math.pi); set_cor(ctx, '#5A3A1E'); ctx.fill()
    elif m == 'divide':
        y = 700; xs = [CX + (i - 2) * 205 for i in range(5)]; fl = lambda x: 26 * k * math.exp(-((x - CX) / 260) ** 2)
        ctx.save(); z = 1 + .45 * ease_in_out(t / .8) if v.get('foco') else 1; ctx.translate(CX, 830 - 250 * (z - 1)); ctx.scale(z, z); ctx.translate(-CX, -830)      # 'foco' chega perto do dormente do meio
        _leito(ctx, 0, y + 100, W, 1130, 27, c='#1D5A78', base='#0C3A55', lw=3); ctx.rectangle(0, 1130, W, H); preencher(ctx, '#0A2C40', lw=6, stroke=cor('raiox_linha'))
        for i, x in enumerate(xs):
            ctx.rectangle(x - 48, y + 92 + fl(x), 96, 74); preencher(ctx, ('amarelo' if i == 2 else MADEIRA) if v.get('foco') else 'laranja', lw=7)
        for esp, dy, c in ((92, 0, '#6B7188'), (30, 0, '#C9CEDD')):      # trilho levemente fletido (exagerado)
            ctx.move_to(-20, y)
            for x in range(-20, W + 40, 20):
                ctx.line_to(x, y + fl(x))
            for x in range(W + 20, -40, -20):
                ctx.line_to(x, y + esp + fl(x))
            ctx.close_path(); preencher(ctx, c, lw=7)
        r = 118; _roda(ctx, CX, y + fl(CX), r, .4)
        for i, (x, f) in enumerate(zip(xs, (.09, .16, .5, .16, .09))):      # setas proporcionais: só a do meio tem valor na fonte
            q = ease_out_cubic(clamp((t - .35 - .12 * abs(i - 2)) / .6))
            if q > .05:
                seta(ctx, x, y + 178 + fl(x), x, y + 178 + fl(x) + 62 + 420 * f * q, 'amarelo' if i == 2 else 'ciano', lw=12 + 24 * f)
        ctx.restore()
        if v.get('foco'):
            texto(ctx, v['foco'], 810, 1120, 110 * pop(t - .3) if t > .3 else 1, 'amarelo', contorno=16)
        else:
            texto(ctx, 'dormentes', 810, 1190, 76, 'laranja', contorno=14)
    elif m == 'mil':      # meia base de dormente de madeira (130 x 23 cm) e manchas de contato de 1,8 cm, tudo na mesma escala
        e = 7.2; x0, y0 = CX - 65 * e, 690; ctx.rectangle(x0, y0, 130 * e, 23 * e); preencher(ctx, MADEIRA, lw=12); nx, ny = 72, 16; px, py = 130 * e / nx, 23 * e / ny; n = int(nx * ny * ease_in_out(clamp((t - .3) / max(.9, dur * .5))))
        for i in range(n):
            a, b = i // ny, i % ny; ctx.new_sub_path(); ctx.arc(x0 + (a + .5) * px, y0 + (b + .5) * py, 5.2, 0, 2 * math.pi)
        set_cor(ctx, 'amarelo'); ctx.fill()
        texto(ctx, 'embaixo do dormente, sob um trilho', CX, y0 - 60, 48, 'branco', contorno=10, largura_max=900); texto(ctx, 'o contato da roda', 370, 1010, 60, 'amarelo', ancora='esquerda', contorno=12); ctx.arc(310, 1010, 6.5, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=3); ctx.arc(310, 1010, 30 + 6 * math.sin(t * 6), 0, 2 * math.pi); preencher(ctx, None, lw=6, stroke=cor('amarelo'))
    elif m == 'conta':      # mesmo quadradinho de 1 cm² nos dois lados
        if not v.get('lado_b'):      # um centímetro quadrado, bem de perto
            q = ease_out_cubic(t / .5); s = 5 * math.sin(t * 22) * max(0, 1 - t); ctx.rectangle(CX - 150 + s, 830, 300, 300); preencher(ctx, 'cinza', lw=14); texto(ctx, '1 cm²', CX + s, 985, 84, 'noite1', contorno=0)
            ctx.save(); ctx.rectangle(0, 400, W, 500); ctx.clip(); dy = -440 * (1 - q); seta(ctx, CX, 460 + dy, CX, 822 + dy + 5 * math.sin(t * 9), 'vermelho', lw=150); ctx.restore(); texto(ctx, v.get('lado_a', ''), CX, 640, 104 * (q if q > .8 else 0), 'branco', contorno=18)
            return _tela(ctx, v, t, y=290)
        ctx.save(); ctx.translate(CX, 745); ctx.scale(1.25, 1.25); ctx.translate(-CX, -790)
        for x, a, c, lb, w, L in ((320, v.get('lado_a', ''), 'vermelho', 'NO TRILHO', 74, 330), (760, v.get('lado_b', ''), 'verde', 'NAS PEDRAS', 12, 120)):
            if not a:
                continue
            texto(ctx, lb, x, 430, 62, 'branco', contorno=12, largura_max=350); q = pop(t - (0 if c == 'vermelho' else .4)) if t > (0 if c == 'vermelho' else .4) else .001
            seta(ctx, x, 905 - L, x, 905 + 6 * math.sin(t * 9), c, lw=w); ctx.rectangle(x - 60, 915, 120, 120); preencher(ctx, 'cinza', lw=10); texto(ctx, '1 cm²', x, 975, 40, 'noite1', contorno=0)
            texto(ctx, a, x, 1120, 100 * q, c, contorno=18, largura_max=360)
        ctx.restore()
    elif m == 'camada':      # a brita chega em volta do dormente
        ctx.save(); ctx.translate(CX, 1000); ctx.scale(1.3, 1.3); ctx.translate(-CX, -1000); ctx.rectangle(0, 1090, W, H); preencher(ctx, TERRA, lw=9); cai = lambda i, j: 900 * (1 - ease_out_cubic(clamp((t - .05 * (6 - j if j < 6 else 0) - .02 * (i % 7)) / .7)))
        _leito(ctx, 0, yt + 118, W, 1100, 34, base=None if t < .9 else '#5D6379', pula=cai); _dormentes(ctx, yt + 112, CX - 360, 360); _trilho(ctx, yt); ctx.restore()
        texto(ctx, 'LASTRO', CX, 1195, 110 * pop(t - .8) if t > .8 else 1, 'amarelo', contorno=18); seta(ctx, CX + 290, 1200, CX + 370, 1085, 'amarelo', lw=18)
    elif m == 'cone':
        y = 480; ctx.rectangle(-20, 816, W + 40, 190); preencher(ctx, '#4A5A3C', lw=6, stroke=cor('raiox_linha')); _leito(ctx, 0, y + 30, W, 820, 30, c='#1D5A78', base='#0C3A55', lw=3); ctx.move_to(-20, 820); ctx.line_to(W + 20, 820); preencher(ctx, None, lw=7, stroke=cor('raiox_linha')); ctx.rectangle(0, 1000, W, H); preencher(ctx, '#5A3A1E', lw=8, stroke=cor('raiox_linha'))
        q = ease_in_out(clamp((t - .2) / 1.1)); yb = y + 116 + (1000 - y - 116) * q; ab = 110 + 180 * q; ctx.move_to(CX - 110, y + 116); ctx.line_to(CX + 110, y + 116); ctx.line_to(CX + ab, yb); ctx.line_to(CX - ab, yb); ctx.close_path(); preencher(ctx, cor('amarelo', .38), lw=8, stroke=cor('amarelo'))
        ctx.rectangle(CX - 110, y, 220, 116); preencher(ctx, MADEIRA, lw=10); seta(ctx, CX, y - 130, CX, y - 6, 'vermelho', lw=46)
        for i in range(3):
            seta(ctx, CX + (i - 1) * 70, y + 130, CX + (i - 1) * 70, y + 218, 'vermelho', lw=22)
        if q > .9:
            for i in range(7):
                seta(ctx, CX + (i - 3) * 84, 935, CX + (i - 3) * 84, 996 + 4 * math.sin(t * 8), 'verde', lw=10)
        texto(ctx, 'dormente', 850, y - 40, 56, 'branco', contorno=12); texto(ctx, 'PEDRA', 150, 720, 64, 'ciano', contorno=13); texto(ctx, 'OUTRA', 124, 854, 50, 'branco', contorno=12); texto(ctx, 'CAMADA', 124, 910, 50, 'branco', contorno=12); texto(ctx, 'CHÃO', CX, 1075, 72, 'branco', contorno=14); texto(ctx, v.get('valor', ''), CX, 1185, 76, 'verde', contorno=16, largura_max=940)
    elif m == 'solta':
        ctx.rectangle(0, 1120, W, H); preencher(ctx, TERRA, lw=0); _leito(ctx, 0, 800, W, 1130, 54, lw=6)
        for i, (x, a, f) in enumerate(((300, 210, 0), (560, 330, .35), (800, 240, .7))):
            q = ((t + f + .25) / 1.25) % 1; _pedra(ctx, x + 50 * (q - .5), 800 - a * 4 * q * (1 - q), 62, i + 3, lw=8, giro=t * 3)
    elif m == 'trava':
        ctx.save(); ctx.rectangle(-20, 400, W + 40, 780); ctx.clip(); ctx.rectangle(-20, 440, W + 40, 740); set_cor(ctx, '#0C3A55'); ctx.fill(); u = 200
        for j in range(5):      # o empurrão passa de pedra em pedra pelo contato (contorno aceso)
            for i in range(-1, 7):
                z = i * 7919 + j * 104729 + 5; rnd = random.Random(z); q = max(0, math.sin(t * 4.2 - (i if j < 2 else 5 - i) * .8)) ** 2; e = 7 * q * (1 if j < 2 else -1)
                _pedra(ctx, i * u + (u / 2 if j % 2 else 0) + rnd.uniform(-10, 10) + e, 505 + j * 165 + rnd.uniform(-10, 10), 126, z, ('#2A86A8', '#3597BC', '#236F90')[(i + j) % 3], 8 + 10 * q, borda=tuple(m0 + (m1 - m0) * q for m0, m1 in zip(CONTORNO, cor('amarelo'))))
        ctx.restore()
        for j, d in ((0, 1), (1, -1)):
            seta(ctx, CX - d * 440, 560 + j * 420, CX - d * (250 - 12 * math.sin(t * 6)), 560 + j * 420, 'vermelho', lw=26)
    elif m == 'bolinha':
        s = 260 * ease_in_out(clamp((t - .3) / 1.2)); ctx.rectangle(0, 1120, W, H); preencher(ctx, TERRA, lw=9)
        for j in range(4):
            for i in range(-2, 13):
                x = i * 100 + (50 if j % 2 else 0) + s * (1.15 - j * .3); y = 1070 - j * 86
                ctx.arc(x, y, 49, 0, 2 * math.pi); preencher(ctx, ('#8FD3F5', '#B6E3FA')[(i + j) % 2], lw=7); a = x / 49; ctx.arc(x + 24 * math.cos(a), y + 24 * math.sin(a), 9, 0, 2 * math.pi); set_cor(ctx, 'azul'); ctx.fill()
        ctx.save(); ctx.translate(300 + s * 1.25, 762); ctx.rotate(.05 * math.sin(t * 5)); ctx.rectangle(-150, -130, 300, 130); preencher(ctx, MADEIRA, lw=10); ctx.rectangle(-40, -160, 80, 30); preencher(ctx, ACO, lw=7); ctx.rectangle(-12, -225, 24, 68); preencher(ctx, '#6B7188', lw=7); ret_arredondado(ctx, -36, -262, 72, 42, 10); preencher(ctx, '#C9CEDD', lw=8); ctx.restore()
        seta(ctx, 60 + s, 522, 250 + s * 1.25, 522, 'vermelho', lw=30)
    elif m == 'lado':      # planta: a roda empurra o trilho, a pedra devolve no lado e na ponta do dormente
        _leito(ctx, 0, 330, W, 1130, 30); e = 7 * math.sin(t * 7); R = 1500; ctx.save(); ctx.rectangle(-20, 318, W + 40, 824); ctx.clip(); ctx.translate(530 - R, 730)
        def no_raio(a, f):      # via em curva: cada peça gira com o raio
            ctx.save(); ctx.rotate(a / R); f(); ctx.restore()
        for y in (-288, -96, 96, 288):
            no_raio(y, lambda: (ctx.rectangle(R - 300 + e, -48, 600, 96), preencher(ctx, MADEIRA, lw=9)))
        for x in (-180, 180):
            ctx.new_path(); ctx.arc(e, 0, R + x, -.6, .6); preencher(ctx, None, lw=56); ctx.new_path(); ctx.arc(e, 0, R + x, -.6, .6); preencher(ctx, None, lw=40, stroke=cor('#C9CEDD'))
        for y in (-192, 0, 192):
            no_raio(y, lambda: seta(ctx, R - 40 + e, 0, R - 40 + 188 * k + e, 0, 'vermelho', lw=28))
        for y in (-288, -96, 96, 288):
            no_raio(y, lambda: seta(ctx, R + 480, 0, R + 480 - 170 * k + e, 0, 'verde', lw=26))
        ctx.restore()
        texto(ctx, 'O TREM EMPURRA', 330, 260, 58, 'vermelho', contorno=12, largura_max=500); texto(ctx, 'A PEDRA SEGURA', 760, 1190, 58, 'verde', contorno=12)
    elif m in ('chuva', 'barro'):
        b = m == 'barro'; q = ease_out_cubic(t / .9); _corte(ctx, t, base='#5D6379' if not b else '#6B4423')
        if b:      # os vãos cheios de barro, e o dormente afunda um pouco
            ctx.save(); ctx.move_to(130, 646); ctx.line_to(950, 646); ctx.line_to(1060, 1080); ctx.line_to(20, 1080); ctx.close_path(); ctx.clip(); set_cor(ctx, cor('#6B4423', .72)); ctx.rectangle(0, 1080 - 440 * q, W, 440 * q); ctx.fill(); ctx.restore()
            for i in range(6):
                z = (t * .8 + i / 6) % 1; ctx.arc(160 + i * 150, 690 - 24 * z, 8 + 14 * z, 0, 2 * math.pi); preencher(ctx, '#8A5A2B', lw=4)
            ctx.save(); ctx.translate(540, 686); ctx.rotate(.07 * q + .012 * math.sin(t * 7)); ctx.translate(-540, -686); _via_frente(ctx, 640, 26 * q); ctx.restore()
        else:
            _via_frente(ctx, 640)
            for i in range(26):      # chuva no ar
                rnd = random.Random(i); x = rnd.uniform(20, 1060); y = 300 + ((rnd.uniform(0, 340) + t * 760) % 330); ctx.move_to(x, y); ctx.line_to(x - 6, y + 34); preencher(ctx, None, lw=7, stroke=cor('ciano'))
            for i in range(16):      # gotas descendo pelos vãos e saindo pelos lados
                rnd = random.Random(i + 60); u = (rnd.random() + t * .55) % 1; x0 = rnd.uniform(170, 910); la = -1 if x0 < CX else 1
                x, y = (x0 + 22 * math.sin(u * 22), 700 + 520 * u) if u < .7 else (x0 + 22 * math.sin(15.4) + la * (u - .7) / .3 * (560 - abs(x0 - CX)), 1064 + 26 * (u - .7) / .3); ctx.arc(x, y, 13, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=5)
            for s in (-1, 1):
                seta(ctx, CX + s * 300, 1052, CX + s * (490 + 14 * math.sin(t * 6)), 1052, 'ciano', lw=26)
    _tela(ctx, v, t, y=290)
