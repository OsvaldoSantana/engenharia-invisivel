"""Espuma (EPS) no miolo da laje. Modos: abre, bloco, sala, raiox, cubos, corte, bolinhas, balanca, placar, quarto, carro, forma, aviso. Seção: 15,3 px por cm (altura 12 cm = base 3 + miolo 5 + capa 4; larguras ilustrativas, 1/3 de costela no miolo)."""
import math

from . import W, H
from .desenho import boca, boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, olhos, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
E = 15.3                          # px por cm
CONC, LADO, TOPO, EPS, ACO = '#9AA1B8', '#6F7690', '#C3C8D8', '#F4FAFF', 'laranja'
X0, LARG = CX - 30 * E, 60 * E    # faixa de 60 cm da laje
BLOCOS, COSTELAS = ((5, 25), (35, 55)), ((0, 5), (25, 35), (55, 60))


def _caixa(ctx, x, y, w, h, c=CONC, topo=TOPO, lado=LADO, p=46, lw=8):
    ctx.move_to(x, y); ctx.line_to(x + p, y - p * .7); ctx.line_to(x + w + p, y - p * .7); ctx.line_to(x + w, y); ctx.close_path(); preencher(ctx, topo, lw=lw)
    ctx.move_to(x + w, y); ctx.line_to(x + w + p, y - p * .7); ctx.line_to(x + w + p, y + h - p * .7); ctx.line_to(x + w, y + h); ctx.close_path(); preencher(ctx, lado, lw=lw)
    ctx.rectangle(x, y, w, h); preencher(ctx, c, lw=lw)


def _espuma(ctx, x, y, w, h, alfa=1.0, p=0):
    if p:
        _caixa(ctx, x, y, w, h, EPS, '#FFFFFF', '#CFE3F2', p)
    else:
        ctx.rectangle(x, y, w, h); preencher(ctx, cor(EPS, alfa), lw=7, stroke=(.08, .07, .16, alfa))
    r = h / 7
    for i in range(int(w / (2.3 * r)) - 1):
        for j in range(3):
            ctx.arc(x + (i + 1 + .5 * (j % 2)) * 2.3 * r, y + (j + .5) * h / 3, r * .55, 0, 2 * math.pi); ctx.set_source_rgba(.55, .75, .9, .7 * alfa); ctx.fill()


def _ferro(ctx, y, x0=X0, dy=0):
    for a, b in COSTELAS:
        m = x0 + (a + b) / 2 * E
        for d in ((-2.6, 2.6) if b - a > 6 else (0,)):
            ctx.arc(m + d * E, y + 10.4 * E + dy, 10, 0, 2 * math.pi); preencher(ctx, ACO, lw=5)


def _secao(ctx, y, miolo='eps', q=1.0, brilho=0.0):
    """Corte da laje. miolo: cheio, eps ou vazio; q = quanto da troca já aconteceu."""
    ctx.rectangle(X0, y, LARG, 12 * E); preencher(ctx, CONC, lw=0)
    for a, b in BLOCOS:
        x, w = X0 + a * E, (b - a) * E
        if miolo == 'cheio':
            continue
        ctx.rectangle(x, y + 4 * E, w, 5 * E); preencher(ctx, '#0B2A44' if miolo == 'vazio' else '#3A3F58', lw=6)
        if miolo == 'eps' and q > .02:
            d = (1 - q) * 105; _espuma(ctx, x, y + 4 * E + d, w, 5 * E)
        if miolo == 'vazio' and q < .98:
            _espuma(ctx, x, y + 4 * E, w, 5 * E, 1 - q)
    if brilho:
        for a, b in COSTELAS:
            ctx.rectangle(X0 + a * E, y + 4 * E, (b - a) * E, 5 * E); preencher(ctx, cor('amarelo', brilho), lw=0)
    _ferro(ctx, y); ctx.rectangle(X0, y, LARG, 12 * E); preencher(ctx, None, lw=10)


def _flecha(x, x0, x1, f):
    a = clamp((x - x0) / (x1 - x0)); return f * 4 * a * (1 - a)


