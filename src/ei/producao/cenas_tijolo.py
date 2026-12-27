"""Tijolo furado. Modos: abre, ar, medidas, pesa, miolo, parede, viga, turma, forno, barro, fino, calor, casa, deitado, empe, desce, engano, engenheiro. Tijolo 9 x 19 x 19 cm em escala; parede de 4 x 3 m com 300 peças; pilares, sol e deformações sem escala."""
import math

from . import W, H
from .desenho import boneco, chama, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
BARRO, ESCURO, CLARO, OCO = '#E07A3F', '#B4531F', '#F29A5E', '#5A2410'
FW, FH = 3.3, 3.6      # furo em cm: 8 furos tiram 56% da face, o mesmo da conta


def _furos():
    """Canto de cada um dos 8 furos na face 9 x 19 (cm)."""
    a, b = (9 - 2 * FW) / 3, (19 - 4 * FH) / 5
    return [(a + i * (FW + a), b + j * (FH + b)) for j in range(4) for i in range(2)]


def _face(ctx, x, y, s, abre=8.0, miolo=OCO, c=BARRO, linha=None, lw=9):
    """Face furada de frente; (x, y) = canto de cima à esquerda; abre = quantos furos já abriram."""
    st = linha or (.08, .07, .16)
    ctx.rectangle(x, y, 9 * s, 19 * s); preencher(ctx, c, lw=lw, stroke=st)
    for i, (a, b) in enumerate(_furos()):
        k = clamp(abre - i)
        if k > 0:
            w, h = FW * s * k, FH * s * k; ret_arredondado(ctx, x + (a + FW / 2) * s - w / 2, y + (b + FH / 2) * s - h / 2, w, h, .5 * s * k); preencher(ctx, miolo, lw=max(4, lw * .7), stroke=st)


def _tijolo(ctx, x, y, s, abre=8.0, fundo_cm=19, **kw):
    """Tijolo em perspectiva, furo virado para a câmera e deitado; (x, y) = canto de cima à esquerda da face."""
    dx, dy = fundo_cm * s * .55, -fundo_cm * s * .3
    ctx.move_to(x, y); ctx.line_to(x + dx, y + dy); ctx.line_to(x + dx + 9 * s, y + dy); ctx.line_to(x + 9 * s, y); ctx.close_path(); preencher(ctx, CLARO, lw=9)
    ctx.move_to(x + 9 * s, y); ctx.line_to(x + 9 * s + dx, y + dy); ctx.line_to(x + 9 * s + dx, y + dy + 19 * s); ctx.line_to(x + 9 * s, y + 19 * s); ctx.close_path(); preencher(ctx, ESCURO, lw=9)
    for k in (.2, .4, .6, .8):      # ranhuras da lateral
        ctx.move_to(x + 9 * s + 8, y + 19 * s * k - 4); ctx.line_to(x + 9 * s + dx - 8, y + dy + 19 * s * k + 4); preencher(ctx, None, lw=5, stroke=(.08, .07, .16, .45))
    _face(ctx, x, y, s, abre, **kw)


def _bloco(ctx, x, y, s):
    """Bloco com furo em pé (29 x 19 x 14 cm), visto de frente e de cima; (x, y) = canto de cima à esquerda da frente."""
    dx, dy = 14 * s * .5, -14 * s * .62; st = (.08, .07, .16)

    def topo(u, v):
        return x + u * 29 * s + v * dx, y + v * dy
    for pts, c in (([(x, y), topo(0, 1), topo(1, 1), (x + 29 * s, y)], CLARO), ([(x + 29 * s, y), topo(1, 1), (x + 29 * s + dx, y + dy + 19 * s), (x + 29 * s, y + 19 * s)], ESCURO)):
        ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.close_path(); preencher(ctx, c, lw=9, stroke=st)
    for i in range(4):
        for j in range(2):
            u0, u1, v0, v1 = .05 + i * .235, .05 + i * .235 + .185, .1 + j * .43, .1 + j * .43 + .35
            ctx.move_to(*topo(u0, v0)); [ctx.line_to(*topo(*p)) for p in ((u1, v0), (u1, v1), (u0, v1))]; ctx.close_path(); preencher(ctx, OCO, lw=6, stroke=st)
    ctx.rectangle(x, y, 29 * s, 19 * s); preencher(ctx, BARRO, lw=9, stroke=st)
    for i in range(1, 6):
        xx = x + i / 6 * 29 * s; ctx.move_to(xx, y + 10); ctx.line_to(xx, y + 19 * s - 10); preencher(ctx, None, lw=5, stroke=(.08, .07, .16, .4))


