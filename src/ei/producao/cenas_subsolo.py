"""Cena do subsolo cavado ao lado de um prédio (formato "obra que dá errado").

Corte da rua: o vizinho à esquerda, o buraco à direita. Cada modo é um passo da história, e o desenho guarda o que já
foi construído. Modos do corte: gancho, cavar, desaba, volta, parede, cavar2, tomba, furar, esticar, fileiras, lajes,
segura, solta, garagem. Modos da vala (zoom no lugar da parede): garra, fecha, lama, empurra, gaiola, concreto, pronta.
Escala do corte: 540 px = 9 m (três andares). Geologia, espessuras e ângulos são esquemáticos.
"""
import math
import random

import cairocffi as cairo

from . import H, W
from .cenas_junta import carro
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, pop, preencher, ret_arredondado, seta, set_cor, texto

CX = W / 2
SOLO, FUNDO_Y, PX, EP = 640, 1180, 470, 44      # nível da rua, fundo do buraco, face do buraco, espessura da parede
PE = 1290                                        # pé da parede, abaixo do fundo do buraco
ANDAR = (FUNDO_Y - SOLO) / 3
_cache = {}


def _ceu(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, SOLO)
    g.add_color_stop_rgb(0, *cor('#1A1546')); g.add_color_stop_rgb(.55, *cor('#3D3A8C')); g.add_color_stop_rgb(1, *cor('#F08A5D'))
    ctx.set_source(g); ctx.paint()
    rnd = random.Random(4)
    for _ in range(26):      # estrelas que piscam
        x, y = rnd.uniform(0, W), rnd.uniform(0, 380); a = .25 + .25 * math.sin(t * rnd.uniform(1, 3) + x)
        ctx.arc(x, y, rnd.uniform(1.5, 3.5), 0, 2 * math.pi); set_cor(ctx, (1, 1, 1, a)); ctx.fill()
    x = -40
    while x < W + 60:        # cidade ao fundo
        w, h = rnd.uniform(70, 150), rnd.uniform(90, 250)
        ctx.rectangle(x - t * 2, SOLO - h, w, h); set_cor(ctx, cor('#2B2760', .8)); ctx.fill(); x += w + rnd.uniform(4, 26)


def _terra(alto=W, largo=H):
    """Textura da terra em camadas, desenhada uma vez só."""
    if 'terra' in _cache:
        return _cache['terra']
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 80, H); c = cairo.Context(s); rnd = random.Random(11)
    faixas = [(SOLO, '#8A5A3A'), (SOLO + 150, '#A06A3E'), (SOLO + 330, '#7C4B33'), (SOLO + 520, '#5E3A30'), (H, None)]
    for (y0, tom), (y1, _) in zip(faixas, faixas[1:]):
        c.move_to(0, H); c.line_to(0, y0)
        for i in range(0, W + 120, 40):
            c.line_to(i, y0 + (10 * math.sin(i / 90 + y0) if y0 > SOLO else 0))
        c.line_to(W + 80, H); c.close_path(); set_cor(c, tom); c.fill()
    for _ in range(420):
        x, y, r = rnd.uniform(0, W + 80), rnd.uniform(SOLO + 24, H), rnd.uniform(2, 9)
        c.save(); c.translate(x, y); c.rotate(rnd.uniform(0, 3)); c.scale(1.5, 1); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        set_cor(c, cor(rnd.choice(['#C99A6B', '#3E2622', '#B98755', '#4A2E28']), rnd.uniform(.3, .75))); c.fill()
    _cache['terra'] = s
    return s


def _solo(ctx):
    ctx.save(); ctx.rectangle(-40, SOLO, W + 80, H); ctx.clip()
    ctx.set_source_surface(_terra(), -40, 0); ctx.paint(); ctx.restore()
    ctx.move_to(-40, SOLO); ctx.line_to(W + 40, SOLO); preencher(ctx, None, lw=16, stroke=cor('#4CC36B'))


