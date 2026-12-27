"""Passarinho no fio. Modos: fio, bota, agua, niveis, pes, cabo, conta, pilha, desvio, asas, tamanho, solucao, gente, pipa. Vista de frente do poste: 7 px por cm; o resto sem escala."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
FIO, FASE2, TERRA = 'amarelo', 'rosa', 'verde'      # voltagem do fio, voltagem do outro fio, ligado à terra


def _raio(ctx, x, y, s, c='amarelo', ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.move_to(.15 * s, -.5 * s)
    for a, b in ((-.3, .08), (-.02, .08), (-.15, .5), (.3, -.1), (.03, -.1)):
        ctx.line_to(a * s, b * s)
    ctx.close_path(); preencher(ctx, c, lw=max(5, s * .07)); ctx.restore()


def _fio(ctx, t, y, esp=44, vel=520, passo=190, corrente=True):
    ctx.rectangle(-60, y - esp / 2, W + 120, esp); preencher(ctx, 'cinza', lw=10)
    for i in range(-1, 16):
        ctx.move_to(-60 + i * 80, y - esp / 2 + 4); ctx.line_to(-20 + i * 80, y + esp / 2 - 4); preencher(ctx, None, lw=4, stroke=(.08, .07, .16, .35))
    if corrente:
        for i in range(8):
            _raio(ctx, (i * passo + t * vel) % (8 * passo) - 150, y, esp * 1.25, FIO)


def _ave(ctx, x, y, s, t=0.0, c='#4FA8FF', vira=1, raiox=False, bota=False, olho='feliz', abre=.16):
    """Passarinho de lado; (x, y) = meio dos dois pés em cima do fio; s = altura."""
    ctx.save(); ctx.translate(x, y); ctx.scale(vira, 1); lw = max(6, s * .022); b = math.sin(t * 5) * s * .012; f = None if raiox else c; tr = cor('raiox_linha') if raiox else (.08, .07, .16)
    for dx in (-abre / 2 * s, abre / 2 * s):
        ctx.move_to(dx * .8, -.3 * s); ctx.line_to(dx, -.02 * s); preencher(ctx, None, lw=s * .06, stroke=tr)
        ctx.move_to(dx * .8, -.3 * s); ctx.line_to(dx, -.02 * s); preencher(ctx, None, lw=s * .032, stroke=cor('laranja'))
        if bota:
            ret_arredondado(ctx, dx - .055 * s, -.17 * s, .11 * s, .17 * s, .03 * s); preencher(ctx, 'vermelho', lw=lw); ret_arredondado(ctx, dx - .055 * s, -.06 * s, .16 * s, .07 * s, .03 * s); preencher(ctx, 'vermelho', lw=lw)
        else:
            for k in (-.055, 0, .055):
                ctx.move_to(dx, -.03 * s); ctx.line_to(dx + k * s, .025 * s); preencher(ctx, None, lw=s * .03, stroke=cor('laranja'))
    ctx.translate(0, b)
    ctx.move_to(-.24 * s, -.5 * s); ctx.line_to(-.62 * s, -.36 * s); ctx.line_to(-.6 * s, -.24 * s); ctx.line_to(-.2 * s, -.32 * s); ctx.close_path(); preencher(ctx, f, lw=lw, stroke=tr)
    ctx.save(); ctx.translate(0, -.5 * s); ctx.rotate(-.25); ctx.scale(1.25, 1); ctx.arc(0, 0, .25 * s, 0, 2 * math.pi); ctx.restore(); preencher(ctx, f, lw=lw, stroke=tr)
    ctx.arc(.2 * s, -.8 * s, .19 * s, 0, 2 * math.pi); preencher(ctx, f, lw=lw, stroke=tr)
    if not raiox:
        ctx.save(); ctx.translate(.1 * s, -.43 * s); ctx.rotate(-.35); ctx.scale(1, .8); ctx.arc(0, 0, .15 * s, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#FFE9C9', lw=0)
        ctx.save(); ctx.translate(-.1 * s, -.52 * s); ctx.rotate(.3 + .06 * math.sin(t * 9)); ctx.scale(1.5, .8); ctx.arc(0, 0, .13 * s, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#2C6FD1', lw=lw)
    ctx.move_to(.37 * s, -.85 * s); ctx.line_to(.55 * s, -.78 * s); ctx.line_to(.37 * s, -.72 * s); ctx.close_path(); preencher(ctx, None if raiox else 'laranja', lw=lw, stroke=tr)
    r = .055 * s * (1.35 if olho == 'surpreso' else 1); ctx.arc(.25 * s, -.84 * s, r, 0, 2 * math.pi); preencher(ctx, 'branco', lw=lw * .7); ctx.arc(.265 * s, -.835 * s, r * .5, 0, 2 * math.pi); preencher(ctx, '#14122A', lw=0)
    ctx.restore()


def _de_frente(ctx, x, y, esq, dir_, t=0.0, c='#2E62E0', queda=0.0, s=402):
    """Ave de frente com as asas abertas; (x, y) = pés; as pontas das asas ficam em x - esq e x + dir_, na altura y - queda; s = altura do corpo."""
    oy = y - .42 * s; lw = max(5, s * .025)
    for v, m in ((-1, max(esq, 20)), (1, max(dir_, 20))):
        ctx.move_to(x + v * .07 * s, oy - .1 * s); ctx.curve_to(x + v * m * .4, oy - .5 * s, x + v * m * .75, oy - .4 * s, x + v * m, y - queda)
        for i in range(1, 6):
            px = m * (1 - i * .155); ctx.line_to(x + v * px, y - queda * (1 - i / 6) - .1 * s * (i % 2) - .16 * s * i / 6)
        ctx.close_path(); preencher(ctx, c, lw=lw)
    ctx.save(); ctx.translate(x, oy + .06 * s); ctx.scale(.6, 1.15); ctx.arc(0, 0, .27 * s, 0, 2 * math.pi); ctx.restore(); preencher(ctx, c, lw=lw)
    for v in (-1, 1):
        ctx.move_to(x + v * .06 * s, y - .1 * s); ctx.line_to(x + v * .07 * s, y); preencher(ctx, None, lw=s * .05); ctx.move_to(x + v * .06 * s, y - .1 * s); ctx.line_to(x + v * .07 * s, y); preencher(ctx, None, lw=s * .03, stroke=cor('laranja'))
    ctx.arc(x, oy - .36 * s, .17 * s, 0, 2 * math.pi); preencher(ctx, c, lw=lw)
    for v in (-1, 1):
        ctx.arc(x + v * .075 * s, oy - .39 * s, .035 * s, 0, 2 * math.pi); preencher(ctx, 'branco', lw=lw * .6); ctx.arc(x + v * .075 * s, oy - .39 * s, .016 * s, 0, 2 * math.pi); preencher(ctx, '#14122A', lw=0)
    ctx.move_to(x - .055 * s, oy - .36 * s); ctx.curve_to(x - .04 * s, oy - .42 * s, x + .04 * s, oy - .42 * s, x + .055 * s, oy - .36 * s); ctx.line_to(x, oy - .24 * s); ctx.close_path(); preencher(ctx, '#2A2838', lw=lw * .7)


def _poste(ctx, y, dist, terra=False, capa=False, e=1.0):
    """Topo do poste visto de frente: cruzeta em y e dois fios (bolinhas) em cima dos isoladores. dist = distância entre fios em px."""
    ctx.rectangle(CX - 48, y, 96, H); preencher(ctx, '#9A9DB0', lw=10); ctx.rectangle(-40, y, W + 80, 54); preencher(ctx, '#A8713C', lw=10)
    if terra:
        ctx.rectangle(CX - 90, y - 12, 180, 26); preencher(ctx, TERRA, lw=8); ctx.move_to(CX + 78, y + 14); ctx.line_to(CX + 78, 2 * H); preencher(ctx, None, lw=24); ctx.move_to(CX + 78, y + 14); ctx.line_to(CX + 78, 2 * H); preencher(ctx, None, lw=13, stroke=cor(TERRA))
    for v, c in ((-1, FIO), (1, FASE2)):
        x = CX + v * dist / 2
        for i in range(3):
            ret_arredondado(ctx, x - (44 - i * 7), y - 32 - i * 30, 2 * (44 - i * 7), 30, 12); preencher(ctx, '#8A4B2E', lw=7)
        ctx.arc(x, y - 112, 26, 0, 2 * math.pi); preencher(ctx, c, lw=8)
        if capa:
            ctx.save(); ctx.translate(x, y - 100); ctx.scale(max(.001, e), max(.001, e)); ctx.new_path(); ctx.arc(0, -8, 58, math.pi, 2 * math.pi); ctx.line_to(58, 34); ctx.line_to(-58, 34); ctx.close_path(); preencher(ctx, 'laranja', lw=9); ctx.restore()


def _cota(ctx, xm, meia, y, c, lw=16):
    if meia < 60:
        return
    for esp, k in ((lw + 8, None), (lw, cor(c))):
        ctx.move_to(xm - meia + lw * 1.6, y); ctx.line_to(xm + meia - lw * 1.6, y); preencher(ctx, None, lw=esp, **({'stroke': k} if k else {}))
    for v in (-1, 1):
        ctx.move_to(xm + v * meia, y); ctx.line_to(xm + v * (meia - lw * 2.4), y - lw * 1.4); ctx.line_to(xm + v * (meia - lw * 2.4), y + lw * 1.4); ctx.close_path(); preencher(ctx, c, lw=6)


def _barra(ctx, x, y, h, cheio, c, nome):
    ret_arredondado(ctx, x - 75, y - h, 150, h, 24); preencher(ctx, '#0B2B45', lw=10); n = max(30, (h - 16) * cheio)
    ret_arredondado(ctx, x - 65, y - 8 - n, 130, n, 18); preencher(ctx, c, lw=0); texto(ctx, nome, x, y + 58, 60, 'branco', contorno=12)


def passarinho(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'fio'); k = ease_out_cubic(t / .6)
    if m in ('niveis', 'desvio', 'conta', 'pes'):
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, *(('#2A7FD6', '#A9E1FF') if m in ('fio', 'bota', 'gente', 'pipa', 'agua') else ('noite1', '#1E5AA8') if m in ('asas', 'tamanho', 'solucao') else ('noite1', 'roxo')), t=t, bolinhas=m in ('cabo', 'pilha'))
    if m == 'fio':
        y = 1040; _fio(ctx, t, y, 58)
        if v.get('muitos'):
            for i, (x, s, c) in enumerate(((215, 270, '#FF8C42'), (550, 310, '#4FA8FF'), (875, 270, '#FF5D8F'))):
                q = min(pop(t - i * .15, .35), 1.15) if t > i * .15 else .001; _ave(ctx, x, y - 30, max(1, s * q), t + i, c, vira=1 if i < 2 else -1)
        else:
            _ave(ctx, 500, y - 30, 620, t, olho='surpreso' if v.get('dentro') else 'feliz')
        if v.get('dentro'):
            for i in range(3):
                q = (t * .9 + i / 3) % 1; ctx.arc(520, 720, 230 + 170 * q, 0, 2 * math.pi); preencher(ctx, None, lw=12, stroke=cor(FIO, .75 * (1 - q)))
    elif m == 'bota':
        _fio(ctx, t, 1040, 58); _ave(ctx, 450, 1010, 640, t, bota=True, abre=.26, olho='surpreso')
        if t > .5:
            q = pop(t - .5, .3); ctx.save(); ctx.translate(850, 900); ctx.scale(.75 * q, .75 * q)
            for a in (-1, 1):
                ctx.move_to(-130, -130 * a); ctx.line_to(130, 130 * a); preencher(ctx, None, lw=62); ctx.move_to(-130, -130 * a); ctx.line_to(130, 130 * a); preencher(ctx, None, lw=38, stroke=cor('vermelho'))
            ctx.restore()
    elif m == 'agua':
        inc = v.get('inclina'); a = .2 * ease_in_out(clamp((t - .2) / .7)) if inc else 0; ctx.rectangle(0, 1190, W, H); preencher(ctx, '#3FA34D', lw=8)
        for x in (270, 810):
            yy = 640 + (x - CX) * math.tan(a); ctx.rectangle(x - 26, yy, 52, 1190 - yy); preencher(ctx, '#8A6A48', lw=9)
        ctx.save(); ctx.translate(CX, 640); ctx.rotate(a); ctx.rectangle(-440, -90, 880, 90); preencher(ctx, 'ciano', lw=0)
        for i in range(9):
            p = (i * 110 + (t * 620 if inc else 0)) % 880 - 440; w = 34 if inc else 26 + 5 * math.sin(t * 3 + i); ctx.move_to(p - w if p - w > -430 else -430, -52); ctx.line_to(min(p + w, 430), -52); preencher(ctx, None, lw=10, stroke=(1, 1, 1, .75))
        ctx.move_to(-440, -120); ctx.line_to(-440, 0); ctx.line_to(440, 0); ctx.line_to(440, -120 if not inc else -8); preencher(ctx, None, lw=26); ctx.restore()
        if inc:
            x0, y0 = CX + 440 * math.cos(a), 640 + 440 * math.sin(a) - 45; ctx.move_to(x0, y0 - 45); ctx.curve_to(x0 + 60, y0, x0 + 70, 1000, x0 + 70, 1200); ctx.line_to(x0 + 10, 1200); ctx.curve_to(x0 + 10, 1000, x0 + 10, y0 + 80, x0 - 4, y0 + 40); ctx.close_path(); preencher(ctx, 'ciano', lw=8)
    elif m == 'niveis':
        dif = v.get('dif'); _barra(ctx, 300, 1000, 460, .88 * k, FIO, 'PONTO 1' if dif else 'PÉ 1'); _barra(ctx, 780, 1000, 460, (.2 if dif else .88) * k, FASE2 if dif else FIO, 'PONTO 2' if dif else 'PÉ 2')
        if dif and t > .5:
            for i in range(3):
                q = (t * 1.3 + i / 3) % 1; _raio(ctx, 400 + 280 * q, 640 + 290 * q, 100, 'vermelho', -.5)
        elif not dif:
            texto(ctx, '≈', CX, 740, 190 * min(pop(t - .4, .3), 1.1) if t > .4 else .1, 'branco', contorno=18)
        texto(ctx, 'VOLTAGEM', CX, 470, 66, 'raiox_linha', contorno=12)
    elif m == 'pes':
        y = 900; _fio(ctx, t, y, 120, passo=230); q = 560
        for x in (CX - q / 2, CX + q / 2):
            ctx.move_to(x + (CX - x) * .25, 430); ctx.line_to(x, y - 70); preencher(ctx, None, lw=74, stroke=cor('raiox_linha')); ctx.move_to(x + (CX - x) * .25, 430); ctx.line_to(x, y - 70); preencher(ctx, None, lw=54, stroke=cor('laranja'))
            for d in (-80, 0, 80):
                ctx.move_to(x, y - 80); ctx.curve_to(x + d * .7, y - 90, x + d, y - 70, x + d * 1.1, y - 20); preencher(ctx, None, lw=46); ctx.move_to(x, y - 80); ctx.curve_to(x + d * .7, y - 90, x + d, y - 70, x + d * 1.1, y - 20); preencher(ctx, None, lw=30, stroke=cor('laranja'))
        w = q / 2 * k
        _cota(ctx, CX, w, 1050, 'ciano')
        if v.get('valor'):
            texto(ctx, v['valor'], CX, 1140, 110, 'ciano', contorno=18)
    elif m == 'cabo':
        y = 760; ctx.save(); ctx.translate(CX, y); ctx.rotate(-.12); ctx.rectangle(-700, -110, 1400 - 480, 220); preencher(ctx, 'cinza', lw=12)
        for i in range(-6, 3):
            ctx.move_to(i * 110, -104); ctx.line_to(i * 110 + 70, 104); preencher(ctx, None, lw=6, stroke=(.08, .07, .16, .4))
        ctx.save(); ctx.translate(220, 0); ctx.scale(.55, 1); ctx.arc(0, 0, 110, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#DDE1EE', lw=12)
        for i, (r, n) in enumerate(((0, 1), (64, 6))):
            for j in range(n):
                a = j * math.pi / 3; ctx.save(); ctx.translate(220 + .55 * r * math.cos(a), r * math.sin(a)); ctx.scale(.55, 1); ctx.arc(0, 0, 32, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#EEF1FA', lw=6)
        for i in range(4):
            q = (t * .8 + i / 4) % 1; _raio(ctx, -640 + 740 * q, 0, 130, FIO, .12)
        ctx.restore(); texto(ctx, v.get('valor', ''), CX, 1050, 150 * min(pop(t - .3, .35), 1.1) if t > .3 else .1, FIO, contorno=22); texto(ctx, 'exemplo', CX, 1150, 54, 'branco', contorno=12)
    elif m == 'conta':
        for i, (s, r, c) in enumerate(((v['a'], 'corrente do exemplo', FIO), (v['b'], v['rot'], 'ciano'))):
            if t > i * .35:
                y = 500 + i * 230; texto(ctx, s, CX, y, 104 * min(pop(t - i * .35, .3), 1.1), c, contorno=18, largura_max=700); texto(ctx, r, CX, y + 88, 50, 'branco', contorno=10)
        texto(ctx, '×', 170, 660, 110, 'branco', contorno=14)
        if t > .9:
            texto(ctx, '= ' + v['c'], CX, 990, 170 * min(pop(t - .9, .35), 1.1), 'verde', contorno=24, largura_max=900); texto(ctx, 'de um pé pro outro', CX, 1110, 56, 'branco', contorno=12)
    elif m == 'pilha':
        ret_arredondado(ctx, 215, 520, 230, 520, 30); preencher(ctx, '#2A2838', lw=12); ret_arredondado(ctx, 215, 520, 230, 170, 30); preencher(ctx, 'laranja', lw=12); ctx.rectangle(285, 478, 90, 42); preencher(ctx, 'cinza', lw=10); texto(ctx, '+', 330, 605, 130, 'branco', contorno=14)
        ret_arredondado(ctx, 215, 520 + 520 * (1 - k), 230, max(1, 520 * k), 30); preencher(ctx, None, lw=16, stroke=cor('laranja')); texto(ctx, v['a'], 330, 1130, 110, 'laranja', contorno=18)
        ctx.rectangle(600, 1038, 330, 3); preencher(ctx, 'verde', lw=0); ctx.move_to(560, 1044); ctx.line_to(970, 1044); preencher(ctx, None, lw=8, stroke=cor('branco')); _ave(ctx, 765, 1036, 300, t); texto(ctx, v['b'], 765, 1130, 100, 'verde', contorno=18)
    elif m == 'desvio':
        y = 1000; _fio(ctx, t, y, 130, vel=760, passo=170); _ave(ctx, 520, y - 66, 560, t, raiox=True, abre=.3)
        for i in range(6):      # sobe por um pé, passa pela ave e desce pelo outro
            q = (t * .3 + i / 6) % 1; a = clamp((q - .3) / .4); ctx.arc(436 + 168 * a, (y - 70 - 170 * min(q / .3, 1)) if q < .3 else (y - 240 - 60 * math.sin(a * math.pi)) if q < .7 else (y - 240 + 170 * (q - .7) / .3), 11, 0, 2 * math.pi); preencher(ctx, FIO, lw=0)
        seta(ctx, 90, 1130, 90 + 860 * max(k, .15), 1130, FIO, lw=40); texto(ctx, 'quase tudo por aqui', CX, 1215, 62, FIO, contorno=14); texto(ctx, 'quase nada', 850, 760, 56, 'branco', contorno=12)
    elif m in ('asas', 'tamanho', 'solucao'):
        y = 960; d = 490; e = ease_in_out(clamp((t - .4) / 1.0)); med = v.get('medidas'); terra = bool(v.get('terra')); z = 1 if med or m == 'solucao' else 1.45
        if m == 'solucao':
            d = 490 + 420 * e
        ctx.save(); ctx.translate(CX, 1010 if z > 1 else 890 if med else 1000); ctx.scale(z, z); ctx.translate(-CX, -y); _poste(ctx, y, d, terra=terra, capa=m == 'solucao', e=pop(t - 1.1, .4) if t > 1.1 else .001)
        ab = .35 + .65 * ease_out_cubic(t / .7); w = ab * d / 2
        if m == 'tamanho':
            _ave(ctx, CX - 10 + 14 * math.sin(t * 2), y - 2, 110, t, '#C98B4E')
        elif m == 'solucao':
            _de_frente(ctx, CX, y - 4, 390 + 6 * math.sin(t * 6), 390 + 6 * math.sin(t * 6), t, queda=112)
        elif med:
            _de_frente(ctx, CX, y - 4, 402, 402, t, queda=125)
        elif terra:      # uma asa no fio, pés na peça ligada à terra; a outra asa não chega no segundo fio
            _de_frente(ctx, CX - 25, y - 14, 220 * ab, 150, t, queda=100, s=330)
        else:
            _de_frente(ctx, CX, y - 4, w, w, t, queda=112, s=330)
        if t > .7 and m == 'asas' and not med:
            for i, x in enumerate((CX - d / 2,) if terra else (CX - d / 2, CX + d / 2)):
                _raio(ctx, x + (-40 if x < CX else 40), y - 190 + 10 * math.sin(t * 17 + i), 110 + 12 * math.sin(t * 23), 'vermelho', -.3 if x < CX else .3)
        ctx.restore()
        if m == 'tamanho':
            texto(ctx, 'NÃO ALCANÇA', CX, 520, 100, 'branco', contorno=18)
            for q in (-1, 1):
                seta(ctx, CX + q * 110, 770, CX + q * (110 + 170 * max(k, .3)), 770, 'branco', lw=12)
        if med:
            for yy, larg, s, c in ((470, 805, v['asa'], 'ciano'), (1000, 490, v['vao'], 'vermelho')):
                w = larg / 2 * k
                _cota(ctx, CX, w, yy, c, 18)
                texto(ctx, s, CX, yy - 88 if yy < 800 else yy + 96, 104, c, contorno=18)
        if terra:
            texto(ctx, 'ligado à terra', 875, 1150, 52, TERRA, contorno=14)
    elif m == 'gente':
        ctx.rectangle(0, 1150, W, H); preencher(ctx, '#3FA34D', lw=8); ctx.rectangle(850, 420, 60, 740); preencher(ctx, '#9A9DB0', lw=9); ctx.rectangle(770, 470, 220, 34); preencher(ctx, '#A8713C', lw=8)
        for x in (795, 965):
            ret_arredondado(ctx, x - 18, 430, 36, 42, 8); preencher(ctx, '#8A4B2E', lw=6); ctx.arc(x, 422, 15, 0, 2 * math.pi); preencher(ctx, FIO, lw=6)
        boneco(ctx, 210, 1165, 440, 'surpreso', None, t); _cota(ctx, 595, 225 * k, 1010, 'branco', 20)
    elif m == 'pipa':
        _fio(ctx, t, 620, 34, corrente=False); g = .25 + .12 * math.sin(t * 2.2); ctx.save(); ctx.translate(500, 620); ctx.rotate(g); ctx.move_to(0, -30); ctx.line_to(170, 190); ctx.line_to(0, 420); ctx.line_to(-170, 190); ctx.close_path(); preencher(ctx, 'vermelho', lw=12)
        ctx.move_to(0, -30); ctx.line_to(170, 190); ctx.line_to(0, 190); ctx.close_path(); preencher(ctx, 'amarelo', lw=8); ctx.move_to(-170, 190); ctx.line_to(0, 190); ctx.line_to(0, 420); ctx.close_path(); preencher(ctx, 'amarelo', lw=8); ctx.move_to(0, 420)
        ctx.curve_to(60, 500, -60, 560, 20 * math.sin(t * 4), 660); preencher(ctx, None, lw=10); ctx.restore()
        for i in range(4):
            ctx.save(); ctx.translate(500 + (i - 1.5) * 26, 620); ctx.scale(.4, 1); ctx.arc(0, 0, 34, 0, 2 * math.pi); ctx.restore(); preencher(ctx, None, lw=7, stroke=cor('branco'))
        _raio(ctx, 850, 800, 210 + 12 * math.sin(t * 15), 'vermelho', .1)
    _tela(ctx, v, t, y=290)
