"""Descarga em massa. Modos: vaso, coro, povo, garrafas, conta, cataratas, tanque (raio-x), cano, rua (raio-x), chuveiro, jogo, grafico, bombas, casa. Tudo sem escala."""
import math

from . import W, H
from .desenho import boneco, caixa_agua, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2


def _elipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(1, ry / rx); ctx.new_path(); ctx.arc(0, 0, rx, 0, 2 * math.pi); ctx.restore()


def _vaso(ctx, x, y, s, t, nivel=1.0, giro=True, lw=None):
    """Vaso de frente com caixa acoplada; (x, y) = base; s = altura; nivel = água na caixa (janela)."""
    lw = lw or max(4, s * .013); ctx.save(); ctx.translate(x, y)
    ret_arredondado(ctx, -.31 * s, -.96 * s, .62 * s, .38 * s, .04 * s); preencher(ctx, 'branco', lw=lw)
    ret_arredondado(ctx, -.25 * s, -.88 * s, .5 * s, .25 * s, .02 * s); preencher(ctx, '#46506E', lw=lw * .7)
    h = .24 * s * clamp(nivel)
    if h > 2:
        ctx.rectangle(-.245 * s, -.635 * s - h, .49 * s, h); preencher(ctx, 'ciano', lw=0)
    ret_arredondado(ctx, -.34 * s, -1.0 * s, .68 * s, .06 * s, .02 * s); preencher(ctx, '#E3E6F0', lw=lw)
    ret_arredondado(ctx, -.06 * s, -1.03 * s + (.018 * s if giro else 0), .12 * s, .035 * s, .012 * s); preencher(ctx, 'cinza', lw=lw * .8)
    ctx.move_to(-.33 * s, -.42 * s); ctx.curve_to(-.3 * s, -.16 * s, -.17 * s, -.18 * s, -.17 * s, 0); ctx.line_to(.17 * s, 0); ctx.curve_to(.17 * s, -.18 * s, .3 * s, -.16 * s, .33 * s, -.42 * s); ctx.close_path(); preencher(ctx, 'branco', lw=lw)
    _elipse(ctx, 0, -.43 * s, .35 * s, .13 * s); preencher(ctx, '#E3E6F0', lw=lw); _elipse(ctx, 0, -.43 * s, .26 * s, .085 * s); preencher(ctx, 'ciano', lw=lw * .8)
    if giro:
        ctx.save(); _elipse(ctx, 0, -.43 * s, .255 * s, .08 * s); ctx.clip(); ctx.translate(0, -.43 * s); ctx.scale(1, .32)
        for b in range(3):
            ctx.new_path()
            for i in range(26):
                r = .26 * s * (1 - i / 27); a = b * 2.094 + i * .21 + t * 7; (ctx.line_to if i else ctx.move_to)(r * math.cos(a), r * math.sin(a))
            preencher(ctx, None, lw=.028 * s, stroke=cor('branco'))
        ctx.arc(0, 0, .045 * s, 0, 2 * math.pi); preencher(ctx, '#0E4A7A', lw=0); ctx.restore()
    ctx.restore()


def _queda(ctx, x, w, y0, y1, t):
    """Um salto de cachoeira: rocha, lençol de água e espuma."""
    ctx.rectangle(x - w / 2, y0, w, y1 - y0); preencher(ctx, '#5A4A3E', lw=8); ctx.save(); ctx.rectangle(x - w * .4, y0 - 12, w * .8, y1 - y0 + 12); preencher(ctx, 'ciano', lw=7); ctx.rectangle(x - w * .4, y0, w * .8, y1 - y0); ctx.clip()
    for i in range(int(w / 26)):
        xx = x - w * .4 + 16 + i * 24; f = (t * 1.6 + i * .37) % 1
        for k in (-1, 0):
            yy = y0 + (f + k) * (y1 - y0) * 1.0; ctx.move_to(xx, yy); ctx.line_to(xx, yy + (y1 - y0) * .45); preencher(ctx, None, lw=8, stroke=(1, 1, 1, .75))
    ctx.restore()
    for i in range(6):
        ctx.arc(x - w * .42 + i * w * .168, y1 + 6 * math.sin(t * 8 + i * 2), w * .1 + 8, 0, 2 * math.pi); preencher(ctx, 'branco', lw=0)


