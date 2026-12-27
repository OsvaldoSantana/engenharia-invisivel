"""Vidro temperado do box. Modos: box, briga, caco, miudo, forno, jato, esfria, encolhe, forcas, livros, forte, trinca, espalha, corre, mede, quadro, naocorta, ordem, compara, longe. Sem escala; ciano = casca espremida, vermelho = miolo esticado, laranja = quente."""
import math
import random

from . import W, H
from .desenho import boca, boneco, chama, clamp, cor, ease_in_out, ease_out_cubic, fundo, olhos, pop, preencher, raiox_fundo, ret_arredondado, set_cor, seta, texto

CX, PI2 = W / 2, 2 * math.pi
VID, BORDA = '#A9E8E0', '#2C8F86'
X0, X1, YA, YB, ESP = 110, 970, 560, 980, 105      # corte do vidro: casca de 105 px em cima e embaixo


def _malha(x, y, w, h, nx, ny, seed=4):
    """Pedacinhos: quadriláteros tortos que se encaixam."""
    r = random.Random(seed); dx, dy = w / nx, h / ny
    P = [[(x + i * dx + (r.uniform(-.34, .34) * dx if 0 < i < nx else 0), y + j * dy + (r.uniform(-.34, .34) * dy if 0 < j < ny else 0)) for i in range(nx + 1)] for j in range(ny + 1)]
    return [(P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]) for j in range(ny) for i in range(nx)]


def _poli(ctx, pts):
    ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.close_path()


def _placa(ctx, x, y, w, h, alfa=.75, lw=10):
    ctx.rectangle(x, y, w, h); preencher(ctx, cor(VID, alfa), lw=lw)
    for k in (.2, .32):
        ctx.move_to(x + w * k, y + h * .12); ctx.line_to(x + w * (k - .1), y + h * .34); preencher(ctx, None, lw=9, stroke=(1, 1, 1, .7))


def _rede_trincas(ctx, malha, o, raio, lw=4, c=(1, 1, 1, .95)):
    """Trincas já alcançadas pela frente que sai de o."""
    for q in malha:
        for a, b in ((q[0], q[1]), (q[1], q[2])):
            if max(math.dist(a, o), math.dist(b, o)) < raio:
                ctx.move_to(*a); ctx.line_to(*b)
    preencher(ctx, None, lw=lw + 4, stroke=cor(BORDA))
    for q in malha:
        for a, b in ((q[0], q[1]), (q[1], q[2])):
            if max(math.dist(a, o), math.dist(b, o)) < raio:
                ctx.move_to(*a); ctx.line_to(*b)
    preencher(ctx, None, lw=lw, stroke=c)


def _cai(ctx, malha, chao, tt, seed=2):
    """Pedaços soltos: caem e viram um monte baixo."""
    r = random.Random(seed)
    for q in malha:
        cx, cy = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4; at = r.uniform(0, .22); u = max(0, tt - at); pilha = r.uniform(0, 1) ** 1.6 * 105; alvo = chao - 10 - pilha * (1 - abs(r.uniform(-1, 1)) * .3); y = min(alvo, cy + 1500 * u * u); xx = cx + r.uniform(-90, 90) * clamp((y - cy) / 500); g = r.uniform(-3, 3) * clamp((y - cy) / 500)
        ctx.save(); ctx.translate(xx, y); ctx.rotate(g); ctx.scale(.9, .9); _poli(ctx, [(p[0] - cx, p[1] - cy) for p in q]); preencher(ctx, cor(VID, .95), lw=4, stroke=cor(BORDA)); ctx.restore()


def _banheiro(ctx, t):
    fundo(ctx, W, H, '#2A5A8C', '#3F86B8', t=t, bolinhas=False)
    for i in range(8):
        ctx.rectangle(i * 155, 0, 4, 1150); ctx.rectangle(0, 100 + i * 155, W, 4)
    set_cor(ctx, (1, 1, 1, .16)); ctx.fill(); ctx.rectangle(-10, 1150, W + 20, H); preencher(ctx, '#3A3560', lw=9)


