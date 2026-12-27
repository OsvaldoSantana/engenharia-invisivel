"""Todo mundo pula. Modos: terra, sai, espalhado, junta, pe, massa, compara, conta, atomo, campo, volta, vaga, quadrado, sergipe, casa, metro, fila. Mapa de Sergipe: 3,3 px por km; o resto é sem escala."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, set_cor, seta, terra, texto

CX = W / 2
CORES = ('ciano', 'rosa', 'laranja', 'verde', 'amarelo', 'roxo')
# contorno simplificado de Sergipe, em km a partir de 37,3° O e 10,55° S (y para o norte)
SE = [(-72, 113), (-65, 112), (-53, 101), (-45, 102), (-31, 90), (-6, 84), (7, 73), (16, 72), (27, 62), (34, 63), (43, 46), (63, 32), (74, 32), (80, 26), (81, 15), (86, 13), (92, 16), (99, 6), (74, -4),
      (49, -21), (4, -82), (-3, -99), (-24, -110), (-38, -107), (-41, -113), (-56, -107), (-61, -100), (-74, -93), (-77, -82), (-74, -71), (-84, -67), (-88, -51), (-96, -48), (-102, -40), (-103, -30),
      (-100, -18), (-83, -17), (-77, -24), (-56, -16), (-59, 0), (-56, 5), (-61, 14), (-59, 19), (-48, 24), (-58, 61), (-72, 64), (-76, 70), (-73, 81), (-81, 89), (-81, 96), (-75, 100), (-81, 108), (-77, 115)]


def _alto(t, atraso=.3, ciclo=1.1):
    """Altura do pulo, de 0 a 1, em parábola; fica no chão antes do atraso e entre os pulos."""
    f = ((t - atraso) % ciclo) / (ciclo * .72) if t > atraso else 1
    return max(0.0, 4 * f * (1 - f)) if f < 1 else 0.0


def _roda(ctx, x, y, r, s, n, salto, t, parado=-1):
    for i in range(n):
        ctx.save(); ctx.translate(x, y); ctx.rotate(2 * math.pi * i / n); h = 0 if i == parado else salto
        boneco(ctx, 0, -r - h, s, 'desdem' if i == parado else ('surpreso' if h > 8 else 'feliz'), 'comemora' if h > 8 else None, t + i, cor_corpo=CORES[i % 6]); ctx.restore()


def _chao(ctx, y, r=1500, c='terra_verde'):
    ctx.arc(CX, y + r, r, 0, 2 * math.pi); preencher(ctx, c, lw=12)


def _turma(ctx, y, s, salto, t, filas=3, cara='feliz', n=6, lado=0):
    for f in range(filas):
        for i in range(n + f % 2):
            x = CX + (i - (n - 1 + f % 2) / 2) * (W - 170) / (n - .3); yy = y + f * s * .62 + ((x - CX) ** 2) / 3000
            if lado and (x >= CX) != (lado > 0):
                continue
            boneco(ctx, x, yy - salto, s, 'surpreso' if salto > 10 else cara, 'comemora' if salto > 10 else None, t + i * 1.7 + f, cor_corpo=CORES[(i + 2 * f) % 6])


def _cabeca(ctx, x, y, r, c):
    ret_arredondado(ctx, x - r * 1.7, y - r * .75, r * 3.4, r * 1.5, r * .7); preencher(ctx, c, lw=max(2, r * .16)); ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, '#4A2C1B', lw=max(2, r * .16))


def _pontilhado(ctx, x, y, r):
    for i in range(0, 48, 2):
        ctx.new_path(); ctx.arc(x, y, r, i * math.pi / 24, (i + 1) * math.pi / 24); preencher(ctx, None, lw=6, stroke=(1, 1, 1, .8))


def _lupa(ctx, x, y, r, de):
    ctx.move_to(*de); ctx.line_to(x, y); preencher(ctx, None, lw=8, stroke=cor('branco', .7)); ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, '#0B2A44', lw=16, stroke=cor('branco'))


def pulo(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'terra'); k = ease_out_cubic(t / .7); val = v.get('valor', ''); rot = v.get('rotulo', '')
    if m in ('espalhado', 'pe', 'conta', 'atomo', 'volta'):
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, *{'junta': ('#2F80ED', '#9BE0FF'), 'casa': ('#3B1E6E', '#FF8C42'), 'fila': ('#2B2F45', '#565D7E'), 'metro': ('#2B2F45', '#565D7E')}.get(m, ('noite1', '#1E5AA8')), t=t, bolinhas=m in ('terra', 'compara', 'massa'))
    if m == 'terra':
        p = _alto(t, .12, 1.05); terra(ctx, CX, 790, 235, rot=t * .12); _roda(ctx, CX, 790, 228, 150, 10, 62 * p, t, 0 if v.get('final') else -1)
    elif m == 'sai':
        p = _alto(t, .25, 1.5); y = 930 + 60 * p; terra(ctx, CX, y, 350, rot=.9)
        for i in range(9):
            ctx.save(); ctx.translate(CX, y); ctx.rotate((i - 4) * .2); boneco(ctx, 0, -342 - 90 * p, 160, 'surpreso' if p > .1 else 'feliz', 'comemora' if p > .1 else None, t + i, cor_corpo=CORES[i % 6]); ctx.restore()
        for x in (110, 970):
            seta(ctx, x, 880, x, 990 + 90 * p, 'vermelho', lw=26)
        texto(ctx, 'movimento exagerado', CX, 1240, 46, 'branco', contorno=10)
    elif m == 'espalhado':
        terra(ctx, CX, 780, 230, rot=.3); a = ease_in_out(clamp((t - .2) / .6))
        for i in range(8):
            ctx.save(); ctx.translate(CX, 780); ctx.rotate(2 * math.pi * i / 8); boneco(ctx, 0, -226 - 46 * _alto(t, .1, 1.2), 135, 'feliz', None, t + i, cor_corpo=CORES[i % 6]); ctx.rotate(math.pi / 8)
            seta(ctx, 0, -230 - 110, 0, -232 + 20 * a * abs(math.sin(t * 4)), 'vermelho', lw=17); ctx.restore()
    elif m == 'junta':
        ja = dur * .8; p = _alto(t, ja, 1.3); aga = 1 - .16 * ease_in_out(clamp((t - dur * .62) / .3)) if t < ja else 1; vem = 1 - ease_out_cubic(clamp((t - .05) / 1.1))
        _chao(ctx, 830)
        for lado in (-1, 1):      # metade chega de cada lado; agacha e pula junto com a fala
            ctx.save(); ctx.translate(CX + lado * 700 * vem, 1230); ctx.scale(1, aga); ctx.translate(-CX, -1230); _turma(ctx, 850, 250, 170 * p, t, lado=lado); ctx.restore()
    elif m == 'pe':
        y = 800; p = 26 * abs(math.sin(t * 3.2)); ctx.rectangle(-20, y, W + 40, 360); preencher(ctx, cor('terra_verde', .22), lw=9, stroke=cor('raiox_linha')); boneco(ctx, CX, y, 410, 'feliz', None, t * .3)
        seta(ctx, CX - 48, y + 14, CX - 48, y + 190 + p, 'vermelho', lw=26); seta(ctx, CX + 48, y + 200 + p, CX + 48, y + 12, 'verde', lw=26)
        for x, c, ls in ((228, 'vermelho', ('O PÉ', 'EMPURRA', 'O CHÃO')), (852, 'verde', ('O CHÃO', 'EMPURRA', 'O PÉ'))):
            for i, l in enumerate(ls):
                texto(ctx, l, x, y + 75 + i * 76, 68, c, contorno=14)
    elif m == 'massa':
        q = pop(t, .4); ret_arredondado(ctx, 130, 880, 820, 90, 30); preencher(ctx, 'cinza', lw=11); ret_arredondado(ctx, 190, 970, 700, 180, 40); preencher(ctx, '#3A4160', lw=11)
        for f in range(3):
            for i in range(6 - f):
                boneco(ctx, CX + (i - (5 - f) / 2) * 128, 880 - f * 118 - (1 - q) * 200, 205, 'surpreso' if f == 2 else 'feliz', None, t + i + f, cor_corpo=CORES[(i + f) % 6])
        texto(ctx, rot, CX, 330, 76, 'branco', contorno=14, largura_max=900); texto(ctx, val, CX, 1062, 92, 'amarelo', contorno=14, largura_max=640)
    elif m == 'compara':
        g = .16 * ease_in_out(clamp(t / .7)) + .008 * math.sin(t * 5); ctx.move_to(CX, 900); ctx.line_to(CX - 90, 1130); ctx.line_to(CX + 90, 1130); ctx.close_path(); preencher(ctx, 'laranja', lw=10)
        ctx.save(); ctx.translate(CX, 890); ctx.rotate(g); ctx.rectangle(-440, -20, 880, 40); preencher(ctx, '#C98B4E', lw=10); terra(ctx, 270, -200, 180, rot=t * .1)
        for i in range(5):
            boneco(ctx, -400 + i * 50, -20, 110, 'surpreso', None, t + i, cor_corpo=CORES[i])
        ctx.restore(); texto(ctx, val, CX, 340, 110, 'amarelo', contorno=18, largura_max=920); texto(ctx, rot, CX, 450, 62, 'branco', contorno=12, largura_max=900)
    elif m == 'conta':
        boneco(ctx, 180, 630 - 90 * _alto(t, .1, 1.0), 230, 'feliz', 'comemora', t); terra(ctx, CX, 1120, 100, rot=t * .2); texto(ctx, 'SEU PULO', CX, 400, 60, 'verde', contorno=12); texto(ctx, val, CX, 530, 170, 'verde', contorno=20); ret_arredondado(ctx, CX - 430 * k, 645, 860 * k + 2, 22, 11); preencher(ctx, 'branco', lw=7)
        texto(ctx, rot, CX, 770, 118 * pop(t - .3, .3) if t > .3 else 1, 'amarelo', contorno=18, largura_max=900)
        if t > dur * .5:
            texto(ctx, '= PASSINHO DA TERRA', CX, 940, 74 * pop(t - dur * .5, .3), 'vermelho', contorno=14, largura_max=900)
    elif m == 'atomo':
        y, r = 800, 270 * pop(t, .45); ctx.arc(CX - 130, y, r, 0, 2 * math.pi); preencher(ctx, cor('ciano', .28), lw=8, stroke=cor('raiox_linha'))
        for i in range(3):
            ctx.save(); ctx.translate(CX - 130, y); ctx.rotate(i * math.pi / 3 + .2); ctx.scale(1, .34); ctx.new_path(); ctx.arc(0, 0, r * .93, 0, 2 * math.pi); ctx.restore(); preencher(ctx, None, lw=5, stroke=cor('branco', .55))
            a = t * 3 + i * 2; X, Y = r * .93 * math.cos(a), r * .93 * .34 * math.sin(a); b = i * math.pi / 3 + .2; ctx.new_path(); ctx.arc(CX - 130 + X * math.cos(b) - Y * math.sin(b), y + X * math.sin(b) + Y * math.cos(b), 17, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=5)
        ctx.arc(CX - 130, y, 20, 0, 2 * math.pi); preencher(ctx, 'rosa', lw=5); texto(ctx, 'UM ÁTOMO', CX - 130, 1130, 66, 'ciano', contorno=12)
        _lupa(ctx, 880, 640, 128, (CX - 40, y - 150)); q = 10 + 26 * ease_in_out(clamp((t - .4) / .6)); seta(ctx, 880, 640 - q, 880, 640 + q, 'vermelho', lw=11)
        texto(ctx, 'A TERRA', 880, 820, 54, 'vermelho', contorno=11); texto(ctx, 'ANDOU ISTO', 880, 878, 54, 'vermelho', contorno=11, largura_max=310); texto(ctx, 'sem escala', 880, 1130, 44, 'branco', contorno=9)
        texto(ctx, val, CX, 340, 116, 'amarelo', contorno=18, largura_max=920)
    elif m == 'campo':
        x0, y0, w, h = 90, 400, 505, 780; ctx.rectangle(x0, y0, w, h); preencher(ctx, '#2F9E4F', lw=12)
        for i in range(0, 8, 2):
            ctx.rectangle(x0, y0 + i * h / 8, w, h / 8); set_cor(ctx, (1, 1, 1, .1)); ctx.fill()
        for f in (lambda: ctx.rectangle(x0 + 22, y0 + 22, w - 44, h - 44), lambda: (ctx.move_to(x0 + 22, y0 + h / 2), ctx.line_to(x0 + w - 22, y0 + h / 2)), lambda: ctx.arc(x0 + w / 2, y0 + h / 2, 68, 0, 2 * math.pi),
                  lambda: ctx.rectangle(x0 + 103, y0 + 22, 300, 118), lambda: ctx.rectangle(x0 + 103, y0 + h - 140, 300, 118)):
            ctx.new_path(); f(); preencher(ctx, None, lw=7, stroke=cor('branco'))
        texto(ctx, 'O ÁTOMO', x0 + w / 2, y0 + 210, 74, 'ciano', contorno=14); _lupa(ctx, 830, 700, 175, (x0 + w / 2 + 30, y0 + h / 2 + 150))
        d = 92 * k; ctx.arc(830, 700, d / 2 + 26, 0, 2 * math.pi); preencher(ctx, 'roxo', lw=9); ctx.arc(812, 682, 14, 0, 2 * math.pi); set_cor(ctx, (1, 1, 1, .7)); ctx.fill()
        texto(ctx, val, 820, 960, 100, 'vermelho', contorno=16, largura_max=400); texto(ctx, 'O PASSINHO', 820, 1050, 54, 'branco', contorno=11, largura_max=400); texto(ctx, 'DA TERRA', 820, 1108, 54, 'branco', contorno=11, largura_max=400)
    elif m == 'volta':
        f = clamp(.12 + .88 * t / (.62 * dur)); p = 4 * f * (1 - f); y = 850 + 70 * p; terra(ctx, CX, y, 270, rot=.2); _pontilhado(ctx, CX, 850, 270)
        for i in range(5):
            ctx.save(); ctx.translate(CX, y); ctx.rotate((i - 2) * .27); boneco(ctx, 0, -264 - 170 * p, 150, 'surpreso' if p > .1 else 'feliz', 'comemora' if p > .1 else None, t + i, cor_corpo=CORES[i]); ctx.restore()
        texto(ctx, 'movimento exagerado', CX, 1240, 46, 'branco', contorno=10)
    elif m == 'vaga':
        L = 540 * pop(t, .4); y, cx = 760, 440; ctx.rectangle(cx - L / 2, y - L / 2, L, L); preencher(ctx, '#F4D58D', lw=14)
        for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            if t > .25 + i * .15:
                _cabeca(ctx, cx + a * L * .24, y + b * L * .23 + 5 * math.sin(t * 5 + i), 78 * pop(t - .25 - i * .15, .25), CORES[i])
        for a, b, c, d in ((cx, 1075, cx - 270, 1075), (cx, 1075, cx + 270, 1075), (758, y, 758, y - 270), (758, y, 758, y + 270)):
            seta(ctx, a, b, c, d, 'ciano', lw=10)
        texto(ctx, '1 metro', cx, 1150, 64, 'ciano', contorno=12); texto(ctx, '1 metro', 795, y, 64, 'ciano', ancora='esquerda', contorno=12, largura_max=230); texto(ctx, val, CX, 350, 110, 'amarelo', contorno=18)
    elif m == 'quadrado':
        x0, y0, L = 80, 420, 620; ctx.rectangle(x0, y0, L, L); preencher(ctx, '#F4D58D', lw=14); n = 16
        for j in range(n):
            for i in range(n):
                if (i + j) / (2 * n) < k:
                    _cabeca(ctx, x0 + (i + .5) * L / n, y0 + (j + .5) * L / n + 2 * math.sin(t * 6 + i * 2 + j), 9.5, CORES[(i * 7 + j * 3) % 6])
        for a, b, c, d in ((x0 + L / 2, 1090, x0, 1090), (x0 + L / 2, 1090, x0 + L, 1090), (752, y0 + L / 2, 752, y0), (752, y0 + L / 2, 752, y0 + L)):
            seta(ctx, a, b, c, d, 'ciano', lw=12)
        texto(ctx, val, x0 + L / 2, 1165, 84, 'ciano', contorno=14); texto(ctx, val, 805, y0 + L / 2, 80, 'ciano', ancora='esquerda', contorno=13, largura_max=215); texto(ctx, '8 BILHÕES DE PESSOAS', CX, 345, 74, 'amarelo', contorno=14, largura_max=900)
    elif m == 'sergipe':
        e = 3.3; ctx.save(); ctx.translate(CX + 10, 800); z = pop(t, .4); ctx.scale(z, z); ctx.move_to(SE[0][0] * e, -SE[0][1] * e)
        for a, b in SE[1:]:
            ctx.line_to(a * e, -b * e)
        ctx.close_path(); preencher(ctx, 'terra_verde', lw=12); L = 45 * e
        if t > .5:
            q = pop(t - .5, .35); ctx.translate(-30, 20); ctx.scale(q, q); ctx.rectangle(-L / 2, -L / 2, L, L); preencher(ctx, '#F4D58D', lw=9)
            for i in range(49):
                _cabeca(ctx, (i % 7 - 3) * L / 7.4, (i // 7 - 3) * L / 7.4, 5.4, CORES[i * 5 % 6])
        ctx.restore(); texto(ctx, 'SERGIPE', 780, 1090, 104, 'verde', contorno=16)
        if t > .8:
            texto(ctx, 'TODO', 160, 560, 74, 'amarelo', contorno=14); texto(ctx, 'MUNDO', 160, 640, 74, 'amarelo', contorno=14); seta(ctx, 220, 700, 432, 790, 'amarelo', lw=16)
    elif m == 'casa':
        _chao(ctx, 900, c='#6B4F8A'); _turma(ctx, 900, 260, 0, t, 2, 'triste', 5); boneco(ctx, CX, 1200, 420, 'surpreso', None, t, cor_corpo='amarelo')
        for i, (x, y) in enumerate(((210, 520), (CX, 460), (870, 520))):
            if t > .15 + i * .2:
                q = pop(t - .15 - i * .2, .3); ctx.save(); ctx.translate(x, y); ctx.scale(q, q); ret_arredondado(ctx, -80, -75, 160, 140, 40); preencher(ctx, 'branco', lw=9); texto(ctx, '?', 0, -5, 120, 'vermelho', contorno=8); ctx.restore()
    elif m == 'metro':
        x = 1100 * (1 - ease_out_cubic(clamp(t / .9))); ctx.rectangle(-20, 1010, W + 40, 60); preencher(ctx, 'amarelo', lw=9); ctx.rectangle(-20, 1070, W + 40, H); preencher(ctx, '#8D93A8', lw=9)
        ret_arredondado(ctx, 60 + x, 560, 1300, 430, 70); preencher(ctx, 'branco', lw=13); ctx.rectangle(66 + x, 880, 1300, 44); preencher(ctx, 'azul', lw=0)
        for i in range(4):
            ret_arredondado(ctx, 110 + x + i * 300, 630, 250, 220, 24); preencher(ctx, '#BFE9FF', lw=9); ctx.save(); ret_arredondado(ctx, 110 + x + i * 300, 630, 250, 220, 24); ctx.clip()
            for j in range(4):
                boneco(ctx, 145 + x + i * 300 + j * 60, 940 + (j % 2) * 22, 250, 'surpreso' if j % 2 else 'triste', None, t + i + j, cor_corpo=CORES[(i + j) % 6])
            ctx.restore()
        for i in range(7):
            boneco(ctx, 90 + i * 150, 1210, 240, 'desdem' if i % 3 else 'triste', None, t + i, cor_corpo=CORES[i % 6])
        texto(ctx, val, CX, 340, 108, 'amarelo', contorno=18, largura_max=920); texto(ctx, rot, CX, 450, 64, 'branco', contorno=13)
    elif m == 'fila':
        ctx.rectangle(-20, 1100, W + 40, H); preencher(ctx, '#8D93A8', lw=9)
        for i in range(9):
            q = i / 9; boneco(ctx, 1010 - 560 * q, 780 + 290 * q, 90 + 200 * q, 'desdem', None, t + i, cor_corpo=CORES[i % 6])
        boneco(ctx, 250, 1190, 560, 'derrota', 'derrota', t, cor_corpo='rosa'); b = 150 * ease_in_out(clamp((t - .3) / .9)); hy = 1190 - .8 * 560 + math.sin(t * 5) * 560 * .012      # a barba cresce na espera
        ctx.move_to(250 - 82, hy + 72); ctx.curve_to(250 - 70, hy + 130 + b, 250 + 70, hy + 130 + b, 250 + 82, hy + 72); ctx.curve_to(290, hy + 96, 210, hy + 96, 250 - 82, hy + 72); ctx.close_path(); preencher(ctx, 'branco', lw=9)
        texto(ctx, val, CX, 380, 170, 'amarelo', contorno=22); texto(ctx, rot, CX, 520, 62, 'branco', contorno=12)
    _tela(ctx, v, t, y=290)
