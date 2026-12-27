"""Cura do concreto. Modos: molhar, bebe, varal, dentro, graos, trava, saco, balde, receita, sol, casca, racha, metade, manta, prazo, fundo. Sem escala, menos balde e garrafa (mesma escala de volume) e as barras."""
import math
import random

from . import W, H
from .desenho import boca, boneco, clamp, copo, cor, ease_in_out, ease_out_cubic, fundo, olhos, pop, preencher, raiox_fundo, ret_arredondado, seta, set_cor, texto

CX = W / 2
CINZA, UMIDO, AGUA, CHAO, LINHA, JUTA = '#C3C6CF', '#8A90A3', '#3EA0FF', 1160, (.08, .07, .16), '#F0B45A'


def _rot(ctx, s, x, y, tam=60, c='branco', **k):
    texto(ctx, s, x, y, tam, c, contorno=max(10, tam * .2), **k)


def _gota(ctx, x, y, r, c=AGUA, lw=6, alfa=1):
    ctx.new_path(); ctx.move_to(x, y - 1.7 * r); ctx.curve_to(x + .5 * r, y - .8 * r, x + r, y - .3 * r, x + r, y + .15 * r); ctx.arc(x, y + .15 * r, r, 0, math.pi); ctx.curve_to(x - r, y - .3 * r, x - .5 * r, y - .8 * r, x, y - 1.7 * r); ctx.close_path()
    preencher(ctx, cor(c, alfa), lw=lw, stroke=(*LINHA, alfa))


def _sol(ctx, x, y, r, t):
    for i in range(10):
        a = i * math.pi / 5 + t * .5; ctx.move_to(x + 1.25 * r * math.cos(a), y + 1.25 * r * math.sin(a)); ctx.line_to(x + 1.65 * r * math.cos(a), y + 1.65 * r * math.sin(a)); preencher(ctx, None, lw=24)
        ctx.move_to(x + 1.25 * r * math.cos(a), y + 1.25 * r * math.sin(a)); ctx.line_to(x + 1.65 * r * math.cos(a), y + 1.65 * r * math.sin(a)); preencher(ctx, None, lw=12, stroke=cor('amarelo'))
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=10)


def _brita(ctx, x, y, w, h, n=26, seed=5, alfa=.35):
    rnd = random.Random(seed)
    for _ in range(n):
        r = rnd.uniform(9, 24); ctx.arc(rnd.uniform(x + 30, x + w - 30), rnd.uniform(y + 30, y + h - 30), r, 0, 2 * math.pi); set_cor(ctx, (.3, .32, .42, alfa)); ctx.fill()


def _laje(ctx, y=900, molhado=0.0):
    for x in (120, 330, 540, 750, 960):
        ctx.rectangle(x - 13, y + 90, 26, CHAO - y - 90); preencher(ctx, '#C98B4E', lw=8)
    ctx.rectangle(-20, y + 90, W + 40, 34); preencher(ctx, '#A66E38', lw=8); ctx.rectangle(-20, y, W + 40, 92); preencher(ctx, CINZA, lw=10); _brita(ctx, 0, y + 6, W, 84, 22)
    if molhado > 0:
        ctx.rectangle(-20, y, (W + 40) * molhado, 22); preencher(ctx, AGUA, lw=6)


def _jato(ctx, x, y, alcance, queda, t):
    for i in range(16):
        s = (i / 16 + t * 1.5) % 1; _gota(ctx, x + alcance * s, y - 150 * math.sin(math.pi * s * .8) + queda * s * s, 13 + 9 * s)
    for i in range(6):      # respingo onde o jato bate
        s = (i / 6 + t * 2) % 1; a = math.pi * (.15 + .14 * i); _gota(ctx, x + alcance + 90 * s * math.cos(a), y - 88 + queda - 90 * s * math.sin(a) * (1.6 - s), 11, lw=5, alfa=1 - .8 * s)


def _grao(ctx, x, y, r, crosta, t, seed=1):
    rnd = random.Random(seed); n = 20
    if crosta > 0:
        ctx.new_path()
        for i in range(2 * n):
            a = i * math.pi / n; e = r + crosta * (rnd.uniform(.75, 1.1) if i % 2 == 0 else rnd.uniform(.3, .5)); (ctx.move_to if i == 0 else ctx.line_to)(x + e * math.cos(a), y + e * math.sin(a))
        ctx.close_path(); preencher(ctx, cor('verde', .9), lw=6)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'cinza', lw=8)


