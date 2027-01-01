"""Linha de alta tensão. Modos: torre, passaro, caminho, fio, cidade, entrega, corrente, calor, chuveiros, tomada, pratos, desce, poste, pipa. Sem escala, menos em chuveiros (um ponto = um chuveiro)."""
import math

from . import W, H
from .desenho import chama, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, predio, preencher, raiox_fundo, ret_arredondado, seta, set_cor, texto

CX = W / 2
ACO, FIO, CHAO = '#9AA3BD', '#C9D0E3', '#2F6B45'


def _linha(ctx, pts, lw=9, c=None):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    preencher(ctx, None, lw=lw, **({'stroke': cor(c)} if c else {}))


def _isolador(ctx, x, y, n, passo, r):
    """Cadeia pendurada de n discos; devolve a ponta de baixo."""
    _linha(ctx, [(x, y), (x, y + n * passo + 8)], max(4, r * .3))
    for i in range(n):
        ctx.save(); ctx.translate(x, y + (i + .7) * passo); ctx.scale(1, .34); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#7FD8E8', lw=max(3, r * .16))
    return y + n * passo + 8


def _torre(ctx, x, y, s, n=9, lw=9, fios=True):
    """Torre treliçada de frente; (x, y) = base, s = altura. Devolve os três pontos onde o fio pende."""
    def L(a, b, k=1.0):
        for l, c in ((lw * 1.9 * k, None), (lw * k, ACO)):
            _linha(ctx, [(x + a[0] * s, y - a[1] * s), (x + b[0] * s, y - b[1] * s)], l, c)
    meia = lambda h: .2 - .16 * min(1, h / .62)
    for i in range(6):
        h0, h1 = i * .62 / 6, (i + 1) * .62 / 6; L((-meia(h0), h0), (meia(h1), h1), .6); L((meia(h0), h0), (-meia(h1), h1), .6)
    for k in (-1, 1):
        L((k * .2, 0), (k * .04, .62)); L((k * .04, .62), (k * .04, .9)); L((k * .04, .9), (0, 1))
    for i in range(3):
        L((-.04, .62 + i * .093), (.04, .713 + i * .093), .6); L((.04, .62 + i * .093), (-.04, .713 + i * .093), .6)
    out = []
    for k, h, b in ((-1, .68, .4), (1, .68, .4), (1, .86, .28)):
        L((0, h), (k * b, h)); L((0, h + .08), (k * b, h)); xx, yy = x + k * b * s, y - h * s; out.append((xx, _isolador(ctx, xx, yy, n, .115 * s / n, .021 * s)))
    return out


def _curva(p0, p1, barriga, n=24):
    return [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n + barriga * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]


def _pulsos(ctx, pts, t, n=4, r=11, c='amarelo', vel=.7):
    for j in range(n):
        f = (t * vel + j / n) % 1 * (len(pts) - 1); i = int(f); q = f - i; (a, b), (d, e) = pts[i], pts[min(i + 1, len(pts) - 1)]
        ctx.arc(a + (d - a) * q, b + (e - b) * q, r, 0, 2 * math.pi); preencher(ctx, c, lw=5)


def _raio(ctx, x0, y0, x1, y1, t, lw=12, c='amarelo'):
    k = int(t * 14); pts = [(x0, y0)]
    for i in range(1, 6):
        q = i / 6; d = 34 * math.sin(k * 2.3 + i * 4.1); pts.append((x0 + (x1 - x0) * q - (y1 - y0) / max(1, math.hypot(x1 - x0, y1 - y0)) * d, y0 + (y1 - y0) * q + (x1 - x0) / max(1, math.hypot(x1 - x0, y1 - y0)) * d))
    pts.append((x1, y1)); _linha(ctx, pts, lw + 9); _linha(ctx, pts, lw, c)


