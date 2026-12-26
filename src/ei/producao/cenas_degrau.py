"""Degrau diferente. Modos: sobe, dif, pe, qual, baixa, pct, piso, conta, faixa, iguais, trena. Escalas: dif e pe 20 px/cm; piso 14 px/cm; conta 13 px/cm; em sobe, qual, baixa, pct e trena a diferença é exagerada."""
import math

from . import W, H
from .desenho import boca, boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, olhos, pop, preencher, raiox_fundo, ret_arredondado, seta, set_cor, texto

CX = W / 2
MAD, CLARO = '#B9773E', '#E8AE6A'


def _escada(ctx, x0, y0, alts, G, vermelho=None, c=MAD, fim=None, lw=9):
    """Escada subindo para a direita, com base em (x0, y0). alts = altura de cada degrau em px; vermelho = índice (1..n) do degrau diferente."""
    ctx.move_to(x0, y0); y = y0
    for i, h in enumerate(alts):
        y -= h; ctx.line_to(x0 + i * G, y); ctx.line_to(x0 + (i + 1) * G, y)
    x1 = x0 + len(alts) * G if fim is None else fim
    ctx.line_to(x1, y); ctx.line_to(x1, y0); ctx.close_path(); preencher(ctx, c, lw=lw); y = y0
    for i, h in enumerate(alts):
        y -= h; ctx.rectangle(x0 + i * G - 8, y, (G if i < len(alts) - 1 else x1 - x0 - i * G) + 8, min(26, h * .3)); preencher(ctx, 'vermelho' if i + 1 == vermelho else CLARO, lw=lw * .7)


def _perna(ctx, x0, y0, x1, y1, lp, larg, c):
    """Coxa e canela de comprimento lp cada, joelho para a frente."""
    d = max(1.0, math.hypot(x1 - x0, y1 - y0)); k = math.sqrt(max(0, lp * lp - d * d / 4)); nx, ny = (y1 - y0) / d, -(x1 - x0) / d; xj, yj = (x0 + x1) / 2 + nx * k, (y0 + y1) / 2 + ny * k
    for l, cc in ((larg, None), (larg * .66, c)):
        ctx.move_to(x0, y0); ctx.line_to(xj, yj); ctx.line_to(x1, y1); preencher(ctx, None, lw=l, **({'stroke': cor(cc)} if cc else {}))