def _vizinho(ctx, t, ang=0.0, dx=0.0, dy=0.0, susto=False):
    """O prédio do lado, com gente na janela. Gira pelo canto de baixo, do lado do buraco."""
    ctx.save(); ctx.translate(398 + dx, SOLO + dy); ctx.rotate(ang); ctx.translate(-398, -SOLO)
    for x, y, w, h, c in ((60, SOLO, 338, 54, '#77798F'), (46, 330, 352, SOLO - 330, '#F2C14E'), (34, 306, 376, 30, '#C9952B')):
        ctx.rectangle(x, y, w, h); preencher(ctx, c, lw=9)
    for i in range(3):
        for j in range(3):
            x, y = 76 + j * 108, 358 + i * 92; acesa = (i * 3 + j) % 4 != 2
            ret_arredondado(ctx, x, y, 74, 62, 8); preencher(ctx, '#FFF2B0' if acesa else '#3B4A7A', lw=7)
            if (i, j) == (1, 2):      # o morador que acompanha a obra
                ctx.save(); ctx.rectangle(x + 4, y + 4, 66, 54); ctx.clip()
                boneco(ctx, x + 37, y + 128, 128, 'surpreso' if susto else 'feliz', None, t, 'rosa'); ctx.restore()
            else:
                ctx.move_to(x + 37, y); ctx.line_to(x + 37, y + 62); preencher(ctx, None, lw=5)
    ctx.restore()


def _buraco(ctx, prof, x0=PX):
    """Vão já cavado, com a luz caindo para o fundo."""
    if prof <= 0:
        return
    y1 = SOLO + (FUNDO_Y - SOLO) * prof
    g = cairo.LinearGradient(0, SOLO, 0, y1 + 40)
    g.add_color_stop_rgb(0, *cor('#6A6FB0')); g.add_color_stop_rgb(1, *cor('#2A2450'))
    ctx.rectangle(x0, SOLO - 9, W + 60 - x0, y1 - SOLO + 9); ctx.set_source(g); ctx.fill()
    ctx.move_to(x0, SOLO); ctx.line_to(x0, y1); ctx.line_to(W + 60, y1); preencher(ctx, None, lw=10)


def _escavadeira(ctx, x, y, t, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); a = .22 * math.sin(t * 2.6)
    ret_arredondado(ctx, -95, -46, 190, 46, 22); preencher(ctx, '#33334A', lw=8)
    for i in range(4):
        ctx.arc(-66 + i * 44, -23, 12, 0, 2 * math.pi); preencher(ctx, '#8D93A8', lw=5)
    ret_arredondado(ctx, -78, -126, 150, 78, 14); preencher(ctx, 'amarelo', lw=8)
    ret_arredondado(ctx, -66, -186, 74, 70, 10); preencher(ctx, '#BFE9FF', lw=8)
    ctx.save(); ctx.translate(-70, -110); ctx.rotate(a)
    ctx.move_to(0, 0); ctx.line_to(-96, -96); ctx.line_to(-176, -6); preencher(ctx, None, lw=34)
    ctx.move_to(0, 0); ctx.line_to(-96, -96); ctx.line_to(-176, -6); preencher(ctx, None, lw=20, stroke=cor('laranja'))
    ctx.move_to(-206, -16); ctx.line_to(-146, -16); ctx.line_to(-152, 42); ctx.line_to(-214, 30); ctx.close_path(); preencher(ctx, '#8D93A8', lw=8)
    ctx.restore(); ctx.restore()