def _chuveiro(ctx, x, y):
    ctx.move_to(x, y); ctx.line_to(x, y - 60); ctx.line_to(x - 150, y - 60); preencher(ctx, None, lw=26); ctx.move_to(x, y); ctx.line_to(x, y - 60); ctx.line_to(x - 150, y - 60); preencher(ctx, None, lw=14, stroke=cor('cinza')); ctx.move_to(x - 30, y - 10); ctx.line_to(x + 30, y - 10); ctx.line_to(x + 62, y + 36); ctx.line_to(x - 62, y + 36); ctx.close_path(); preencher(ctx, 'branco', lw=9)


def _corte(ctx, casca='#8FD8FF', miolo=VID, x0=X0, x1=X1):
    ctx.rectangle(x0, YA, x1 - x0, YB - YA); preencher(ctx, miolo, lw=0)
    for y in (YA, YB - ESP):
        ctx.rectangle(x0, y, x1 - x0, ESP); preencher(ctx, casca, lw=6)
    ctx.rectangle(x0, YA, x1 - x0, YB - YA); preencher(ctx, None, lw=12)


def _forcas(ctx, t, escala=1.0):
    p = 12 * math.sin(t * 5)
    for y in (YA + ESP / 2, YB - ESP / 2):
        for s in (-1, 1):
            for d in (0, 185):
                x = CX + s * (395 - d - p * .5); seta(ctx, x, y, x - s * 140 * escala, y, 'ciano', lw=20)
    y = (YA + YB) / 2
    for s in (-1, 1):
        seta(ctx, CX + s * 70, y, CX + s * (330 + p), y, 'vermelho', lw=30)


def _livro(ctx, x, y, w, h, c):
    ctx.rectangle(x, y - h, w, h); preencher(ctx, c, lw=9); ctx.rectangle(x + w * .25, y - h * .85, w * .5, h * .22); preencher(ctx, 'branco', lw=5)


def _cacos(ctx, x, y, w, h, k=1.0):
    """Placa comum partida em cacos compridos que saem do ponto da pancada."""
    o = (x + w * .42, y + h * .4); B = [(.12, 0), (.5, 0), (.86, 0), (1, .22), (1, .62), (.9, 1), (.55, 1), (.2, 1), (0, .8), (0, .42), (0, .1)]; P = [(x + a * w, y + b * h) for a, b in B]
    for i, p in enumerate(P):
        q = P[(i + 1) % len(P)]; tri = [o, p, q] if not ((p[0] != q[0]) and (p[1] != q[1])) else [o, p, (p[0] if p[0] in (x, x + w) else q[0], p[1] if p[1] in (y, y + h) else q[1]), q]; mx, my = sum(z[0] for z in tri) / len(tri) - o[0], sum(z[1] for z in tri) / len(tri) - o[1]; d = math.hypot(mx, my)
        ctx.save(); ctx.translate(o[0] + mx / d * 62 * k, o[1] + my / d * 62 * k); ctx.rotate(.09 * k * (1 if i % 2 else -1)); _poli(ctx, [(z[0] - o[0], z[1] - o[1]) for z in tri]); preencher(ctx, cor(VID, .92), lw=9); ctx.restore()


