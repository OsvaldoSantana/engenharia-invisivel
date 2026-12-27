"""Panela de pressão. Modos: fogao, segredo, corte, relogio, aperta, grao, barras, serra, tampa, forca, conta, gente, trava, valvula, espera. Sem escala; laranja = calor, branco = vapor, ciano = água."""
import math
import random

from . import W, H
from .desenho import boneco, chama, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, set_cor, seta, texto

CX, CHAO = W / 2, 1160
ACO, GRAO = '#C9CEDD', '#7A3B2A'


def _puf(ctx, x, y, r, a, c='branco'):
    ctx.new_path()
    for dx, dy, k in ((-.6, .1, .6), (.55, .15, .55), (0, -.25, .75), (0, .3, .6)):
        ctx.arc(x + dx * r, y + dy * r, k * r, 0, 2 * math.pi); ctx.new_sub_path()
    set_cor(ctx, cor(c, a)); ctx.fill()


def _jato(ctx, x, y, alt, t, n=6, forca=1.0, abre=.35):
    """Vapor que nasce em (x, y) e sobe `alt` px."""
    for i in range(n):
        p = (t * 1.15 + i / n) % 1; _puf(ctx, x + math.sin(i * 2.1 + t) * alt * abre * p, y - alt * p, (12 + 44 * p) * forca, .8 * (1 - p))


def _fogo(ctx, x, y, larg, t, s, n=6):
    """Boca do fogão: (x, y) = topo da boca, onde a panela apoia."""
    ctx.rectangle(x - larg / 2 - 40, y + 66, larg + 80, 26); preencher(ctx, '#3A3F55', lw=8)
    for d in (-1, 1):
        ctx.rectangle(x + d * larg * .47 - 12, y + 2, 24, 70); preencher(ctx, '#3A3F55', lw=7)
    if s > 0:
        for i in range(n):
            chama(ctx, x + (i - (n - 1) / 2) * larg * .78 / (n - 1), y + 68, s, t + i * .4)


def _tampa(ctx, x, y, w, t, treme=0.0, raio=False):
    """Tampa de lado: (x, y) = centro da borda. Válvula com peso no meio."""
    c = '#0E4A6B' if raio else ACO; tr = treme * 5 * math.sin(t * 34)
    ctx.rectangle(x - w * .02, y - w * .27, w * .04, w * .1); preencher(ctx, 'cinza', lw=6)
    ctx.save(); ctx.translate(x, y - w * .26); ctx.rotate(math.radians(tr)); ret_arredondado(ctx, -w * .065, -w * .1, w * .13, w * .11, 10); preencher(ctx, 'vermelho', lw=8); ctx.restore()
    ctx.move_to(x - w / 2 - 8, y); ctx.curve_to(x - w * .44, y - w * .14, x - w * .25, y - w * .18, x, y - w * .18); ctx.curve_to(x + w * .25, y - w * .18, x + w * .44, y - w * .14, x + w / 2 + 8, y); ctx.close_path(); preencher(ctx, c, lw=11, stroke=cor('raiox_linha') if raio else (.08, .07, .16))
    ret_arredondado(ctx, x - w / 2 - 16, y - 14, w + 32, 30, 12); preencher(ctx, c, lw=9, stroke=cor('raiox_linha') if raio else (.08, .07, .16)); ret_arredondado(ctx, x + w / 2 + 6, y - 22, w * .36, 36, 16); preencher(ctx, '#2B2F42', lw=9)


def _feijao(ctx, x, y, s, a=0.0, c=GRAO, lw=6):
    ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(s, s); ctx.move_to(-1, 0); ctx.curve_to(-1.05, -.75, -.3, -.8, 0, -.62); ctx.curve_to(.35, -.8, 1.05, -.7, 1, 0); ctx.curve_to(.95, .75, .4, .62, 0, .4); ctx.curve_to(-.4, .62, -.95, .7, -1, 0); ctx.close_path(); ctx.restore(); preencher(ctx, c, lw=lw)