def _parede(ctx, ang=0.0, flecha=0.0, brilho=0.0, c='#D9DCE6'):
    """Parede de concreto enterrada; ang gira pelo pé, como régua espetada na areia."""
    ctx.save(); ctx.translate(PX - EP / 2, PE); ctx.rotate(ang); ctx.translate(-(PX - EP / 2), -PE)
    topo, n = SOLO - 16, 16
    def x(f):
        return flecha * math.sin(math.pi * f)
    ctx.move_to(PX - EP, topo)
    for i in range(n + 1):
        ctx.line_to(PX + x(i / n), topo + (PE - topo) * i / n)
    for i in range(n, -1, -1):
        ctx.line_to(PX - EP + x(i / n), topo + (PE - topo) * i / n)
    ctx.close_path(); preencher(ctx, c, lw=9)
    if brilho:
        ctx.move_to(PX - EP / 2, topo + 20); ctx.line_to(PX - EP / 2, PE - 20); preencher(ctx, None, lw=12, stroke=cor('ciano', brilho))
    ctx.restore()


CABOS = (720, 880, 1040)


def _cabo(ctx, y, k, t, tenso=0.0, alfa=1.0):
    """Cabo ancorado: entra pela parede e desce por baixo do vizinho. k = quanto já entrou."""
    ang, comp = math.radians(155), 430 * k      # 25 graus abaixo da horizontal, para dentro da terra
    x0, y0 = PX + 8, y; x1, y1 = x0 + math.cos(ang) * comp, y0 + math.sin(ang) * comp
    if k > .72:      # bulbo de cimento na ponta
        b = (k - .72) / .28 * 130
        ctx.move_to(x1, y1); ctx.line_to(x1 - math.cos(ang) * b, y1 - math.sin(ang) * b); preencher(ctx, None, lw=40, stroke=(.08, .07, .16, alfa))
        ctx.move_to(x1, y1); ctx.line_to(x1 - math.cos(ang) * b, y1 - math.sin(ang) * b); preencher(ctx, None, lw=26, stroke=cor('cinza', alfa))
    ctx.move_to(x0, y0); ctx.line_to(x1, y1); preencher(ctx, None, lw=17, stroke=(.08, .07, .16, alfa))
    ctx.move_to(x0, y0); ctx.line_to(x1, y1); preencher(ctx, None, lw=9, stroke=cor('ciano' if tenso else 'amarelo', alfa))
    if tenso:        # a força correndo pelo cabo
        for i in range(3):
            f = (t * .9 + i / 3) % 1
            ctx.arc(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 9, 0, 2 * math.pi); set_cor(ctx, cor('branco', alfa * tenso)); ctx.fill()
    ret_arredondado(ctx, PX - 4, y - 24, 26, 48, 6); preencher(ctx, cor('laranja', alfa), lw=7 if alfa > .5 else 0)


def _empurrao(ctx, t, k=1.0, c='vermelho'):
    """A terra empurra mais no fundo: seta cresce com a fundura."""
    for i in range(5):
        y = SOLO + 90 + i * 100; L = (50 + i * 42) * k; d = 12 * math.sin(t * 7 + i)
        if L > 26:
            seta(ctx, PX - EP - 18 - L + d, y, PX - EP - 10 + d * .3, y, c, lw=16)


def _lajes(ctx, n, t, destaque=False):
    """Lajes de baixo para cima, com a última descendo no lugar."""
    for i in range(4):
        q = clamp(n - i)
        if q <= 0:
            continue
        y = FUNDO_Y - i * ANDAR - (1 - ease_out_cubic(q)) * 70
        for x in (760, 1020):
            if i:
                ctx.rectangle(x - 17, y, 34, ANDAR * q); preencher(ctx, '#8D93A8', lw=7)
        ctx.rectangle(PX, y - 15, W, 30); preencher(ctx, 'ciano' if destaque else '#D9DCE6', lw=8)
        if destaque:
            seta(ctx, PX + 250 + 14 * math.sin(t * 6 + i), y, PX + 30, y, 'branco', lw=12)


