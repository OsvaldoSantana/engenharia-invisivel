"""Tatuzão (tuneladora de solo). Modos: cidade, aperta, frente, corta, camara, empate, medir, rosca, aneis, anel, folga, apoio, piscina, conta, caminhoes, preso, poco. Escudo e anel na mesma proporção (10,6 m contra 10,2 m por fora e 9,4 m por dentro); comprimento do escudo, profundidade e folga do anel sem escala."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, predio, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
SOLO, SOLO2, ACO, CONC = '#9A6A3C', '#7A4E2A', '#3FA7A0', '#D9DCE6'
ANEL = 118      # px de um anel de 1,8 m no corte lateral


def _solo(ctx, y, t):
    """Terra com pedrinhas fixas, do nível y para baixo."""
    ctx.rectangle(-60, y, W + 120, H - y + 60); preencher(ctx, SOLO, lw=9)
    for i in range(70):
        a, b = (i * 197) % 1160 - 40, y + 40 + (i * 131) % 900; ctx.arc(a, b, 5 + i % 4 * 3, 0, 2 * math.pi); preencher(ctx, SOLO2, lw=0)


def _rua(ctx, y, t):
    """Prédios em cima do chão."""
    for i, (x, w, h, a, c) in enumerate(((120, 170, 300, 6, '#FF8C42'), (330, 150, 210, 4, '#B9BED1'), (560, 190, 360, 7, '#FF5D8F'), (775, 140, 230, 5, '#7BE35A'), (965, 170, 300, 6, '#B9BED1'))):
        predio(ctx, x, y, w, h, a, c)


def _maq(ctx, x, cy, r, t, rx=False, gira=True, camara=None, rosca=True):
    """Escudo em corte lateral, cavando para a direita; x = face da roda; r = raio externo do escudo."""
    st = cor('raiox_linha') if rx else (.08, .07, .16); L = r * 1.75; x0 = x - L; g = t * 3
    ctx.rectangle(x0, cy - r, L - 40, 2 * r); preencher(ctx, cor('raiox1') if rx else '#22304A', lw=9, stroke=st)
    if camara is not None:      # câmara cheia de terra atrás da roda
        ctx.rectangle(x - 40 - r * .42, cy + r * .94 - r * 1.88 * camara, r * .42, r * 1.88 * camara); preencher(ctx, cor('laranja', .75) if rx else SOLO, lw=0)
    for s in (-1, 1):      # casca de aço
        ctx.rectangle(x0, cy + s * r - (0 if s < 0 else r * .07), L - 30, r * .07); preencher(ctx, cor(ACO, .6) if rx else ACO, lw=8, stroke=st)
    ctx.rectangle(x - 40 - r * .42 - 20, cy - r * .93, 20, r * 1.86); preencher(ctx, cor(ACO, .6) if rx else ACO, lw=7, stroke=st)
    if rosca:
        ctx.save(); ctx.translate(x - 50 - r * .42, cy + r * .72); ctx.rotate(math.radians(20)); a = r * 1.5; ctx.rectangle(-a, -r * .13, a, r * .26); preencher(ctx, cor('cinza', .5) if rx else '#8D93A8', lw=7, stroke=st)
        for i in range(8):
            u = -a + ((i + (-g * .35) % 1) / 8) * a
            if u > -a + 8:
                ctx.move_to(u, -r * .12); ctx.line_to(u + a / 16, r * .12); preencher(ctx, None, lw=8, stroke=cor('laranja'))
        ctx.restore()
    ctx.rectangle(x - 40, cy - r, 40, 2 * r); preencher(ctx, cor('amarelo', .7) if rx else 'amarelo', lw=9, stroke=st)
    for i in range(9):      # dentes que passam pela frente
        yy = cy - r + ((i + (g * .3 if gira else 0)) % 9) / 9 * 2 * r; h = r * .09
        if yy + h < cy + r:
            ctx.move_to(x, yy); ctx.line_to(x + 22, yy + h / 2); ctx.line_to(x, yy + h); ctx.close_path(); preencher(ctx, 'vermelho', lw=6, stroke=st)
    return x0


def _aneis(ctx, x_fim, cy, r, n=9, rx=False, novo=None):
    """Anéis de concreto em corte: só o teto e o piso aparecem. x_fim = borda do último anel."""
    st = cor('raiox_linha') if rx else (.08, .07, .16); re, ri = r * 10.2 / 10.6, r * 9.4 / 10.6
    ctx.rectangle(x_fim - n * ANEL, cy - re, n * ANEL, 2 * re); preencher(ctx, cor('raiox1') if rx else '#1A2238', lw=0)
    for i in range(n):
        x = x_fim - (i + 1) * ANEL
        for s in (-1, 1):
            y = cy - re if s < 0 else cy + ri; c = 'verde' if novo is not None and i == 0 else CONC; ctx.rectangle(x, y, ANEL, re - ri); preencher(ctx, cor(c, .7) if rx else c, lw=7, stroke=st)


def _roda(ctx, x, y, r, a):
    """Roda de corte vista de frente."""
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, ACO, lw=12); ctx.arc(x, y, r * .93, 0, 2 * math.pi); preencher(ctx, SOLO2, lw=7)
    for i in range(6):
        ctx.save(); ctx.translate(x, y); ctx.rotate(a + i * math.pi / 3); ctx.move_to(0, -r * .1); ctx.line_to(r * .92, -r * .17); ctx.line_to(r * .92, r * .17); ctx.line_to(0, r * .1); ctx.close_path(); preencher(ctx, 'amarelo', lw=8)
        for k in (.35, .55, .75):
            ctx.arc(r * k, 0, r * .045, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=5)
        ctx.restore()
    ctx.arc(x, y, r * .2, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=9)


def _segmentos(ctx, x, y, re, ri, n, total=9):
    """Anel visto de frente, com os n primeiros pedaços no lugar (n pode ser fração: o último chega de dentro)."""
    for i in range(total):
        k = clamp(n - i)
        if k > 0:
            a0 = math.pi / 2 + i * 2 * math.pi / total; a1 = a0 + 2 * math.pi / total - .02; am = (a0 + a1) / 2; d = -(1 - ease_out_cubic(k)) * ri * .7; dx, dy = d * math.cos(am), d * math.sin(am)
            ctx.new_path(); ctx.arc(x + dx, y + dy, re, a0, a1); ctx.arc_negative(x + dx, y + dy, ri, a1, a0); ctx.close_path(); preencher(ctx, 'verde' if i == total - 1 else CONC, lw=8)


def _caminhao(ctx, x, y, s):
    for dx in (.2, .72):
        ctx.arc(x + dx * s, y, .09 * s, 0, 2 * math.pi); preencher(ctx, '#2A2E3E', lw=6)
    ctx.move_to(x, y - .42 * s); ctx.line_to(x + .62 * s, y - .42 * s); ctx.line_to(x + .57 * s, y - .1 * s); ctx.line_to(x + .06 * s, y - .1 * s); ctx.close_path(); preencher(ctx, 'laranja', lw=7)
    ctx.move_to(x + .03 * s, y - .42 * s); ctx.curve_to(x + .15 * s, y - .6 * s, x + .45 * s, y - .6 * s, x + .59 * s, y - .42 * s); ctx.close_path(); preencher(ctx, SOLO, lw=6)
    ret_arredondado(ctx, x + .65 * s, y - .38 * s, .27 * s, .3 * s, .05 * s); preencher(ctx, 'ciano', lw=7)


def tatuzao(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'cidade'); k = ease_out_cubic(t / .7); kk = ease_in_out(clamp((t - .15) / max(.8, dur * .7))); rx = m in ('empate', 'apoio', 'folga')
    if rx:
        raiox_fundo(ctx, W, H, t)
    else:
        c1, c2 = {'frente': ('noite1', '#1E5AA8'), 'anel': ('noite1', 'roxo'), 'conta': ('#0F4C5C', '#1E7A6B'), 'caminhoes': ('#2F80ED', '#9ADCFF'), 'piscina': ('#FF8C42', '#FFD23F'), 'preso': ('noite1', '#1E5AA8')}.get(m, ('#2F80ED', '#9ADCFF')); fundo(ctx, W, H, c1, c2, t=t, bolinhas=m in ('frente', 'anel', 'conta', 'preso'))
    if m == 'aperta':      # de perto: a máquina comprime o chão à frente
        _solo(ctx, 560, t); ctx.save(); ctx.translate(CX, 560); ctx.scale(.56, .56); [(ctx.save(), ctx.translate(d, 0), _rua(ctx, 0, t), ctx.restore()) for d in (-1050, 0)]; ctx.restore(); x, cy, r = 500 + 16 * math.sin(t * 5), 890, 270; _maq(ctx, x, cy, r, t, camara=1, rosca=False)
        for i in range(4):
            q = (t * .9 + i / 4) % 1; ctx.new_path(); ctx.arc(x - 210, cy, 300 + 250 * q, -.62, .62); preencher(ctx, None, lw=16, stroke=cor('amarelo', .85 * (1 - q)))
        for i in range(3):
            y = cy - 150 + i * 150; seta(ctx, x + 40, y, x + 220 + 20 * math.sin(t * 5), y, 'verde', lw=30)
        ctx.rectangle(-60, cy - 235, 95, 470); preencher(ctx, '#22304A', lw=0)
    elif m == 'cidade':
        _solo(ctx, 730, t); _rua(ctx, 730, t); x, cy, r = 560 + 70 * t, 1000, 155; x0 = x - r * 1.75; _aneis(ctx, x0 + 60, cy, r, 9)
        _maq(ctx, x, cy, r, t, camara=1); ctx.save(); ctx.translate(x + 40, cy)
        for i in range(5):
            q = (t * 1.6 + i / 5) % 1; ctx.arc(10 + 26 * q, -110 + i * 55, 11 * (1 - q) + 3, 0, 2 * math.pi); preencher(ctx, SOLO2, lw=5)
        ctx.restore()
    elif m == 'frente':
        _roda(ctx, 385, 815, 340, t * 1.1); ctx.rectangle(0, 1155, W, H); preencher(ctx, '#4A3560', lw=8); s = 680 / 10.6      # px por metro
        boneco(ctx, 810, 1155, 1.7 * s, 'surpreso', None, t, cor_corpo='laranja', epi=True); y1, y2 = 475, 1155
        seta(ctx, 920, (y1 + y2) / 2, 920, y1 + 6, 'ciano', lw=12); seta(ctx, 920, (y1 + y2) / 2, 920, y2 - 6, 'ciano', lw=12); texto(ctx, v.get('valor', ''), 880, 415, 92 * pop(t - .3, .35), 'ciano', contorno=16)
    elif m in ('corta', 'camara', 'rosca'):
        if m == 'camara':      # mais perto, para não repetir o quadro da roda
            ctx.translate(660, 800); ctx.scale(1.18, 1.18); ctx.translate(-700, -780)
        cy, r = 800, 330; ctx.rectangle(-60, -60, W + 120, H + 120); preencher(ctx, SOLO, lw=0)
        for i in range(60):
            a, b = (i * 197) % 1160 - 40, 20 + (i * 131) % 1880; ctx.arc(a, b, 6 + i % 4 * 4, 0, 2 * math.pi); preencher(ctx, SOLO2, lw=0)
        x = {'corta': 700 + 60 * t, 'camara': 860, 'rosca': 960}[m]; cheia = {'corta': .5, 'camara': .15 + .85 * kk, 'rosca': 1}[m]; _maq(ctx, x, cy, r, t, camara=cheia, rosca=m != 'corta')
        ctx.rectangle(-60, cy - r * 9.4 / 10.6, x - r * 1.75 + 62, 2 * r * 9.4 / 10.6); preencher(ctx, '#22304A', lw=0)
        if m == 'corta':
            for i in range(9):
                q = (t * 1.5 + i / 9) % 1; ctx.arc(x + 34 + 40 * q, cy - r * .85 + i * r * .21, 20 * (1 - q) + 4, 0, 2 * math.pi); preencher(ctx, SOLO2, lw=6)
        if m == 'camara':
            for i in range(5):
                q = (t * 1.2 + i / 5) % 1; xx = x - 60 - 90 * q; ctx.arc(xx, cy - r * .75 + i * r * .33, 17, 0, 2 * math.pi); preencher(ctx, SOLO2, lw=6)
            texto(ctx, 'CÂMARA', 430, 610, 76, 'laranja', contorno=16); seta(ctx, 560, 670, 690, 730, 'laranja', lw=16)
        if m == 'rosca':
            ex = x - 50 - r * .42 - r * 1.5 * math.cos(math.radians(20)); ey = cy + r * .72 - r * 1.5 * math.sin(math.radians(20)); ret_arredondado(ctx, -60, ey + 130, ex + 110, 34, 16); preencher(ctx, '#2A2E3E', lw=8)
            for i in range(5):
                xx = ex - ((t * 220 + i * 120) % 600); ctx.arc(xx, ey + 112, 26, 0, 2 * math.pi); preencher(ctx, SOLO, lw=7)
            q = (t * 1.6) % 1; ctx.arc(ex - 6, ey + 10 + 95 * q, 22, 0, 2 * math.pi); preencher(ctx, SOLO, lw=7)
            texto(ctx, 'ROSCA', 600, 620, 80, 'laranja', contorno=16); texto(ctx, 'ESTEIRA', 210, ey + 230, 70, 'branco', contorno=14)
    elif m == 'empate':
        cy, r, x = 800, 300, 560; ctx.rectangle(x, 380, W, 860); preencher(ctx, cor('laranja', .16), lw=0); _maq(ctx, x, cy, r, t, rx=True, camara=1, gira=False, rosca=False); ctx.rectangle(-60, cy - r * .88, x - r * 1.75 + 62, 2 * r * .88); preencher(ctx, cor('raiox1'), lw=0); b = 14 * math.sin(t * 5)
        for i in range(4):
            y = cy - 210 + i * 140; seta(ctx, 900 + b, y, 625, y, 'vermelho', lw=26); seta(ctx, 215 - b * .3, y, 375, y, 'verde', lw=26)
        texto(ctx, 'CHÃO', 850, 440, 80, 'vermelho', contorno=16); texto(ctx, 'MÁQUINA', 270, 440, 80, 'verde', contorno=16); texto(ctx, '=', 505, 1185, 170 * pop(t - .7, .35), 'amarelo', contorno=24)
    elif m == 'medir':
        _solo(ctx, 1160, t); predio(ctx, 190, 1160, 230, 620, 9, '#FF8C42'); predio(ctx, 470, 1160, 220, 460, 7, '#B9BED1')
        boneco(ctx, 890, 1160, 420, 'feliz', None, t, cor_corpo='laranja', vira=-1, epi=True)
        for dx in (-60, 0, 60):
            ctx.move_to(740, 930); ctx.line_to(740 + dx, 1160); preencher(ctx, None, lw=14, stroke=cor('amarelo'))
        ret_arredondado(ctx, 690, 850, 110, 80, 16); preencher(ctx, 'ciano', lw=8); q = .5 + .5 * math.sin(t * 8)
        ctx.move_to(690, 890); ctx.line_to(305, 800); preencher(ctx, None, lw=8, stroke=cor('vermelho', .4 + .6 * q)); ctx.arc(305, 800, 20, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=7)
    elif m == 'aneis':      # a máquina para e o anel novo nasce atrás dela
        cy, r, x = 800, 300, 960; ctx.rectangle(-60, -60, W + 120, H + 120); preencher(ctx, SOLO, lw=0)
        for i in range(60):
            a, b = (i * 197) % 1160 - 40, 20 + (i * 131) % 1880; ctx.arc(a, b, 6 + i % 4 * 4, 0, 2 * math.pi); preencher(ctx, SOLO2, lw=0)
        _maq(ctx, x, cy, r, t, camara=1, gira=False, rosca=False); xa = 470; _aneis(ctx, xa, cy, r, 5); q = ease_in_out(clamp((t - .4) / .9)); re, ri = r * 10.2 / 10.6, r * 9.4 / 10.6
        for e in (-1, 1):
            y = (cy - re if e < 0 else cy + ri) - e * 190 * (1 - q); ctx.rectangle(xa, y, ANEL, re - ri); preencher(ctx, 'verde', lw=8)
        yy = cy - 120; ctx.move_to(xa, cy - ri + 14); ctx.line_to(xa, yy); ctx.move_to(xa + ANEL, cy - ri + 14); ctx.line_to(xa + ANEL, yy); preencher(ctx, None, lw=6, stroke=cor('ciano')); seta(ctx, xa - 80, yy, xa, yy, 'ciano', lw=10); seta(ctx, xa + ANEL + 80, yy, xa + ANEL, yy, 'ciano', lw=10)
        texto(ctx, v.get('valor', ''), xa + ANEL / 2, yy + 85, 90, 'ciano', contorno=16); texto(ctx, 'ANEL NOVO', xa + ANEL / 2, 1180, 66, 'verde', contorno=14)
    elif m == 'anel':
        n = v.get('pecas', 9) * clamp(t / max(1, dur * .75)); _segmentos(ctx, CX, 790, 400, 400 * 9.4 / 10.2, n); boneco(ctx, CX, 790 + 360, 130, 'feliz', None, t, cor_corpo='laranja', epi=True)
        texto(ctx, str(int(n + .001)), CX, 760, 230, 'amarelo', contorno=30)
    elif m == 'folga':      # corte de perto: terra, argamassa, anel
        ctx.rectangle(-60, 380, W + 120, 270); preencher(ctx, cor(SOLO, .75), lw=8, stroke=cor('raiox_linha')); ctx.rectangle(-60, 780, W + 120, 300); preencher(ctx, cor(CONC, .8), lw=8, stroke=cor('raiox_linha'))
        ctx.rectangle(0, 654, W * kk, 122); preencher(ctx, cor('verde', .85), lw=0)
        for x in (360, 720):
            ctx.move_to(x, 780); ctx.line_to(x, 1080); preencher(ctx, None, lw=8, stroke=cor('raiox_linha'))
        if W * kk > 850:
            seta(ctx, W * kk - 190, 715, W * kk - 60, 715, 'amarelo', lw=20)
        texto(ctx, 'TERRA', CX, 515, 90, 'branco', contorno=16); texto(ctx, 'ANEL', CX, 930, 90, 'branco', contorno=16); texto(ctx, 'ARGAMASSA', 380, 715, 70, 'branco', contorno=14) if kk > .45 else None
    elif m == 'apoio':
        cy, r = 800, 300; av = 130 * kk; xa = 330; x = 800 + av; ctx.rectangle(-60, cy - r, W + 120, 2 * r); preencher(ctx, cor('raiox1'), lw=0); x0 = _maq(ctx, x, cy, r, t, rx=True, camara=1, rosca=False); _aneis(ctx, xa, cy, r, 5, rx=True, novo=1)
        for s in (-1, 1):
            y = cy + s * r * .82; ctx.rectangle(xa, y - 17, x - 40 - r * .42 - 20 - xa, 34); preencher(ctx, 'rosa', lw=7); ctx.rectangle(xa, y - 38, 20, 76); preencher(ctx, 'cinza', lw=7)
            seta(ctx, xa + 190, y - s * 80, xa + 6, y - s * 80, 'vermelho', lw=24)
        seta(ctx, 480, cy, 700 + av * .4, cy, 'verde', lw=36); texto(ctx, 'ANEL', 230, 1165, 62, 'verde', contorno=14); texto(ctx, 'MACACO', 560, 1165, 62, 'rosa', contorno=14)
    elif m == 'piscina':
        ctx.rectangle(150, 620, W, H); preencher(ctx, '#3EC6FF', lw=10); ctx.rectangle(-20, 560, 190, H); preencher(ctx, 'branco', lw=10)
        for y in range(620, 1300, 90):
            ctx.move_to(0, y); ctx.line_to(165, y); preencher(ctx, None, lw=5, stroke=cor('cinza'))
        p = ease_out_cubic(clamp((t - .5) / 1.6)); x = 190 + 330 * p; ctx.save(); ctx.translate(x, 860); ctx.rotate(math.pi / 2); boneco(ctx, 0, 0, 480, 'feliz', 'comemora', t); ctx.restore()
        for i in range(4):
            xx = (i * 290 + t * 40) % 900 + 180; ctx.move_to(xx, 660 + i % 2 * 30); ctx.curve_to(xx + 25, 640, xx + 50, 680, xx + 80, 655); preencher(ctx, None, lw=8, stroke=cor('branco'))
        seta(ctx, 330, 1050, 190, 1050, 'vermelho', lw=22); seta(ctx, 480 + 60 * p, 1050, 740 + 60 * p, 1050, 'verde', lw=30)
    elif m == 'conta':
        x, y, r, e = 310, 800, 250, 200; ctx.save(); ctx.translate(x + e * k, y); ctx.scale(.42, 1); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); preencher(ctx, SOLO2, lw=10)
        ctx.rectangle(x, y - r, e * k, 2 * r); preencher(ctx, SOLO2, lw=0); [preencher(ctx, None, lw=10) for yy in (y - r, y + r) if (ctx.move_to(x, yy), ctx.line_to(x + e * k, yy))]
        ctx.save(); ctx.translate(x, y); ctx.scale(.42, 1); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); preencher(ctx, SOLO, lw=10); a, b, c = v['partes']
        texto(ctx, a, x, y, 62, 'branco', contorno=14); seta(ctx, x + e / 2, y - r - 40, x, y - r - 40, 'ciano', lw=10); seta(ctx, x + e / 2, y - r - 40, x + e, y - r - 40, 'ciano', lw=10); texto(ctx, b, x + e / 2 + 20, y - r - 95, 72, 'ciano', contorno=14)
        texto(ctx, '=', 720, y, 120, 'branco', contorno=16); texto(ctx, c, 800, y + 180, 104 * pop(t - 1, .35), 'amarelo', contorno=20, largura_max=420); texto(ctx, 'DE TERRA', 800, y + 280, 60, 'branco', contorno=12)
        texto(ctx, 'BOCA', x, y + r + 60, 60, 'branco', contorno=12)
    elif m == 'caminhoes':
        ctx.rectangle(0, 480, W, H); preencher(ctx, '#8A8FA3', lw=8); n = v.get('total', 16)
        for i in range(n):
            q = ease_out_cubic(clamp((t - i * .07) / .5)); _caminhao(ctx, 45 + (i % 4) * 255 - (1 - q) * 1200, 620 + (i // 4) * 155, 230)
        texto(ctx, v.get('rotulo', ''), CX, 1185, 66, 'branco', contorno=14)
    elif m == 'preso':
        cy, s = 780, 40; r = 5.3 * s; ri = 4.7 * s; re = 5.1 * s; x = 275; ctx.arc(x, cy, r * 1.0, 0, 2 * math.pi); preencher(ctx, ACO, lw=10); _roda(ctx, x, cy, r * .98, t); ctx.arc(800, cy, re, 0, 2 * math.pi); preencher(ctx, CONC, lw=10); ctx.arc(800, cy, ri, 0, 2 * math.pi); preencher(ctx, '#1A2238', lw=9)
        a, b = v['partes']; texto(ctx, 'MÁQUINA', x, 490, 70, 'amarelo', contorno=14); texto(ctx, 'TÚNEL', 800, 490, 70, 'branco', contorno=14); texto(ctx, a, x, 1080, 92, 'amarelo', contorno=16); texto(ctx, b, 800, 1080, 92, 'branco', contorno=16)
        texto(ctx, '>', 540, 1080, 120, 'vermelho', contorno=18); ctx.set_dash([18, 14]); ctx.arc(800, cy, r, 0, 2 * math.pi); preencher(ctx, None, lw=9, stroke=cor('amarelo')); ctx.set_dash([])
    elif m == 'poco':
        y = 620; _solo(ctx, y, t); predio(ctx, 130, y, 180, 260, 5, '#FF8C42'); predio(ctx, 330, y, 150, 190, 4, '#B9BED1'); cy, r = 1010, 150; ctx.rectangle(560, y - 5, 380, cy + r - y + 5); preencher(ctx, '#1A2238', lw=10); ctx.rectangle(-60, cy - r, 640, 2 * r); preencher(ctx, '#1A2238', lw=0); _aneis(ctx, 560, cy, r, 6)
        sobe = 400 * ease_in_out(clamp((t - .4) / max(1, dur * .7)))
        ctx.rectangle(985, 390, 34, y - 390); preencher(ctx, 'amarelo', lw=8); ctx.rectangle(640, 375, 390, 34); preencher(ctx, 'amarelo', lw=8); ctx.move_to(690, 409); ctx.line_to(690, cy - sobe - 100); preencher(ctx, None, lw=9)
        for lado, dy in ((-1, sobe), (1, 0)):      # a roda cortada em dois: um pedaço sobe, o outro espera
            ctx.save(); ctx.rectangle(560 if lado < 0 else 754, 0, 186 if lado < 0 else 186, H); ctx.clip(); _roda(ctx, 750, cy - dy, 138, .3); ctx.restore(); ctx.move_to(750 + lado * 4, cy - dy - 138); ctx.line_to(750 + lado * 4, cy - dy + 138); preencher(ctx, None, lw=9)
        texto(ctx, 'POÇO', 750, 1200, 66, 'branco', contorno=14)
    _tela(ctx, v, t, y=290)