def _casa(ctx, x, y, s):
    ctx.rectangle(x - s / 2, y - .6 * s, s, .6 * s); preencher(ctx, 'laranja', lw=9); ctx.move_to(x - .62 * s, y - .6 * s); ctx.line_to(x, y - 1.05 * s); ctx.line_to(x + .62 * s, y - .6 * s); ctx.close_path(); preencher(ctx, '#B8433A', lw=9)
    ctx.rectangle(x - .36 * s, y - .46 * s, .26 * s, .22 * s); preencher(ctx, 'amarelo', lw=7); ctx.rectangle(x + .08 * s, y - .4 * s, .24 * s, .4 * s); preencher(ctx, '#7A4A2A', lw=7)


def _caminhao(ctx, x, y, s, caixas, t):
    """Caminhão indo para a direita; (x, y) = chão, no meio; caixas empilhadas na carroceria."""
    y += 2 * math.sin(t * 20 + x)
    for i in range(caixas):
        col, lin = i % 5, i // 5; ctx.rectangle(x - .5 * s + col * .125 * s, y - .29 * s - lin * .125 * s, .118 * s, .118 * s); preencher(ctx, 'amarelo', lw=max(3, s * .012))
    ctx.rectangle(x - .52 * s, y - .17 * s, .68 * s, .06 * s); preencher(ctx, 'cinza', lw=max(4, s * .015)); ret_arredondado(ctx, x + .19 * s, y - .38 * s, .27 * s, .29 * s, .05 * s); preencher(ctx, 'ciano', lw=max(4, s * .015))
    ctx.rectangle(x + .31 * s, y - .33 * s, .12 * s, .11 * s); preencher(ctx, 'branco', lw=max(3, s * .012))
    for dx in (-.36, -.02, .33):
        ctx.arc(x + dx * s, y - .06 * s, .065 * s, 0, 2 * math.pi); preencher(ctx, '#2A2A3A', lw=max(3, s * .012))


def _poste(ctx, x, y, s, t, cheio=True):
    """Poste de rua: fios da média tensão no alto, transformador e fios baixos."""
    for yy, n in ((.95, 3), (.6, 3)):
        for j in range(n):
            _linha(ctx, _curva((-30, y - (yy + .0 - j * .025) * s), (W + 30, y - (yy - j * .025) * s), 16 + 4 * j), 6, FIO)
    ctx.rectangle(x - .025 * s, y - s, .05 * s, s); preencher(ctx, '#A9A49A', lw=9); ctx.rectangle(x - .16 * s, y - .94 * s, .32 * s, .03 * s); preencher(ctx, '#7A5A3A', lw=7)
    if cheio:
        ret_arredondado(ctx, x + .035 * s, y - .85 * s, .17 * s, .2 * s, .03 * s); preencher(ctx, 'cinza', lw=10)
        for i in range(4):
            _linha(ctx, [(x + (.06 + i * .04) * s, y - .8 * s), (x + (.06 + i * .04) * s, y - .69 * s)], 6)
        for i in range(2):
            ret_arredondado(ctx, x + (.07 + i * .07) * s, y - .885 * s, .025 * s, .04 * s, 5); preencher(ctx, '#B8433A', lw=6)