def _anda(ctx, p, s, x0, y0, alts, G, t, expr='feliz', queda=0.0, olha=False, corda=None):
    """Personagem de lado, no passo p (inteiro = os dois pés apoiados). queda 0..1: o pé da frente prende na quina e o corpo tomba."""
    alt = lambda i: y0 - sum(alts[:max(0, min(i, len(alts)))])
    xc = lambda i: x0 + (i - .5) * G
    n = math.floor(p); u = p - n; e = ease_in_out(u)
    xa, ya, xb, yb = xc(n - 1), alt(n - 1), xc(n + 1), alt(n + 1)
    fx, fy = xa + (xb - xa) * e, ya + (yb - ya) * ease_out_cubic(u * 1.35) - 14 * math.sin(math.pi * u)
    if queda > 0:      # ponta do pé encostada no espelho do degrau diferente
        fx, fy = x0 + n * G - .1 * s, alt(n + 1) + .1 * s
    m0, m1 = (alt(n - 1) + alt(n)) / 2, (alt(n) + alt(n + 1)) / 2; hx, hy = x0 + (n - 1 + u) * G, m0 + (m1 - m0) * u - .4 * s + 5 * math.sin(t * 9)
    hx += queda * .12 * s; hy -= queda * .05 * s
    for qx, qy, c in (((fx, fy, '#2B50C8'), (xc(n), alt(n), 'azul')) if n % 2 else ((xc(n), alt(n), '#2B50C8'), (fx, fy, 'azul'))):
        _perna(ctx, hx, hy, qx, qy - .05 * s, .27 * s, .085 * s, c)
        ret_arredondado(ctx, qx - .07 * s, qy - .075 * s, .19 * s, .075 * s, .035 * s); preencher(ctx, 'rosa', lw=6)
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(.06 + .75 * queda + .03 * queda * math.sin(t * 13)); lw = max(6, s * .022)
    if corda is not None:
        tx, ty = ctx.user_to_device(0, -.3 * s); ctx.restore(); dx, dy = ctx.device_to_user(tx, ty); ctx.move_to(dx, dy); ctx.line_to(dx + 10, corda); preencher(ctx, None, lw=14); ctx.move_to(dx, dy); ctx.line_to(dx + 10, corda); preencher(ctx, None, lw=7, stroke=cor('laranja'))
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(.06 + .75 * queda)
    b = (.5 + .5 * math.sin(math.pi * p)) if not queda else 1
    for k, cc in ((-1, '#2E9FD0'), (1, 'ciano')):      # braço de trás, tronco, braço da frente
        a = .9 * (b - .5) * k + 1.35 * queda + .25 * queda * math.sin(t * 15) * k; bx, by = .27 * s * math.sin(a), -.27 * s + .27 * s * math.cos(a)
        if k == 1:
            ret_arredondado(ctx, -.15 * s, -.33 * s, .3 * s, .37 * s, .11 * s); preencher(ctx, 'ciano', lw=lw)
            if corda is not None:
                for q in ((-.14, -.3, .14, -.02), (.14, -.3, -.14, -.02)):
                    ctx.move_to(q[0] * s, q[1] * s); ctx.line_to(q[2] * s, q[3] * s); preencher(ctx, None, lw=11, stroke=cor('laranja'))
        for l, c2 in ((.06, None), (.038, cc)):
            ctx.move_to(0, -.27 * s); ctx.line_to(bx, by); preencher(ctx, None, lw=l * s, **({'stroke': cor(c2)} if c2 else {}))
        ctx.arc(bx, by, .04 * s, 0, 2 * math.pi); preencher(ctx, 'pele', lw=lw * .8)
    ctx.arc(0, -.5 * s, .2 * s, 0, 2 * math.pi); preencher(ctx, 'pele', lw=lw); dy = .05 * s if olha else 0
    olhos(ctx, .05 * s, -.52 * s + dy, s, expr, t); boca(ctx, .07 * s, -.41 * s + dy * .6, s, expr, t); ctx.restore()
    return hx, hy - .5 * s


def _cota(ctx, x, y0, y1, c, lw=10):
    m = (y0 + y1) / 2; seta(ctx, x, m, x, y0, c, lw=lw); seta(ctx, x, m, x, y1, c, lw=lw)