def _poeira(ctx, x, y, t, n=14, r=52):
    rnd = random.Random(5)
    for _ in range(n):
        a, v = rnd.uniform(math.pi, 2 * math.pi), rnd.uniform(60, 260); k = clamp(t / 1.3)
        ctx.arc(x + math.cos(a) * v * k, y + math.sin(a) * v * k * .6, r * rnd.uniform(.4, 1) * (.5 + k), 0, 2 * math.pi)
        set_cor(ctx, cor('#C9A27A', .5 * (1 - k))); ctx.fill()


def _desabado(ctx, k, t):
    """A cunha de terra escorrega para dentro do buraco e leva o vizinho."""
    _ceu(ctx, t); _solo(ctx); _buraco(ctx, 1)
    ctx.move_to(150, SOLO - 8); ctx.line_to(PX + 6, SOLO - 8); ctx.line_to(PX + 6, FUNDO_Y - 20); ctx.close_path()      # vazio deixado pela cunha
    set_cor(ctx, cor('#4A3350')); ctx.fill()
    ctx.save(); ctx.rectangle(0, 0, W, FUNDO_Y); ctx.clip(); ctx.translate(250 * k, 300 * k); ctx.rotate(.10 * k)
    ctx.move_to(150, SOLO); ctx.line_to(PX, SOLO); ctx.line_to(PX, FUNDO_Y - 20); ctx.close_path(); ctx.clip()
    ctx.set_source_surface(_terra(), -40, 0); ctx.paint(); ctx.restore()
    _vizinho(ctx, t, .44 * k, 150 * k, 190 * k, susto=True)
    ctx.move_to(PX - 90 * k, FUNDO_Y)                        # monte no fundo
    for i in range(9):
        ctx.line_to(PX + i * 70, FUNDO_Y - 210 * k * math.exp(-((i - 2.2) / 2.6) ** 2) - 10 * k * math.sin(i * 2.1))
    ctx.line_to(W + 60, FUNDO_Y); ctx.close_path(); preencher(ctx, '#A06A3E', lw=8 if k > .05 else 0)


# --- zoom na vala ---------------------------------------------------------------------------------------------------
VX0, VX1, VTOPO, VFUNDO = 410, 670, 560, 1210