def _balde(ctx, x, base, h, nivel, c='laranja'):
    a, b = h * .5, h * .36; y = base - h
    ctx.new_path(); ctx.move_to(x - a, y); ctx.line_to(x + a, y); ctx.line_to(x + b, base); ctx.line_to(x - b, base); ctx.close_path(); preencher(ctx, cor(c, .35), lw=0)
    if nivel > 0:
        k = b + (a - b) * nivel * .93; yy = base - h * nivel * .93; ctx.new_path(); ctx.move_to(x - k, yy); ctx.line_to(x + k, yy); ctx.line_to(x + b, base); ctx.line_to(x - b, base); ctx.close_path(); preencher(ctx, AGUA, lw=0)
    ctx.new_path(); ctx.move_to(x - a, y); ctx.line_to(x + a, y); ctx.line_to(x + b, base); ctx.line_to(x - b, base); ctx.close_path(); preencher(ctx, None, lw=13)
    ctx.new_path(); ctx.arc(x, y, a, math.pi, 2 * math.pi); preencher(ctx, None, lw=11)


def _garrafa(ctx, x, base, h, nivel):
    w = h * .29; corpo = lambda: (ctx.new_path(), ctx.move_to(x - w / 2, base), ctx.line_to(x + w / 2, base), ctx.line_to(x + w / 2, base - h * .62), ctx.curve_to(x + w / 2, base - h * .8, x + w * .17, base - h * .8, x + w * .17, base - h * .92), ctx.line_to(x - w * .17, base - h * .92), ctx.curve_to(x - w * .17, base - h * .8, x - w / 2, base - h * .8, x - w / 2, base - h * .62), ctx.close_path())
    corpo(); preencher(ctx, (1, 1, 1, .3), lw=0); ctx.save(); corpo(); ctx.clip(); ctx.rectangle(x - w, base - h * .86 * nivel, 2 * w, h); preencher(ctx, AGUA, lw=0); ctx.restore(); corpo(); preencher(ctx, None, lw=10)
    ctx.rectangle(x - w * .22, base - h, w * .44, h * .09); preencher(ctx, 'vermelho', lw=8)


def _saco(ctx, x, base, w, h, valor):
    ctx.save(); ret_arredondado(ctx, x - w / 2, base - h, w, h, 46); ctx.clip(); ctx.rectangle(x - w, base - h, 2 * w, h); preencher(ctx, '#D9C39A', lw=0)
    ctx.restore(); ret_arredondado(ctx, x - w / 2, base - h, w, h, 46); preencher(ctx, None, lw=14)
    for s in (-1, 1):
        ctx.move_to(x + s * w * .5, base - h + 40); ctx.line_to(x + s * w * .4, base - h + 90); preencher(ctx, None, lw=8)
    texto(ctx, 'CIMENTO', x, base - h * .72, 84, 'branco', contorno=16, largura_max=w - 60); texto(ctx, valor, x, base - h * .47, 124, 'amarelo', contorno=20, largura_max=w - 60)


