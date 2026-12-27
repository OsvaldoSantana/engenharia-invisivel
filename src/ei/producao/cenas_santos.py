"""Prédios inclinados de Santos. Modos: rua, lista, corte, soma (raio-x), esponja, lados, metro, conta, porta, estacas, prumo. Inclinação ampliada; só 'estacas' tem escala (6,4 px por m)."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
AREIA, ARGILA, FIRME = '#EBCB82', '#6E5A8C', '#5B4636'
CHAO, FA, FB = 690, 850, 1040      # chão, fundo da areia, fundo da argila


def _aviso(ctx, y=165, s='INCLINAÇÃO AMPLIADA · SEM ESCALA'):
    texto(ctx, s, CX, y, 46, 'branco', contorno=10)


def _predio(ctx, x, y, w, h, ang, c='ciano', rx=False, raso=34, and_=11):
    """(x, y) = meio da base no chão; ang > 0 inclina para a direita; raso = altura da fundação enterrada."""
    lin = cor('raiox_linha') if rx else (.08, .07, .16); ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    if raso:
        ctx.rectangle(-w * .62, 0, w * 1.24, raso); preencher(ctx, cor('cinza', .5) if rx else 'cinza', lw=8, stroke=lin)
    ctx.rectangle(-w / 2, -h, w, h); preencher(ctx, cor(c, .3) if rx else c, lw=10, stroke=lin); hf = h / and_
    for i in range(and_):
        for j in range(3):
            ctx.rectangle(-w * .38 + j * w * .28, -h + i * hf + hf * .24, w * .2, hf * .5); preencher(ctx, cor('raiox_linha', .35) if rx else ('amarelo' if (i * 3 + j) % 4 == 0 else '#24406B'), lw=0)
    ctx.restore()


def _solo(ctx, rx, afunda=lambda x: 0.0, fa=FA, fb=FB, chao=CHAO):
    """Camadas; afunda(x) é quanto a areia desce e espreme a argila naquele ponto."""
    lin = cor('raiox_linha') if rx else (.08, .07, .16); a = .55 if rx else 1
    ctx.rectangle(-20, fb, W + 40, H); preencher(ctx, cor(FIRME, a), lw=8, stroke=lin)
    for c, topo, fundo_ in ((ARGILA, lambda x: fa + afunda(x), lambda x: fb), (AREIA, lambda x: chao + afunda(x) * .9, lambda x: fa + afunda(x))):
        xs = list(range(-20, W + 40, 20)); ctx.move_to(-20, topo(-20))
        for x in xs:
            ctx.line_to(x, topo(x))
        for x in reversed(xs):
            ctx.line_to(x, fundo_(x))
        ctx.close_path(); preencher(ctx, cor(c, a), lw=8, stroke=lin)


def _praia(ctx, t, chao=1090):
    ctx.rectangle(-20, 940, W + 40, 200); preencher(ctx, '#2F8FD8', lw=8)
    for i in range(4):
        x = (i * 300 + t * 50) % (W + 200) - 100; ctx.move_to(x, 975 + 28 * (i % 2)); ctx.line_to(x + 110, 975 + 28 * (i % 2)); preencher(ctx, None, lw=8, stroke=(1, 1, 1, .5))
    ctx.rectangle(-20, chao, W + 40, H); preencher(ctx, AREIA, lw=9)


def _palmeira(ctx, x, y, s, t):
    b = .05 * math.sin(t * 2); ctx.move_to(x, y); ctx.curve_to(x + .06 * s, y - .4 * s, x + .02 * s, y - .7 * s, x + .1 * s, y - s); preencher(ctx, None, lw=.13 * s); ctx.move_to(x, y); ctx.curve_to(x + .06 * s, y - .4 * s, x + .02 * s, y - .7 * s, x + .1 * s, y - s); preencher(ctx, None, lw=.08 * s, stroke=cor('#A8713E'))
    for a in (-2.9, -2.2, -1.2, -.3, .35, 2.8):
        ctx.save(); ctx.translate(x + .1 * s, y - s); ctx.rotate(a + b); ctx.move_to(0, 0); ctx.curve_to(.18 * s, -.14 * s, .4 * s, -.1 * s, .5 * s, .08 * s); ctx.curve_to(.35 * s, .04 * s, .16 * s, .04 * s, 0, 0); preencher(ctx, 'verde_escuro', lw=6); ctx.restore()


def _camadas(ctx, v):
    for nome, y, c in ((v.get('l1', ''), (CHAO + FA) / 2 + 22, 'branco'), (v.get('l2', ''), (FA + FB) / 2 + 12, 'branco'), (v.get('l3', ''), FB + 66, 'branco')):
        if nome:
            texto(ctx, nome, 40 if v.get('_esq') else CX, y, 62, c, ancora='esquerda' if v.get('_esq') else 'centro', contorno=14)


def santos(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'rua'); k = ease_out_cubic(t / .7); rx = m == 'soma' or bool(v.get('_rx'))
    raiox_fundo(ctx, W, H, t) if rx else fundo(ctx, W, H, *(('noite1', 'roxo') if m in ('conta', 'metro', 'esponja') else ('#3FA7E0', '#BFE9FF')), t=t, bolinhas=m in ('conta', 'metro', 'esponja'))
    if m == 'rua':
        g = ease_in_out(clamp(t / 1.1)); _praia(ctx, t); o = .008 * math.sin(t * 2)
        _predio(ctx, 330, 1100, 250, 640, .085 * g + o, 'rosa', raso=0); _predio(ctx, 690, 1100, 230, 590, -.095 * g - o, 'laranja', raso=0); _palmeira(ctx, 930, 1130, 330, t); boneco(ctx, 110, 1150, 250, 'surpreso', 'aponta', t)
    elif m == 'lista':
        _praia(ctx, t, 1060)
        for i in range(5):
            if t > i * .12:
                _predio(ctx, 130 + i * 205, 1080, 120, (430, 360, 470, 390, 440)[i] * pop(t - i * .12), (.08, -.06, .07, -.09, .06)[i], ('rosa', 'laranja', 'ciano', 'verde', 'amarelo')[i], raso=0, and_=9)
        texto(ctx, v.get('valor', ''), CX, 330, 210 * pop(t, .4), 'amarelo', contorno=28); texto(ctx, v.get('rotulo', ''), CX, 480, 66, 'branco', contorno=14)
    elif m == 'corte':      # um prédio só; afunda e inclina conforme o roteiro
        g = ease_in_out(clamp(t / (dur * .8))); d, a = v.get('_desce', 0) * g, v.get('_ang', 0) * g; x = v.get('px', 540)
        _solo(ctx, rx, lambda q: (d + (q - x) * math.tan(a) * .8) * math.exp(-((q - x) / 210) ** 4)); _predio(ctx, x, CHAO + d * .9, 190, 300, a, 'rosa', rx)
        if v.get('_agua'):
            for i in range(8):      # a água sai devagar da argila, para os lados
                s = -1 if i % 2 else 1; q = (t * .22 + i * .125) % 1; gx, gy = x + s * (130 + 330 * q), 930 + 26 * ((i * 3) % 4) ; ctx.new_path(); ctx.arc(gx, gy, 17, 0, 2 * math.pi); preencher(ctx, cor('ciano', min(1, 4 * (1 - q))), lw=5)
        if v.get('_pula'):
            boneco(ctx, 200, CHAO - 60 * abs(math.sin(t * 4)), 260, 'feliz', 'comemora', t)
        if v.get('aponta'):
            seta(ctx, 830, CHAO - 130, x + 130, CHAO + 18, 'amarelo', lw=18); texto(ctx, v['aponta'], 800, CHAO - 190, 64, 'amarelo', contorno=14, largura_max=460)
        _camadas(ctx, v)
    elif m == 'soma':      # dois vizinhos: o peso se espalha e se soma no meio
        g = ease_in_out(clamp((t - .4) / (dur * .6))) if v.get('_torce') else 0; f = lambda q: 62 * g * math.exp(-((q - CX) / 250) ** 2); _solo(ctx, True, f)
        for x, s in ((330, 1), (750, -1)):
            for j in range(3):
                q = (t * .6 + j / 3) % 1; ctx.save(); ctx.translate(x, CHAO + 34); ctx.scale(1, .95); ctx.new_path(); ctx.arc(0, 0, 90 + 230 * q, .12, math.pi - .12); ctx.restore(); preencher(ctx, None, lw=11, stroke=cor('laranja', .9 * (1 - q)))
            _predio(ctx, x, CHAO + f(x) * .9, 170, 300, s * .1 * g, 'rosa' if s > 0 else 'laranja', True)
        z = 1 + .08 * math.sin(t * 6); seta(ctx, CX, CHAO + 40, CX, CHAO + 40 + 150 * z, 'vermelho', lw=34); texto(ctx, v.get('meio', ''), CX, 975, 76, 'vermelho', contorno=16)
    elif m == 'esponja':
        g = ease_in_out(clamp((t - .3) / (dur * .7))); h = 300 - 130 * g; y = 1060; ctx.rectangle(0, y, W, H); preencher(ctx, '#3A2A66', lw=8)
        ret_arredondado(ctx, 220 - 20 * g, y - h, 640 + 40 * g, h, 46); preencher(ctx, 'amarelo', lw=12)
        for i in range(14):
            ctx.save(); ctx.translate(280 + (i * 137) % 520, y - h * (.2 + .15 * (i % 5))); ctx.scale(1, h / 300); ctx.new_path(); ctx.arc(0, 0, 15 + 5 * (i % 3), 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#D9A520', lw=0)
        ret_arredondado(ctx, 270, y - h - 170, 540, 170, 20); preencher(ctx, 'rosa', lw=11); texto(ctx, 'PRÉDIO', CX, y - h - 85, 96, 'branco', contorno=16)
        for i in range(10):      # gotas só enquanto aperta
            s = -1 if i % 2 else 1; q = (t * .9 + i * .1) % 1; ctx.new_path(); ctx.arc(CX + s * (345 + 130 * q), y - 60 + 45 * q * q, 25 * (1 - .4 * q), 0, 2 * math.pi)
            if .3 < t:
                preencher(ctx, 'ciano', lw=5)
    elif m == 'lados':      # frente do mesmo prédio: um lado desce mais
        g = ease_in_out(clamp((t - .2) / 1.3)); e, d = v.get('_e', 130) * g, v.get('_d', 60) * g; ctx.rectangle(-20, 850, W + 40, H); preencher(ctx, AREIA, lw=9); a = math.atan2(d - e, 420)
        _predio(ctx, CX, 850 + (e + d) / 2, 380, 440, a, 'rosa', raso=0, and_=7); ctx.rectangle(-20, 850, W + 40, 6); preencher(ctx, '#8C6D2F', lw=0)
        for x, q, val, c in ((205, e, v.get('esq', ''), 'vermelho'), (875, d, v.get('dir', ''), 'amarelo')):
            seta(ctx, x, 850, x, 856 + max(q, 30), c, lw=20); texto(ctx, val, x, 1100, 88, c, contorno=18, largura_max=380)
        ctx.move_to(60, 850); ctx.line_to(1020, 850); preencher(ctx, None, lw=8, stroke=cor('branco'))
    elif m == 'conta':
        g = .16 * k; bx, by, hh = 330, 1110, 640; _predio(ctx, bx, by, 190, hh, g, 'rosa', raso=0, and_=12); ctx.rectangle(-20, by, W + 40, H); preencher(ctx, AREIA, lw=9)
        px = bx + 95; ctx.move_to(px, by); ctx.line_to(px, by - hh); ctx.set_dash([26, 18]); preencher(ctx, None, lw=8, stroke=cor('ciano')); ctx.set_dash([])
        tx, ty = px + hh * math.sin(g), by - hh * math.cos(g) + 15
        if v.get('desvio'):
            seta(ctx, px, ty - 46, tx + 4, ty - 46, 'amarelo', lw=18); texto(ctx, v['desvio'], tx + 40, ty - 50, 120, 'amarelo', ancora='esquerda', contorno=20, largura_max=950 - tx)
        texto(ctx, v.get('a', ''), 800, 720, 110, 'amarelo' if not v.get('desvio') else 'ciano', contorno=18, largura_max=380); texto(ctx, v.get('b', ''), 800, 830, 58, 'branco', contorno=13, largura_max=400)
    elif m == 'metro':      # de perto: um metro de parede e o fio de prumo
        q = 150 * k; ctx.move_to(-20, 380); ctx.line_to(430 + q * 1.15, 380); ctx.line_to(430 - q * .15, 1110); ctx.line_to(-20, 1110); ctx.close_path(); preencher(ctx, 'rosa', lw=12)
        for j in range(1, 6):      # pastilhas da parede
            yy = 380 + j * 122; ctx.move_to(-20, yy); ctx.line_to(430 + q * (1.15 - 1.3 * j / 6), yy); preencher(ctx, None, lw=5, stroke=(.08, .07, .16, .45))
        for j in range(4):
            ctx.move_to(60 + 100 * j + q * .9, 384); ctx.line_to(60 + 100 * j - q * .15, 1106); preencher(ctx, None, lw=5, stroke=(.08, .07, .16, .45))
        ctx.move_to(430, 1020); ctx.line_to(430, 440); ctx.set_dash([26, 18]); preencher(ctx, None, lw=10, stroke=cor('ciano')); ctx.set_dash([]); seta(ctx, 640, 730, 640, 1020, 'ciano', lw=14); seta(ctx, 640, 730, 640, 440, 'ciano', lw=14); texto(ctx, v.get('b', ''), 800, 740, 120, 'ciano', contorno=20, largura_max=300)
        seta(ctx, 430, 440, 430 + q * .92 + 14, 440, 'amarelo', lw=22); texto(ctx, v.get('a', ''), 800, 440, 140, 'amarelo', contorno=22, largura_max=400)
    elif m == 'porta':
        ctx.rectangle(0, 1130, W, H); preencher(ctx, '#4A3560', lw=8); e = 270      # 270 px por m
        ctx.rectangle(400, 1130 - 2.1 * e, 270, 2.1 * e); preencher(ctx, '#C98B4E', lw=12); ctx.new_path(); ctx.arc(630, 860, 17, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=6)
        q = 1130 - 2.1 * e * k; seta(ctx, 800, 1125, 800, q, 'amarelo', lw=22); ctx.move_to(360, 1130 - 2.1 * e); ctx.line_to(900, 1130 - 2.1 * e); ctx.set_dash([24, 16]); preencher(ctx, None, lw=7, stroke=cor('amarelo')); ctx.set_dash([])
        texto(ctx, v.get('valor', ''), 820, 460, 100, 'amarelo', contorno=18); boneco(ctx, 220, 1130, 1.7 * e, 'surpreso', 'aponta', t)
    elif m == 'estacas':      # escala: 6,4 px por m; prédio 55 m, estaca 55 m
        e = 6.4; c = 770; _solo(ctx, False, fa=c + 10 * e, fb=c + 25 * e, chao=c); ctx.rectangle(-20, c + 50 * e, W + 40, H); preencher(ctx, '#3A2E2A', lw=8); g = ease_in_out(clamp((t - .2) / (dur * .5)))
        _predio(ctx, 400, c, 150, 55 * e, .045, 'rosa', raso=0, and_=14)
        for x in (290, 510):
            ctx.rectangle(x - 15, c - 6, 30, 55 * e * g + 6); preencher(ctx, 'verde', lw=8)
        for a, b, val, cc in ((c, c - 55 * e, v.get('cima', ''), 'branco'), (c, c + 55 * e, v.get('baixo', ''), 'verde')):
            seta(ctx, 640, a, 640, a + (b - a) * (g if b > a else 1), cc, lw=14); texto(ctx, val, 820, (a + b) / 2 + (30 if b > a else 0), 104, cc, contorno=18, largura_max=320)
        texto(ctx, v.get('firme', ''), 860, c + 50 * e + 42, 50, 'branco', contorno=12, largura_max=360)
    elif m == 'prumo':      # macacos entre a viga nova e as estacas
        g = 1 - ease_in_out(clamp((t - .3) / (dur * .65))) if v.get('_sobe') else 0; a = .11 * g; _solo(ctx, False, chao=950, fa=1090, fb=1500); x, w = CX, 420; y = 830 + 270 * math.tan(a)      # o lado esquerdo fica parado, o direito sobe
        for s, xx in ((-1, x - 270), (1, x + 270)):
            topo = y + 40 + (xx - x) * math.tan(a); ctx.rectangle(xx - 32, 980, 64, H); preencher(ctx, '#2C7A44', lw=9); ctx.rectangle(xx - 42, 965, 84, 26); preencher(ctx, 'verde', lw=8)
            ctx.rectangle(xx - 15, topo, 30, max(8, 965 - topo)); preencher(ctx, 'branco', lw=7); ret_arredondado(ctx, xx - 36, 965 - 36, 72, 40, 8); preencher(ctx, 'vermelho', lw=8)
        ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.rectangle(-330, 0, 660, 40); preencher(ctx, 'cinza', lw=9); ctx.restore(); _predio(ctx, x, y, w * .8, 430, a, 'rosa', raso=0, and_=8)
        if v.get('_sobe'):
            seta(ctx, 900, 850, 900, 850 - 150 * (1 - g) - 40, 'amarelo', lw=26)
        else:      # fio de prumo
            ctx.move_to(800, 400); ctx.line_to(800 + 26 * math.exp(-t * 1.2) * math.sin(t * 5), 740); preencher(ctx, None, lw=8, stroke=cor('branco')); xx = 800 + 26 * math.exp(-t * 1.2) * math.sin(t * 5); ctx.move_to(xx - 34, 730); ctx.line_to(xx + 34, 730); ctx.line_to(xx, 810); ctx.close_path(); preencher(ctx, 'amarelo', lw=8)
    if m in ('rua', 'corte', 'soma', 'lados', 'conta', 'metro', 'prumo') and not v.get('_sem_aviso'):
        _aviso(ctx, 145 if m == 'rua' else 165)
    _tela(ctx, v, t, y=290)
