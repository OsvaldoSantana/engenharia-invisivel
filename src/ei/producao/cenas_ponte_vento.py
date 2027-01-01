"""Ponte que balançava no vento. Modos: caixa, secao (raio-x), vao, regua, painel, parque, conta, ritmo (raio-x), ads (raio-x), peso, pessoa. Vão: 2 px por m; movimento ampliado; vaivém no tempo real (0,32 Hz)."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX, OM = W / 2, 2 * math.pi * .32
ACO, LIN = '#8FA6C4', (.08, .07, .16)


def _aviso(ctx):
    texto(ctx, 'MOVIMENTO AMPLIADO · SEM ESCALA', CX, 165, 46, 'branco', contorno=10)


def _mar(ctx, t, y=1090):
    ctx.move_to(-20, H); ctx.line_to(-20, y)
    for x in range(-20, W + 40, 20):
        ctx.line_to(x, y + 12 * math.sin(x * .018 + t * 2.2))
    ctx.line_to(W + 40, H); ctx.close_path(); preencher(ctx, '#1F6FB8', lw=9)
    for i in range(5):
        x = (i * 260 + t * 40) % (W + 200) - 100; ctx.move_to(x, y + 60 + 34 * (i % 3)); ctx.line_to(x + 90, y + 60 + 34 * (i % 3)); preencher(ctx, None, lw=8, stroke=(1, 1, 1, .35))


def _carro(ctx, x, y, s, c):
    ret_arredondado(ctx, x - .5 * s, y - .34 * s, s, .24 * s, .08 * s); preencher(ctx, c, lw=7)
    ctx.move_to(x - .3 * s, y - .34 * s); ctx.line_to(x - .2 * s, y - .55 * s); ctx.line_to(x + .16 * s, y - .55 * s); ctx.line_to(x + .3 * s, y - .34 * s); ctx.close_path(); preencher(ctx, '#BFE9FF', lw=7)
    for d in (-.27, .27):
        ctx.new_path(); ctx.arc(x + d * s, y - .1 * s, .11 * s, 0, 2 * math.pi); preencher(ctx, '#2A2E45', lw=5)


def _mola(ctx, x, y1, y2, r=40, c='branco', lw=13):
    n = 7; pts = [(x, y1), (x, y1 + 14)] + [(x + (r if i % 2 else -r), y1 + 14 + (y2 - y1 - 28) * (i + .5) / n) for i in range(n)] + [(x, y2 - 14), (x, y2)]
    for w, s in ((lw + 9, LIN), (lw, cor(c))):
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        preencher(ctx, None, lw=w, stroke=s)


def _peso(ctx, x, y, w, h, nome='PESO'):
    """(x, y) = meio do topo."""
    ret_arredondado(ctx, x - w / 2, y, w, h, 18); preencher(ctx, 'amarelo', lw=10); texto(ctx, nome, x, y + h / 2, w * .3, '#2A2440', contorno=0)


def _caixa(ctx, t, y0, n=3, amp=70):
    """Corte ao comprido da viga oca, com os pesos pendurados por dentro."""
    ctx.rectangle(-30, y0, W + 60, 470); preencher(ctx, ACO, lw=12); ctx.rectangle(-30, y0 + 60, W + 60, 370); preencher(ctx, '#22345C', lw=9)
    for i in range(n + 1):
        ctx.rectangle(W * i / n - 13, y0 + 60, 26, 370); preencher(ctx, ACO, lw=6)
    for i in range(n):
        x = W * (i + .5) / n; y = y0 + 235 + amp * math.sin(t * 5 + i * .5); _mola(ctx, x, y0 + 60, y, r=120 / n, lw=24 / n + 3); _peso(ctx, x, y, 600 / n, 105 if n < 4 else 80, 'PESO')
    ctx.rectangle(-30, y0 - 22, W + 60, 30); preencher(ctx, '#3A3F55', lw=8)
    for i, c in enumerate(('vermelho', 'verde', 'laranja')):
        _carro(ctx, (t * 190 + i * 460) % (W + 380) - 190, y0 - 18, 180, c)


def _vao(ctx, t, amp, y0=640, carros=0.0, sinal=1.0):
    """Vista de lado: vão central de 300 m (600 px) entre dois pilares; viga mais alta em cima dos pilares."""
    f = lambda x: -amp * sinal * (math.sin(math.pi * (x - 240) / 600) if 240 <= x <= 840 else -.35 * math.sin(math.pi * min(abs(x - 240), abs(x - 840)) / 400))
    h = lambda x: 52 + 46 * max(0, 1 - min(abs(x - 240), abs(x - 840)) / 130) ** 1.5; _mar(ctx, t)
    for x in (240, 840):
        ctx.rectangle(x - 34, y0 + h(x), 68, 1178 - y0 - h(x)); preencher(ctx, '#B9BED1', lw=9); ctx.rectangle(x - 70, 1050, 140, 90); preencher(ctx, '#9298AE', lw=9)
    xs = list(range(-40, W + 60, 20)); ctx.move_to(xs[0], y0 + f(xs[0]))
    for x in xs[1:]:
        ctx.line_to(x, y0 + f(x))
    for x in reversed(xs):
        ctx.line_to(x, y0 + f(x) + h(x))
    ctx.close_path(); preencher(ctx, ACO, lw=10)
    if carros:
        for i, c in enumerate(('vermelho', 'verde', 'laranja', 'rosa')):
            x = (t * carros + i * 300) % (W + 200) - 100; _carro(ctx, x, y0 + f(x), 92, c)
    return f


def _secao(ctx, x, y, k=1.0, rx=True):
    """Corte de través: tabuleiro com duas vigas-caixão."""
    lin = cor('raiox_linha') if rx else LIN
    for d in (-150, 150):
        ctx.rectangle(x + (d - 68) * k, y, 136 * k, 135 * k); preencher(ctx, cor('ciano', .3) if rx else ACO, lw=9, stroke=lin)
    ctx.rectangle(x - 300 * k, y - 26 * k, 600 * k, 40 * k); preencher(ctx, cor('ciano', .75) if rx else '#5E7392', lw=9, stroke=lin)


def _redemoinho(ctx, x, y, r, gira, alfa, t):
    for lw, c in ((20, (*LIN, alfa)), (11, cor('branco', alfa))):
        ctx.new_path()
        for i in range(40):
            a = gira * (i * .3 - t * 7); q = r * (1 - i / 44); ctx.line_to(x + q * math.cos(a), y + q * math.sin(a) * .85)
        preencher(ctx, None, lw=lw, stroke=c)


def _vento(ctx, t, x, y, k, redemoinhos=True):
    for i in range(5):
        yy = y - 250 * k + i * 125 * k; q = (t * 1.3 + i * .23) % 1; seta(ctx, 10 + 40 * q, yy, 125 + 40 * q, yy, 'branco', lw=17)
    if redemoinhos:
        for j in range(4):      # um por cima, outro por baixo, levados pelo vento
            q = (t * .256 + j / 4) % 1; cima = j % 2 == 0; _redemoinho(ctx, x + 350 * k + q * 420, y + (-90 if cima else 190) * k, 84 * k * (.6 + .5 * q), 1 if cima else -1, min(1, 4 * (1 - q)) * .95, t)


def ponte_vento(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'vao'); k = ease_out_cubic(t / .7); s = math.sin(OM * t + .5)
    raiox_fundo(ctx, W, H, t) if m in ('secao', 'ads', 'ritmo') else fundo(ctx, W, H, '#1C3F7A' if m not in ('conta', 'peso', 'pessoa') else 'noite1', '#6BB4E8' if m not in ('conta', 'peso', 'pessoa') else 'roxo', t=t, bolinhas=m in ('conta', 'peso', 'pessoa'))
    if m == 'caixa':
        _mar(ctx, t, 1120); _caixa(ctx, t, 560 + 10 * s, v.get('n', 2), 62 if v.get('n', 2) < 3 else 44)
        if v.get('nota'):
            texto(ctx, v['nota'], CX, 1180, 56, 'branco', contorno=12)
    elif m == 'secao':
        kk = v.get('px', 90) / 100; cresce = v.get('_cresce'); a = (20 + 95 * ease_in_out(t / (dur * .8))) if cresce else v.get('_amp', 60); y = 720 - a * math.sin(OM * 1.6 * t + .3); x = 450
        _vento(ctx, t, x, 690, kk, not v.get('_so_vento')); _secao(ctx, x, y, kk)
        if v.get('_forca'):      # o empurrão troca de lado a cada redemoinho
            f = math.sin(OM * 1.6 * t + .3 + math.pi / 2); up = f > 0; y1 = y + 135 * kk if up else y - 26 * kk; tam = 60 + 110 * abs(f)
            seta(ctx, x, y1 + (tam + 14 if up else -tam - 14), x, y1 + (14 if up else -14), 'vermelho', lw=26)
            if v.get('nota'):
                texto(ctx, v['nota'], x + 90, y1 + (tam + 62 if up else -tam - 66), 66, 'vermelho', contorno=14, largura_max=760)
        texto(ctx, 'VENTO', 140, 405, 58, 'branco', contorno=12); _aviso(ctx)
    elif m == 'vao':
        amp = v.get('amp', 0); y0 = 735 if v.get('antes') else 660; _vao(ctx, t, amp, y0, v.get('_carros', 0) if not v.get('antes') else 0, math.sin(OM * 1.5 * t + .4))
        for i, c in enumerate(('vermelho', 'verde', 'laranja', 'rosa') if v.get('antes') else ()):
            _carro(ctx, min(80 - i * 130, 80) + 520 * max(0, t - dur * .5 - .25) if t > dur * .5 else 80 - i * 130, y0, 110, c)
        if v.get('medida'):
            seta(ctx, CX, 860, CX - 262 * k, 860, 'amarelo', lw=12); seta(ctx, CX, 860, CX + 262 * k, 860, 'amarelo', lw=12); texto(ctx, v['medida'], CX, 950, 104, 'amarelo', contorno=18)
        if v.get('antes'):      # antes: cancela fechada e pista vazia; hoje: os carros passam
            a = clamp((t - dur * .5) / .35); ctx.save(); ctx.translate(187, y0 - 70); ctx.rotate(-1.4 * ease_in_out(a)); ctx.rectangle(-14, -14, 135, 28); preencher(ctx, 'vermelho', lw=8)
            for i in range(2):
                ctx.rectangle(30 + i * 48, -10, 24, 20); preencher(ctx, 'branco', lw=0)
            ctx.restore(); ctx.rectangle(174, y0 - 90, 26, 88); preencher(ctx, 'cinza', lw=8)
            texto(ctx, 'ANTES FECHAVA COM', CX, 215, 58, 'branco', contorno=13); texto(ctx, v['antes'], CX, 300, 88, 'vermelho', contorno=18)
            if a:
                texto(ctx, 'HOJE, EM GERAL, SÓ COM', CX, 405, 58, 'branco', contorno=13); texto(ctx, v.get('hoje', ''), CX, 490, 88 * pop(t - dur * .5), 'verde', contorno=18)
        if amp:
            _aviso(ctx)
    elif m == 'regua':
        d = 125 * math.sin(OM * 1.5 * t + .2); y = 720 - d; _mar(ctx, t, 1130)
        ctx.rectangle(-30, y, W + 60, 230); preencher(ctx, ACO, lw=12); ctx.rectangle(-30, y - 34, W + 60, 44); preencher(ctx, '#3A3F55', lw=9)
        for i in range(6):
            ctx.rectangle(40 + i * 190, y - 110, 16, 76); preencher(ctx, 'cinza', lw=5)
        ctx.rectangle(-30, y - 122, W + 60, 22); preencher(ctx, 'cinza', lw=6)
        for yy in (561, 811):      # o asfalto no ponto mais alto e no mais baixo
            for lw, c in ((18, LIN), (9, cor('amarelo'))):
                ctx.set_dash([46, 26]); ctx.move_to(60, yy); ctx.line_to(1020, yy); preencher(ctx, None, lw=lw, stroke=c); ctx.set_dash([])
        seta(ctx, 800, 686, 800, 574, 'amarelo', lw=18); seta(ctx, 800, 686, 800, 798, 'amarelo', lw=18); texto(ctx, v.get('valor', ''), CX, 370, 170, 'amarelo', contorno=26); _aviso(ctx)
    elif m == 'painel':      # biruta e mostrador de vento
        ctx.arc(CX, 830, 330, math.pi, 2 * math.pi); ctx.close_path(); preencher(ctx, '#17224A', lw=14)
        for q0, q1, c in ((0, .5, 'verde'), (.5, .6, 'vermelho'), (.6, 1, 'laranja')):
            ctx.new_path(); ctx.arc(CX, 830, 270, math.pi * (1 + q0), math.pi * (1 + q1)); ctx.set_source_rgb(*cor(c)); ctx.set_line_width(58); ctx.set_line_cap(0); ctx.stroke()
        a = math.pi * (1 + (.55 + .02 * math.sin(t * 7)) * ease_out_cubic(t / .9)); seta(ctx, CX, 830, CX + 250 * math.cos(a), 830 + 250 * math.sin(a), 'branco', lw=20)
        ctx.new_path(); ctx.arc(CX, 830, 34, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=9)
        texto(ctx, v.get('valor', ''), CX, 960, 130, 'vermelho', contorno=22); texto(ctx, 'km/h', CX, 1080, 84, 'branco', contorno=16)
    elif m == 'parque':
        ctx.rectangle(0, 1130, W, H); preencher(ctx, '#3A9A4A', lw=8); px, py = 600, 440; am = .18 + .62 * clamp(t / (dur * .85)); a = am * math.sin(3.2 * t - 1.3)
        for d in (-1, 1):
            ctx.move_to(px, py); ctx.line_to(px + d * 250, 1130); preencher(ctx, None, lw=34); ctx.move_to(px, py); ctx.line_to(px + d * 250, 1130); preencher(ctx, None, lw=20, stroke=cor('laranja'))
        ctx.save(); ctx.translate(px, py); ctx.rotate(-a); boneco(ctx, 0, 640, 300, 'feliz', 'comemora', t, cor_corpo='rosa'); ctx.rectangle(-115, 548, 230, 26); preencher(ctx, '#C98B4E', lw=8); ctx.restore()
        for d in (-90, 90):
            q = lambda y: (px + d * math.cos(a) + y * math.sin(a), py - d * math.sin(a) + y * math.cos(a)); ctx.move_to(px + d, py); ctx.line_to(*q(550)); preencher(ctx, None, lw=11); b = q(388); ctx.new_path(); ctx.arc(*b, 13, 0, 2 * math.pi); preencher(ctx, 'pele', lw=6)
        ret_arredondado(ctx, px - 135, py - 20, 270, 40, 16); preencher(ctx, 'laranja', lw=9); boneco(ctx, 130, 1135, 430, 'feliz', 'aponta', t)
    elif m == 'conta':
        texto(ctx, v.get('a', ''), CX, 480, 104, 'ciano', contorno=20, largura_max=900)
        if t > .4:
            texto(ctx, v.get('c', ''), CX, 720, 270 * pop(t - .4), 'amarelo', contorno=30, largura_max=900)
        yb = 1090 - 110 * math.sin(OM * t); ctx.move_to(170, 1090); ctx.curve_to(400, yb, 680, yb, 910, 1090); preencher(ctx, None, lw=44); ctx.move_to(170, 1090); ctx.curve_to(400, yb, 680, yb, 910, 1090); preencher(ctx, None, lw=28, stroke=cor(ACO))
        for x in (170, 910):
            ctx.rectangle(x - 20, 1090, 40, 110); preencher(ctx, 'cinza', lw=7)
    elif m == 'ritmo':      # duas ondas: a do peso vem um quarto de volta depois
        for nome, c, y, at in (('PONTE', 'ciano', 600, 0), ('PESO', 'amarelo', 930, math.pi / 2)):
            for lw, st in ((26, LIN), (15, cor(c))):
                ctx.new_path()
                for x in range(60, 860, 12):
                    ctx.line_to(x, y - 85 * math.sin(OM * 1.6 * t - at - (860 - x) * .0125))
                preencher(ctx, None, lw=lw, stroke=st)
            ctx.new_path(); ctx.arc(860, y - 85 * math.sin(OM * 1.6 * t - at), 34, 0, 2 * math.pi); preencher(ctx, c, lw=9); texto(ctx, nome, 70, y - 150, 66, c, ancora='esquerda', contorno=14)
    elif m == 'ads':      # peso um quarto de volta atrasado: a ponte sobe com ele embaixo, desce com ele em cima
        p0 = -80 if v.get('lado') == 'sobe' else 100; ph = math.radians(p0 + 145 * clamp(t / max(dur, .1))); y = 700 - 60 * math.sin(ph); w = 910 - 70 * math.sin(ph - math.pi / 2); up = v.get('lado') == 'sobe'
        ctx.rectangle(90, y - 60, 900, 505); preencher(ctx, cor('ciano', .12), lw=12, stroke=cor('raiox_linha')); ctx.rectangle(-30, y - 60, W + 60, 60); preencher(ctx, cor('ciano', .7), lw=9, stroke=cor('raiox_linha')); _mola(ctx, CX, y, w, 66, 'branco', 16); _peso(ctx, CX, w, 300, 110)
        for x in (215, 865):      # movimento da ponte, encostado na viga
            seta(ctx, x, y + (270 if up else 90), x, y + (90 if up else 270), 'ciano', lw=22)
        texto(ctx, 'PONTE', 215, y + 335, 56, 'ciano', contorno=12); texto(ctx, 'SOBE' if up else 'DESCE', 865, y + 335, 56, 'ciano', contorno=12)
        z = 1 + .12 * math.sin(t * 8); ya = y - 76; seta(ctx, CX, ya - 120 * z if up else ya, CX, ya if up else ya - 120 * z, 'amarelo', lw=32)
        _aviso(ctx)
    elif m == 'peso':
        for nome, val, c, lado, x in (('PEDAÇO DO MEIO', v.get('a', ''), ACO, 540, 370), ('PESOS', v.get('b', ''), 'amarelo', 540 * math.sqrt(120 / 3420), 860)):      # áreas na proporção das massas
            q = lado * (k if x < 500 else pop(t - .35, .4) if t > .35 else .001); ctx.rectangle(x - q / 2, 1060 - q, q, q); preencher(ctx, c, lw=11)
            texto(ctx, val, x, 800 if x < 500 else 1060 - lado - 75, 92 if x < 500 else 76, 'branco' if x < 500 else 'amarelo', contorno=18, largura_max=480 if x < 500 else 330); texto(ctx, nome, x, 1125, 54, 'branco' if x < 500 else 'amarelo', contorno=12)
    elif m == 'pessoa':
        ctx.rectangle(0, 1160, W, H); preencher(ctx, '#4A3560', lw=8); g = .16 * math.exp(-t * .8) * math.sin(t * 6); ctx.save(); ctx.translate(380, 1160); ctx.rotate(g); boneco(ctx, 0, 0, 640, 'surpreso' if t < dur * .5 else 'feliz', None, t); ctx.restore()
        hx, hy = 380 + .27 * 640, 1160 - .33 * 640; yy = hy + 95 + 26 * math.sin(t * 6 - 1.5) * math.exp(-t * .4); _mola(ctx, hx, hy, yy, 26, 'branco', 9); _peso(ctx, hx, yy, 110, 74, '')      # preso na mão
        texto(ctx, v.get('a', ''), 380, 440, 110, 'branco', contorno=18); seta(ctx, 800, 1010, hx + 84, yy + 40, 'amarelo', lw=14); texto(ctx, v.get('b', ''), 860, 920, 130, 'amarelo', contorno=18)
    _tela(ctx, v, t, y=290)
