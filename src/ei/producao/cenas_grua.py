"""Grua que cresce. Modos: cidade, inicio, pecas, zoom, balanca, altura, conta, amarra, desce, telhado. Escala: 10 px/m de longe, 40 px/m no zoom, módulo de 6 m."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX, CHAO = W / 2, 1180
AMA, AZ, CINZA = 'amarelo', 'ciano', '#8A90A8'


def _ripas(ctx, segs, c, lw):
    """Barras com contorno: primeiro o escuro, depois a cor."""
    for esp, tinta in ((lw + max(4, lw * .7), None), (lw, cor(c))):
        for x1, y1, x2, y2 in segs:
            ctx.move_to(x1, y1); ctx.line_to(x2, y2)
        preencher(ctx, None, lw=esp, **({'stroke': tinta} if tinta else {}))


def _peca(ctx, x, y, w, h, c=AMA, lw=8, dx=0.0):
    """Um pedaço de torre com a base em (x, y); dx inclina o topo."""
    a, b = w / 2, h / 2; m = dx / 2
    _ripas(ctx, [(x - a, y, x - a + dx, y - h), (x + a, y, x + a + dx, y - h), (x - a, y, x + a, y), (x - a + dx, y - h, x + a + dx, y - h),
                 (x - a, y, x + a + m, y - b), (x + a + m, y - b, x - a + dx, y - h)], c, lw)


def _viga(ctx, x1, x2, y, h, passo, c, lw):
    """Braço treliçado de x1 a x2, com a face de baixo em y."""
    n = max(1, round(abs(x2 - x1) / passo)); d = (x2 - x1) / n; s = [(x1, y, x2, y), (x1, y - h, x2, y - h), (x1, y, x1, y - h), (x2, y, x2, y - h)]
    for i in range(n):
        s += [(x1 + i * d, y, x1 + (i + .5) * d, y - h), (x1 + (i + .5) * d, y - h, x1 + (i + 1) * d, y)]
    _ripas(ctx, s, c, lw)


def _topo(ctx, x, y, e, lw, lanca=50, contra=15, carro=30, cabo=12, carga=None, dx=0.0):
    """Parte de cima, apoiada na torre em (x, y): giro, cabine, braço comprido, braço curto e contrapeso. e = px por metro."""
    ctx.rectangle(x - 1.5 * e, y - 1.4 * e, 3 * e, 1.4 * e); preencher(ctx, CINZA, lw=lw); yb = y - 1.4 * e
    _viga(ctx, x - contra * e, x, yb, 1.1 * e, 2.6 * e, AMA, lw * .8); _viga(ctx, x, x + lanca * e, yb, 1.7 * e, 2.6 * e, AMA, lw * .8)
    ctx.rectangle(x - contra * e, yb - .2 * e, 3.6 * e, 3.2 * e); preencher(ctx, CINZA, lw=lw)
    ret_arredondado(ctx, x + 1.2 * e, yb + .1 * e, 2.2 * e, 2.3 * e, .4 * e); preencher(ctx, 'branco', lw=lw)
    ctx.rectangle(x + 2.1 * e, yb + .5 * e, 1.0 * e, 1.0 * e); preencher(ctx, 'azul', lw=lw * .5)
    if carro:
        cx = x + carro * e; ctx.rectangle(cx - e, yb, 2 * e, .7 * e); preencher(ctx, 'vermelho', lw=lw * .7)
        ctx.move_to(cx, yb + .7 * e); ctx.line_to(cx + dx, yb + cabo * e); preencher(ctx, None, lw=max(4, lw * .5), stroke=cor('branco'))
        if carga == 'peca':
            _peca(ctx, cx + dx, yb + (cabo + 6) * e, 2.4 * e, 6 * e, 'verde', lw * .8)
        elif carga:
            ctx.rectangle(cx + dx - 1.8 * e, yb + cabo * e, 3.6 * e, 2.4 * e); preencher(ctx, 'laranja', lw=lw * .8)


def _longe(ctx, x, n, e=10, y=CHAO, novos=0, sobe=0.0, dx=0.0, **k):
    """Grua inteira com n pedaços; os últimos `novos` em verde. sobe = fração de pedaço que ainda falta."""
    ctx.rectangle(x - 5 * e, y - 1.6 * e, 10 * e, 1.6 * e); preencher(ctx, CINZA, lw=7)
    for i in range(n):
        f0, f1 = (i / max(n, 1)) ** 2, ((i + 1) / max(n, 1)) ** 2
        _peca(ctx, x + dx * f0, y - 1.6 * e - i * 6 * e, 2.4 * e, 6 * e, 'verde' if i >= n - novos else AMA, 5, dx * (f1 - f0))
    yt = y - 1.6 * e - (n + sobe) * 6 * e; _topo(ctx, x + dx, yt, e, 6, **k); return yt


def _predio(ctx, x, w, andares, e=10, y=CHAO, c='#5C6FA8', obra=True):
    h = 3 * e
    for i in range(andares):
        crua = obra and i >= andares - 2; ctx.rectangle(x, y - (i + 1) * h, w, h); preencher(ctx, '#C9A27A' if crua else c, lw=6)
        for j in range(4):
            ctx.rectangle(x + w * (j + .22) / 4, y - (i + 1) * h + h * .25, w * .13, h * .5); preencher(ctx, '#3B2E4F' if crua else ('amarelo' if (i * 3 + j) % 5 == 0 else '#BFE3FF'), lw=0)


def _zoom(ctx, t, dur, v, rx):
    """De perto: torre parada, gaiola e parte de cima que sobe. fase: gaiola, solta, macaco, sobe, vao, entra, prende, ciclo."""
    f = v.get('fase', 'gaiola'); e, x, y0, h, w = 40, 520, 760, 240, 96; q = clamp(t / max(dur, .1))
    if f == 'ciclo':
        q = (t / 1.7) % 1; lift = ease_in_out(q / .4) * h; ent = ease_in_out((q - .4) / .3); desl = h * ease_in_out((q - .82) / .18)
    else:
        lift = {'gaiola': 0, 'solta': 34 * ease_in_out((t - .9) / .6), 'macaco': h * .3 * ease_in_out((t - .8) / 1.6), 'sobe': h * (.3 + .7 * ease_in_out((t - .1) / 1.7))}.get(f, h)
        ent = {'entra': ease_in_out((t - .15) / (dur * .85)), 'prende': 1}.get(f, 0); desl = 0
    z, fx, fy = v.get('_z', (1, CX, 700)); ctx.save(); ctx.translate(CX, 700); ctx.scale(z, z); ctx.translate(-fx, -fy)
    ctx.save(); ctx.translate(0, desl); yt = y0 - lift
    for i in range(0, 5):      # torre já montada
        _peca(ctx, x, y0 + (i + 1) * h, w, h, AMA, 13)
    if ent > 0:                # pedaço novo entra pelo lado aberto
        xs = x + 480 * (1 - ent); _peca(ctx, xs, y0, w, h, 'verde', 13)
    ctx.restore(); yg = desl if f == 'ciclo' else 0; yt += yg
    if f in ('vao', 'entra', 'ciclo'):      # trilho que guia o pedaço novo
        ctx.rectangle(x + 40, yt + 4, 520, 18); preencher(ctx, CINZA, lw=7)
    if f == 'entra' and ent < 1:
        for d in (-30, 30):
            ctx.move_to(xs + d, yt + 22); ctx.line_to(xs + d, y0 - h + 6); preencher(ctx, None, lw=8)
    _topo(ctx, x, yt, e, 11, lanca=16, contra=15, carro=0)
    g = ease_out_cubic((t - .15) / .9) if f == 'gaiola' else 1; yc = yt + 520 * (1 - g); L, M = 440, 116      # gaiola pendurada na parte de cima
    segs = [(x - M, yc, x - M, yc + L), (x + M, yc, x + M, yc + L), (x - M, yc, x + M, yc), (x - M, yc + L, x + M, yc + L)]
    segs += [(x - M, yc + 270, x + M, yc + 270), (x - M, yc + 270, x + M, yc + 355), (x + M, yc + 355, x - M, yc + L)]
    _ripas(ctx, segs, AZ, 17)
    if f not in ('gaiola', 'solta'):      # corpo preso na gaiola, haste apoiada na torre
        xj, pe = x - 80, y0 + L + 24 + yg; ctx.rectangle(xj - 11, yc + 250, 22, pe - yc - 250); preencher(ctx, 'branco', lw=7)
        ctx.rectangle(xj - 22, yc + 170, 44, 250); preencher(ctx, 'vermelho', lw=9); ctx.rectangle(xj - 34, pe, 90, 26); preencher(ctx, 'laranja', lw=8)
    if f == 'solta':
        for d in (-w / 2, w / 2):
            k = ease_out_cubic((t - .5) / .7); ctx.arc(x + d + math.copysign(150 * k, d), y0 - 6 + 80 * k * k, 17, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=7)
    if f == 'prende':
        for i, (dx, yy) in enumerate(((-1, y0), (1, y0), (-1, y0 - h), (1, y0 - h))):
            if t > .25 + .3 * i:
                ctx.arc(x + dx * w / 2, yy, 20 * pop(t - .25 - .3 * i, .3), 0, 2 * math.pi); preencher(ctx, 'laranja', lw=8)
    if f in ('macaco', 'sobe'):
        a = 16 * math.sin(t * 7)
        for d in (-250, 250):
            seta(ctx, x + d, yt + 330 + a, x + d, yt + 150 + a, 'verde', lw=26)
    ctx.restore()


def grua(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'cidade'); rx = m in ('conta', 'balanca') or v.get('_rx')
    raiox_fundo(ctx, W, H, t) if rx else fundo(ctx, W, H, '#2C7BD6', '#9AD8FF', t=t, bolinhas=False) if m in ('cidade', 'inicio', 'amarra', 'desce', 'telhado') else fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    if m in ('cidade', 'inicio', 'amarra', 'desce'):
        for i, (nx, ny) in enumerate(((180, 520), (900, 700), (640, 430))):      # nuvens
            xx = (nx + t * (14 + 5 * i)) % 1300 - 100
            for d, r in ((-50, 36), (0, 54), (52, 38)):
                ctx.arc(xx + d, ny, r, 0, 2 * math.pi); preencher(ctx, (1, 1, 1, .5), lw=0)
        ctx.rectangle(0, CHAO, W, H); preencher(ctx, '#6B5B4B', lw=8)
    if m == 'cidade':
        p = 3 + 8 * ease_in_out((t - .1) / 1.5) if v.get('cresce') else 11; n = int(p + 1e-6); _predio(ctx, 500, 260, min(18, int(2 * p - 3)), obra=not v.get('pronto'))
        s = p - n; yt = _longe(ctx, 250, n, sobe=s, novos=1 if v.get('cresce') and t < 1.8 else 0, carro=37, cabo=8 if p > 10.9 else 3, carga='bloco' if p > 10.9 else None)
        if v.get('final') and t > 1.2:
            ctx.arc(273, yt - 3, 54 + 6 * math.sin(t * 6), 0, 2 * math.pi); preencher(ctx, None, lw=12, stroke=cor('vermelho'))
        if v.get('pronto'):
            boneco(ctx, 905, CHAO, 230, 'surpreso', None, t)
    elif m == 'inicio':
        e = 26; d = 150 * (1 - ease_in_out((t - .2) / 1.3)); x = 660; yt = CHAO - 1.6 * e - 10 * e
        ctx.rectangle(x - 4 * e, CHAO - 1.6 * e, 8 * e, 1.6 * e); preencher(ctx, CINZA, lw=9)
        for i in range(2):
            _peca(ctx, x, CHAO - 1.6 * e - i * 5 * e, 2.4 * e, 5 * e, AMA, 9)
        _topo(ctx, x, yt - d, e, 9, lanca=13, contra=6, carro=0)
        ctx.rectangle(70, CHAO - 150, 330, 84); preencher(ctx, 'laranja', lw=11); ret_arredondado(ctx, 330, CHAO - 220, 110, 154, 20); preencher(ctx, 'laranja', lw=11); ctx.rectangle(362, CHAO - 200, 62, 56); preencher(ctx, '#BFE3FF', lw=7)
        for rx_ in (130, 230, 380):
            ctx.arc(rx_, CHAO - 44, 44, 0, 2 * math.pi); preencher(ctx, '#2A2740', lw=9); ctx.arc(rx_, CHAO - 44, 16, 0, 2 * math.pi); preencher(ctx, 'cinza', lw=5)
        for lw, c in ((46, None), (30, cor('laranja'))):
            ctx.move_to(170, CHAO - 170); ctx.line_to(x + 20, 440); preencher(ctx, None, lw=lw, **({'stroke': c} if c else {}))
        ctx.move_to(x + 20, 440); ctx.line_to(x + 20, yt - d - 3.1 * e); preencher(ctx, None, lw=9)
    elif m == 'pecas':
        for i in range(4):
            k = ease_out_cubic((t - .1 - .32 * i) / .4)
            if t > .1 + .32 * i:
                _peca(ctx, CX, 1200 - i * 212 - 900 * (1 - k), 190, 206, ('amarelo', 'laranja', 'verde', 'ciano')[i], 20)
    elif m == 'zoom':
        _zoom(ctx, t, dur, v, rx)
        fase = v.get('fase')
        if fase == 'gaiola':
            texto(ctx, 'GAIOLA', 895, 860, 74, AZ, contorno=16, largura_max=240); seta(ctx, 765, 860, 708, 860, AZ, lw=14)
        elif fase == 'macaco':
            texto(ctx, 'MACACO', 215, 1050, 80, 'vermelho', contorno=16, largura_max=320); seta(ctx, 330, 1000, 420, 930, 'vermelho', lw=16)
        elif fase == 'ciclo':
            q = (t / 1.7) % 1; texto(ctx, 'EMPURRA' if q < .4 else 'ENCAIXA' if q < .7 else 'PRENDE', CX, 300, 120, 'verde', contorno=20)
    elif m == 'balanca':
        e = 12.5; x, y = 390, 760; a = .05 * math.exp(-t * 1.6) * math.cos(t * 6); ctx.save(); ctx.translate(x, y); ctx.rotate(a)
        _topo(ctx, 0, 0, e, 8, lanca=48, contra=16, carro=30, cabo=9, carga='bloco'); ctx.restore()
        for i in range(5):
            _peca(ctx, x, y + (i + 1) * 6 * e, 2.4 * e, 6 * e, AMA, 7)
        k = .6 + .4 * ease_out_cubic(t / .8); xa, xb = x - 14.2 * e, x + 30 * e
        seta(ctx, xa, y + 40, xa, y + 40 + 230 * k, 'vermelho', lw=30); seta(ctx, xb, y + 160, xb, y + 160 + 115 * k, 'verde', lw=22)
        texto(ctx, 'contrapeso', 206, y + 330, 54, 'vermelho', contorno=12, largura_max=290); texto(ctx, 'peso no braço', xb, y + 330, 54, 'verde', contorno=12)
    elif m == 'altura':
        e = 118; b = 1170; k = ease_out_cubic(t / .7)
        for i in range(2):
            ctx.rectangle(500, b - (i + 1) * 3 * e, 480, 3 * e); preencher(ctx, '#5C6FA8', lw=11); ctx.rectangle(484, b - i * 3 * e - 14, 512, 28); preencher(ctx, 'cinza', lw=8)
            ctx.rectangle(760, b - i * 3 * e - 270, 170, 130); preencher(ctx, '#BFE3FF', lw=9)
        boneco(ctx, 620, b - 14, 1.75 * e, 'feliz', None, t, epi=True); boneco(ctx, 620, b - 3 * e - 14, 1.75 * e, 'feliz', None, t + 1, epi=True)
        _peca(ctx, 290, b, 230, 6 * e * k, 'verde', 20)
        seta(ctx, 110, b - 3 * e, 110, b - 6 * e, 'branco', lw=12); seta(ctx, 110, b - 3 * e, 110, b, 'branco', lw=12); texto(ctx, v.get('valor', ''), 290, b - 6 * e - 80, 130 * pop(t - .3, .35), 'verde', contorno=20)
    elif m == 'conta':
        n = min(10, int(max(0, t - .3) / .16)); e = 9
        _peca(ctx, 170, CHAO, 40, 74, AMA, 8)
        for i in range(n):
            _peca(ctx, 170, CHAO - 74 * (i + 1), 40, 74, 'verde', 8)
        texto(ctx, v.get('a', ''), 640, 480, 130, 'branco', contorno=18); texto(ctx, '÷ ' + v.get('b', ''), 640, 640, 130, 'ciano', contorno=18)
        ctx.rectangle(420, 730, 440, 12); preencher(ctx, 'branco', lw=6)
        if t > dur * .55:
            k = pop(t - dur * .55, .35); texto(ctx, v.get('c', ''), 640, 860, 200 * k, 'verde', contorno=24); texto(ctx, 'ENCAIXES', 640, 1020, 100 * k, 'verde', contorno=18)
    elif m == 'amarra':
        _predio(ctx, 420, 270, 19); preso = clamp((t - dur * .5) / .5); dx = 16 * math.sin(t * 5) * (1 - preso)
        yt = _longe(ctx, 250, 11, dx=dx, lanca=46, carro=32, cabo=5, carga='bloco')
        for i, yy in enumerate((900, 670)):
            k = ease_out_cubic((t - dur * .5 - .25 * i) / .35)
            if k > 0:
                ctx.rectangle(420 - 180 * k, yy - 13, 180 * k, 26); preencher(ctx, 'vermelho', lw=8)
    elif m == 'desce':
        p = 11 - 7 * ease_in_out((t - .2) / (dur - .5)); n = int(p); _predio(ctx, 660, 270, 19, obra=False); _longe(ctx, 300, n, sobe=p - n, lanca=33, contra=14, carro=10, cabo=5, carga='peca')
        seta(ctx, 100, 760 + 14 * math.sin(t * 6), 100, 1060 + 14 * math.sin(t * 6), 'vermelho', lw=28)
    elif m == 'telhado':
        e = 17; b = 900; ctx.rectangle(400, b, W, H); preencher(ctx, '#5C6FA8', lw=11); ctx.rectangle(380, b - 24, W, 48); preencher(ctx, 'cinza', lw=9)
        for i in range(7):
            for j in range(4):
                ctx.rectangle(460 + j * 150, b + 70 + i * 130, 84, 78); preencher(ctx, 'amarelo' if (i + j) % 3 == 0 else '#BFE3FF', lw=7)
        x = 210
        for i in range(12):
            _peca(ctx, x, 700 + (i + 1) * 6 * e, 2.4 * e, 6 * e, AMA, 8)
        ctx.rectangle(x - 1.5 * e, 700 - 1.4 * e, 3 * e, 1.4 * e); preencher(ctx, CINZA, lw=8); _viga(ctx, x - 9 * e, x, 700 - 1.4 * e, 1.1 * e, 2.6 * e, AMA, 6)
        s = ease_in_out((t - .3) / 1.6); bx, by = 700, b - 24; px, py = bx - 170 + 60 * s, 420      # guindaste pequeno no telhado
        ctx.rectangle(bx - 70, by - 46, 190, 46); preencher(ctx, 'laranja', lw=9); _ripas(ctx, [(bx, by - 46, px, py), (bx + 70, by - 46, px, py), (bx + 70, by - 46, bx + 80, by - 200), (bx + 80, by - 200, px, py)], 'laranja', 12)
        yp = 610 - 70 * s; ctx.move_to(px, py); ctx.line_to(px, yp - 1.7 * e); preencher(ctx, None, lw=8); _viga(ctx, px - 150, px + 150, yp, 1.7 * e, 2.6 * e, AMA, 7)
        texto(ctx, 'o pequeno', 480, 800, 62, 'laranja', contorno=14); texto(ctx, 'o grandão', 215, 560, 62, AMA, contorno=14)
    _tela(ctx, v, t, y=290)