def _tenis(ctx, x, y, ang):
    """Tênis com a ponta da sola em (x, y); 23 cm na escala de 20 px/cm."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.move_to(-190, -170); ctx.line_to(-420, -170); ctx.line_to(-470, -640); ctx.line_to(-200, -640); ctx.close_path(); preencher(ctx, 'azul', lw=12)
    ctx.move_to(-10, -16); ctx.curve_to(10, -110, -90, -120, -170, -150); ctx.line_to(-200, -215); ctx.line_to(-430, -215); ctx.line_to(-455, -16); ctx.close_path(); preencher(ctx, 'rosa', lw=12)
    for i in range(3):
        ctx.move_to(-150 - 34 * i, -128 - 18 * i); ctx.line_to(-190 - 34 * i, -88 - 12 * i); preencher(ctx, None, lw=11, stroke=cor('branco'))
    ret_arredondado(ctx, -462, -36, 462, 36, 16); preencher(ctx, 'branco', lw=10); ctx.restore()


QX, QY = 600, 830      # quina do degrau em close


def _trilha(x):
    return 1130 + (QY - 84 - 1130) * math.sin(math.pi / 2 * clamp((x - 170) / (QX - 170))) if x < QX else QY - 84 + 72 * (1 - math.cos(math.pi / 2 * clamp((x - QX) / 360)))


def degrau(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'sobe'); k = ease_out_cubic(t / .7); rx = m in ('pe', 'conta')
    raiox_fundo(ctx, W, H, t) if rx else fundo(ctx, W, H, 'noite1', '#1E5AA8' if m in ('sobe', 'trena', 'baixa') else 'roxo', t=t, bolinhas=m not in ('sobe', 'trena', 'baixa'))
    if m == 'sobe':
        n = v.get('n', 6); G = 900 / n; h = G * .625; torto = v.get('_torto', 0) if v.get('mostra') or v.get('tropeca') else 0
        alts = [h + (20 if i + 1 == torto else 0) - (20 if torto and i == torto else 0) for i in range(n)]; x0, y0, s = 130, 1200, v.get('tam', 400); ctx.save()
        if v.get('perto'):
            ctx.translate(0, 1200); ctx.scale(1.45, 1.45); ctx.translate(0, -1200)
        ctx.rectangle(-20, y0, W + 40, H); preencher(ctx, '#4A3560', lw=8); corda = 400 if v.get('cinto') else None
        if corda:
            ctx.rectangle(-20, corda - 14, W + 40, 28); preencher(ctx, 'cinza', lw=8)
        _escada(ctx, x0, y0, alts, G, torto, fim=W + 40)
        if v.get('tropeca'):
            p = min(v.get('_de', 1.0) + 2.6 * t, torto - 1 + .7); q = ease_out_cubic((v.get('_de', 1.0) + 2.6 * t - p) / .8); cx, cy = _anda(ctx, p, s, x0, y0, alts, G, t, 'surpreso', q, corda=corda)
            if q > 0:
                xq, yq = x0 + (torto - 1) * G, y0 - sum(alts[:torto])
                for i in range(7):
                    a = -math.pi * (.12 + .76 * i / 6); r = 44 + 30 * pop((t * 1.6) % 1, .6); ctx.move_to(xq + 28 * math.cos(a), yq + 28 * math.sin(a)); ctx.line_to(xq + r * math.cos(a), yq + r * math.sin(a)); preencher(ctx, None, lw=11, stroke=cor('amarelo'))
        else:
            p = min(v.get('_de', 0) + v.get('ritmo', 1.6) * t, v.get('_ate', n - 1)); cx, cy = _anda(ctx, p, s, x0, y0, alts, G, t, 'feliz', 0, v.get('olha'), corda)
            if v.get('olha'):
                i = min(n, math.floor(p) + 2); tx, ty = x0 + (i - .8) * G, y0 - sum(alts[:i])
                for j in range(1, 9):
                    f = ((j + t * 3) % 8 + .5) / 8.5; ctx.arc(cx + .13 * s + (tx - cx - .13 * s) * f, cy + .05 * s + (ty - cy - .05 * s) * f, 6, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=4)
            if v.get('assobia'):
                for j in range(3):
                    f = (t * .7 + j / 3) % 1; xx, yy = cx + .3 * s + 110 * f, cy - 150 * f + 14 * math.sin(t * 6 + j); ctx.arc(xx, yy, 15, 0, 2 * math.pi); preencher(ctx, 'verde', lw=5); ctx.move_to(xx + 13, yy); ctx.line_to(xx + 13, yy - 52); ctx.line_to(xx + 34, yy - 40); preencher(ctx, None, lw=8, stroke=cor('verde'))
        ctx.restore()
        if torto and v.get('seta'):
            xq, yq = x0 + (torto - .5) * G, y0 - sum(alts[:torto]); seta(ctx, xq, yq - 210 + 12 * math.sin(t * 7), xq, yq - 14, 'vermelho', lw=20)
            texto(ctx, v['seta'], xq + 20, yq - 275, 100, 'vermelho', contorno=16)
        if torto:
            texto(ctx, 'diferença exagerada no desenho', CX, 1246, 40, 'branco', contorno=9)
    elif m == 'dif':
        for x, dy, c in ((90, 0, 'verde'), (590, 20, 'vermelho')):      # 17,5 cm e 18,5 cm na escala de 20 px/cm
            y = 1080 - (350 + dy) * k; ctx.rectangle(x, y, 400, 1080 - y); preencher(ctx, MAD, lw=11); ctx.rectangle(x - 12, y, 424, 34); preencher(ctx, c, lw=9)
        ctx.set_dash([26, 18]); ctx.move_to(60, 730); ctx.line_to(1020, 730); preencher(ctx, None, lw=8, stroke=cor('branco')); ctx.set_dash([])
        if t > .5:
            texto(ctx, v['valor'], 790, 610, 130 * pop(t - .5, .35), 'vermelho', contorno=20); texto(ctx, 'normal', 290, 640, 80, 'verde', contorno=14)
        ctx.rectangle(-20, 1080, W + 40, 60); preencher(ctx, '#4A3560', lw=8); texto(ctx, 'tamanho proporcional', CX, 1190, 46, 'branco', contorno=10)
    elif m == 'pe':
        d = 20 if v.get('mais') else 0; y = QY - (d if v.get('fixo') else d * ease_out_cubic((t - .25) / .5))
        ctx.move_to(-20, QY + 350); ctx.line_to(QX, QY + 350); ctx.line_to(QX, y); ctx.line_to(W + 20, y); ctx.line_to(W + 20, H + 20); ctx.line_to(-20, H + 20); ctx.close_path(); preencher(ctx, '#0E4A6B', lw=12, stroke=cor('raiox_linha'))
        if d:
            ctx.rectangle(QX, y, W, QY - y); preencher(ctx, 'vermelho', lw=0); texto(ctx, '+1 cm', 850, QY + 75, 92, 'vermelho', contorno=16)
        x = 170 + (QX - 170) * ease_in_out(t / .9) if v.get('folga') else 170 + 780 * ease_in_out(clamp((t % 1.9) / 1.35))
        for i in range(27):
            xx = 170 + i * 30; ctx.arc(xx, _trilha(xx), 7, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=0)
        _tenis(ctx, x, _trilha(x) + 3 * math.sin(t * 8), .2 * (1 - clamp((x - QX) / 340)))
        if v.get('folga') and t > .8:
            seta(ctx, QX + 34, QY - 84 - 120, QX + 34, QY - 84, 'amarelo', lw=12); seta(ctx, QX + 34, y + 130, QX + 34, y + 4, 'amarelo', lw=12)
            texto(ctx, 'folga', 860, 575, 70, 'branco', contorno=12); texto(ctx, v['folga'], 860, 670, 120 * pop(t - .8, .35), 'amarelo', contorno=20, largura_max=330)
        if not d:
            texto(ctx, 'quina', 800, QY + 80, 66, 'branco', contorno=12)
    elif m == 'qual':
        for i in range(7):
            y, l = 1130 - i * 104, 800 - i * 62; ctx.rectangle(CX - l / 2, y - 78, l, 78); preencher(ctx, MAD, lw=9)
            ctx.move_to(CX - l / 2, y - 78); ctx.line_to(CX + l / 2, y - 78); ctx.line_to(CX + l / 2 - 31, y - 104); ctx.line_to(CX - l / 2 + 31, y - 104); ctx.close_path(); preencher(ctx, CLARO, lw=9)
            if t > .15 + i * .1:
                texto(ctx, '?', CX + 90 * math.sin(i * 2.4), y - 40, 84 * pop(t - .15 - i * .1, .3) * (1 + .12 * math.sin(t * 7 + i * 1.7)), 'amarelo', contorno=14)
        boneco(ctx, 190, 1210, 430, 'surpreso', None, t); boneco(ctx, 890, 1210, 430, 'desdem', None, t + 1, cor_corpo='rosa')
    elif m == 'baixa':
        ctx.rectangle(0, 1130, W, H); preencher(ctx, '#4A3560', lw=8)
        _escada(ctx, 40, 1130, [66 * max(.02, k)] * 10, 50, c='#7D86A8'); dd = 34 * abs(math.sin(t * 4)); _escada(ctx, 640, 1130, [88, 88 + dd, 88 - dd], 125, 2)
        texto(ctx, 'ALTA', 200, 560, 90, 'branco', contorno=16); texto(ctx, 'BAIXINHA', 810, 660, 80, 'vermelho', contorno=16); texto(ctx, 'E TORTA', 810, 750, 80, 'vermelho', contorno=16)
        texto(ctx, 'diferença exagerada no desenho', CX, 1190, 40, 'branco', contorno=9)
    elif m == 'pct':
        for i in range(10):
            x, y = 90 + (i % 5) * 186, 820 + (i // 5) * 260; q = ease_out_cubic((t - .35 - .13 * i) / .3) if i < 6 else 0; dd = 26 * q; ruim = q > .3
            _escada(ctx, x, y, [44, 44 + dd, 44 - dd, 44], 38, 2 if ruim else None, c='#8E3B4E' if ruim else '#3FA34D', lw=6)
        texto(ctx, v['valor'], CX, 480, 200 * pop(t - .1, .4), 'vermelho', contorno=26); texto(ctx, 'das escadas, com degraus desiguais', CX, 1165, 54, 'branco', contorno=12)
    elif m == 'piso':
        q = 1 if v.get('fixo') else 0; d = 28 * q; y0 = 1080; xe = 420 if q else -470 + 890 * ease_out_cubic((t - .35) / .8)
        ctx.move_to(-20, y0); ctx.line_to(420, y0); ctx.line_to(420, y0 - 245); ctx.line_to(812, y0 - 245); ctx.line_to(812, y0 - 490); ctx.line_to(W + 20, y0 - 490); ctx.line_to(W + 20, H + 20); ctx.line_to(-20, H + 20); ctx.close_path(); preencher(ctx, MAD, lw=11)
        ctx.rectangle(405, y0 - 245, 407, 26); preencher(ctx, CLARO, lw=8); ctx.rectangle(797, y0 - 490, 320, 26); preencher(ctx, CLARO, lw=8); ctx.rectangle(-20 if q else xe - 460, y0 - 28, (440 if q else 460), 28); preencher(ctx, 'ciano', lw=8); texto(ctx, 'piso novo', 200, y0 + 60, 66, 'ciano', contorno=12); texto(ctx, v['novo'], 200, y0 + 140, 80, 'ciano', contorno=14)
        if q:
            _cota(ctx, 372, y0 - d, y0 - 245, 'vermelho', 12); texto(ctx, v['um'], 190, y0 - 150, 88 * (1 + .06 * math.sin(t * 7)), 'vermelho', contorno=16, largura_max=300); _cota(ctx, 764, y0 - 245, y0 - 490, 'verde', 12); texto(ctx, v['dois'], 590, y0 - 370, 88, 'verde', contorno=16, largura_max=290)
        else:
            texto(ctx, 'primeiro degrau', 740, y0 - 170, 58, 'branco', contorno=12)
    elif m == 'conta':
        P = [(170, 1130), (170, 902), (534, 902), (534, 675), (898, 675)]; ctx.move_to(*P[0])
        for q in P[1:] + [(1100, 675), (1100, 1130)]:
            ctx.line_to(*q)
        ctx.close_path(); preencher(ctx, '#0E4A6B', lw=0)
        for i, (a, b, c) in enumerate(((0, 1, 'amarelo'), (2, 3, 'amarelo'), (1, 2, 'ciano'))):
            f = ease_out_cubic((t - .15 - .35 * i) / .35)
            if f > 0:
                (x1, y1), (x2, y2) = P[a], P[b]; ctx.move_to(x1, y1); ctx.line_to(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f); preencher(ctx, None, lw=26, stroke=cor(c))
        a, b = v.get('a', 'altura'), v.get('b', 'onde pisa'); texto(ctx, a, 344, 1015, 78, 'amarelo', contorno=14, largura_max=280); texto(ctx, a, 710, 790, 78, 'amarelo', contorno=14, largura_max=280); texto(ctx, b, 352, 830, 78, 'ciano', contorno=14, largura_max=320)
        texto(ctx, '2 × ALTURA + PISADA', CX, 420, 78, 'branco', contorno=14)
        if v.get('soma') and t > .9:
            texto(ctx, v['soma'], CX, 550, 116 * pop(t - .9, .35), 'verde', contorno=18)
    elif m == 'faixa':
        X = lambda cm: 100 + (cm - 60) * 110
        ctx.rectangle(X(60) - 30, 640, 8 * 110 + 60, 130); preencher(ctx, 'amarelo', lw=11); ctx.rectangle(X(63), 640, 220 * k + .1, 130); preencher(ctx, 'verde', lw=9)
        for i in range(9):
            ctx.move_to(X(60 + i), 640); ctx.line_to(X(60 + i), 690); preencher(ctx, None, lw=8)
        texto(ctx, v['lo'], X(63) - 40, 830, 74, 'verde', contorno=14); texto(ctx, v['hi'], X(65) + 40, 830, 74, 'verde', contorno=14); yy = 610 - 90 * abs(math.cos(min(t, 1.2) * 4)) * (1 - clamp(t / 1.2)); seta(ctx, X(63), yy - 130, X(63), yy, 'branco', lw=22); texto(ctx, 'a nossa', X(63), yy - 175, 66, 'branco', contorno=12)
        ctx.rectangle(-20, 1230, W + 40, H); preencher(ctx, '#4A3560', lw=8); _anda(ctx, .8 + 1.15 * t, 330, 0, 1230, [], 175, t)
    elif m == 'iguais':
        _escada(ctx, 90, 1200, [106] * 6, 150, fim=W + 40)
        for i in range(6):
            q = pop(t - .15 - .16 * i, .3) if t > .15 + .16 * i else 0
            if q:
                x, y = 90 + i * 150, 1200 - i * 106; ctx.rectangle(x - 9, y - 106, 24, 106); preencher(ctx, 'verde', lw=6); texto(ctx, '=', x + 78, y - 38, 96 * q, 'verde', contorno=16)
    elif m == 'trena':
        G, h = 235, 150; torto = 3; alts = [h, h, h + 34, h - 34]; _escada(ctx, 110, 1200, alts, G, torto if t > 1.35 else None, fim=W + 40); ctx.rectangle(-20, 1200, W + 40, H); preencher(ctx, '#4A3560', lw=8)
        i = min(2, int(t / .6)); x, y = 110 + i * G - 66, 1200 - sum(alts[:i]); q = ease_out_cubic((t - i * .6) / .3); a = alts[i] * q
        ctx.rectangle(x - 2, y - a - 40, 34, a + 6); preencher(ctx, 'amarelo', lw=8)
        for j in range(1, int(a / 18)):
            ctx.move_to(x, y - j * 18 - 34); ctx.line_to(x + (18 if j % 2 else 26), y - j * 18 - 34); preencher(ctx, None, lw=4)
        ret_arredondado(ctx, x - 64, y - 74, 100, 74, 18); preencher(ctx, 'laranja', lw=9)
        for j in range(i + (1 if t > i * .6 + .35 else 0)):
            ruim = j == 2; texto(ctx, 'OPA!' if ruim else 'ok', 110 + j * G + (118 if ruim else 80), 1200 - sum(alts[:j + 1]) - 60, (110 if ruim else 76) * (1 + (.06 * math.sin(t * 8) if ruim else 0)), 'vermelho' if ruim else 'verde', contorno=16)
        texto(ctx, 'diferença exagerada no desenho', CX, 1246, 40, 'branco', contorno=9)
    _tela(ctx, v, t, y=290)