def _panela(ctx, x, base, w, h, t, corte=False, ferve=0.0, nivel=.55, tampa=True, treme=0.0, raio=False, vapor=0.0, abre=0.0, graos=9):
    """Panela apoiada em y = base. corte mostra a água, os grãos e o vapor preso."""
    top = base - h; linha = cor('raiox_linha') if raio else (.08, .07, .16)
    for d in ((1,) if tampa else (-1, 1)):
        ret_arredondado(ctx, x + (w / 2 + 6 if d > 0 else -w / 2 - w * .2 - 6), top + 26, w * (.36 if tampa else .2), 38, 16); preencher(ctx, '#2B2F42', lw=9)
    ret_arredondado(ctx, x - w / 2, top, w, h, 34); preencher(ctx, ('#06324F' if raio else '#E9EDF7') if corte else ACO, lw=16 if corte else 11, stroke=linha)
    if corte:
        ya = base - 14 - (h - 28) * nivel; ctx.save(); ret_arredondado(ctx, x - w / 2 + 12, top + 6, w - 24, h - 18, 26); ctx.clip()
        for i in range(int(26 * vapor)):
            rnd = random.Random(i); f = rnd.uniform(0, 6); _puf(ctx, x + rnd.uniform(-.44, .44) * w + 16 * math.sin(t * 5 + f), top + 14 + rnd.uniform(0, 1) * max(10, ya - top - 40) + 12 * math.cos(t * 6 + f), w * .045, .75)
        ctx.move_to(x - w / 2, base); ctx.line_to(x - w / 2, ya)
        for i in range(13):
            ctx.line_to(x - w / 2 + i * w / 12, ya + 7 * ferve * math.sin(i * 2.2 + t * 13))
        ctx.line_to(x + w / 2, base); ctx.close_path(); preencher(ctx, cor('ciano', .85), lw=7)
        for i in range(graos):
            rnd = random.Random(40 + i); _feijao(ctx, x + (-.4 + .8 * (i + .5) / graos) * w, base - 34 - rnd.uniform(0, .16) * h - 10 * ferve * abs(math.sin(t * 5 + i)), w * .05, rnd.uniform(-.6, .6))
        for i in range(int(22 * ferve)):
            rnd = random.Random(90 + i); p = (t * rnd.uniform(.9, 1.6) + rnd.random()) % 1; ctx.arc(x + rnd.uniform(-.44, .44) * w, base - 20 - (base - 20 - ya) * p, 5 + 9 * p, 0, 2 * math.pi); preencher(ctx, (1, 1, 1, .75), lw=3)
        ctx.restore()
    else:
        ctx.rectangle(x - w * .4, top + 40, w * .06, h - 90); preencher(ctx, (1, 1, 1, .6), lw=0)
    if tampa:
        _tampa(ctx, x, top - 14 - abre, w, t, treme, raio)
    return top


def _termo(ctx, x, y, h, f, lw=9):
    r = h * .115; w = r * .95; ret_arredondado(ctx, x - w / 2 - 6, y - h, w + 12, h, w / 2 + 6); preencher(ctx, 'branco', lw=lw); ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=lw)
    alt = (h - r * 2) * clamp(f); ctx.rectangle(x - w * .28, y - r * .6 - alt, w * .56, alt); set_cor(ctx, 'vermelho'); ctx.fill()
    for i in range(1, 8):
        yy = y - r - (h - r * 2.4) * i / 8; ctx.move_to(x + w / 2 + 2, yy); ctx.line_to(x + w * .2, yy); preencher(ctx, None, lw=max(3, h * .009))


def _relogio(ctx, x, y, r, volta, c='laranja'):
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'branco', lw=14)
    if volta > .002:
        ctx.new_path(); ctx.move_to(x, y); ctx.arc(x, y, r * .78, -math.pi / 2, -math.pi / 2 + 2 * math.pi * min(volta, .9999)); ctx.close_path(); preencher(ctx, cor(c, .7), lw=0)
    for i in range(12):
        a = i * math.pi / 6; ctx.move_to(x + r * .8 * math.cos(a), y + r * .8 * math.sin(a)); ctx.line_to(x + r * .9 * math.cos(a), y + r * .9 * math.sin(a)); preencher(ctx, None, lw=8)
    a = -math.pi / 2 + 2 * math.pi * volta; ctx.move_to(x, y); ctx.line_to(x + r * .7 * math.cos(a), y + r * .7 * math.sin(a)); preencher(ctx, None, lw=16)


def _cozinha(ctx, t, c1='#0F6E6A', c2='#3FB59B'):
    fundo(ctx, W, H, c1, c2, t=t, bolinhas=False); set_cor(ctx, (1, 1, 1, .10)); ctx.set_line_width(5)
    for i in range(1, 6):
        ctx.move_to(0, 200 + i * 160); ctx.line_to(W, 200 + i * 160); ctx.move_to(i * 180, 200); ctx.line_to(i * 180, CHAO)
    ctx.stroke(); ctx.rectangle(-30, CHAO, W + 60, H); preencher(ctx, '#5A3F6E', lw=9)