def _tanque(ctx, t, nivel, entra):
    """Corte da caixa acoplada. nivel 0..1; a boia acompanha a água e abre a entrada quando desce."""
    x0, x1, y0, y1 = 210, 870, 480, 1090; ag = y1 - 40 - 430 * nivel
    ret_arredondado(ctx, x0, y0, x1 - x0, y1 - y0, 40); preencher(ctx, cor('raiox_linha', .1), lw=14, stroke=cor('raiox_linha'))
    ctx.rectangle(x0 + 12, ag, x1 - x0 - 24, y1 - ag - 12); preencher(ctx, cor('ciano', .75), lw=0)
    ctx.move_to(x0 + 12, ag)
    for i in range(23):
        ctx.line_to(x0 + 12 + i * (x1 - x0 - 24) / 22, ag + 7 * math.sin(t * 6 + i * .9))
    preencher(ctx, None, lw=8, stroke=cor('branco'))
    ctx.rectangle(x0 - 210, 560, 330, 46); preencher(ctx, 'ciano' if entra else 'cinza', lw=8); ret_arredondado(ctx, 300, 535, 90, 96, 16); preencher(ctx, 'cinza', lw=9)
    if entra:
        ctx.rectangle(322, 631, 34, max(4, ag - 631)); preencher(ctx, 'ciano', lw=6)
        for i in range(3):
            yy = 631 + ((t * 1.8 + i / 3) % 1) * max(1, ag - 660); ctx.move_to(339, yy); ctx.line_to(339, yy + 24); preencher(ctx, None, lw=7, stroke=cor('branco'))
    ctx.move_to(385, 583); ctx.line_to(690, ag - 14); preencher(ctx, None, lw=22); ctx.move_to(385, 583); ctx.line_to(690, ag - 14); preencher(ctx, None, lw=11, stroke=cor('branco'))
    ctx.arc(700, ag - 8, 62, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=10)
    return ag


def _relogio(ctx, x, y, r, k):
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'branco', lw=10)
    if k > .01:
        ctx.move_to(x, y); ctx.arc(x, y, r * .8, -math.pi / 2, -math.pi / 2 + 2 * math.pi * min(k, .999)); ctx.close_path(); preencher(ctx, 'laranja', lw=0)
    a = -math.pi / 2 + 2 * math.pi * k; ctx.move_to(x, y); ctx.line_to(x + r * .74 * math.cos(a), y + r * .74 * math.sin(a)); preencher(ctx, None, lw=12)


def _casinha(ctx, x, y, s, c):
    ctx.rectangle(x - s * .4, y - s * .55, s * .8, s * .55); preencher(ctx, c, lw=8); ctx.move_to(x - s * .52, y - s * .52); ctx.line_to(x, y - s); ctx.line_to(x + s * .52, y - s * .52); ctx.close_path(); preencher(ctx, 'vermelho', lw=8)
    ctx.rectangle(x - s * .12, y - s * .36, s * .24, s * .36); preencher(ctx, '#7A4A2A', lw=6)


def _manometro(ctx, x, y, r, k):
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'branco', lw=12)
    for a0, a1, c in ((.8, 1.2, 'vermelho'), (1.2, 1.6, 'amarelo'), (1.6, 2.2, 'verde')):
        ctx.new_path(); ctx.arc(x, y, r * .74, a0 * math.pi, a1 * math.pi); preencher(ctx, None, lw=r * .2, stroke=cor(c))
    a = (.86 + 1.2 * k) * math.pi; ctx.move_to(x, y); ctx.line_to(x + r * .7 * math.cos(a), y + r * .7 * math.sin(a)); preencher(ctx, None, lw=r * .11); ctx.arc(x, y, r * .13, 0, 2 * math.pi); preencher(ctx, '#2A2F45', lw=0)


def _curva(u):
    """Consumo de água (0..1) ao longo do jogo: cai com o jogo rolando e dispara nos dois intervalos e no fim."""
    return .42 - .2 * ease_in_out(clamp(u / .08)) + sum(.62 * math.exp(-((u - c) / .038) ** 2) for c in (.33, .63, .93))