def _vala(ctx, t, m, k):
    _ceu(ctx, t)
    ctx.save(); ctx.rectangle(0, VTOPO, W, H); ctx.clip(); ctx.translate(0, -120); ctx.translate(CX, 0); ctx.scale(1.35, 1.1); ctx.translate(-CX, 0)
    ctx.set_source_surface(_terra(), -40, 0); ctx.paint(); ctx.restore()
    ctx.move_to(0, VTOPO); ctx.line_to(W, VTOPO); preencher(ctx, None, lw=18, stroke=cor('#4CC36B'))
    prof = {'garra': .18 + .82 * k, 'fecha': 1}.get(m, 1); yf = VTOPO + (VFUNDO - VTOPO) * prof
    aperto = 86 * ease_in_out(k) if m == 'fecha' else 0
    def lado(s, y):      # paredes da vala; quando fecha, estufa no meio
        f = clamp((y - VTOPO) / (VFUNDO - VTOPO)); return (VX0 if s < 0 else VX1) - s * aperto * math.sin(math.pi * clamp(f * 1.05)) * (1 + .05 * math.sin(t * 20 + y))
    ys = [VTOPO - 9 + (yf - VTOPO + 9) * i / 16 for i in range(17)]
    def contorno():
        ctx.move_to(lado(-1, ys[0]), ys[0])
        for y in ys[1:]:
            ctx.line_to(lado(-1, y), y)
        for y in reversed(ys):
            ctx.line_to(lado(1, y), y)
        ctx.close_path()
    contorno(); preencher(ctx, '#2A2450', lw=10)
    nivel = {'lama': ease_in_out(k), 'empurra': 1, 'gaiola': 1, 'concreto': 1}.get(m, 0)
    if nivel:
        y0 = yf - (yf - VTOPO - 26) * nivel
        ctx.save(); contorno(); ctx.clip(); ctx.move_to(0, H); ctx.line_to(0, y0)
        for i in range(0, W + 40, 30):
            ctx.line_to(i, y0 + 8 * math.sin(i / 26 + t * 5))
        ctx.line_to(W, H); ctx.close_path(); set_cor(ctx, '#B9A06A'); ctx.fill()
        rnd = random.Random(3)
        for _ in range(26):      # a lama é viva: grumos girando
            x = rnd.uniform(VX0, VX1); y = y0 + (rnd.uniform(0, yf - VTOPO) + t * rnd.uniform(-40, 40)) % max(1, yf - y0)
            ctx.arc(x + 10 * math.sin(t * 2 + y), y, rnd.uniform(5, 15), 0, 2 * math.pi); set_cor(ctx, cor('#8E7847', .55)); ctx.fill()
        ctx.restore()
    if m in ('gaiola', 'concreto'):
        dy = -(1 - ease_out_cubic(k)) * 560 if m == 'gaiola' else 0
        ctx.save(); ctx.rectangle(0, 350, W, VFUNDO - 350 - 14); ctx.clip()
        for x in (VX0 + 36, VX0 + 99, VX1 - 99, VX1 - 36):
            ctx.move_to(x, VTOPO + 10 + dy); ctx.line_to(x, VFUNDO - 30 + dy); preencher(ctx, None, lw=17)
            ctx.move_to(x, VTOPO + 10 + dy); ctx.line_to(x, VFUNDO - 30 + dy); preencher(ctx, None, lw=9, stroke=cor('laranja'))
        for i in range(12):
            y = VTOPO + 36 + i * 50 + dy
            ctx.move_to(VX0 + 26, y); ctx.line_to(VX1 - 26, y); preencher(ctx, None, lw=8, stroke=cor('laranja'))
        if m == 'gaiola':
            ctx.move_to(CX, 350); ctx.line_to(CX, max(350, VTOPO + 10 + dy)); preencher(ctx, None, lw=8)
        ctx.restore()
    if m == 'concreto':
        y0 = VFUNDO - (VFUNDO - VTOPO - 20) * k
        ctx.save(); contorno(); ctx.clip(); ctx.rectangle(0, y0, W, H); set_cor(ctx, '#D9DCE6'); ctx.fill()
        ctx.move_to(0, y0); ctx.line_to(W, y0); preencher(ctx, None, lw=9); ctx.restore()
        ctx.rectangle(CX - 22, 450, 44, max(120, y0 + 40 - 450)); preencher(ctx, '#8D93A8', lw=8)
        ctx.move_to(CX - 90, 372); ctx.line_to(CX + 90, 372); ctx.line_to(CX + 26, 456); ctx.line_to(CX - 26, 456); ctx.close_path(); preencher(ctx, 'amarelo', lw=8)
        for s in (-1, 1):      # a lama sai por cima
            for i in range(4):
                f = (t * 1.1 + i / 4) % 1; x = CX + s * (150 + 250 * f); y = VTOPO - 20 - 150 * math.sin(math.pi * f)
                ctx.arc(x, y, 20 - 8 * f, 0, 2 * math.pi); preencher(ctx, '#B9A06A', lw=5)
    if m == 'pronta':
        contorno(); preencher(ctx, '#D9DCE6', lw=10)
        ctx.move_to(CX, VTOPO + 30); ctx.line_to(CX, VFUNDO - 30); preencher(ctx, None, lw=14, stroke=cor('ciano', .5 + .4 * math.sin(t * 5)))
    if m == 'garra':
        y = yf - 120 + 16 * math.sin(t * 9); ab = .3 + .3 * abs(math.sin(t * 4))
        ctx.move_to(CX, 350); ctx.line_to(CX, y - 90); preencher(ctx, None, lw=12)
        ctx.rectangle(CX - 74, y - 110, 148, 60); preencher(ctx, 'amarelo', lw=8)
        for s in (-1, 1):
            ctx.save(); ctx.translate(CX + s * 58, y - 50); ctx.rotate(-s * ab)
            ctx.move_to(-s * 58, 0); ctx.line_to(s * 30, 0); ctx.line_to(s * 24, 84); ctx.line_to(-s * 44, 124); ctx.close_path(); preencher(ctx, '#8D93A8', lw=8); ctx.restore()
    if m == 'fecha':
        for s in (-1, 1):
            for i in range(3):
                y = VTOPO + 170 + i * 160; d = 16 * math.sin(t * 8 + i)
                seta(ctx, CX + s * (430 + d), y, CX + s * (210 + d), y, 'vermelho', lw=20)
    if m == 'empurra':
        for s in (-1, 1):
            for i in range(3):
                y = VTOPO + 190 + i * 160; d = 12 * math.sin(t * 6 + i)
                seta(ctx, CX + s * (400 + d), y, CX + s * 190, y, 'vermelho', lw=18)
                seta(ctx, CX + s * 20, y + 52, CX + s * (122 + d * .4), y + 52, 'branco', lw=18)