def panela(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'fogao'); k = ease_out_cubic(t / .7); val = v.get('valor', '')
    if m in ('aperta', 'grao', 'forca'):
        raiox_fundo(ctx, W, H, t)
    elif m in ('barras', 'tampa', 'conta', 'segredo', 'trava', 'gente'):
        fundo(ctx, W, H, 'noite1', '#8A3A6E', t=t)
    elif m == 'serra':
        fundo(ctx, W, H, '#2A6FC4', '#BFE4F5', t=t, bolinhas=False)
    else:
        _cozinha(ctx, t, *(('#4A2F7A', '#A86BC0') if m == 'relogio' else ('#0F6E6A', '#3FB59B')))
    if m == 'fogao':
        fim = v.get('final'); _fogo(ctx, 285, CHAO - 90, 380, t, 74); _jato(ctx, 285, CHAO - 90 - 330 - 14 - 130, 250, t, 8, 1.0); _panela(ctx, 285, CHAO - 90, 410, 330, t, treme=1)
        boneco(ctx, 885, CHAO + 60, 540, 'feliz' if fim else 'surpreso', None, t)
        if fim:
            ctx.save(); ctx.translate(865, 960); ctx.move_to(-150, 0); ctx.curve_to(-140, 110, -70, 130, 0, 130); ctx.curve_to(70, 130, 140, 110, 150, 0); ctx.close_path(); preencher(ctx, 'branco', lw=11)
            ctx.scale(1, .28); ctx.arc(0, 0, 150, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#5A2A1E', lw=11)
            for i in range(9):
                _feijao(ctx, 755 + i * 28, 952 + 14 * math.sin(i * 2.4), 19, i * .7, '#8E4A34', 4)
            _jato(ctx, 865, 930, 130, t, 4, .5)
    elif m == 'segredo':
        chama(ctx, 270, 1000, 400 * pop(t, .3), t); x = clamp((t - .9) / .3)
        if x > 0:
            ctx.move_to(110, 620); ctx.line_to(110 + 320 * x, 620 + 400 * x); ctx.move_to(430, 620); ctx.line_to(430 - 320 * x, 620 + 400 * x); preencher(ctx, None, lw=46); ctx.move_to(110, 620); ctx.line_to(110 + 320 * x, 620 + 400 * x); ctx.move_to(430, 620); ctx.line_to(430 - 320 * x, 620 + 400 * x); preencher(ctx, None, lw=28, stroke=cor('vermelho'))
        s = (.75 + .25 * pop(t - 1.3, .4) if t > 1.3 else .75) * (1 + .03 * math.sin(t * 6)); ctx.save(); ctx.translate(780, 850); ctx.scale(s, s); ctx.move_to(0, -270); ctx.curve_to(60, -130, 170, -40, 170, 70); ctx.curve_to(170, 170, 90, 230, 0, 230); ctx.curve_to(-90, 230, -170, 170, -170, 70); ctx.curve_to(-170, -40, -60, -130, 0, -270); ctx.close_path(); preencher(ctx, 'ciano', lw=14); ctx.restore()
        texto(ctx, 'FOGO', 270, 1130, 84, 'laranja', contorno=16); texto(ctx, 'ÁGUA', 780, 1160, 84, 'ciano', contorno=16)
    elif m == 'corte':
        alto = v.get('alto'); f = ease_in_out(clamp((t - .3) / 1.0)) if alto else 0; ab = v.get('fecha'); b = CHAO - 110
        _fogo(ctx, 400, b, 470, t, 74 + 34 * f, 7)
        if ab:
            q = ease_in_out(clamp((t - .15) / .9)); _panela(ctx, 400, b, 520, 440, t, True, .8, .5, True, 0, vapor=.25 + .75 * clamp((t - .8) / 1.6), abre=230 * (1 - q)); texto(ctx, 'vapor preso', 855, 850, 58, 'branco', contorno=12)
            if q >= 1:
                seta(ctx, 830, 800, 620, 735, 'amarelo', lw=16)
        else:
            _jato(ctx, 400, b - 440, 230 + 60 * f, t, 7 + int(5 * f), .9 + .5 * f, .6); _panela(ctx, 400, b, 520, 440, t, True, .8 + .2 * f, .62 - .1 * f * clamp(t / dur), False)
            _termo(ctx, 880, 1020, 430, (.2 + .4 * k) if not alto else .6, 10); texto(ctx, val, 860, 480, 110, 'vermelho' if alto else 'branco', contorno=18, largura_max=330)
    elif m == 'relogio':
        lento = v.get('lento'); vv = (t / dur) * 2 if lento else ease_in_out(clamp(t / 1.5)) * 25 / 60; _relogio(ctx, 330, 720, 220, vv % 1 if lento else vv, 'laranja' if lento else 'verde'); texto(ctx, val, 330, 1050, 120 if lento else 130, 'amarelo' if lento else 'verde', contorno=20, largura_max=520)
        if lento:
            boneco(ctx, 820, CHAO + 60, 600, 'desdem', 'derrota', t); _feijao(ctx, 720, 480, 62, -.3 + .08 * math.sin(t * 5), lw=9); texto(ctx, 'duro!', 900, 480, 72, 'branco', contorno=12)
        else:
            _jato(ctx, 800, 700, 210, t, 8); _panela(ctx, 790, 1130, 330, 270, t, treme=1); texto(ctx, 'feijão preto', 790, 1000, 48, 'branco', contorno=12)
    elif m == 'aperta':
        te = v.get('temp'); b = 1130; _panela(ctx, 400 if te else CX, b, 540 if te else 680, 470, t, True, clamp((t - 1.2) / 1) if te else .12, .48, True, .3, True, vapor=1); x = 400 if te else CX; w = 540 if te else 680
        for i in range(4 if te else 5):
            n = 4 if te else 5; X = x + (i - (n - 1) / 2) * w * .19; q = 10 * math.sin(t * 7 + i); seta(ctx, X, 700 + q, X, 700 + 60 + 92 * k + q * .2, 'amarelo', lw=26)
        if te:
            q = ease_in_out(clamp((t - .2) / 1.5)); _termo(ctx, 900, 1030, 460, .6 + .22 * q, 11); texto(ctx, val, 860, 480, 110 * pop(t - 1.1, .35) if t > 1.1 else 1, 'vermelho', contorno=18, largura_max=350)
        else:
            texto(ctx, 'O VAPOR APERTA', CX, 955, 66, 'amarelo', contorno=16)
    elif m == 'grao':
        q = ease_in_out(clamp((t - .3) / 1.8)); a, b = cor('#6A3020'), cor('#D98A5E'); c = tuple(a[i] + (b[i] - a[i]) * q for i in range(3)); s = 235 + 40 * q + 5 * math.sin(t * 5); _feijao(ctx, CX, 790, s, -.12, c, 16); ctx.save(); ctx.translate(CX, 790); ctx.rotate(-.12)
        for i in range(4):      # a casca racha um pouco quando amolece
            if q > .25:
                y0 = -90 + i * 48; ctx.move_to(-110 + i * 30, y0); ctx.curve_to(-60 + i * 30, y0 - 26 * q, i * 30, y0 + 26 * q, -110 + i * 30 + 190 * q, y0); preencher(ctx, None, lw=10, stroke=cor('#FFE3C2', .85 * q))
        ctx.restore()
        for i in range(8):
            an = i * math.pi / 4 + .2; p = (t * 1.1 + i * .13) % 1; r0, r1 = 500 - 60 * p, 350 - 50 * p; seta(ctx, CX + r0 * math.cos(an), 790 + r0 * .82 * math.sin(an), CX + r1 * math.cos(an), 790 + r1 * .82 * math.sin(an), 'laranja', lw=26)
        texto(ctx, 'AMOLECENDO' if q > .3 else 'DURO', CX, 790, 74, 'branco', contorno=16)
    elif m == 'barras':
        for y, r, vl, f, c in ((560, 'PANELA COMUM', v.get('a', ''), 1.0, 'laranja'), (860, 'NA PRESSÃO', v.get('b', ''), 25 / 60, 'verde')):
            texto(ctx, r, 90, y - 90, 66, c, ancora='esquerda', contorno=14); ret_arredondado(ctx, 90, y - 40, 900, 130, 24); preencher(ctx, (0, 0, 0, .35), lw=8); ret_arredondado(ctx, 90, y - 40, max(50, 900 * f * k), 130, 24); preencher(ctx, c, lw=10); texto(ctx, vl, 90 + 450 * f, y + 25, 82, 'branco', contorno=16)
        ctx.move_to(540, 665); ctx.line_to(540, 1000); ctx.set_dash([22, 18]); preencher(ctx, None, lw=8, stroke=cor('amarelo')); ctx.set_dash([]); texto(ctx, 'metade', 540, 1050, 64, 'amarelo', contorno=14); texto(ctx, 'e a comum pode passar de 1 hora', CX, 1150, 48, 'branco', contorno=12)
    elif m == 'serra':
        for x, y, l, c in ((880, 700, 640, '#5B7FA6'), (420, 560, 900, '#3F6B5A')):
            ctx.move_to(x - l * .75, 1300); ctx.line_to(x - 90, y); ctx.line_to(x + 90, y); ctx.line_to(x + l * .75, 1300); ctx.close_path(); preencher(ctx, c, lw=11)
        ctx.rectangle(-30, 1200, W + 60, H); preencher(ctx, '#2F8F4E', lw=9)
        for i in range(3):
            _puf(ctx, (120 + i * 420 + t * 26) % 1240 - 80, 880 + i * 50, 60, .75)
        _fogo(ctx, 420, 800, 230, t, 52, 4); _jato(ctx, 420, 600, 130, t, 6, .6, .6); _panela(ctx, 420, 800, 270, 200, t, True, .8, .6, False, graos=6); _termo(ctx, 690, 800, 300, .5, 8); texto(ctx, val, 890, 600, 110 * pop(t - .3, .35) if t > .3 else 1, 'branco', contorno=20, largura_max=265)
        seta(ctx, 135, 1190, 135, 1190 - 600 * k, 'amarelo', lw=16); texto(ctx, v.get('alt', ''), 330, 1100, 84, 'amarelo', contorno=16)
    elif m in ('tampa', 'conta'):
        y = 690 if m == 'tampa' else 575; R = (290 if m == 'tampa' else 170) * (.6 + .4 * k); ret_arredondado(ctx, CX + R - 30, y - 34, R * .8, 68, 26); preencher(ctx, '#2B2F42', lw=10); ctx.arc(CX, y, R, 0, 2 * math.pi); preencher(ctx, ACO, lw=14); ctx.arc(CX, y, R * .84, 0, 2 * math.pi); preencher(ctx, None, lw=6, stroke=(.08, .07, .16, .4))
        ctx.save(); ctx.translate(CX, y); ctx.rotate(.12 * math.sin(t * 14) if m == 'tampa' else 0); ctx.arc(0, 0, R * .17, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=9); ctx.restore()
        if m == 'tampa':
            for d in (-1, 1):
                seta(ctx, CX, 1050, CX + d * R * k, 1050, 'amarelo', lw=16); ctx.move_to(CX + d * R, y); ctx.line_to(CX + d * R, 1070); ctx.set_dash([14, 14]); preencher(ctx, None, lw=6, stroke=cor('amarelo')); ctx.set_dash([])
            texto(ctx, val, CX, 1140, 110, 'amarelo', contorno=18)
        else:
            for i, l in enumerate(v.get('linhas', [])):
                if t > .3 + i * .8:
                    f = pop(t - .3 - i * .8, .3); texto(ctx, l, CX, (820, 950, 1110)[i], (84, 84, 130)[i] * f, ('ciano', 'branco', 'amarelo')[i], contorno=18, largura_max=920)
    elif m == 'forca':
        ctx.move_to(-60, 760); ctx.curve_to(200, 640, 880, 640, W + 60, 760); ctx.line_to(W + 60, 680); ctx.curve_to(880, 560, 200, 560, -60, 680); ctx.close_path(); preencher(ctx, '#0E4A6B', lw=12, stroke=cor('raiox_linha'))
        texto(ctx, 'TAMPA', 170, 540, 64, 'raiox_linha', contorno=12); ctx.move_to(370, 697); ctx.curve_to(480, 681, 600, 681, 710, 697); preencher(ctx, None, lw=26, stroke=cor('amarelo'))
        for i in range(9):
            X = 60 + i * 120; q = 12 * math.sin(t * 8 + i); no = i in (3, 4, 5); Y = 670 + 8 + (abs(X - CX) / 540) ** 2 * 60; seta(ctx, X, Y + 190 + q, X, Y + 40, 'amarelo' if no else 'branco', lw=28 if no else 18)
        for i in range(16):
            rnd = random.Random(i); _puf(ctx, rnd.uniform(40, 1040) + 16 * math.sin(t * 4 + i), rnd.uniform(940, 1200) + 12 * math.cos(t * 5 + i), 30, .35)
        texto(ctx, val, CX, 1020, 170 * pop(t - .2, .35) if t > .2 else 1, 'amarelo', contorno=26); texto(ctx, v.get('rotulo', ''), CX, 1150, 70, 'branco', contorno=16)
    elif m == 'gente':
        for i in range(4):
            if t > i * .22:
                boneco(ctx, 95 + i * 118, 930, 320 * pop(t - i * .22, .3), 'feliz', 'derrota', t + i, cor_corpo=('ciano', 'rosa', 'verde', 'laranja')[i])
        ctx.rectangle(25, 930, 500, 26); preencher(ctx, 'cinza', lw=8); texto(ctx, val, 290, 1040, 84, 'branco', contorno=16, largura_max=500); texto(ctx, '≈', 592, 640, 120, 'branco', contorno=16); _tampa(ctx, 800, 720, 300, t, 1)
        for i in range(3):
            q = 12 * math.sin(t * 7 + i); seta(ctx, 700 + i * 100, 940 + q, 700 + i * 100, 765, 'amarelo', lw=28)
        texto(ctx, 'pra fora', 800, 1040, 74, 'amarelo', contorno=14)
    elif m == 'trava':
        c2 = '#8892B0'; p = 1 + .05 * math.sin(t * 6)      # corte da borda: garra da tampa por baixo da aba da panela
        ctx.move_to(420, 1200); ctx.line_to(420, 800); ctx.line_to(620, 800); ctx.line_to(620, 730); ctx.line_to(340, 730); ctx.line_to(340, 1200); ctx.close_path(); preencher(ctx, c2, lw=13)
        ctx.move_to(-60, 560); ctx.line_to(720, 560); ctx.line_to(720, 910); ctx.line_to(500, 910); ctx.line_to(500, 830); ctx.line_to(640, 830); ctx.line_to(640, 640); ctx.line_to(-60, 640); ctx.close_path(); preencher(ctx, ACO, lw=13); ret_arredondado(ctx, 350, 650, 270, 70, 30); preencher(ctx, 'vermelho', lw=9)
        texto(ctx, 'TAMPA', 180, 500, 66, 'branco', contorno=14); texto(ctx, 'PANELA', 580, 1080, 66, 'branco', contorno=14); texto(ctx, 'TRAVA', 895, 660, 84 * p, 'verde', contorno=16, largura_max=290); seta(ctx, 890, 740, 735, 865, 'verde', lw=20)
        for i in range(3):
            q = 14 * math.sin(t * 7 + i); seta(ctx, 60 + i * 100, 900 + q, 60 + i * 100, 665, 'amarelo', lw=26)
        texto(ctx, 'vapor', 160, 980, 60, 'amarelo', contorno=12)
    elif m == 'valvula':
        ctx.move_to(-60, CHAO + 80); ctx.curve_to(250, 960, 830, 960, W + 60, CHAO + 80); ctx.close_path(); preencher(ctx, ACO, lw=14); ctx.rectangle(CX - 46, 850, 92, 170); preencher(ctx, 'cinza', lw=12)
        for d in (-1, 1):
            for i in range(7):
                p = (t * 1.5 + i / 7) % 1; _puf(ctx, CX + d * (70 + 400 * p), 850 - 190 * p + 14 * math.sin(i + t * 6), 18 + 60 * p, .85 * (1 - p))
        ctx.save(); ctx.translate(CX, 850 - 12 * abs(math.sin(t * 17))); ctx.rotate(.07 * math.sin(t * 31)); ret_arredondado(ctx, -120, -230, 240, 220, 34); preencher(ctx, 'vermelho', lw=14); ret_arredondado(ctx, -84, -200, 40, 160, 18); preencher(ctx, (1, 1, 1, .45), lw=0); ctx.restore()
        texto(ctx, 'TSSS', 190, 560, 100 * (1 + .06 * math.sin(t * 20)), 'branco', contorno=18); texto(ctx, 'TSSS', 890, 560, 100 * (1 + .06 * math.cos(t * 20)), 'branco', contorno=18)
    elif m == 'espera':
        f = clamp(1 - t / (dur * .75)); _fogo(ctx, 310, CHAO - 90, 380, t, 0)
        if f > .05:
            _jato(ctx, 310, CHAO - 90 - 460, 200 * (.4 + .6 * f), t, 6, max(.2, f))
        _panela(ctx, 310, CHAO - 90, 410, 310, t, treme=0); texto(ctx, 'FOGO APAGADO', 310, 1192, 52, 'branco', contorno=12); boneco(ctx, 900, CHAO + 40, 470, 'feliz', None, t); _relogio(ctx, 850, 540, 105, (t * .16) % 1, 'ciano')
    _tela(ctx, v, t, y=290)