def _faixa(ctx, y, h, f, c, a=0.0, b=1.0, x0=130, x1=950, lw=0, borda=(.08, .07, .16)):
    """Faixa da laje dobrada, da fração a até a fração b da altura."""
    xs = [x0 + (x1 - x0) * i / 40 for i in range(41)]; ctx.move_to(xs[0], y + h * a)
    for x in xs[1:]:
        ctx.line_to(x, y + h * a + _flecha(x, x0, x1, f))
    for x in reversed(xs):
        ctx.line_to(x, y + h * b + _flecha(x, x0, x1, f))
    ctx.close_path(); preencher(ctx, c, lw=lw, stroke=borda)


def _paredes(ctx, y, y1, c='#C46B4A', borda=(.08, .07, .16)):
    for x in (120, 890):
        ctx.rectangle(x, y, 70, y1 - y); preencher(ctx, c, lw=9, stroke=borda)


def _carro(ctx, x, y, s, t=0.0):
    """(x, y) = chão no meio; s = comprimento."""
    ctx.move_to(x - .5 * s, y - .1 * s); ctx.line_to(x - .5 * s, y - .25 * s); ctx.curve_to(x - .46 * s, y - .3 * s, x - .36 * s, y - .3 * s, x - .3 * s, y - .3 * s)
    ctx.line_to(x - .18 * s, y - .46 * s); ctx.line_to(x + .22 * s, y - .46 * s); ctx.line_to(x + .36 * s, y - .29 * s); ctx.line_to(x + .5 * s, y - .25 * s); ctx.line_to(x + .5 * s, y - .1 * s); ctx.close_path(); preencher(ctx, 'vermelho', lw=9)
    for a, b, c, d in ((-.22, -.15, .0, .0), (.03, .03, .2, .29)):
        ctx.move_to(x + a * s, y - .3 * s); ctx.line_to(x + b * s, y - .42 * s); ctx.line_to(x + c * s, y - .42 * s); ctx.line_to(x + d * s, y - .3 * s); ctx.close_path(); preencher(ctx, '#BFE9FF', lw=6)
    for d in (-.3, .3):
        ctx.arc(x + d * s, y - .09 * s, .09 * s, 0, 2 * math.pi); preencher(ctx, '#2A2D3E', lw=7); ctx.arc(x + d * s, y - .09 * s, .04 * s, 0, 2 * math.pi); preencher(ctx, 'cinza', lw=4)


def _placa(ctx, x, y, s, eps):
    """Um metro quadrado de laje, em perspectiva; (x, y) = canto de baixo à esquerda da frente."""
    h = s * .24
    if not eps:
        return _caixa(ctx, x, y - h, s, h, p=s * .32)
    _caixa(ctx, x, y - h, s, h, p=s * .32)
    for i in range(3):
        _espuma(ctx, x + s * (.055 + i * .315), y - h * 8 / 12, s * .21, h * 5 / 12)