def vidro(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'box'); rx = m in ('briga', 'forcas', 'trinca', 'esfria', 'encolhe')
    if m == 'box':
        _banheiro(ctx, t); q = v.get('quebra'); _chuveiro(ctx, 330, 560); x, y, w, h = 150, 430, 440 if q else 370, 720
        ctx.rectangle(130, 395, 860, 34); preencher(ctx, 'cinza', lw=9)
        if q:
            _placa(ctx, 600, y, 380, h, .55); mal = _malha(x, y, w, h, 11, 18)
            if t < .35:
                _placa(ctx, x, y, w, h)
            elif t < .75:
                _placa(ctx, x, y, w, h); _rede_trincas(ctx, mal, (x + w, y + h * .55), 1000 * ease_out_cubic((t - .35) / .3))
            else:
                _cai(ctx, mal, 1150, t - .75)
            if t > .75:
                boneco(ctx, 800, 1235, 420, 'surpreso', None, t)
        else:
            _placa(ctx, x, y, w, h, .6); ctx.arc(x + w - 45, y + h * .5, 20, 0, PI2); preencher(ctx, 'cinza', lw=8); k = .5 + .5 * math.sin(t * 2.2); ondas = 7; lar = 320 - 70 * k; ctx.move_to(980 - lar, 430)      # cortina abre e fecha
            for i in range(ondas):
                a, b = 980 - lar + i * lar / ondas, 980 - lar + (i + 1) * lar / ondas; ctx.curve_to(a, 440, b, 440, b, 430)
            ctx.line_to(980, 1140)
            for i in range(ondas, 0, -1):
                a, b = 980 - lar + i * lar / ondas, 980 - lar + (i - 1) * lar / ondas; ctx.curve_to(a, 1110, b, 1110, b, 1140)
            ctx.close_path(); preencher(ctx, 'rosa', lw=10)
            for i in range(1, ondas):
                xx = 980 - lar + i * lar / ondas; ctx.move_to(xx, 450); ctx.line_to(xx, 1120); preencher(ctx, None, lw=5, stroke=(.4, .05, .2, .45))
            texto(ctx, 'OU', 590, 790, 84, 'amarelo', contorno=16)
    elif rx:
        raiox_fundo(ctx, W, H, t)
        if m == 'briga':
            k = max(.001, ease_out_cubic(t / .4)); tr = 5 * math.sin(t * 38); ctx.save(); ctx.translate(CX + tr, 770); ctx.scale(k, k); ctx.translate(-CX, -770); _corte(ctx, 'ciano', '#FF8A8A')
            for y, e in ((YA + 45, 'nojo'), (YB - 60, 'nojo')):
                olhos(ctx, CX, y - 8, 240, e, t); boca(ctx, CX, y + 24, 200, 'nojo', t)
            olhos(ctx, CX, 735, 460, 'surpreso', t); boca(ctx, CX, 810, 420, 'surpreso', t)
            for s in (-1, 1):
                seta(ctx, CX + s * 150, 770, CX + s * (350 + 20 * math.sin(t * 9)), 770, 'vermelho', lw=28)
                for y in (YA + ESP / 2, YB - ESP / 2):
                    seta(ctx, CX + s * 400, y, CX + s * (150 + 16 * math.sin(t * 9)), y, 'branco', lw=20)
            ctx.restore(); texto(ctx, 'BRIGA PRESA!', CX, 380, 124, 'amarelo', contorno=20); texto(ctx, 'o vidro visto de lado', CX, 1080, 54, 'branco', contorno=12)
        elif m == 'esfria':
            k = ease_in_out(clamp((t - .2) / 1.2)); a, b = cor('laranja'), cor('ciano'); _corte(ctx, tuple(a[i] + (b[i] - a[i]) * k for i in range(3)), 'laranja')
            texto(ctx, 'CASCA DURA', CX, YA + ESP / 2, 66, 'branco', contorno=14); texto(ctx, 'CASCA DURA', CX, YB - ESP / 2, 66, 'branco', contorno=14); texto(ctx, 'MIOLO QUENTE', CX, 770, 84 + 4 * math.sin(t * 7), 'amarelo', contorno=16)
            for i in range(4):
                xx = 200 + i * 225; d = 18 * math.sin(t * 6 + i); seta(ctx, xx, YA - 150 + d, xx, YA - 22 + d * .3, 'branco', lw=16); seta(ctx, xx, YB + 150 - d, xx, YB + 22 - d * .3, 'branco', lw=16)
            texto(ctx, 'AR FRIO', CX, 340, 90, 'ciano', contorno=16)
        elif m == 'encolhe':
            _corte(ctx, 'ciano', '#F0B090'); k = ease_in_out(clamp((t - .3) / 1.2)); d = 150 * k + 8 * math.sin(t * 8) * k; ctx.rectangle(X0 + d, YA + ESP + 18, X1 - X0 - 2 * d, YB - YA - 2 * ESP - 36); ctx.set_dash([26, 18]); preencher(ctx, None, lw=8, stroke=cor('branco')); ctx.set_dash([])
            for s in (-1, 1):
                seta(ctx, CX + s * 410, 770, CX + s * (410 - 20 - 130 * k), 770, 'laranja', lw=26)
            texto(ctx, 'QUER ENCOLHER', CX, 770, 56, 'branco', contorno=13, largura_max=500)
            if t > 1.4:
                texto(ctx, 'NÃO DEIXO!', CX, YA + ESP / 2, 74 * pop(t - 1.4, .3), 'amarelo', contorno=14); texto(ctx, 'NÃO DEIXO!', CX, YB - ESP / 2, 74 * pop(t - 1.4, .3), 'amarelo', contorno=14)
            texto(ctx, 'O MIOLO ESFRIA', CX, 380, 96, 'branco', contorno=16)
        elif m == 'forcas':
            _corte(ctx, '#1F6E94', '#6E2A3A'); _forcas(ctx, t); texto(ctx, 'CASCA ESPREMIDA', CX, 460, 90, 'ciano', contorno=16)
            texto(ctx, 'MIOLO ESTICADO', CX, 1085, 90, 'vermelho', contorno=16); ctx.move_to(CX, 1035); ctx.line_to(CX, 805); ctx.set_dash([18, 14]); preencher(ctx, None, lw=7, stroke=cor('vermelho')); ctx.set_dash([])
        else:      # trinca
            _corte(ctx, '#1F6E94', '#6E2A3A'); fim = ESP + 22; f = clamp((t - .4) / (dur * .78 - .4)) * fim; pts = [(540, 0), (556, 26), (532, 52), (550, 80), (538, 112), (546, 130)]; tq = dur * .78; rompe = t > tq; prof = f
            if not rompe:
                _forcas(ctx, t); ctx.move_to(540, YA - 6)
                for a, b in zip(pts, pts[1:]):
                    if b[1] <= prof:
                        ctx.line_to(b[0], YA + b[1])
                    else:
                        u = clamp((prof - a[1]) / (b[1] - a[1])); ctx.line_to(a[0] + (b[0] - a[0]) * u, YA + a[1] + (b[1] - a[1]) * u); break
                preencher(ctx, None, lw=26); ctx.move_to(540, YA - 6)
                for a, b in zip(pts, pts[1:]):
                    if b[1] <= prof:
                        ctx.line_to(b[0], YA + b[1])
                    else:
                        u = clamp((prof - a[1]) / (b[1] - a[1])); ctx.line_to(a[0] + (b[0] - a[0]) * u, YA + a[1] + (b[1] - a[1]) * u); break
                preencher(ctx, None, lw=16, stroke=cor('amarelo')); texto(ctx, 'TRINCA', 540, YA - 90, 84, 'amarelo', contorno=16)
            else:
                mal = _malha(X0, YA, X1 - X0, YB - YA, 13, 6, 8); _rede_trincas(ctx, mal, (546, YA + 130), 1200 * ease_out_cubic((t - tq) / .4), 7, cor('amarelo')); texto(ctx, 'JÁ ERA!', CX, 400, 150 * pop(t - tq, .3), 'vermelho', contorno=22)
    elif m == 'caco':
        fundo(ctx, W, H, 'noite1', '#1E7A6A', t=t); k = ease_out_cubic((t - .35) / .5) if t > .35 else 0
        if k == 0:
            _placa(ctx, 230, 440, 620, 660)
        else:
            _cacos(ctx, 270, 460, 540, 600, k)
        texto(ctx, 'VIDRO COMUM', CX, 310, 104, 'branco', contorno=18)
        if t > 1.3:
            texto(ctx, 'COMPRIDO E PONTUDO', CX, 1190, 70 * pop(t - 1.3, .3), 'vermelho', contorno=14)
    elif m == 'miudo':
        fundo(ctx, W, H, 'noite1', '#1E7A6A', t=t); mal = _malha(230, 420, 620, 640, 14, 14); _placa(ctx, 230, 420, 620, 640) if t < .9 else None
        if t < .9:
            _rede_trincas(ctx, mal, (850, 740), 1100 * ease_out_cubic((t - .3) / .5) if t > .3 else 0)
        else:
            _cai(ctx, mal, 1150, t - .9)
        ctx.rectangle(-10, 1150, W + 20, H); preencher(ctx, '#2C2450', lw=9); texto(ctx, 'TEMPERADO', CX, 310, 120, 'amarelo', contorno=20)
        if t > 1.7:
            texto(ctx, 'DE PROPÓSITO', CX, 740, 110 * pop(t - 1.7, .3), 'verde', contorno=20)
    elif m == 'forno':
        fundo(ctx, W, H, '#2A1030', '#8A2A1E', t=t); x = -640 + 860 * ease_out_cubic(t / 1.3); q = clamp((t - .5) / 1.4); a, b = cor(VID), cor('laranja')
        ret_arredondado(ctx, 180, 470, 780, 640, 40); preencher(ctx, '#59607A', lw=14); ctx.rectangle(240, 560, 660, 440); preencher(ctx, '#3A0E12', lw=10)
        for i in range(6):
            chama(ctx, 300 + i * 108, 998, 170 + 30 * math.sin(t * 5 + i), t + i)
        for i in range(9):
            ctx.arc(70 + i * 118, 815, 28, 0, PI2); preencher(ctx, 'cinza', lw=7)
        ctx.rectangle(x, 750, 600, 38); preencher(ctx, tuple(a[i] + (b[i] - a[i]) * q for i in range(3)), lw=9)
        ctx.rectangle(180, 1010, 780, 60); preencher(ctx, '#59607A', lw=0); texto(ctx, 'FORNO', 570, 1055, 66, 'branco', contorno=13)
    elif m == 'jato':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t); q = ease_in_out(clamp((t - .4) / 1.6)); a, b = cor('laranja'), cor(VID); ctx.rectangle(150, 745, 780, 60); preencher(ctx, tuple(a[i] + (b[i] - a[i]) * q for i in range(3)), lw=10)
        for i in range(5):
            x = 220 + i * 160
            for yb, s in ((470, 1), (1080, -1)):
                ctx.move_to(x - 48, yb - s * 40); ctx.line_to(x + 48, yb - s * 40); ctx.line_to(x + 22, yb + s * 30); ctx.line_to(x - 22, yb + s * 30); ctx.close_path(); preencher(ctx, 'cinza', lw=9); d = (t * 2.4 + i * .3) % 1
                for j in range(3):
                    u = (d + j / 3) % 1; y1 = yb + s * (40 + 165 * u); ctx.move_to(x, y1); ctx.line_to(x, y1 + s * 36); preencher(ctx, None, lw=16, stroke=cor('ciano', .95))
    elif m == 'livros':
        fundo(ctx, W, H, 'noite1', 'roxo', t=t); k = ease_in_out(clamp((t - .3) / .7)); y = 1010 - 130 * k + 6 * math.sin(t * 5); ctx.rectangle(60, 1010, 960, 40); preencher(ctx, '#C98B4E', lw=10); cs = ('vermelho', 'amarelo', 'verde', 'laranja', 'azul', 'rosa', 'ciano'); hs = (330, 380, 350, 390, 340, 370, 345)
        for i in range(7):
            _livro(ctx, 290 + i * 72, y, 72, hs[i], cs[i])
        for s in (-1, 1):
            xx = CX + s * (252 + 14 + 80 * (1 - ease_out_cubic(t / .35))); ret_arredondado(ctx, xx - (0 if s > 0 else 56), y - 240, 56, 150, 26); preencher(ctx, 'pele', lw=9); seta(ctx, CX + s * 500, y - 165, CX + s * 330, y - 165, 'ciano', lw=30)
        texto(ctx, 'APERTOU, NÃO ABRE', CX, 370, 92, 'ciano', contorno=16)
    elif m == 'forte':
        fundo(ctx, W, H, 'noite1', '#0E5A7A', t=t); ctx.rectangle(0, 1100, W, H); preencher(ctx, '#2C2450', lw=8); k = ease_out_cubic((t - .2) / 1.1)
        for x, n, c, nome in ((300, 1, 'cinza', 'COMUM'), (760, 4, 'verde', 'TEMPERADO')):
            for j in range(n):
                if n == 1 or k * 4 > j:
                    ctx.rectangle(x - 130, 1100 - 150 * (j + 1), 260, 146); preencher(ctx, c, lw=11)
            texto(ctx, nome, x, 1165, 66, c if n > 1 else 'branco', contorno=14, largura_max=430)
        texto(ctx, v['vezes'], 760, 390, 190 * pop(t - 1.1, .35), 'amarelo', contorno=26) if t > 1.1 else None; texto(ctx, 'FORÇA', 300, 400, 90, 'branco', contorno=16)
    elif m in ('espalha', 'corre', 'mede'):
        fundo(ctx, W, H, '#0A0A24', '#1E5AA8', t=t, bolinhas=False)
        if m == 'espalha':      # galhos: a trinca se divide
            _placa(ctx, 130, 400, 820, 780, .55); r = random.Random(5); fr = [(130, 790, 0.0, 0)]; n = 0; lim = 7 * clamp(t / 2.2)
            while fr:
                x, y, a, g = fr.pop(0)
                if g >= lim or g > 6:
                    continue
                L = (150 - 8 * g) * clamp(lim - g); a2 = a + r.uniform(-.12, .12); x2, y2 = x + L * math.cos(a2), y + L * math.sin(a2); x2 = min(x2, 948); y2 = clamp(y2, 402, 1178); ctx.move_to(x, y); ctx.line_to(x2, y2); preencher(ctx, None, lw=17 - 1.5 * g); ctx.move_to(x, y); ctx.line_to(x2, y2); preencher(ctx, None, lw=9 - g * .8, stroke=cor('amarelo')); ab = .42 if g else .6
                if lim - g >= 1 and x2 < 945 and 404 < y2 < 1176:
                    fr += [(x2, y2, a2 - ab, g + 1), (x2, y2, a2 + ab, g + 1)]
            texto(ctx, 'SOLTOU TUDO!', CX, 310, 116, 'vermelho', contorno=20)
        else:
            x, y, w, h = (90, 560, 900, 420) if m == 'corre' else (330, 400, 420, 780); _placa(ctx, x, y, w, h, .6); mal = _malha(x, y, w, h, *((18, 8) if m == 'corre' else (10, 17))); o = (x, y + h * .5) if m == 'corre' else (x + w * .5, y); ci = 1.5 if m == 'corre' else 2.2; u = min(1, t / ci) if m == 'mede' else (t % ci) / ci; R = (w if m == 'corre' else h) * 1.05 * u
            _rede_trincas(ctx, mal, o, R); ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip(); ctx.new_path(); ctx.arc(o[0], o[1], max(R, 1), 0, PI2); preencher(ctx, None, lw=16, stroke=cor('amarelo')); ctx.restore()
            if m == 'corre':
                texto(ctx, v['valor'], CX, 390, 170 * pop(t, .35), 'amarelo', contorno=26); texto(ctx, 'em câmera superlenta', CX, 1070, 58, 'branco', contorno=12)
            else:
                seta(ctx, 240, 790, 240, 405, 'ciano', lw=14); seta(ctx, 240, 790, 240, 1175, 'ciano', lw=14); texto(ctx, v['alto'], 140, 790, 96, 'ciano', contorno=16); texto(ctx, v['valor'], CX, 300, 140, 'amarelo', contorno=22)
    elif m == 'quadro':
        fundo(ctx, W, H, 'noite1', 'roxo', t=t); ret_arredondado(ctx, 70, 400, 940, 790, 30); preencher(ctx, '#14122C', lw=14)
        for i in range(9):
            for y in (418, 1132):
                ret_arredondado(ctx, 100 + i * 100, y, 56, 40, 10); preencher(ctx, 'branco', lw=0)
        n = 24 * clamp(t / (dur * .8))
        for i in range(24):
            r, c = divmod(i, 8); x, y = 105 + c * 110, 480 + r * 215; _placa(ctx, x, y, 96, 195, .7, 6)
            if n > i:
                _rede_trincas(ctx, _malha(x, y, 96, 195, 4, 8, i), (x + 48, y), 215 * clamp(n - i), 3)
    elif m == 'naocorta':
        fundo(ctx, W, H, '#3A1030', '#8A2A4E', t=t); _placa(ctx, 220, 450, 640, 700, .85); ctx.move_to(220, 640); ctx.line_to(860, 640); ctx.set_dash([34, 22], -t * 60); preencher(ctx, None, lw=12); ctx.set_dash([]); ctx.new_path(); ctx.arc(540, 960, 80, 0, PI2); ctx.set_dash([26, 18], t * 60); preencher(ctx, None, lw=12); ctx.set_dash([])
        for x, y, at in ((540, 640, .7), (540, 960, 1.3)):
            if t > at:
                s = 105 * pop(t - at, .3)
                for lw, c in ((44, None), (28, 'vermelho')):
                    for q in (-1, 1):
                        ctx.move_to(x - s, y - q * s); ctx.line_to(x + s, y + q * s); preencher(ctx, None, lw=lw, **({'stroke': cor(c)} if c else {}))
    elif m == 'ordem':
        fundo(ctx, W, H, 'noite1', '#1E7A6A', t=t)
        for i, (nome, c) in enumerate((('FURA', 'ciano'), ('FORNO', 'laranja'), ('PRONTO', 'verde'))):
            k = pop(t - .1 - .5 * i, .3) if t > .1 + .5 * i else 0
            if k:
                x, y = 340, 450 + i * 300; ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.rectangle(-210, -105, 420, 210); preencher(ctx, cor('laranja') if i == 1 else cor(VID), lw=11); ctx.new_path(); ctx.arc(130, 0, 34, 0, PI2); preencher(ctx, '#14122C', lw=9)
                if i == 1:
                    for j in range(4):
                        chama(ctx, -150 + j * 95, 128, 100, t + j)
                if i == 2:
                    ret_arredondado(ctx, 108, -78, 44, 156, 20); preencher(ctx, 'cinza', lw=9)
                ctx.restore(); texto(ctx, nome, 800, y, 88 * min(k, 1), c, contorno=17)
                if i:
                    seta(ctx, 340, y - 188, 340, y - 118, 'amarelo', lw=20)
    elif m == 'compara':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False); k = 1 + .04 * math.sin(t * 6); ctx.rectangle(CX - 6, 420, 12, 700); preencher(ctx, 'branco', lw=0)
        ctx.save(); ctx.translate(280, 720); ctx.rotate(-.35 + .06 * math.sin(t * 3)); ctx.scale(k, k); _poli(ctx, [(-30, 260), (70, 230), (48, -40), (12, -300), (-20, -20)]); preencher(ctx, VID, lw=12); ctx.restore()
        for i, q in enumerate(_malha(620, 560, 380, 340, 5, 5, 3)):
            cx, cy = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4; ctx.save(); ctx.translate(810 + (cx - 810) * 1.12, 730 + (cy - 730) * 1.12 + 6 * math.sin(t * 4 + i)); ctx.rotate(.3 * math.sin(i * 7)); _poli(ctx, [(p[0] - cx, p[1] - cy) for p in q]); preencher(ctx, VID, lw=7); ctx.restore()
        texto(ctx, 'CORTA MUITO', 280, 1080, 72, 'vermelho', contorno=14, largura_max=440); texto(ctx, 'CORTA MENOS', 810, 1080, 72, 'amarelo', contorno=14, largura_max=440); texto(ctx, 'MAS CORTA!' if t > 1.4 else 'NO CORTE...', CX, 330, 120 * (pop(t - 1.4, .3) if t > 1.4 else 1), 'amarelo' if t > 1.4 else 'branco', contorno=20)
    elif m == 'longe':
        _banheiro(ctx, t); ctx.rectangle(60, 455, 400, 28); preencher(ctx, 'cinza', lw=9); g = .025 + .008 * math.sin(t * 5); ctx.save(); ctx.translate(80, 483); ctx.rotate(g); _poli(ctx, [(0, 0), (340, 0), (340, 655), (75, 655), (52, 622), (22, 610), (0, 575)]); preencher(ctx, cor(VID, .8), lw=10); ctx.restore()
        ctx.new_path(); ctx.arc(112, 1105, 78 + 10 * math.sin(t * 8), 0, PI2); preencher(ctx, None, lw=14, stroke=cor('vermelho'))
        boneco(ctx, 905 + 160 * (1 - ease_out_cubic(t / .8)), 1160, 420, 'falando', None, t, cor_corpo='laranja', epi=True); boneco(ctx, 680, 1160, 360, 'surpreso', None, t); texto(ctx, 'NÃO MEXE', CX, 320, 124, 'vermelho', contorno=20); texto(ctx, 'profissional', 880, 660, 54, 'branco', contorno=12)
    _tela(ctx, v, t, y=290)