def linha(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'torre'); k = ease_out_cubic(t / .7); ceu = m in ('torre', 'caminho', 'poste', 'pipa', 'entrega', 'cidade', 'passaro')
    if m in ('fio', 'pratos', 'calor'):
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, 'noite1', '#2C6FB8' if ceu else 'roxo', t=t, bolinhas=not ceu)
    if m == 'torre':
        ctx.rectangle(-20, 1190, W + 40, H); preencher(ctx, CHAO, lw=9); _torre(ctx, 760, 1190, 300, 5, 4); P = _torre(ctx, 470, 1190, 800, 14, 9)
        for i, (x, y) in enumerate(P):
            q = _curva((x, y), (-40 if i == 0 else W + 40, y + (250 if i == 0 else 130) + 4 * math.sin(t * 5 + i)), 70); _linha(ctx, q, 17); _linha(ctx, q, 9, FIO); _pulsos(ctx, q, t + i * .2, 3, 15, vel=1.1)
            ctx.arc(x, y, 20 + 8 * abs(math.sin(t * 9 + i)), 0, 2 * math.pi); set_cor(ctx, cor('amarelo', .55)); ctx.fill()
    elif m == 'passaro':
        q = _curva((-40, 860), (W + 40, 860), 60); g = .5 + .5 * math.sin(t * 7)
        for l, c in ((110 + 30 * g, cor('vermelho', .22)), (64, cor('vermelho', .45))):
            ctx.move_to(*q[0]); [ctx.line_to(*p) for p in q[1:]]; set_cor(ctx, c); ctx.set_line_width(l); ctx.stroke()
        _linha(ctx, q, 46); _linha(ctx, q, 30, '#FF6A2A')
        for i in range(6):
            x = 90 + i * 180; pts = [(x + 16 * math.sin(j * 1.1 - t * 7), 1000 + j * 16) for j in range(9)]; _linha(ctx, pts, 12, 'laranja')
        d = 16 * abs(math.sin(t * 8)); x, y = 540, 900 - d      # pula de um pé só: nunca toca em mais nada
        for dx, dd in ((-34, d if math.sin(t * 8) > 0 else 0), (34, 0 if math.sin(t * 8) > 0 else d)):
            _linha(ctx, [(x + dx, y - 40), (x + dx, y - 5)], 13, 'laranja')
        ctx.move_to(x - 130, y - 130); ctx.line_to(x - 260, y - 90); ctx.line_to(x - 235, y - 170); ctx.close_path(); preencher(ctx, '#2B62C9', lw=10); ctx.save(); ctx.translate(x, y - 140); ctx.scale(1.25, 1); ctx.arc(0, 0, 110, 0, 2 * math.pi); ctx.restore(); preencher(ctx, 'ciano', lw=11)
        ctx.arc(x + 95, y - 250, 78, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=11); ctx.move_to(x + 165, y - 265); ctx.line_to(x + 245, y - 240); ctx.line_to(x + 162, y - 215); ctx.close_path(); preencher(ctx, 'amarelo', lw=9)
        ctx.arc(x + 112, y - 268, 24, 0, 2 * math.pi); preencher(ctx, 'branco', lw=7); ctx.arc(x + 118, y - 264, 10, 0, 2 * math.pi); preencher(ctx, '#14122A', lw=0)
        ctx.save(); ctx.translate(x - 20, y - 150); ctx.rotate(-.5 * abs(math.sin(t * 11))); ctx.scale(1.3, .75); ctx.arc(-30, 0, 62, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#2B62C9', lw=9)
        for i in range(3):
            f = (t * 1.3 + i / 3) % 1; xx, yy = x + 60 - 60 * i - 50 * f, y - 330 - 40 * math.sin(math.pi * f) + 60 * f; ctx.arc(xx, yy, 13, 0, 2 * math.pi); preencher(ctx, '#BFEFFF', lw=5)
    elif m == 'caminho':
        ctx.move_to(-20, 1000)
        for i in range(12):
            ctx.line_to(i * 100, 1000 - 60 * math.sin(i * 1.1))
        ctx.line_to(W + 20, H); ctx.line_to(-20, H); ctx.close_path(); preencher(ctx, '#23573A', lw=9)
        des = 1500 * ease_in_out(clamp(t / max(.1, dur * .85))); ctx.save(); ctx.translate(-des, 0); ctx.rectangle(-60, 1120, 2900, H); preencher(ctx, CHAO, lw=9)
        ctx.rectangle(40, 780, 250, 345); preencher(ctx, 'cinza', lw=10); ctx.move_to(40, 780); ctx.line_to(-80, 780); ctx.line_to(-80, 1120); ctx.line_to(40, 1120); ctx.close_path(); preencher(ctx, '#2F80ED', lw=9)
        for i in range(3):
            ctx.rectangle(70 + i * 72, 1000 + 6 * math.sin(t * 9 + i), 44, 125); preencher(ctx, '#CFF3FF', lw=7)
        X = [560, 960, 1360, 1760, 2110]; P = [_torre(ctx, x, 1130, 480, 7, 6) for x in X]; ult = (290, 830)
        for i in range(3):
            pts = _curva(ult, P[0][i], 50); [pts.extend(_curva(P[j][i], P[j + 1][i], 60)) for j in range(len(X) - 1)]; pts += _curva(P[-1][i], (2330, 960), 30); _linha(ctx, pts, 6, FIO); _pulsos(ctx, pts, t + i * .1, 9, 10, vel=.22)
        for x, h in ((2330, 330), (2450, 470), (2560, 260)):
            predio(ctx, x, 1125, 105, h, 8)
        ctx.restore()
        for s, x, y in (('USINA', 170, 700), ('CIDADE', 2430, 590)):
            if 130 < x - des < W - 40:
                texto(ctx, s, x - des, y, 76, 'branco', contorno=14)
    elif m == 'fio':
        q = 1 if v.get('muita') else (0 if v.get('pouca') else .5); n = {0: 2, .5: 7, 1: 16}[q]; y0, h = 740, 260; g = .5 + .5 * math.sin(t * 6)
        ctx.rectangle(-30, y0 - h / 2 - 40, W + 60, h + 80); set_cor(ctx, cor('vermelho', (.12 + .5 * q) * (.6 + .4 * g))); ctx.fill()
        ctx.rectangle(-30, y0 - h / 2, W + 60, h); preencher(ctx, ('#8A3B2E', '#6B4A3A', '#3A4A5E')[0 if q == 1 else (1 if q else 2)], lw=13, stroke=cor('raiox_linha'))
        for i in range(n):
            x = (i * (W + 160) / n + t * 430) % (W + 160) - 80; y = y0 + (0 if n < 3 else 78 * math.sin(i * 2.4)); ctx.arc(x, y, 28, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=8)
        for i in range(int(2 + 5 * q) if q != .5 else 5):
            x = 110 + i * (860 / max(1, (int(2 + 5 * q) if q != .5 else 5) - 1)); chama(ctx, x, y0 - h / 2 - 10, 90 + 100 * q, t + i)
        texto(ctx, 'corrente', 300, 945, 76, 'ciano', contorno=14); seta(ctx, 480, 945, 720 + 20 * math.sin(t * 6), 945, 'ciano', lw=18)
        if v.get('nome'):
            texto(ctx, v['nome'], CX, 1100, 92, 'vermelho' if q else 'verde', contorno=16)
    elif m == 'cidade':
        ctx.rectangle(-20, 1150, W + 40, H); preencher(ctx, '#2A2350', lw=9)
        for i, (x, l, h) in enumerate(((110, 150, 420), (280, 130, 300), (440, 160, 560), (625, 140, 380), (800, 160, 500), (970, 150, 330))):
            predio(ctx, x, 1150, l, max(1, h * ease_out_cubic((t - .06 * i) / .5)), 9, '#8A93B5')
        if v.get('valor'):
            texto(ctx, v['valor'], CX, 440, 120 * pop(t - .3, .35), 'amarelo', contorno=20, largura_max=940); texto(ctx, 'cidade de exemplo', CX, 1215, 50, 'branco', contorno=12)
        else:
            texto(ctx, 'PRECISA DA MESMA ENERGIA', CX, 440, 70, 'amarelo', contorno=14, largura_max=940)
    elif m == 'entrega':
        ctx.rectangle(-20, 560, W + 40, 640); preencher(ctx, '#3B3F55', lw=9)
        for yy in (720, 880, 1040):
            for i in range(8):
                x = (i * 170 - t * 260) % 1360 - 170; ctx.rectangle(x, yy - 5, 90, 10); set_cor(ctx, 'branco'); ctx.fill()
        if v.get('mostra'):
            _caminhao(ctx, CX, 1010, 720, 5, t); texto(ctx, 'VOLTAGEM', CX, 252, 100, 'amarelo', contorno=17); texto(ctx, 'carga de cada caminhão', CX, 338, 62, 'branco', contorno=13)
            if t > dur * .55:
                texto(ctx, 'CORRENTE', CX, 428, 100 * pop(t - dur * .55, .3), 'ciano', contorno=17); texto(ctx, 'quantos passam', CX, 512, 62, 'branco', contorno=13)
        else:
            q = clamp((t - dur * .5) / .35); tx = 1300 * ease_in_out(q)
            if q < 1:
                for i in range(10):
                    _caminhao(ctx, 130 + (i % 4) * 270 + (135 if i // 4 == 2 else 0) + tx, 715 + (i // 4) * 200, 235, 1, t)
            if q > 0:
                _caminhao(ctx, CX - 1300 + tx, 990, 720, 10, t)
            texto(ctx, v['um'] if q < .5 else v['dez'], CX, 400, 92, 'vermelho' if q < .5 else 'verde', contorno=16, largura_max=940)
    elif m == 'corrente':
        for i, (y, volts, amp, n, c) in enumerate(((560, v['v1'], v['a1'], 40, 'vermelho'), (900, v.get('v2'), v.get('a2'), 4, 'verde'))):
            if i and t < dur * .5:
                continue
            texto(ctx, volts, 60, y - 110, 80, c, ancora='esquerda', contorno=14); ctx.rectangle(-30, y - 50, W + 60, 100); preencher(ctx, '#2A2350', lw=10, stroke=cor(c))
            for j in range(n):
                x = (j * (W + 80) / n + t * 330) % (W + 80) - 40; ctx.arc(x, y + (30 * math.sin(j * 2.4) if n > 9 else 0), 13, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=4)
            if t > .5 + i * dur * .5:
                texto(ctx, amp, 1010, y + 112, 92, 'ciano', ancora='direita', contorno=16)
        texto(ctx, 'mesma energia entregue', CX, 330, 56, 'branco', contorno=12)
    elif m == 'calor':
        q = clamp((t - dur * .5) / (dur * .25)) 
        for i in range(100):
            x, y = 180 + (i % 10) * 80, 590 + (i // 10) * 65; vivo = i == 99 or (i / 99) >= q; s = 58
            if vivo:
                chama(ctx, x, y, s * (1.5 if q >= 1 else 1), t + i * .3)
            else:
                ctx.arc(x, y - 22, 9, 0, 2 * math.pi); set_cor(ctx, (1, 1, 1, .16)); ctx.fill()
        if q >= 1:
            ctx.arc(900, 1150, 74 + 6 * math.sin(t * 7), 0, 2 * math.pi); preencher(ctx, None, lw=13, stroke=cor('verde'))
    elif m == 'chuveiros':
        n = v['quantos']; ac = int(n * clamp(t / .8)) if n > 100 else n
        for i in range(2000):
            x, y = 60 + (i % 50) * 19.6, 560 + (i // 50) * 14.4; on = i < ac
            ctx.rectangle(x, y, 13, 9); set_cor(ctx, cor('vermelho' if n > 100 else 'verde') if on else (1, 1, 1, .1)); ctx.fill()
        for x in ((250, 830) if n > 100 else (CX,)):
            ctx.save(); ctx.translate(x, 380); ctx.scale(.9, .9); _linha(ctx, [(0, -120), (0, -40)], 30); _linha(ctx, [(0, -120), (0, -40)], 16, 'cinza'); ctx.move_to(-36, -44); ctx.line_to(36, -44); ctx.line_to(84, 20); ctx.line_to(-84, 20); ctx.close_path(); preencher(ctx, 'branco', lw=10)
            for j in range(5):
                f = (t * 2.2 + j * .37) % 1; xx = -60 + j * 30; _linha(ctx, [(xx, 32 + 60 * f), (xx * 1.05, 56 + 60 * f)], 8, 'ciano')
            ctx.restore()
        if n > 100:
            texto(ctx, v['valor'], CX, 400, 130, 'vermelho', contorno=20, largura_max=330)
        else:
            texto(ctx, v['valor'], 800, 400, 150 * pop(t - .1, .35), 'verde', contorno=20); seta(ctx, 250, 660, 250, 585, 'verde', lw=16)
        texto(ctx, 'um ponto = um chuveiro de 5 kW', CX, 1190, 48, 'branco', contorno=12)
    elif m == 'tomada':
        ctx.save(); ctx.translate(CX + 8 * math.sin(t * 45) * clamp(t / .5), 790); ret_arredondado(ctx, -270, -330, 540, 660, 60); preencher(ctx, '#F2F3F8', lw=14); ctx.move_to(-190, 40)
        for a, b in ((-190, -70), (-120, -160), (120, -160), (190, -70), (190, 40), (120, 130), (-120, 130)):
            ctx.line_to(a, b)
        ctx.close_path(); preencher(ctx, '#D5D9E6', lw=11)
        for x in (-95, 95):
            ctx.arc(x, -30, 40, 0, 2 * math.pi); preencher(ctx, 'branco', lw=9); ctx.arc(x + 6 * math.sin(t * 5), -48, 16, 0, 2 * math.pi); preencher(ctx, '#14122A', lw=0)
        ctx.save(); ctx.translate(0, 70); ctx.scale(1, .7 + .2 * math.sin(t * 9)); ctx.arc(0, 0, 30, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#7A1E3A', lw=9)
        for k_ in (-1, 1):
            f = (t * .9 + (k_ + 1) / 4) % 1; ctx.arc(k_ * 225, -230 + 160 * f, 16, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=6)
        ctx.restore()
    elif m == 'pratos':
        n = v.get('n', 26); ctx.rectangle(-20, 330, W + 40, 44); preencher(ctx, ACO, lw=10); y = _isolador(ctx, 360, 374, n, 27, 92); _linha(ctx, _curva((-40, y + 60), (360, y + 20), 20), 34); _linha(ctx, _curva((360, y + 20), (W + 40, y + 60), 20), 34)
        _linha(ctx, _curva((-40, y + 60), (360, y + 20), 20), 20, 'amarelo'); _linha(ctx, _curva((360, y + 20), (W + 40, y + 60), 20), 20, 'amarelo')
        i = min(n - 1, int(t / .055)); ctx.save(); ctx.translate(360, 374 + (i + .7) * 27); ctx.scale(1, .34); ctx.arc(0, 0, 104, 0, 2 * math.pi); ctx.restore(); preencher(ctx, 'amarelo', lw=7)
        texto(ctx, v['valor'], 770, 640, 150 * pop(t - .2, .35), 'amarelo', contorno=22, largura_max=480); texto(ctx, 'pratinhos', 770, 760, 74, 'branco', contorno=14); texto(ctx, 'fio', 850, y - 40, 72, 'amarelo', contorno=14); texto(ctx, 'torre', 850, 430, 72, 'branco', contorno=14)
        for a in (620, 700):
            _raio(ctx, a, y + 20, a + 20 * math.sin(t * 8), y - 90, t + a, 8)
    elif m == 'desce':
        for i, (x, y, l, s) in enumerate(((60, 560, 330, v['v1']), (390, 780, 330, v['v2']), (720, 1000, 330, v['v3']))):
            f = ease_out_cubic((t - .1 - .3 * i) / .4); ctx.rectangle(x, y + 500 * (1 - f), l, H); preencher(ctx, ('#7B4DFF', '#5A3AC4', '#3FA34D')[i], lw=10)
            if f > .9:
                texto(ctx, s, x + l / 2, y + 70, 64, 'branco', contorno=13, largura_max=300); texto(ctx, ('viagem', 'rua', 'tomada')[i], x + l / 2, y + 140, 54, 'amarelo', contorno=12)
        _torre(ctx, 215, 556, 270, 5, 5); ctx.rectangle(545, 590, 20, 190); preencher(ctx, '#A9A49A', lw=7); ctx.rectangle(490, 606, 130, 14); preencher(ctx, '#7A5A3A', lw=6); ret_arredondado(ctx, 570, 640, 56, 70, 10); preencher(ctx, 'cinza', lw=7); _casa(ctx, 885, 996, 150)
        f = (t * .7) % 1; pts = [(215, 330), (420, 480), (550, 590), (720, 760), (885, 850)]; g = f * 4; i = int(g); q = g - i; ctx.arc(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * q, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * q - 60 * math.sin(math.pi * q), 20 - 3 * i, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=7)
    elif m == 'poste':
        ctx.rectangle(-20, 1190, W + 40, H); preencher(ctx, '#4A4660', lw=9); _casa(ctx, 860, 1190, 300); _poste(ctx, 230, 1190, 860, t); z = 1 + .04 * math.sin(t * 7)
        ctx.arc(230 + .12 * 860, 1190 - .75 * 860, 135 * z, 0, 2 * math.pi); preencher(ctx, None, lw=16, stroke=cor('amarelo')); q = _curva((320, 1190 - .6 * 860), (860, 890), 40); _linha(ctx, q, 8, FIO); _pulsos(ctx, q, t, 3, 11, vel=.8)
        texto(ctx, 'transformador', 770, 470, 68, 'amarelo', contorno=14, largura_max=480); texto(ctx, v['valor'], 770, 575, 80, 'verde', contorno=14, largura_max=480)
    elif m == 'pipa':
        ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, '#3A9A4A', lw=9); ctx.save(); ctx.translate(0, 1120); ctx.scale(.42, .42)
        for j in range(3):
            _linha(ctx, _curva((-60, -760 + j * 30), (300, -760 + j * 30), 14), 12, FIO)
        ctx.rectangle(180, -800, 44, 800); preencher(ctx, '#A9A49A', lw=16); ctx.rectangle(60, -750, 290, 30); preencher(ctx, '#7A5A3A', lw=14); ctx.restore()
        x, y = 800 + 50 * math.sin(t * 2.2), 560 + 26 * math.sin(t * 3.1); mx, my = 850 - .3 * 330, 1190 - (.85 + .04 * math.sin(t * 9)) * 330; pts = _curva((mx, my), (x, y), 40); _linha(ctx, pts, 6, 'branco'); ctx.save(); ctx.translate(x, y); ctx.rotate(.18 * math.sin(t * 2.7)); ctx.move_to(0, -120); ctx.line_to(95, 0); ctx.line_to(0, 120); ctx.line_to(-95, 0); ctx.close_path(); preencher(ctx, 'rosa', lw=11); _linha(ctx, [(0, -120), (0, 120)], 7); _linha(ctx, [(-95, 0), (95, 0)], 7)
        rab = [(0, 120)] + [(-10 - i * 14 + 12 * math.sin(t * 6 - i), 150 + i * 30) for i in range(6)]; _linha(ctx, rab, 7)
        for bx, by in rab[1:]:
            ctx.arc(bx, by, 12, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=5)
        ctx.restore()
        from .desenho import boneco
        boneco(ctx, 850, 1190, 330, 'feliz', 'comemora', t); ctx.arc(mx, my, 12, 0, 2 * math.pi); preencher(ctx, 'branco', lw=5); seta(ctx, 420, 1010, 190, 1010, 'amarelo', lw=16); seta(ctx, 420, 1010, 680, 1010, 'amarelo', lw=16); texto(ctx, 'LONGE', 435, 930, 100 * pop(t - .2, .35), 'amarelo', contorno=18)
    _tela(ctx, v, t, y=290)