def _balanca(ctx, x, y, larg, valor, c='amarelo'):
    """Balança de mesa; (x, y) = centro do prato."""
    ctx.rectangle(x - larg / 2, y, larg, 26); preencher(ctx, 'cinza', lw=9)
    ctx.move_to(x - larg * .36, y + 26); ctx.line_to(x + larg * .36, y + 26); ctx.line_to(x + larg * .45, y + 190); ctx.line_to(x - larg * .45, y + 190); ctx.close_path(); preencher(ctx, '#3A6BFF', lw=9)
    if valor:
        ret_arredondado(ctx, x - larg * .34, y + 52, larg * .68, 112, 16); preencher(ctx, '#0B1D2E', lw=7); texto(ctx, valor, x, y + 108, 84, c, contorno=8, largura_max=larg * .6)


def _parede(ctx, x, y, s, n):
    """Parede de 20 x 15 peças vista de frente, as n primeiras no lugar (de baixo para cima); s = px por peça."""
    for i in range(int(n)):
        a, b = i % 20, i // 20; xx, yy = x + a * s, y - (b + 1) * s
        ctx.rectangle(xx + 1, yy + 1, s - 2, s - 2); preencher(ctx, BARRO if (a + b) % 3 else '#D06A32', lw=3)
        if s > 30:
            for k in (.35, .65):
                ctx.move_to(xx + 5, yy + s * k); ctx.line_to(xx + s - 5, yy + s * k); preencher(ctx, None, lw=2.5, stroke=(.08, .07, .16, .45))