def isopor(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'abre'); k = ease_out_cubic(clamp(t / .8)); raio = m == 'raiox' or v.get('miolo') == 'vazio'
    raiox_fundo(ctx, W, H, t) if raio else fundo(ctx, W, H, 'noite1', {'sala': '#1E5AA8', 'abre': '#1E5AA8', 'carro': '#2F80ED', 'quarto': '#1E5AA8', 'forma': '#8A4B2A'}.get(m, 'roxo'), t=t, bolinhas=m not in ('sala', 'carro'))
    if m == 'abre':      # a laje se abre e mostra o miolo
        a = ease_in_out(clamp((t - .1) / .8)); b = 10 * math.sin(t * 5); x = X0 - 20; y = 1020
        _caixa(ctx, x, y, LARG, 3 * 30, p=70)
        for i, (p, q) in enumerate(COSTELAS):
            _caixa(ctx, x + p * E, y - 5 * 30, (q - p) * E, 5 * 30, p=70)
        for i, (p, q) in enumerate(BLOCOS):
            _espuma(ctx, x + p * E, y - 5 * 30 - a * (70 + 26 * math.sin(t * 4 + i * 1.7)), (q - p) * E, 5 * 30, p=70)
        _caixa(ctx, x, y - 9 * 30 - a * 270 + b * a, LARG, 4 * 30, p=70)
    elif m == 'bloco':      # a espuma relaxando entre a capa e a base
        ctx.rectangle(-20, 440, W + 40, 190); preencher(ctx, CONC, lw=12); ctx.rectangle(-20, 1010, W + 40, 170); preencher(ctx, CONC, lw=12)
        for x in range(60, W, 160):
            ctx.arc(x, 1100, 20, 0, 2 * math.pi); preencher(ctx, ACO, lw=7)
        for x in (-20, 900):
            ctx.rectangle(x, 636, 200, 368); preencher(ctx, CONC, lw=0)
        _espuma(ctx, 190, 640, 700, 364); ret_arredondado(ctx, 330, 700, 420, 240, 90); preencher(ctx, '#FFFFFF', lw=0)
        olhos(ctx, CX, 790, 560, 'desdem', t); boca(ctx, CX, 880, 560, 'desdem', t)
        for i in range(2):      # assobio
            u = (t * .7 + i * .5) % 1; ctx.save(); ctx.translate(740 + u * 90, 880 - u * 170); ctx.arc(0, 0, 15, 0, 2 * math.pi); set_ = cor('roxo', 1 - u); preencher(ctx, set_, lw=0)
            ctx.move_to(13, 0); ctx.line_to(13, -58); ctx.line_to(38, -44); preencher(ctx, None, lw=8, stroke=set_); ctx.restore()
    elif m == 'sala':
        f = (44 if v.get('dobra') else 6) * k * (1 + .05 * math.sin(t * 6)); y = 830
        ctx.rectangle(150, 430, 780, y - 430); preencher(ctx, '#F2D6A2', lw=9); ctx.rectangle(560, 500, 150, 130); preencher(ctx, '#BFE9FF', lw=8)
        ctx.rectangle(150, y, 780, 350); preencher(ctx, '#7E5B8E', lw=0); _paredes(ctx, y + 58, 1180); ctx.rectangle(0, 1180, W, H); preencher(ctx, '#4A3560', lw=8)
        for x, s, c in ((310, 330, 'ciano'), (770, 300, 'rosa')):
            boneco(ctx, x, y + _flecha(x, 130, 950, f), s, 'feliz' if x < 500 else 'falando', None, t + x, cor_corpo=c)
        d = _flecha(CX, 130, 950, f); ret_arredondado(ctx, 430, y - 120 + d, 220, 70, 26); preencher(ctx, 'verde_escuro', lw=8); ret_arredondado(ctx, 410, y - 74 + d, 260, 64, 22); preencher(ctx, 'verde', lw=8)
        _faixa(ctx, y, 72, f, CONC, lw=10)
        if v.get('dobra'):
            ctx.set_dash([18, 14]); ctx.move_to(200, y + 72); ctx.line_to(880, y + 72); preencher(ctx, None, lw=6, stroke=cor('amarelo')); ctx.set_dash([])
        texto(ctx, v.get('rotulo', 'LAJE'), CX, y + 235, 62, 'amarelo', contorno=13)
    elif m == 'raiox':
        f = 74 * k; y, h = 700, 210; _paredes(ctx, y + h + 8, 1130, cor('raiox_linha', .22), cor('raiox_linha')); _faixa(ctx, y, h, f, cor('ciano', .16), lw=8, borda=cor('raiox_linha')); d = 16 * math.sin(t * 6)
        if v.get('folga'):
            for i in range(20):      # quanto mais longe do meio, mais esforço
                z = (i + .5) / 20; e = 2 * z - 1; _faixa(ctx, y, h, f, cor('vermelho' if e < 0 else 'verde', abs(e) ** 1.2 * .95), i / 20, (i + 1.1) / 20)
            _faixa(ctx, y, h, f, None, lw=8, borda=cor('raiox_linha')); texto(ctx, v['folga'], CX, y + h / 2 + f, 62 * pop(t - .3, .4) if t > .3 else 1, 'branco', contorno=14)
            texto(ctx, 'aperta', 235, y - 60, 62, 'vermelho', contorno=12); texto(ctx, 'puxa', 300, y + h + 125, 62, 'verde', contorno=12)
        else:
            if v.get('aco'):
                g = ease_in_out(clamp(t / 1.0)); _faixa(ctx, y, h, f, ACO, .78, .9, 130, 950, lw=6) if g > .98 else None
                if g <= .98:
                    ctx.save(); ctx.rectangle(0, 0, 130 + 820 * g, H); ctx.clip(); _faixa(ctx, y, h, f, ACO, .78, .9, lw=6); ctx.restore()
            for s in (-1, 1):
                if not v.get('aco'):
                    seta(ctx, CX + s * (300 + d), y + 42 + f * .5, CX + s * 60, y + 46 + f, 'vermelho', lw=22)
                seta(ctx, CX + s * 60, y + h - (34 if not v.get('aco') else -44) + f, CX + s * (300 + d), y + h - (38 if not v.get('aco') else -40) + f * .5, 'verde', lw=22)
            if v.get('aco'):
                texto(ctx, 'AÇO', CX, y + h * .3 + f, 84, ACO, contorno=15)
            else:
                texto(ctx, 'APERTA', CX, y - 80 + f * .3, 84, 'vermelho', contorno=15)
            texto(ctx, 'PUXA', CX, y + h + 110 + f, 84, 'verde', contorno=15)
        texto(ctx, 'dobra exagerada no desenho', CX, 1200, 44, 'branco', contorno=10)
    elif m == 'cubos':
        a = ease_in_out(clamp(t / .9)); s = 230; d = 8 * math.sin(t * 8)
        ctx.rectangle(290 - s / 2, 690, s, s); preencher(ctx, CONC, lw=10)
        for y0, y1 in ((500, 670), (1110, 940)):
            seta(ctx, 290, y0 + d * (1 if y1 > y0 else -1), 290, y1, 'vermelho', lw=30)
        g = 34 * a; x = 780
        for sg in (-1, 1):      # as duas metades se afastam
            ctx.move_to(x + sg * (s / 2 + g), 690); ctx.line_to(x + sg * g, 690)
            for i in range(1, 6):
                ctx.line_to(x + sg * g + (22 if i % 2 else -14) * (1 if i < 6 else 0), 690 + i * s / 6)
            ctx.line_to(x + sg * g, 690 + s); ctx.line_to(x + sg * (s / 2 + g), 690 + s); ctx.close_path(); preencher(ctx, CONC, lw=10)
        for sg in (-1, 1):
            seta(ctx, x + sg * (s / 2 + g + 8), 805, x + sg * (s / 2 + g + 88 + d), 805, 'verde', lw=24)
        texto(ctx, 'APERTOU', 290, 1190 - 20, 66, 'vermelho', contorno=13); texto(ctx, 'PUXOU', x, 1170, 66, 'verde', contorno=13)
        texto(ctx, 'ok', 290, 805, 90, 'branco', contorno=14)
        texto(ctx, 'CRAC!', x, 600, 84 * pop(t - .5, .3) if t > .5 else 1, 'amarelo', contorno=15)
    elif m == 'corte':
        pt = v.get('perto'); z = {'bloco': 2.1, 'costela': 1.75}.get(pt, 1.0); fx = X0 + 15 * E if pt == 'bloco' else CX; y = 690; ctx.save(); ctx.translate(CX, y + 6 * E); ctx.scale(z, z); ctx.translate(-fx, -(y + 6 * E)); mi = v.get('miolo', 'eps')
        if mi == 'cheio':
            _secao(ctx, y, 'cheio')
            for a, b in BLOCOS:
                bx = X0 + (a + b) / 2 * E; q = 9 * math.sin(t * 5 + a); seta(ctx, bx, y + 6.5 * E + q * .3, bx, y + 21 * E + q, 'amarelo', lw=24); ctx.set_dash([14, 10]); ctx.rectangle(X0 + a * E, y + 4 * E, (b - a) * E, 5 * E); preencher(ctx, cor('amarelo', .25), lw=6, stroke=cor('amarelo')); ctx.set_dash([])
        elif mi == 'vazio':
            _paredes(ctx, y + 12 * E + 8, 1160, cor('raiox_linha', .22), cor('raiox_linha')); _secao(ctx, y, 'vazio', ease_in_out(clamp((t - .3) / .9)))
        else:
            _secao(ctx, y, 'eps', ease_in_out(clamp((t - .15) / .9)) if v.get('troca') else 1.0, (.45 + .35 * math.sin(t * 6)) if v.get('costela') else 0)
        ctx.restore()
        if v.get('troca'):      # o concreto que sai
            u = clamp((t - .15) / .9)
            for a, b in BLOCOS:
                if u < 1:
                    ctx.rectangle(CX + (X0 + a * E - fx) * z, y + 6 * E + (-2 * E) * z - u * 420, (b - a) * E * z, 5 * E * z); preencher(ctx, cor(CONC, 1 - u * .7), lw=7)
        if v.get('costela'):
            for i, (a, b) in enumerate(COSTELAS):
                xx = CX + ((X0 + (a + b) / 2 * E) - CX) * z
                if 0 < i < 2:
                    for sg in (-1, 1):      # a costela liga em cima com embaixo
                        seta(ctx, xx, y + 6.5 * E, xx, y + 6.5 * E + sg * (3.4 * E * z + 8 * math.sin(t * 6)), 'amarelo', lw=26)
    elif m == 'bolinhas':
        zz = 1 + .12 * k; ctx.save(); ret_arredondado(ctx, 130, 430, 820, 700, 60); preencher(ctx, '#BBD9EC', lw=14); ret_arredondado(ctx, 137, 437, 806, 686, 54); ctx.clip(); r = 62 * zz
        for j in range(-1, 9):
            for i in range(-1, 9):
                x, y = 130 + (i + .5 * (j % 2)) * 1.93 * r, 440 + j * 1.68 * r; q = 3 * math.sin(t * 3 + i * 1.3 + j)
                ctx.arc(x + q, y, r, 0, 2 * math.pi); preencher(ctx, EPS, lw=6, stroke=(.45, .62, .78)); ctx.arc(x + q - r * .3, y - r * .3, r * .2, 0, 2 * math.pi); preencher(ctx, '#FFFFFF', lw=0)
        ctx.restore(); ret_arredondado(ctx, 130, 430, 820, 700, 60); preencher(ctx, None, lw=14)
        for i in range(5):      # o ar
            u = (t * .55 + i / 5) % 1; ctx.arc(250 + i * 145 + 20 * math.sin(t * 3 + i), 1080 - u * 600, 26, 0, 2 * math.pi); preencher(ctx, cor('ciano', .75 * (1 - u)), lw=5, stroke=(.1, .4, .7, 1 - u))
    elif m == 'balanca':
        q = 14 * max(0, 1 - t / .5) * math.sin(t * 24); eps = bool(v.get('eps')); _placa(ctx, 250, 800 + q, 480, eps)
        ret_arredondado(ctx, 200, 806 + q, 640, 40, 14); preencher(ctx, 'cinza', lw=9); ctx.move_to(300, 850); ctx.line_to(780, 850); ctx.line_to(840, 1130); ctx.line_to(240, 1130); ctx.close_path(); preencher(ctx, '#3A6BFF', lw=10)
        ret_arredondado(ctx, 330, 900, 420, 170, 26); preencher(ctx, '#0D1B2E', lw=9); texto(ctx, v['valor'], CX, 985, 116 * pop(t - .15, .35) if t > .15 else 1, 'ciano' if eps else 'rosa', contorno=8, largura_max=380)
        texto(ctx, v['rotulo'], CX, 505, 60, 'branco', contorno=12)
    elif m == 'placar':
        for x, val, eps, c, px in ((90, v['valores'][0], False, 'rosa', 300), (610, v['valores'][1], True, 'ciano', 218)):
            hh = px * 1.6 * k; ctx.rectangle(x, 1010 - hh, 330, hh); preencher(ctx, c, lw=10)
            _placa(ctx, x + 15, 1150, 230, eps); texto(ctx, val, x + 165, 1010 - hh + 70, 74, 'branco', contorno=13)
        texto(ctx, 'maciça', 255, 1218, 56, 'rosa', contorno=12); texto(ctx, 'com espuma', 775, 1218, 56, 'ciano', contorno=12)
        if t > .7:
            y0, y1 = 1010 - 480, 1010 - 349; seta(ctx, 540, y0, 540, y1, 'amarelo', lw=16)
            texto(ctx, v['dif'], 775, 545, 92 * pop(t - .7, .3), 'amarelo', contorno=16)
    elif m == 'quarto':
        n = int(clamp((t - .1) / max(.8, dur * .55)) * 12 + .001); lx, ly = 190, 172
        for i in range(12):
            c_, l_ = i % 4, i // 4; x, y = CX - 2 * lx + c_ * lx, 520 + l_ * ly; on = i < n
            ctx.rectangle(x + 5, y + 5, lx - 10, ly - 10); preencher(ctx, 'laranja' if on else '#59607A', lw=8)
            if on:
                texto(ctx, v['rotulo'], x + lx / 2, y + ly / 2, 70, 'branco', contorno=12, largura_max=lx - 44)
        ctx.rectangle(CX - 2 * lx - 14, 506, 4 * lx + 28, 3 * ly + 28); preencher(ctx, None, lw=20, stroke=cor('#C46B4A'))
        texto(ctx, 'quilos em cada metro quadrado', CX, 1115, 54, 'branco', contorno=10)
    elif m == 'carro':
        u = ease_in_out(clamp((t - .2) / 1.0)); ctx.rectangle(0, 1180, W, H); preencher(ctx, '#3A9A4A', lw=9); _paredes(ctx, 860, 1180); ctx.rectangle(190, 860, 700, 320); preencher(ctx, '#F2D6A2', lw=9)
        ctx.rectangle(450, 960, 180, 220); preencher(ctx, '#C98B4E', lw=9); ctx.rectangle(110, 800, 860, 66); preencher(ctx, CONC, lw=10)
        yc = 792 - 130 * u + 7 * math.sin(t * 5); _carro(ctx, CX, yc, 460, t)
        for x in (190, 890):
            seta(ctx, x, 760, x, 760 - 60 - 130 * u, 'amarelo', lw=24)
    elif m == 'forma':      # concreto mole caindo por cima da espuma
        y = 760; q = ease_in_out(clamp(t / max(1.2, dur * .8))); ctx.rectangle(X0, y + 9 * E, LARG, 3 * E); preencher(ctx, CONC, lw=9); _ferro(ctx, y)
        ctx.save(); ctx.rectangle(X0, y - 8, LARG * clamp(q * 1.15), 9 * E + 8); ctx.clip(); ctx.move_to(X0, y + 9 * E); ctx.line_to(X0, y)
        for i in range(31):
            ctx.line_to(X0 + LARG * i / 30, y + 5 * math.sin(i * .9 + t * 6))
        ctx.line_to(X0 + LARG, y + 9 * E); ctx.close_path(); preencher(ctx, '#7D849C', lw=8); ctx.restore()
        for a, b in BLOCOS:
            _espuma(ctx, X0 + a * E, y + 4 * E, (b - a) * E, 5 * E)
        xt = clamp(X0 + LARG * clamp(q * 1.15), 170, 910); ctx.rectangle(xt - 34, 560, 68, y - 545); preencher(ctx, '#7D849C', lw=8); ctx.rectangle(xt - 52, 400, 104, 170); preencher(ctx, 'amarelo', lw=10)
        seta(ctx, X0 + 15 * E, 1080, X0 + 15 * E, y + 8.4 * E, 'ciano', lw=16); texto(ctx, 'espuma', X0 + 15 * E, 1120, 66, 'ciano', contorno=13)
        texto(ctx, 'concreto mole', xt - 80 if xt > CX else xt + 80, 610, 62, 'branco', ancora='direita' if xt > CX else 'esquerda', contorno=13)
    elif m == 'aviso':      # quem decide furo e corte é o projeto
        ctx.rectangle(0, 1180, W, H); preencher(ctx, '#4A3560', lw=9); boneco(ctx, 300, 1180, 640, 'falando', 'aponta', t, cor_corpo='laranja', epi=True)
        g = .02 * math.sin(t * 3); ctx.save(); ctx.translate(770, 760); ctx.rotate(g); ctx.scale(pop(t, .4), pop(t, .4)); ret_arredondado(ctx, -190, -250, 380, 500, 18); preencher(ctx, '#EAF4FF', lw=10)
        texto(ctx, 'PROJETO', 0, -185, 62, 'azul', contorno=0, largura_max=320); ctx.rectangle(-150, -110, 300, 60); preencher(ctx, CONC, lw=6)
        for a in (-105, 25):
            ctx.rectangle(a, -92, 80, 25); preencher(ctx, EPS, lw=4)
        for i in range(4):
            ctx.move_to(-150, 10 + i * 52); ctx.line_to(150 - 60 * (i % 2), 10 + i * 52); preencher(ctx, None, lw=8, stroke=cor('#7FA6D6'))
        ctx.restore()
    _tela(ctx, v, t, y=290)