def cura(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'molhar'); k = ease_out_cubic(t / .8); lento = ease_in_out(clamp(t / max(1.2, dur * .8))); rx = m in ('graos', 'trava', 'casca', 'dentro')
    if rx:
        raiox_fundo(ctx, W, H, t)
    elif m in ('molhar', 'varal', 'sol', 'manta', 'racha'):
        fundo(ctx, W, H, '#F08A3C' if m in ('sol', 'racha') else '#2A6FC9', '#FFE3A0' if m in ('sol', 'racha') else '#A9DEFF', t=t, bolinhas=False)
    elif m == 'fundo':
        fundo(ctx, W, H, '#1C7FC8', '#072C5A', t=t)
    else:
        fundo(ctx, W, H, 'noite1', 'roxo' if m in ('bebe', 'saco', 'prazo') else '#1E5AA8', t=t)
    if m in ('molhar', 'varal', 'manta'):
        ctx.rectangle(-20, CHAO, W + 40, H); preencher(ctx, '#B98A5A' if m != 'varal' else '#6FA84B', lw=9)
    if m == 'molhar':
        _sol(ctx, 960, 480, 50, t); _laje(ctx, molhado=.35 + .65 * lento)
        ctx.move_to(-20, 868); ctx.curve_to(60, 880, 120, 860, 170, 800); ctx.line_to(330, 640); preencher(ctx, None, lw=34); ctx.move_to(-20, 868); ctx.curve_to(60, 880, 120, 860, 170, 800); ctx.line_to(330, 640); preencher(ctx, None, lw=20, stroke=cor('verde_escuro'))
        boneco(ctx, 200, 898, 420, 'surpreso' if v.get('final') else 'feliz', 'aponta', t, cor_corpo='laranja', epi=True); _jato(ctx, 385, 610, 420 + 100 * math.sin(t * 2.2), 366, t)
    elif m == 'bebe':
        z = 8 * math.sin(t * 6); ret_arredondado(ctx, 130, 560 - z, 500, 560 + z, 40); preencher(ctx, CINZA, lw=15); _brita(ctx, 130, 560, 500, 560, 24, alfa=.28); olhos(ctx, 380, 760 - z, 520, 'surpreso', t); boca(ctx, 455, 900 - z, 420, 'surpreso', t)
        copo(ctx, 830, 960, 330, nivel=max(.12, .95 - .75 * lento), c_liq=AGUA)
        for lw, c in ((38, LINHA), (22, cor('vermelho'))):
            ctx.move_to(462, 900 - z); ctx.line_to(720, 700); ctx.line_to(836, 1085); preencher(ctx, None, lw=lw, stroke=c)
        for i in range(3):
            s = (t * 1.6 + i / 3) % 1; ctx.arc(720 - 250 * s, 700 + 194 * s, 10, 0, 2 * math.pi); set_cor(ctx, AGUA); ctx.fill()
    elif m == 'varal':
        ctx.rectangle(80, 480, 30, CHAO - 480); preencher(ctx, '#A66E38', lw=8); ctx.rectangle(970, 480, 30, CHAO - 480); preencher(ctx, '#A66E38', lw=8); ctx.move_to(95, 520); ctx.curve_to(400, 570, 700, 570, 985, 520); preencher(ctx, None, lw=11)
        g = .05 * math.sin(t * 3); ctx.save(); ctx.translate(CX, 550); ctx.rotate(g); a = 1 - lento; c = tuple(p * (1 - .38 * a) for p in cor('rosa'))
        ctx.move_to(-110, 0); ctx.line_to(-290, 110); ctx.line_to(-220, 220); ctx.line_to(-150, 180); ctx.line_to(-150, 470); ctx.line_to(150, 470); ctx.line_to(150, 180); ctx.line_to(220, 220); ctx.line_to(290, 110); ctx.line_to(110, 0); ctx.curve_to(50, 60, -50, 60, -110, 0); ctx.close_path(); preencher(ctx, c, lw=13)
        for x in (-95, 95):
            ctx.rectangle(x - 11, -34, 22, 62); preencher(ctx, 'amarelo', lw=7)
        ctx.restore()
        for i in range(8):      # a água sai da roupa para o ar
            s = (t * .55 + i / 8) % 1; x = CX - 250 + (i * 167) % 500; _gota(ctx, x + 20 * math.sin(6 * s + i), 900 - 470 * s, 22, alfa=(1 - s) * (1 - .6 * lento) + .05)
        for x in (190, 890):
            seta(ctx, x, 950, x, 720 - 14 * math.sin(t * 5), 'ciano', lw=20)
    elif m == 'dentro':
        ret_arredondado(ctx, 190, 640, 700, 480, 30); preencher(ctx, cor('raiox_linha', .14), lw=11, stroke=cor('raiox_linha')); q = clamp(t / max(1, dur * .8)); rnd = random.Random(8)
        for i in range(24):      # a gota que entrou vira pedaço de pedra (verde)
            x, y = 250 + (i % 6) * 116 + rnd.uniform(-16, 16), 710 + (i // 6) * 112 + rnd.uniform(-12, 12); a = clamp(q * 1.5 - i * .02)
            if a < .5:
                _gota(ctx, x, y - 60 * (.5 - a), 24)
            else:
                e = 50 * pop(a - .5, .3); ctx.save(); ctx.translate(x, y); ctx.rotate(i * .7)
                ctx.move_to(-e, 0)
                for j in range(1, 6):
                    ctx.line_to(-e * math.cos(j * math.pi / 3), -e * math.sin(j * math.pi / 3))
                ctx.close_path(); preencher(ctx, cor('verde', .85), lw=7); ctx.restore()
        _rot(ctx, 'ÁGUA', CX if q < .45 else 290, 480, 92, 'ciano')
        if q >= .45:      # a água da mistura vira pedra ali dentro mesmo
            seta(ctx, 462, 480, 596, 480, 'branco', lw=20); _rot(ctx, 'PEDRA', 780, 480, 92 * pop((q - .45) * max(1, dur * .8), .3), 'verde')
    elif m in ('graos', 'trava'):
        ctx.rectangle(-20, 380, W + 40, 780); preencher(ctx, cor(AGUA, .2), lw=0)
        pts = ((290, 620, 96), (750, 690, 116), (390, 980, 106)) if m == 'graos' else tuple((110 + (i % 5) * 215 + (100 if (i // 5) % 2 else 0), 535 + (i // 5) * 178, 48 + 10 * (i * 7 % 3)) for i in range(20))
        for i, (x, y, r) in enumerate(pts):
            _grao(ctx, x + 7 * math.sin(t * 2 + i) * (1 - lento), y + 7 * math.cos(t * 2.3 + i) * (1 - lento), r, (r * .95 if m == 'graos' else 112) * lento, t, seed=i + 2)
        if m == 'graos':
            _rot(ctx, 'ÁGUA', 860, 1060, 84, 'branco'); _rot(ctx, 'cimento', 750, 690, 60, 'branco', largura_max=236)
            if t > dur * .55:
                _rot(ctx, 'CROSTA NOVA', CX, 320, 84 * pop(t - dur * .55, .3), 'verde')
    elif m == 'saco':
        n = v.get('nivel', 0) / 100; q = pop(t, .4); a = ease_in_out(clamp(t / .6)) if n else 0; ctx.save(); ctx.translate(CX - 190 * a, 1130); ctx.scale(q, q) if not n else None; _saco(ctx, 0, 0, 560, 700, v.get('valor', '')); ctx.restore()
        if n and t > .5:      # coluna de água ao lado, com 23% da área do saco
            h = 700 * 560 / 330 * n * ease_in_out(clamp((t - .5) / .9)); ctx.rectangle(680, 1130 - h, 330, max(4, h)); preencher(ctx, AGUA, lw=13)
            _rot(ctx, v.get('parte', ''), 845, 1130 - h - 190, 116 * pop(t - .5, .3), 'branco', largura_max=360); _rot(ctx, 'DE ÁGUA', 845, 1130 - h - 80, 80 * pop(t - .5, .3), 'ciano', largura_max=360)
    elif m == 'balde':      # 10 L e 1,5 L na mesma escala de volume
        ctx.rectangle(-20, 1080, W + 40, H); preencher(ctx, '#2A2450', lw=9); q = ease_in_out(clamp(t / 1.0)); p = ease_in_out(clamp((t - 1.0) / .6)); _balde(ctx, 380, 1080, 460, q); _garrafa(ctx, 850, 1080, 430, p * .9)
        if q < 1:
            for i in range(5):
                _gota(ctx, 380 + 26 * math.sin(i * 2.1), 480 + ((t * 900 + i * 110) % 480), 22)
        _rot(ctx, v.get('a', ''), 380, 850, 110, 'branco'); _rot(ctx, '+', 680, 860, 110, 'amarelo'); _rot(ctx, v.get('b', ''), 850, 1150, 76, 'branco')
    elif m == 'receita':
        _balde(ctx, CX, 1130, 480, .95); ctx.save(); ctx.translate(CX, 880); s = pop(t - .15, .35) if t > .15 else .001; ctx.scale(s, s); ctx.rotate(.04 * math.sin(t * 5))
        ctx.arc(0, 0, 300, 0, 2 * math.pi); preencher(ctx, None, lw=58); ctx.new_path(); ctx.arc(0, 0, 300, 0, 2 * math.pi); preencher(ctx, None, lw=38, stroke=cor('vermelho'))
        for lw, c in ((58, LINHA), (38, cor('vermelho'))):
            ctx.move_to(-212, -212); ctx.line_to(212, 212); preencher(ctx, None, lw=lw, stroke=c)
        ctx.restore()
    elif m == 'sol':
        _sol(ctx, 250, 470, 92, t); ctx.rectangle(-20, 860, W + 40, 320); preencher(ctx, UMIDO, lw=12); _brita(ctx, 0, 880, W, 290, 50); ctx.rectangle(-20, 860, W + 40, 16 + 60 * lento); preencher(ctx, '#E4DCC8', lw=6)
        for i in range(9):
            s = (t * .7 + i / 9) % 1; _gota(ctx, 90 + i * 115 + 60 * s, 850 - 360 * s, 25 * (1 - .4 * s), alfa=1 - s)
        for i in range(3):
            x = 520 + (t * 380 + i * 60) % 200; seta(ctx, x, 440 + i * 85, x + 230, 440 + i * 85, 'branco', lw=18)
        _rot(ctx, 'VENTO', 830, 370, 66, 'branco')
    elif m == 'casca':
        ctx.rectangle(110, 460, 860, 680); preencher(ctx, cor('verde', .25), lw=11, stroke=cor('raiox_linha')); e = 200 * ease_in_out(clamp((t - .2) / max(1, dur * .55))); rnd = random.Random(4)
        ctx.rectangle(110, 460, 860, max(4, e)); preencher(ctx, cor('vermelho', .5), lw=9, stroke=cor('raiox_linha'))
        for i in range(30):
            x, y = rnd.uniform(160, 920), rnd.uniform(500, 1100); vivo = y > 460 + e + 20; z = (.5 + .5 * math.sin(t * 7 + i)) if vivo else 0
            if vivo and 150 < x < 930 and 815 < y < 965:      # livra o texto
                continue
            if vivo:
                _gota(ctx, x, y, 13 + 5 * z, lw=4)
            else:
                ctx.arc(x, y, 9, 0, 2 * math.pi); set_cor(ctx, (.75, .7, .66, .7)); ctx.fill()
        for i in range(5):
            s = (t * .8 + i / 5) % 1; _gota(ctx, 200 + i * 170, 445 - 110 * s, 20, alfa=1 - s)
        if e > 150:
            _rot(ctx, 'PAROU', CX, 460 + e / 2, 100, 'branco')
        _rot(ctx, 'AINDA REAGE', CX, 890, 96, 'verde')
    elif m == 'racha':
        ctx.move_to(-20, 640); ctx.line_to(W + 20, 640); ctx.line_to(W + 20, 1240); ctx.line_to(-20, 1240); ctx.close_path(); preencher(ctx, UMIDO, lw=12); _brita(ctx, 0, 830, W, 400, 46); ctx.rectangle(-20, 640, W + 40, 130); preencher(ctx, '#E4DCC8', lw=9)
        for i, (x, p) in enumerate(((180, 150), (430, 210), (690, 170), (920, 200))):
            f = p * ease_out_cubic(clamp((t - .15 - i * .12) / .8))
            if f > 4:
                ctx.move_to(x - 17, 636); ctx.line_to(x - 4, 640 + f * .45); ctx.line_to(x - 14, 640 + f * .6); ctx.line_to(x + 2, 640 + f); ctx.line_to(x + 8, 640 + f * .55); ctx.line_to(x + 20, 636); ctx.close_path(); preencher(ctx, '#2A2338', lw=6)
        for i in (0, 1, 3.5, 4.2):
            s = (t * .8 + i / 5) % 1; _gota(ctx, 90 + i * 210 - 130 * (i == 1), 610 - 200 * s, 22, alfa=1 - s)
        _rot(ctx, 'CASCA SECA', CX - 20, 520, 78, 'branco')
    elif m == 'metade':      # altura da barra = força
        base = 1080; ctx.move_to(90, base); ctx.line_to(990, base); preencher(ctx, None, lw=12, stroke=cor('branco'))
        for x, f, c, r in ((310, 1, 'verde', 'ÚMIDO'), (770, v['barra'][0], 'vermelho', 'LARGADO NO AR')):
            h = 580 * f * ease_in_out(clamp(t / 1.1)); ctx.rectangle(x - 145, base - h, 290, max(4, h)); preencher(ctx, c, lw=12); y = base - 125      # corpo de prova na frente da barra
            ctx.rectangle(x - 55, y - 60, 110, 165); preencher(ctx, UMIDO if f == 1 else '#E4DCC8', lw=9); _brita(ctx, x - 75, y - 78, 150, 200, 9, seed=int(x))
            _gota(ctx, x, y - 95 - 8 * math.sin(t * 5), 24) if f == 1 else [seta(ctx, x + dx, y - 72, x + dx, y - 125 - 8 * math.sin(t * 5), 'branco', lw=9) for dx in (-34, 34)]
            _rot(ctx, r, x, base + 65, 62, 'branco', largura_max=440)
        ctx.set_dash([26, 20]); ctx.move_to(480, base - 580); ctx.line_to(960, base - 580); preencher(ctx, None, lw=9, stroke=cor('verde')); ctx.set_dash([])
    elif m == 'manta':
        _sol(ctx, 160, 480, 62, t); _laje(ctx, molhado=0); q = ease_in_out(clamp(t / 1.0)); ctx.new_path(); ctx.move_to(-20, 902)
        for i in range(29):
            ctx.line_to(-20 + i * 40 * q, 868 + 4 * math.sin(i * 1.3))
        ctx.line_to(-20 + 1120 * q, 902); ctx.close_path(); preencher(ctx, JUTA, lw=10)
        for i in range(int(56 * q)):      # trama do pano
            ctx.move_to(-10 + i * 20, 896); ctx.line_to(2 + i * 20, 880); preencher(ctx, None, lw=4, stroke=cor('#8A5A2B'))
        ctx.arc(-20 + 1120 * q, 862, 44 * (1 - q) + 4, 0, 2 * math.pi); preencher(ctx, JUTA, lw=9)
        for i in range(7):      # a gota sobe, bate na manta e volta
            s = (t * .9 + i / 7) % 1; _gota(ctx, 90 + i * 150, 965 - 46 * math.sin(math.pi * s), 15, lw=5)
        boneco(ctx, 850, 872, 360, 'feliz', 'aponta', t, cor_corpo='laranja', vira=-1, epi=True); _rot(ctx, 'MANTA MOLHADA', 370, 660, 74, JUTA, largura_max=600); seta(ctx, 370, 720, 370, 850 - 8 * math.sin(t * 5), JUTA, lw=20)
    elif m == 'prazo':
        boneco(ctx, 330, 1160, 720, 'falando', 'aponta', t, cor_corpo='laranja', epi=True); ctx.save(); ctx.translate(780, 740); ctx.rotate(.05 + .02 * math.sin(t * 4)); s = pop(t, .4); ctx.scale(s, s)
        ret_arredondado(ctx, -190, -230, 380, 460, 26); preencher(ctx, 'branco', lw=13); ctx.rectangle(-190, -230, 380, 90); preencher(ctx, 'vermelho', lw=11)
        for i in range(20):
            x, y = -145 + (i % 5) * 72, -95 + (i // 5) * 78; ctx.rectangle(x - 25, y - 25, 50, 50); preencher(ctx, AGUA if i < t * 7 else '#DDE2F0', lw=6)
        ctx.restore()
    elif m == 'fundo':
        ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, '#C9A86A', lw=9); ret_arredondado(ctx, 270, 700, 540, 430, 26); preencher(ctx, tuple(a * (1 - lento) + b * lento for a, b in zip(cor('#7C8294'), cor(CINZA))), lw=14); _brita(ctx, 270, 700, 540, 430, 26)
        for i in range(12):
            s = (t * .5 + i / 12) % 1; ctx.arc(80 + (i * 211) % 940, 1100 - 720 * s, 10 + 8 * (i % 3), 0, 2 * math.pi); set_cor(ctx, (1, 1, 1, .35)); ctx.set_line_width(6); ctx.stroke()
        for i, (y, c) in enumerate(((560, 'laranja'), (900, 'amarelo'))):      # peixes
            d = 1 if i == 0 else -1; x = (t * 190 + 150 + 420 * i) % (W + 300) - 150; x = x if d > 0 else W - x; ctx.save(); ctx.translate(x, y + 12 * math.sin(t * 4)); ctx.scale(d, 1); ctx.move_to(-52, 0); ctx.line_to(-112, -44); ctx.line_to(-112, 44); ctx.close_path(); preencher(ctx, c, lw=9)
            ctx.save(); ctx.scale(1.6, 1); ctx.arc(0, 0, 46, 0, 2 * math.pi); ctx.restore(); preencher(ctx, c, lw=9); ctx.arc(36, -10, 9, 0, 2 * math.pi); preencher(ctx, 'branco', lw=6); ctx.restore()
        if t > dur * .4:
            q = pop(t - dur * .4, .3); ctx.save(); ctx.translate(CX, 910); ctx.rotate(-.08); _rot(ctx, 'DURO', 0, 0, 150 * q, 'verde'); ctx.restore()
    _tela(ctx, v, t, y=290, tam=96)