def tijolo(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'abre'); k = ease_out_cubic(t / .7); kk = ease_in_out(clamp((t - .2) / 1.1))
    if m in ('forno', 'fino', 'calor', 'desce'):
        raiox_fundo(ctx, W, H, t)
    else:
        c1, c2 = {'casa': ('#2F80ED', '#9ADCFF'), 'viga': ('#0F4C5C', '#1E7A6B'), 'parede': ('noite1', '#1E5AA8'), 'medidas': ('#0F4C5C', '#2F80ED'), 'pesa': ('noite1', '#1E5AA8'), 'barro': ('#3B1E2E', '#7A2E1E'),
                  'deitado': ('#0F4C5C', '#1E7A6B'), 'empe': ('noite1', 'roxo'), 'engenheiro': ('#2F80ED', '#9ADCFF')}.get(m, ('noite1', 'roxo')); fundo(ctx, W, H, c1, c2, t=t, bolinhas=m not in ('casa', 'engenheiro'))
    if m == 'abre':
        if v.get('final'):
            ctx.save(); ctx.translate(0, 10 * math.sin(t * 3)); _tijolo(ctx, 110, 640, 21, lw=8); ctx.restore()
            ctx.save(); ctx.translate(0, 10 * math.sin(t * 3 + 2)); _bloco(ctx, 560, 700, 12.4); ctx.restore()
            texto(ctx, 'DEITADO', 270, 1130, 74, 'ciano', contorno=14); texto(ctx, 'EM PÉ', 790, 1130, 74, 'verde', contorno=14)
        else:
            ctx.save(); ctx.translate(520, 850); ctx.rotate(.05 * math.sin(t * 3)); z = 1.1 - .1 * k; ctx.scale(z, z); _tijolo(ctx, -290, -220, 31, abre=clamp(t / 1.0) * 8 + .001); ctx.restore()
    elif m == 'ar':
        _face(ctx, 130, 440, 36, miolo=cor('ciano', .75 + .2 * math.sin(t * 5)))
        for i, (a, b) in enumerate(_furos()):
            texto(ctx, 'AR', 130 + (a + FW / 2) * 36, 440 + (b + FH / 2) * 36, 56, 'branco', contorno=10)
        x, y, h = 640, 440, 684; q = .557 * k
        ctx.rectangle(x, y, 260, h); preencher(ctx, BARRO, lw=10); ctx.rectangle(x, y, 260, h * q); preencher(ctx, 'ciano', lw=10)
        ctx.set_dash([22, 16]); ctx.move_to(x - 50, y + h / 2); ctx.line_to(x + 310, y + h / 2); preencher(ctx, None, lw=8, stroke=cor('branco')); ctx.set_dash([])
        texto(ctx, 'AR', x + 130, y + h * .22, 100, 'branco', contorno=16); texto(ctx, 'BARRO', x + 130, y + h * .8, 66, 'branco', contorno=14); texto(ctx, 'METADE', x + 130, y + h * .5 - 44, 44, 'branco', contorno=10)
    elif m == 'medidas':
        s = 29; x, y = 330, 540; _tijolo(ctx, x, y, s)
        a, b, c = v.get('lados', ['9 cm', '19 cm', '19 cm']); dx, dy = 19 * s * .55, -19 * s * .3
        for i, (x1, y1, x2, y2, tx, ty, r) in enumerate(((x, y + 19 * s + 40, x + 9 * s, y + 19 * s + 40, x + 4.5 * s, y + 19 * s + 95, a), (x - 45, y, x - 45, y + 19 * s, x - 165, y + 9.5 * s, b),
                                                          (x + 9 * s + 30, y + 19 * s + 25, x + 9 * s + dx + 30, y + 19 * s + dy + 25, x + 9 * s + dx * .5 + 130, y + 19 * s + dy * .5 + 70, c))):
            q = pop(t - .15 * i, .35)
            if q > .01:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2; seta(ctx, mx, my, x1, y1, 'amarelo', lw=9); seta(ctx, mx, my, x2, y2, 'amarelo', lw=9); texto(ctx, r, tx, ty, 72 * q, 'amarelo', contorno=14)
    elif m == 'pesa':
        cai = 260 * (1 - k)
        if v.get('valor2'):
            for x, val, ab, c in ((285, v['valor'], 0, 'vermelho'), (795, v['valor2'], 8, 'verde')):
                _tijolo(ctx, x - 150, 1000 - 19 * 19.5 - (cai if ab else 0), 19.5, abre=ab); _balanca(ctx, x, 1000, 440, val, c)
            texto(ctx, 'MACIÇO', 285, 440, 72, 'vermelho', contorno=14); texto(ctx, 'FURADO', 795, 440, 72, 'verde', contorno=14)
        else:
            _tijolo(ctx, CX - 215, 950 - 19 * 27 - cai, 27, abre=0); _balanca(ctx, CX, 950, 640, v.get('valor', ''), 'vermelho')
    elif m == 'miolo':      # os miolos saem dos furos
        s = 27; x, y = 590, 610; _tijolo(ctx, x, y, s, fundo_cm=12); g = 420 * kk
        for a, b in _furos():
            xx, yy = x + a * s - g, y + b * s + 8 * math.sin(t * 5 + a + b) * kk; ctx.rectangle(xx, yy, FW * s, FH * s); preencher(ctx, CLARO if g > 6 else OCO, lw=6)
        texto(ctx, 'FICOU DE FORA', 290, 480, 62, 'amarelo', contorno=12); texto(ctx, v.get('valor', ''), CX, 340, 150 * pop(t - .3, .35), 'amarelo', contorno=22)
    elif m == 'parede':
        s = 44; x0, y0 = CX - 10 * s, 1130; n = v.get('total', 300) * clamp(t / max(1, dur * .7)); ctx.rectangle(0, y0, W, H); preencher(ctx, '#3A9A4A', lw=8)
        _parede(ctx, x0, y0, s, n); texto(ctx, f'{int(n)}', CX, 360, 170, 'amarelo', contorno=24)
    elif m == 'viga':      # a mesma parede, maciça e furada, em cima da mesma viga; flecha exagerada
        fl = 60 * (1 - kk) + 14 * kk; y0 = 960
        for x in (90, 900):
            ctx.rectangle(x, y0 + 40, 90, 230); preencher(ctx, '#8D93A8', lw=9)
        ctx.move_to(60, y0); ctx.curve_to(380, y0 + fl * 1.33, 700, y0 + fl * 1.33, 1020, y0); ctx.line_to(1020, y0 + 64); ctx.curve_to(700, y0 + 64 + fl * 1.33, 380, y0 + 64 + fl * 1.33, 60, y0 + 64); ctx.close_path(); preencher(ctx, '#C7CBD8', lw=10)
        for b in range(15):
            for a in range(20):
                xx = 220 + a * 32; u = (xx + 16 - 60) / 960; yy = y0 + fl * 4 * u * (1 - u) - (b + 1) * 32; ctx.rectangle(xx, yy, 32, 32); preencher(ctx, BARRO, lw=3)
                if kk > .3:
                    ctx.rectangle(xx + 7, yy + 7, 18, 18); preencher(ctx, OCO, lw=0)
        sobe = 150 * k; seta(ctx, 955, 720, 955, 720 - sobe - 40, 'verde', lw=26); texto(ctx, v.get('valor', ''), CX, 350, 150 * pop(t - .3, .35), 'verde', contorno=22); texto(ctx, 'VIGA', CX, y0 + 50 + fl, 54, 'branco', contorno=12)
    elif m == 'turma':
        y0 = 1020; bal = 6 * math.sin(t * 7); _balanca(ctx, CX, y0 + bal, 900, v.get('valor', ''), 'verde')
        for i in range(12):
            q = pop(t - .06 * i, .3); f, x = i // 6, 165 + (i % 6) * 150; cc = ('ciano', 'rosa', 'verde', 'laranja', 'amarelo', 'roxo')[(i * 5 + f) % 6]
            if q > .01:
                boneco(ctx, x, y0 + bal - 4 - (1 - f) * 290, 280 * q, 'feliz' if i % 3 else 'surpreso', None, t + i, cor_corpo=cc)
        ctx.rectangle(90, y0 + bal - 296, 900, 16); preencher(ctx, 'cinza', lw=7)
    elif m == 'forno':
        for x, ab, nome, c in ((150, 0, 'MACIÇO', 'vermelho'), (600, 8, 'FURADO', 'verde')):
            q = clamp(t / max(1, dur * .8)); s = 33; ctx.rectangle(x, 470, 9 * s, 19 * s); preencher(ctx, '#7A3A1C', lw=9, stroke=cor('raiox_linha')); g = (.16 if not ab else 1) * q * 4.5 * s
            ctx.save(); ctx.rectangle(x, 470, 9 * s, 19 * s); ctx.clip()
            if ab:
                ctx.rectangle(x, 470, 9 * s, 19 * s); preencher(ctx, cor('amarelo', .95 * min(1, q * 1.3)), lw=0)
            else:
                for r in range(12):
                    d = g * 2.4 * (r + 1) / 12; ctx.rectangle(x + d / 2, 470 + d / 2, 9 * s - d, 19 * s - d); preencher(ctx, None, lw=g * .22 + 1, stroke=cor('amarelo', .95 * (1 - r / 12)))
            ctx.restore(); ctx.rectangle(x, 470, 9 * s, 19 * s); preencher(ctx, None, lw=9, stroke=cor('raiox_linha'))
            if ab:
                for a, b in _furos():
                    ret_arredondado(ctx, x + a * s, 470 + b * s, FW * s, FH * s, 16); preencher(ctx, 'raiox1', lw=6, stroke=cor('raiox_linha')); chama(ctx, x + (a + FW / 2) * s, 470 + (b + FH) * s - 14, 78 + 8 * math.sin(t * 9 + a), t + a)
            texto(ctx, nome, x + 4.5 * s, 410, 68, c, contorno=14)
            for i in range(3):
                chama(ctx, x + 40 + i * 108, 1240, 95 + 10 * math.sin(t * 8 + i), t + i)
    elif m == 'fino':      # o mesmo calor entra pelos dois lados: na placa grossa ele ainda não chegou no meio
        for x, e, nome, c in ((300, 380, 'GROSSO', 'vermelho'), (800, 70, 'FININHO', 'verde')):
            q = clamp(t / max(1, dur * .7)); g = 60 * q; ctx.rectangle(x - e / 2, 520, e, 560); preencher(ctx, '#7A3A1C', lw=0); n = 8
            for i in range(n):
                w = min(e / 2, g * (1 - i / n)); [preencher(ctx, cor('amarelo', .32), lw=0) for xx in (x - e / 2, x + e / 2 - w) if ctx.rectangle(xx, 520, w, 560) is None]
            ctx.rectangle(x - e / 2, 520, e, 560); preencher(ctx, None, lw=9, stroke=cor('raiox_linha')); texto(ctx, nome, x, 450, 76, c, contorno=14)
            for i in range(3):
                y = 620 + i * 180; f = 10 * math.sin(t * 7 + i); a = min(90, 70 + f); seta(ctx, x - e / 2 - 16 - a, y, x - e / 2 - 12, y, 'laranja', lw=20); seta(ctx, x + e / 2 + 16 + a, y, x + e / 2 + 12, y, 'laranja', lw=20)
        texto(ctx, 'FRIO', 300, 800, 70, 'ciano', contorno=14); texto(ctx, 'QUENTE', 800, 1140, 70, 'amarelo', contorno=14)
    elif m == 'barro':
        for x, r, f, nome, c in ((250, 180, 260, 'MACIÇO', 'vermelho'), (830, 180 * (2.3 / 5.2) ** (1 / 3) * (1 + .15 * (1 - k)), 190, 'FURADO', 'verde')):
            ctx.save(); ctx.translate(x, 790); ctx.scale(1, .8); ctx.arc(0, -r, r, 0, 2 * math.pi); ctx.restore(); preencher(ctx, BARRO, lw=10)
            for i in range(3):
                ctx.arc(x - r * .4 + i * r * .4, 790 - r * (.7 + .25 * (i % 2)), r * .07, 0, 2 * math.pi); preencher(ctx, ESCURO, lw=0)
            chama(ctx, x, 1130, f, t); texto(ctx, nome, x, 410, 70, c, contorno=14)
        texto(ctx, 'BARRO', CX + 10, 700, 56, 'branco', contorno=12); texto(ctx, 'FOGO', CX + 10, 1050, 56, 'branco', contorno=12)
    elif m == 'calor':      # corte da parede: 9 cm de espessura, dois tijolos empilhados
        s = 20; x = 450; ctx.arc(110, 470, 120 + 8 * math.sin(t * 4), 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=10); ctx.rectangle(x, 410 + 19 * s, 9 * s, 18); preencher(ctx, 'cinza', lw=0)
        for y in (410, 410 + 19 * s + 18):
            _face(ctx, x, y, s, miolo=cor('ciano', .7), c=cor('laranja', .55), linha=cor('raiox_linha'))
        for i in range(4):
            y = 660 + i * 135; q = (t * .9 + i * .25) % 1; seta(ctx, 130 + 60 * q, y, 350 + 70 * q, y, 'vermelho', lw=26)
            seta(ctx, 670 + 20 * q, y, 760 + 20 * q, y, 'vermelho', lw=11)
        texto(ctx, 'RUA', 230, 1180, 66, 'vermelho', contorno=14); texto(ctx, 'CASA', 860, 1180, 66, 'ciano', contorno=14); boneco(ctx, 900, 1100, 400, 'feliz', None, t)
    elif m == 'casa':
        ctx.rectangle(0, 1150, W, H); preencher(ctx, '#3A9A4A', lw=8); x0, x1, ty, by = 170, 910, 560, 1150; resp = v.get('resposta')
        for y in range(ty, by, 50):
            for i in range(14):
                xx = x0 + 60 + i * 45; ctx.rectangle(xx, y, 45, 50); preencher(ctx, BARRO if (i + y // 50) % 3 else '#D06A32', lw=4)
        ctx.rectangle(CX - 80, 790, 160, 360); preencher(ctx, '#6B4A2E', lw=9)
        ctx.move_to(110, 520); ctx.line_to(CX, 330); ctx.line_to(970, 520); ctx.close_path(); preencher(ctx, '#C0392B', lw=10)
        br = .5 + .5 * math.sin(t * 6); c = '#FFD23F' if resp and br > .35 else '#C7CBD8'
        for x in (x0, x1 - 70):
            ctx.rectangle(x, ty, 70, by - ty); preencher(ctx, c, lw=10)
        ctx.rectangle(x0 - 20, 510, x1 - x0 + 40, 70); preencher(ctx, c, lw=10)
        if resp:
            texto(ctx, 'VIGA', CX, 545, 58, 'branco', contorno=12); texto(ctx, 'PILAR', x0 + 40, 1210, 58, 'amarelo', contorno=12); texto(ctx, 'PILAR', x1 - 40, 1210, 58, 'amarelo', contorno=12)
            for i in range(2):
                y = 640 + ((t * .7 + i * .5) % 1) * 330; seta(ctx, x0 + 35, y, x0 + 35, y + 110, 'vermelho', lw=18); seta(ctx, x1 - 35, y, x1 - 35, y + 110, 'vermelho', lw=18)
        else:
            texto(ctx, '?', CX + 215, 900, 260 * pop(t - .2, .4), 'amarelo', contorno=26); texto(ctx, '?', CX - 215, 900, 260 * pop(t - .35, .4), 'amarelo', contorno=26)
    elif m == 'deitado':
        s = 15.5
        for b in range(2):
            for a in (1, 0):
                x, y = 150 + a * 19 * s * .55 * 1.06, 870 - b * 20 * s - a * 19 * s * .3 * 1.06; _tijolo(ctx, x, y, s)
        g = 60 + 300 * kk; seta(ctx, 192, 736, 192 + g, 736 - g * .545, 'ciano', lw=24)
        ctx.save(); ctx.translate(840, 1160); boneco(ctx, 0, 0, 420, 'feliz', 'aponta', t, cor_corpo='laranja', vira=-1, epi=True); ctx.restore()
    elif m == 'empe':
        s = 22; y = 720 - 160 * (1 - k); _bloco(ctx, 130, y, s)
        for i in range(3):
            q = (t * .8 + i / 3) % 1; x = 285 + i * 210; seta(ctx, x, 430 + 40 * q, x, 540 + 60 * q, 'ciano', lw=20)
        texto(ctx, 'BLOCO ESTRUTURAL', CX, 1190, 72, 'branco', contorno=14)
    elif m == 'desce':
        s, x, y = 27, 148, 560; st = cor('raiox_linha'); desce = 6 * math.sin(t * 6); ctx.rectangle(90, y - 120 + desce, 900, 110 - desce); preencher(ctx, cor('cinza', .55), lw=9, stroke=st); texto(ctx, 'PESO DE CIMA', CX, y - 62 + desce, 72, 'branco', contorno=14)
        ctx.rectangle(x, y, 29 * s, 19 * s); preencher(ctx, cor('ciano', .25), lw=9, stroke=st)
        for i in range(5):      # paredinhas em pé, por dentro do bloco
            xx = x + (1.2 + i * 6.65) * s; ctx.rectangle(xx - 1.2 * s, y, 2.4 * s, 19 * s); preencher(ctx, cor('laranja', .9), lw=6, stroke=st)
            q = (t * .9 + i * .1) % 1; seta(ctx, xx, y + 20 + 230 * q, xx, y + 230 + 230 * q, 'vermelho', lw=22)
            if i < 4:
                texto(ctx, 'FURO', xx + 3.32 * s, y + 9.5 * s, 50, 'ciano', contorno=9, largura_max=104)
        ctx.rectangle(90, y + 19 * s + 6, 900, 70); preencher(ctx, cor('cinza', .55), lw=9, stroke=st)
    elif m == 'engano':
        for x, r, c, i in ((60, 'DE FECHAR', 'ciano', 0), (580, 'DE CARREGAR', 'verde', 1)):
            _bloco(ctx, x, 720 + 10 * math.sin(t * 4 + i * 2), 11.6); texto(ctx, r, x + 210, 1040, 64, c, contorno=14, largura_max=430)
        texto(ctx, '?', CX, 540, 230 * pop(t - .2, .4), 'amarelo', contorno=26)
    elif m == 'engenheiro':
        ctx.rectangle(0, 1160, W, H); preencher(ctx, '#8A8FA3', lw=8); s = 62
        for b in range(11):
            for a in range(9):
                xx = 60 + a * s - (s / 2 if b % 2 else 0); ctx.save(); ctx.rectangle(60, 470, 8 * s, 690); ctx.clip(); ctx.rectangle(xx, 1160 - (b + 1) * s, s, s); preencher(ctx, BARRO if (a + b) % 3 else '#D06A32', lw=5); ctx.restore()
        ctx.rectangle(60, 1160 - 11 * s, 8 * s, 11 * s); preencher(ctx, None, lw=10)
        texto(ctx, '?', 60 + 4 * s, 830, 330 * pop(t - .1, .4) * (1 + .04 * math.sin(t * 5)), 'branco', contorno=30); boneco(ctx, 800, 1160, 560, 'falando', 'aponta', t, cor_corpo='laranja', vira=-1, epi=True)
    _tela(ctx, v, t, y=290)