VALA = {'garra', 'fecha', 'lama', 'empurra', 'gaiola', 'concreto', 'pronta'}


def subsolo(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'gancho'); k = clamp(t / max(.7, dur * .8)); e = ease_in_out(k)
    if m in VALA:
        _vala(ctx, t, m, k); return _tela(ctx, v, t, y=290)
    if m == 'desaba':
        q = clamp((t - .25) / max(.8, dur * .5)) ** 2
        ctx.save(); ctx.translate(10 * math.sin(t * 50) * (0 < q < 1), 6 * math.cos(t * 43) * (0 < q < 1))
        _desabado(ctx, q, t); ctx.restore()
        if q > .5:
            _poeira(ctx, PX + 120, FUNDO_Y - 120, t - .25 - dur * .3, 22, 90)
        return _tela(ctx, v, t, y=230)
    if m == 'volta':
        _desabado(ctx, (1 - ease_in_out(clamp(t / (dur * .75)))) ** 1.2, 9 - t)
        for i in range(7):      # faixas de fita voltando
            ctx.rectangle(0, (i * 290 - t * 900) % H, W, 12 + 8 * (i % 3)); set_cor(ctx, (1, 1, 1, .22)); ctx.fill()
        for i in range(2):
            x = 470 + i * 120 - 14 * math.sin(t * 8)
            ctx.move_to(x, 800); ctx.line_to(x + 110, 720); ctx.line_to(x + 110, 880); ctx.close_path(); preencher(ctx, 'branco', lw=12)
        return _tela(ctx, v, t, y=230)
    cava = clamp((t - .75 * dur) / max(.3, .23 * dur))      # cavar2: chão inteiro até o "Agora sim"
    prof = {'gancho': 1, 'cavar': .12 + .88 * e, 'parede': 0, 'cavar2': .55 * cava, 'tomba': .55 + .45 * clamp(k * 2), 'furar': .36, 'esticar': .36,
            'fileiras': .36 + .64 * e}.get(m, 1)
    ang = {'tomba': .105 * ease_in_out(clamp((k - .2) / .8)) * (1 + .05 * math.sin(t * 9)), 'furar': .035, 'esticar': .035 * (1 - ease_out_cubic(clamp(k * 1.7)))}.get(m, 0)
    balanco = .018 * math.sin(t * 7) * math.exp(-t * .25) if m == 'gancho' else 0
    queda = {'tomba': .055 * e}.get(m, 0)
    _ceu(ctx, t); _solo(ctx)
    _buraco(ctx, prof)
    if ang > 0:           # vão entre a terra e a parede inclinada
        ctx.move_to(PX - EP, SOLO - 8); ctx.line_to(PX + math.sin(ang) * (PE - SOLO), SOLO - 8); ctx.line_to(PX - EP / 2, PE); ctx.close_path(); set_cor(ctx, '#7C4B33'); ctx.fill()
    _vizinho(ctx, t, balanco + queda, 0, 26 * queda / .055 if queda else 0, susto=m in ('gancho', 'cavar', 'tomba', 'furar'))
    if m not in ('gancho', 'cavar'):
        _parede(ctx, ang, brilho=.5 + .4 * math.sin(t * 5) if m in ('parede', 'segura') else 0)
    if m in ('gancho', 'cavar', 'cavar2', 'fileiras'):
        _escavadeira(ctx, 850 + (20 * math.sin(t) if m == 'gancho' else 0), SOLO + (FUNDO_Y - SOLO) * prof - 4, t if m != 'cavar2' else max(0.0, t - .75 * dur), .95)
    if m in ('gancho', 'cavar'):      # torrões soltando da beirada
        for i in range(5):
            f = (t * .8 + i / 5) % 1
            ctx.arc(PX + 12 + i * 9 + 40 * f, SOLO + 30 + i * 30 + (prof * 540 - 40) * f * f, 13 - i, 0, 2 * math.pi); preencher(ctx, '#8A5A3A', lw=5)
    if m == 'tomba':
        _empurrao(ctx, t, clamp(k * 2.4))
    if m == 'furar':
        _cabo(ctx, CABOS[0], ease_in_out(clamp(k * 1.05)), t)
        if k < .95:
            ctx.save(); ctx.translate(PX + 20, CABOS[0]); ctx.rotate(math.radians(-25)); ctx.rectangle(0, -26, 190, 52); preencher(ctx, 'amarelo', lw=8)
            ctx.rectangle(190, -44, 70, 88); preencher(ctx, '#33334A', lw=8); ctx.restore()
    if m == 'esticar':
        _cabo(ctx, CABOS[0], 1, t, tenso=clamp(k * 3))
        q = clamp(t / .5); seta(ctx, PX + 60, CABOS[0], PX + 60 + 230 * q + 8 * math.sin(t * 14), CABOS[0] - 2, 'verde', lw=22)
    if m == 'fileiras':
        for i, y in enumerate(CABOS):
            q = clamp((e - (0, .28, .62)[i]) / .25) if i else 1
            if q > 0:
                _cabo(ctx, y, q, t, tenso=1 if q >= 1 else 0)
    if m == 'lajes':
        for y in CABOS:
            _cabo(ctx, y, 1, t, tenso=1)
        _lajes(ctx, 4.2 * k, t)
    if m == 'segura':
        for y in CABOS:
            _cabo(ctx, y, 1, t, tenso=.4, alfa=.55)
        _lajes(ctx, 4, t, destaque=True); _empurrao(ctx, t, .8)
    if m == 'solta':
        _lajes(ctx, 4, t)
        for i, y in enumerate(CABOS):
            a = 1 - clamp((k - .12 - i * .22) / .18)
            if a > 0:
                _cabo(ctx, y, 1, t, alfa=a)
            if 0 < a < 1:
                texto(ctx, 'CLEC', PX + 170, y - 46, 76, 'branco', contorno=14)
    if m == 'garagem':
        _lajes(ctx, 4, t)
        for i, (c, x) in enumerate((('vermelho', 640), ('verde', 900), ('rosa', 700))):
            xx = x + (1 - ease_out_cubic(clamp((t - i * .25) / .9))) * 620; carro(ctx, xx, FUNDO_Y - i * ANDAR - 16, 190, c)
        _empurrao(ctx, t, .8)
    if v.get('valor'):
        q = pop(t - .35, .4) if t > .35 else 0
        if q > .01:
            texto(ctx, v['valor'], 770, 430, 190 * q, 'amarelo', contorno=26, largura_max=560)
            texto(ctx, v.get('rotulo', ''), 770, 545, 50, 'branco', contorno=12, largura_max=560)
    _tela(ctx, v, t, y=230)