def descarga(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'vaso'); val, rot = v.get('valor', ''), v.get('rotulo', '')
    raiox_fundo(ctx, W, H, t) if m in ('tanque', 'rua', 'casa') else fundo(ctx, W, H, *{'vaso': ('#0E6E7A', '#1B3A7A'), 'cataratas': ('#2E86D8', '#1F5C3A'), 'cano': ('noite1', '#1E5AA8'), 'chuveiro': ('#1B4A7A', '#0E6E7A')}.get(m, ('noite1', 'roxo')), t=t, bolinhas=m not in ('vaso', 'cataratas', 'chuveiro'))
    if m == 'vaso':
        for i in range(9):      # azulejo
            ctx.rectangle(i * 135 - 60, 0, 6, 1130); preencher(ctx, (1, 1, 1, .1), lw=0); ctx.rectangle(0, i * 135 + 30, W, 6); preencher(ctx, (1, 1, 1, .1), lw=0)
        ctx.rectangle(-20, 1130, W + 40, H); preencher(ctx, '#33406B', lw=9)
        tr = 5 * math.sin(t * 40) * math.exp(-t * .9); _vaso(ctx, 390 + tr, 1190, 780, t, 1 - .95 * ease_in_out(clamp((t - .15) / max(1.2, dur * .6))))
        boneco(ctx, 885, 1190, 460, v.get('cara', 'surpreso'), v.get('acao'), t)
    elif m == 'coro':
        for i in range(12):
            l, c = divmod(i, 4); k = pop(t - .05 * i, .3) if t > .05 * i else 0
            if k:
                _vaso(ctx, 165 + c * 250 + 3 * math.sin(t * 38 + i), (650 if v.get('vazio') else 590) + l * (280 if v.get('vazio') else 300), 250 * k, t + i, .04 if v.get('vazio') else 1 - clamp(t * .55 - i * .03), giro=not v.get('vazio'))
    elif m == 'povo':
        cs = ('ciano', 'rosa', 'laranja', 'verde', 'amarelo', 'roxo')
        for i in range(18):
            l, c = divmod(i, 6); boneco(ctx, 130 + c * 164 + (l % 2) * 30 - 15, 800 + l * 185, 230, ('feliz', 'surpreso', 'desdem')[(i * 7) % 3], 'comemora' if (i * 5) % 4 == 0 else None, t + i * .6, cor_corpo=cs[(i * 5 + l) % 6])
    elif m == 'garrafas':
        for i in range(3):
            if t < .1 + i * .28:
                continue
            k = pop(t - .1 - i * .28, .3); ctx.save(); ctx.translate(270 + i * 270, 1120); ctx.scale(k, k)
            ctx.move_to(-85, 0); ctx.line_to(-85, -330); ctx.curve_to(-85, -430, -32, -430, -32, -500); ctx.line_to(32, -500); ctx.curve_to(32, -430, 85, -430, 85, -330); ctx.line_to(85, 0); ctx.close_path(); preencher(ctx, cor('ciano', .9), lw=10)
            ctx.rectangle(-85, -290, 170, 130); preencher(ctx, 'branco', lw=8); ret_arredondado(ctx, -40, -545, 80, 50, 10); preencher(ctx, 'vermelho', lw=8); texto(ctx, v.get('cada', ''), 0, -225, 74, 'azul', contorno=0); ctx.restore()
        texto(ctx, val, CX, 410, 170, 'amarelo', contorno=24); texto(ctx, rot, CX, 530, 60, 'branco', contorno=12)
    elif m == 'conta':
        for i, (a, b, c) in enumerate(v.get('linhas', [])):
            if t > .1 + i * .35:
                k = pop(t - .1 - i * .35, .3); texto(ctx, a, CX, 420 + i * 190, 116 * k, c, contorno=18, largura_max=900); texto(ctx, b, CX, 505 + i * 190, 54, 'branco', contorno=10)
        if t > .8:
            ctx.rectangle(150, 775, 780, 12); preencher(ctx, 'branco', lw=6); k = pop(t - .8, .35); texto(ctx, val, CX, 900, 150 * k, 'ciano', contorno=24, largura_max=930); texto(ctx, rot, CX, 1040, 82, 'ciano', contorno=16)
    elif m == 'cataratas':
        ctx.rectangle(-20, 560, W + 40, 120); preencher(ctx, '#2F8F45', lw=8)
        for x, w, y in ((130, 250, 640), (950, 250, 640), (370, 270, 620), (720, 270, 620), (545, 200, 600)):
            _queda(ctx, x, w, y, 1080, t + x)
        ctx.rectangle(-20, 1090, W + 40, H); preencher(ctx, '#1B6FB3', lw=0)
        for i in range(12):
            ctx.arc(i * 100 - 10, 1092 + 8 * math.sin(t * 5 + i), 58, 0, 2 * math.pi); preencher(ctx, 'branco', lw=0)
        texto(ctx, val, CX, 345, 170, 'amarelo', contorno=26, largura_max=940); texto(ctx, rot, CX, 475, 60, 'branco', contorno=12)
    elif m == 'tanque':
        n = v.get('estado', 'enche'); k = ease_in_out(clamp((t - .2) / max(1.2, dur * .75)))
        nivel = 1 - .92 * ease_in_out(clamp((t - .3) / (dur * .5))) if n == 'esvazia' else .08 + .8 * k if n == 'enche' else .08
        ag = _tanque(ctx, t, nivel, n != 'esvazia' or t > dur * .5)
        if n == 'esvazia' and t < dur * .62:
            seta(ctx, CX, ag + 40 if ag < 960 else 1000, CX, 1180, 'ciano', lw=26)
        if n == 'enche':
            _relogio(ctx, 490, 965, 98, k)
        texto(ctx, 'boia', 795 if n != 'enche' else 800, max(ag - 90, 530), 58, 'laranja', contorno=12)
    elif m == 'cano':
        q = v.get('n', 3); w = 300 if q > 1 else 420
        for i in range(q):
            _queda(ctx, CX + (i - (q - 1) / 2) * 320, w, 500, 800, t + i)
        ctx.move_to(40, 830); ctx.line_to(W - 40, 830); ctx.line_to(CX + 90, 990); ctx.line_to(CX - 90, 990); ctx.close_path(); preencher(ctx, '#5A6078', lw=10)
        tr = 5 * math.sin(t * 45); ctx.rectangle(CX - 80 + tr, 990, 160, 190); preencher(ctx, 'cinza', lw=10); ctx.rectangle(CX - 46 + tr, 996, 92, 180); preencher(ctx, 'ciano', lw=0)
        for i in range(4):
            yy = 1000 + ((t * 2.2 + i / 4) % 1) * 140; ctx.move_to(CX + tr, yy); ctx.line_to(CX + tr, yy + 24); preencher(ctx, None, lw=9, stroke=cor('branco'))
        texto(ctx, rot, CX, 1222, 68, 'ciano', contorno=14)
    elif m == 'rua':
        cheio = v.get('aperto', 0); ctx.rectangle(-20, 820, W + 40, 90); preencher(ctx, cor('ciano', .8), lw=12, stroke=cor('raiox_linha'))
        for i in range(8):
            xx = ((t * (420 if cheio else 220) + i * 150) % (W + 150)) - 80; ctx.move_to(xx, 865); ctx.line_to(xx + 50, 865); preencher(ctx, None, lw=9, stroke=cor('branco'))
        for i in range(5):
            x = 130 + i * 205; _casinha(ctx, x, 730, 180, ('amarelo', 'rosa', 'verde', 'laranja', 'branco')[i])
            if cheio or i % 2 == 0:
                seta(ctx, x, 830, x, 738, 'ciano', lw=22 if cheio else 14)
        k = 1 - .85 * ease_in_out(clamp((t - .4) / 1.4)) if cheio else .72; _manometro(ctx, CX, 1060, 115, k + .015 * math.sin(t * 14)); texto(ctx, 'PRESSÃO', 250, 1060, 66, 'branco', contorno=12)
    elif m == 'chuveiro':
        k = ease_in_out(clamp((t - .5) / 1.2)); ctx.rectangle(-20, 1150, W + 40, H); preencher(ctx, '#33406B', lw=9); boneco(ctx, 430, 1160, 600, 'surpreso' if t < 1.1 else 'triste', None, t)
        for i in range(7):      # espuma na cabeça
            ctx.arc(330 + i * 34, 590 - 42 * math.sin(i / 6 * math.pi), 34 + 4 * math.sin(t * 5 + i), 0, 2 * math.pi); preencher(ctx, 'branco', lw=6)
        ctx.rectangle(424, 330, 480, 34); preencher(ctx, 'cinza', lw=9); ctx.rectangle(880, 330, 34, 900); preencher(ctx, 'cinza', lw=9); ctx.move_to(350, 420); ctx.line_to(400, 340); ctx.line_to(480, 340); ctx.line_to(530, 420); ctx.close_path(); preencher(ctx, 'cinza', lw=9)
        for i in range(7):
            if i != 3 and k > .15 + .1 * abs(i - 3) + .3 * (i % 2):
                continue
            x = 368 + i * 24; ctx.set_dash([34, 18], -t * 500); ctx.move_to(x, 430); ctx.line_to(x, 535); preencher(ctx, None, lw=11 if k < .5 else 7, stroke=cor('ciano')); ctx.set_dash([])
        _manometro(ctx, 896, 640, 120, .95 - .85 * k + .015 * math.sin(t * 14)); texto(ctx, 'pressão', 740, 455, 56, 'branco', contorno=12)
    elif m == 'jogo':
        ctx.rectangle(-20, 1130, W + 40, H); preencher(ctx, '#33406B', lw=9); ret_arredondado(ctx, 130, 390, 820, 440, 30); preencher(ctx, '#2A2F45', lw=12); ctx.rectangle(165, 425, 750, 370); preencher(ctx, '#EAF6FF', lw=7)
        ctx.rectangle(530, 425, 20, 370); preencher(ctx, 'vermelho', lw=0); ctx.arc(CX, 610, 80, 0, 2 * math.pi); preencher(ctx, None, lw=8, stroke=cor('azul'))
        for x in (330, 740):
            ctx.rectangle(x, 425, 14, 370); preencher(ctx, 'azul', lw=0)
        px = CX + 270 * math.sin(t * 2.6)
        for k, c in ((-1, 'laranja'), (1, 'roxo')):      # jogadores e tacos
            x = CX + k * 150 + 110 * math.sin(t * 2.6 - .3 * k); y = 590 + 40 * math.sin(t * 3 + k); boneco(ctx, x, y + 110, 210, 'feliz', None, t + k, cor_corpo=c); ctx.move_to(x + 40, y + 40); ctx.line_to(x + 85, y + 125); ctx.line_to(x + 125, y + 125); preencher(ctx, None, lw=16); ctx.move_to(x + 40, y + 40); ctx.line_to(x + 85, y + 125); ctx.line_to(x + 125, y + 125); preencher(ctx, None, lw=8, stroke=cor('#C98B4E'))
        ctx.save(); ctx.translate(px, 755); ctx.scale(1, .5); ctx.arc(0, 0, 24, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#1A1A22', lw=5)
        for i, (x, c) in enumerate(((250, 'ciano'), (CX, 'rosa'), (830, 'verde'))):      # torcida se segurando
            boneco(ctx, x + 9 * math.sin(t * 22 + i), 1210, 330, ('surpreso', 'nojo', 'triste')[i], 'derrota', t + i, cor_corpo=c)
    elif m == 'grafico':
        x0, x1, y0, y1 = 110, 980, 480, 1060; ate = clamp((t + .15) / max(1.4, dur * .7)) if v.get('tudo') else .24 * clamp((t + .3) / 1.6) + .02
        ctx.rectangle(x0, y0, x1 - x0, y1 - y0); preencher(ctx, '#121A3E', lw=8)
        for a, b in ((.27, .39), (.57, .69), (.87, .99)):
            ctx.rectangle(x0 + a * (x1 - x0), y0 + 4, (b - a) * (x1 - x0), y1 - y0 - 8); preencher(ctx, cor('laranja', .5), lw=0)
        ctx.move_to(x0, y1); xs = [ate * i / 120 for i in range(121)]
        for u in xs:
            ctx.line_to(x0 + u * (x1 - x0), y1 - _curva(u) * 560)
        ctx.line_to(x0 + ate * (x1 - x0), y1); ctx.close_path(); preencher(ctx, cor('ciano', .45), lw=0); ctx.new_path()
        for u in xs:
            ctx.line_to(x0 + u * (x1 - x0), y1 - _curva(u) * 560)
        preencher(ctx, None, lw=16, stroke=cor('ciano')); ctx.arc(x0 + ate * (x1 - x0), y1 - _curva(ate) * 560, 22 + 4 * math.sin(t * 9), 0, 2 * math.pi); preencher(ctx, 'branco', lw=7)
        texto(ctx, 'ÁGUA NA CIDADE', x0, 435, 54, 'ciano', ancora='esquerda', contorno=12); texto(ctx, 'JOGO', x0 + .11 * (x1 - x0), 1112, 50, 'branco', contorno=10); texto(ctx, 'INTERVALO', x0 + .4 * (x1 - x0), 1112, 50, 'laranja', contorno=10); texto(ctx, 'desenho sem escala', CX, 1195, 40, 'branco', contorno=8)
    elif m == 'bombas':
        ctx.rectangle(-20, 1130, W + 40, H); preencher(ctx, '#33406B', lw=9); g = t * 4 + 5 * max(0, t - .7) ** 1.6
        ctx.rectangle(-20, 830, 330, 90); preencher(ctx, 'ciano', lw=10); ctx.rectangle(330, 420, 100, 300); preencher(ctx, 'ciano', lw=10); ctx.arc(380, 875, 215, 0, 2 * math.pi); preencher(ctx, 'azul', lw=12); ctx.arc(380, 875, 160, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=9)
        for i in range(6):
            a = g + i * math.pi / 3; ctx.move_to(380, 875); ctx.curve_to(380 + 70 * math.cos(a - .5), 875 + 70 * math.sin(a - .5), 380 + 120 * math.cos(a - .3), 875 + 120 * math.sin(a - .3), 380 + 145 * math.cos(a), 875 + 145 * math.sin(a)); preencher(ctx, None, lw=22, stroke=cor('branco'))
        ctx.arc(380, 875, 34, 0, 2 * math.pi); preencher(ctx, 'cinza', lw=8); seta(ctx, 380, 640, 380, 440 - 20 * math.sin(t * 8), 'branco', lw=20); boneco(ctx, 800, 1150, 540, 'falando', 'aponta', t, vira=-1, epi=True)
    elif m == 'casa':
        liga = v.get('setas'); ctx.rectangle(-20, 1120, W + 40, H); preencher(ctx, cor('raiox_linha', .12), lw=10, stroke=cor('raiox_linha'))
        ctx.rectangle(250, 700, 720, 420); preencher(ctx, cor('raiox_linha', .08), lw=12, stroke=cor('raiox_linha')); ctx.rectangle(220, 676, 780, 28); preencher(ctx, 'cinza', lw=8)
        if liga:      # rua -> caixa (fino) e caixa -> vaso (grosso)
            for lw, c in ((26, '#0B1B30'), (12, 'ciano')):
                ctx.move_to(-20, 1190); ctx.line_to(140, 1190); ctx.line_to(140, 470); ctx.line_to(400, 470); preencher(ctx, None, lw=lw, stroke=cor(c))
            for lw, c in ((56, '#0B1B30'), (38, 'ciano')):
                ctx.move_to(560, 640); ctx.line_to(560, 745); ctx.line_to(760, 745); preencher(ctx, None, lw=lw, stroke=cor(c))
            for i in range(3):
                yy = 1160 - ((t * .5 + i / 3) % 1) * 640; ctx.arc(140, yy, 8, 0, 2 * math.pi); preencher(ctx, 'branco', lw=0)
            seta(ctx, 760, 730, 760, 800, 'ciano', lw=28); texto(ctx, 'rápido', 420, 860, 74, 'amarelo', contorno=14); texto(ctx, 'devagar', 60, 400, 66, 'amarelo', ancora='esquerda', contorno=14)
        caixa_agua(ctx, 560, 676, 260 * (pop(t, .4) if not liga else 1)); _vaso(ctx, 760, 1112, 340, t, .5 + .4 * math.sin(t * 2) if not liga else .2 + .7 * clamp(t / 2), giro=bool(liga))
        if not liga:
            seta(ctx, 900, 430, 760, 540, 'amarelo', lw=22)
    if m == 'povo':
        texto(ctx, val, CX, 380, 150, 'amarelo', contorno=24, largura_max=940); texto(ctx, rot, CX, 495, 62, 'branco', contorno=12)
    _tela(ctx, v, t, y=290)
