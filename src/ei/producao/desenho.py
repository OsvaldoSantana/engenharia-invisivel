"""Primitivas de desenho 2D (cairo): paleta, texto com contorno, personagem e objetos.

Estética da estratégia v2: desenho saturado, contorno escuro e grosso, formas simples.
"""
import math
import random

import cairocffi as cairo

from . import W

CONTORNO = (0.08, 0.07, 0.16)
PALETA = {
    'amarelo': '#FFD23F', 'verde': '#7BE35A', 'verde_escuro': '#3FA34D', 'rosa': '#FF5D8F',
    'ciano': '#3EC6FF', 'laranja': '#FF8C42', 'vermelho': '#FF3B3B', 'branco': '#FFFFFF',
    'pele': '#FFC59E', 'azul': '#3A6BFF', 'roxo': '#7B4DFF', 'cinza': '#B9BED1',
    'oceano': '#2F80ED', 'terra_verde': '#4CC36B', 'noite1': '#1B1340', 'noite2': '#3B1E6E',
    'raiox1': '#041A2E', 'raiox2': '#06324F', 'raiox_linha': '#5FF6FF',
}
FONTE = 'Inter'
MARGEM_CENTRAL, MARGEM = .05, .02      # parte da tela que fica livre de cada lado


def cor(nome_ou_hex, alfa=None):
    h = PALETA.get(nome_ou_hex, nome_ou_hex).lstrip('#')
    rgb = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return rgb if alfa is None else (*rgb, alfa)


def set_cor(ctx, c):
    c = cor(c) if isinstance(c, str) else c
    (ctx.set_source_rgba if len(c) == 4 else ctx.set_source_rgb)(*c)


def preencher(ctx, fill, lw=9, stroke=CONTORNO):
    if fill is not None:
        set_cor(ctx, fill)
        ctx.fill_preserve() if lw else ctx.fill()
    if lw:
        set_cor(ctx, stroke); ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_cubic(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x); return 3 * x * x - 2 * x * x * x


def ease_out_back(x, s=1.9):
    """Nunca chega a zero: escala zero quebra a matriz do cairo e fonte de tamanho zero."""
    x = clamp(x); x -= 1; return max(.001, 1 + x * x * ((s + 1) * x + s))


def pop(t, dur=0.35):
    """Escala de entrada com quique (0 → 1)."""
    return ease_out_back(t / dur)


def ret_arredondado(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def fundo(ctx, w, h, c1='noite1', c2='noite2', t=0.0, bolinhas=True):
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *cor(c1)); g.add_color_stop_rgb(1, *cor(c2))
    ctx.set_source(g); ctx.paint()
    if bolinhas:
        rnd = random.Random(7)
        for _ in range(40):
            x = rnd.uniform(0, w); y = (rnd.uniform(0, h) - t * rnd.uniform(8, 30)) % h
            r = rnd.uniform(3, 9)
            ctx.arc(x, y, r, 0, 2 * math.pi); set_cor(ctx, (1, 1, 1, rnd.uniform(.04, .12))); ctx.fill()


def _tinta(ctx, s, x, y, tam, ancora, contorno):
    """Caixa real do texto na tela (tinta + contorno), já com câmera, quique e giro. Devolve (esquerda, direita, avanço)."""
    ctx.set_font_size(tam); xb, yb, tw, th, w, _ = ctx.text_extents(s); xx = x - w / 2 if ancora == 'centro' else (x - w if ancora == 'direita' else x)
    c = contorno / 2; yy = y + tam * .36; px = [ctx.user_to_device(a, b)[0] for a in (xx + xb - c, xx + xb + tw + c) for b in (yy + yb - c, yy + yb + th + c)]
    return min(px), max(px), w


def texto(ctx, s, x, y, tam, c='branco', ancora='centro', contorno=14, peso=cairo.FONT_WEIGHT_BOLD, largura_max=None):
    """Escreve sem deixar tinta nem contorno passar da margem: 5% no texto central e 2% nos demais, em qualquer instante."""
    ctx.select_font_face(FONTE, cairo.FONT_SLANT_NORMAL, peso)
    tam = max(1.0, tam); ctx.set_font_size(tam)
    w = ctx.text_extents(s)[4]
    if largura_max and w > largura_max:
        tam = tam * largura_max / w
    alvo = ctx.get_target(); tela = alvo.get_width() if hasattr(alvo, 'get_width') and alvo.get_width() >= 100 else W
    if s.strip() and tam > 2:
        a, b, w = _tinta(ctx, s, x, y, tam, ancora, contorno); central = ancora == 'centro' and abs((a + b) / 2 - tela / 2) < tela * .025; m = tela * ((MARGEM_CENTRAL if central else MARGEM) + .004)
        for _ in range(4):      # o contorno não encolhe junto com a letra; a repetição acerta o resto
            if b - a <= tela - 2 * m:
                break
            tam *= (tela - 2 * m) / (b - a) * .998; a, b, w = _tinta(ctx, s, x, y, tam, ancora, contorno)
        d = max(m - a, 0) or min(tela - m - b, 0)
        if d:
            u, v = ctx.device_to_user_distance(d, 0); x += u; y += v
    ctx.set_font_size(tam); w = ctx.text_extents(s)[4]
    xx = x - w / 2 if ancora == 'centro' else (x - w if ancora == 'direita' else x)
    yy = y + tam * 0.36
    ctx.move_to(xx, yy); ctx.text_path(s)
    if contorno:
        set_cor(ctx, CONTORNO); ctx.set_line_width(contorno); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    set_cor(ctx, c); ctx.fill()
    return w, tam


def largura_texto(ctx, s, tam, peso=cairo.FONT_WEIGHT_BOLD):
    ctx.select_font_face(FONTE, cairo.FONT_SLANT_NORMAL, peso); ctx.set_font_size(tam)
    return ctx.text_extents(s)[4]


def nuvem(ctx, x, y, r, c='verde', t=0.0, seed=1, lw=8, alfa=1.0):
    rnd = random.Random(seed)
    bolas = [(rnd.uniform(-1, 1) * r * .8, rnd.uniform(-.5, .5) * r * .6, r * rnd.uniform(.45, .7)) for _ in range(7)]
    for dx, dy, rr in bolas:
        wob = 1 + .05 * math.sin(t * 6 + dx)
        ctx.arc(x + dx, y + dy, rr * wob, 0, 2 * math.pi)
        ctx.new_sub_path()
    set_cor(ctx, (*CONTORNO, alfa)); ctx.set_line_width(lw * 2); ctx.stroke_preserve()
    set_cor(ctx, cor(c, alfa)); ctx.fill()
    # brilho
    ctx.arc(x - r * .3, y - r * .25, r * .18, 0, 2 * math.pi); set_cor(ctx, (1, 1, 1, .35 * alfa)); ctx.fill()


def olhos(ctx, x, y, s, expressao, t):
    piscar = (t % 3.1) < 0.12
    for dx in (-0.16, 0.16):
        ex, ey = x + dx * s, y
        if expressao == 'nojo':
            ctx.move_to(ex - .07 * s, ey - .02 * s); ctx.line_to(ex + .07 * s, ey + .02 * s); preencher(ctx, None, lw=s * .035)
            continue
        if piscar:
            ctx.move_to(ex - .06 * s, ey); ctx.line_to(ex + .06 * s, ey); preencher(ctx, None, lw=s * .03); continue
        rr = .085 * s * (1.25 if expressao == 'surpreso' else 1)
        ctx.arc(ex, ey, rr, 0, 2 * math.pi); preencher(ctx, 'branco', lw=s * .025)
        px = .025 * s * math.sin(t * 1.3)
        ctx.arc(ex + px, ey + .01 * s, rr * .45, 0, 2 * math.pi); set_cor(ctx, CONTORNO); ctx.fill()


def boca(ctx, x, y, s, expressao, t):
    if expressao in ('surpreso', 'falando'):
        a = .05 + (.03 * abs(math.sin(t * 14)) if expressao == 'falando' else .03)
        ctx.save(); ctx.translate(x, y); ctx.scale(1, a / .05); ctx.arc(0, 0, .05 * s, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, '#7A1E3A', lw=s * .025)
    elif expressao == 'nojo':
        ctx.move_to(x - .12 * s, y)
        for i in range(1, 7):
            ctx.line_to(x - .12 * s + i * .04 * s, y + (.025 * s if i % 2 else -.01 * s))
        preencher(ctx, None, lw=s * .028)
    elif expressao in ('triste', 'derrota'):
        ctx.arc(x, y + .07 * s, .09 * s, math.pi * 1.15, math.pi * 1.85); preencher(ctx, None, lw=s * .03)
    elif expressao == 'desdem':
        ctx.move_to(x - .09 * s, y + .01 * s); ctx.curve_to(x - .03 * s, y + .03 * s, x + .05 * s, y - .02 * s, x + .1 * s, y - .04 * s)
        preencher(ctx, None, lw=s * .03)
    else:
        ctx.arc(x, y - .03 * s, .1 * s, math.pi * .15, math.pi * .85); preencher(ctx, None, lw=s * .03)


def boneco(ctx, x, y, s, expressao='feliz', acao=None, t=0.0, cor_corpo='ciano', vira=1, epi=False):
    """Personagem recorrente. (x, y) = pés; s = altura total em px."""
    bob = math.sin(t * 5) * s * .012
    ctx.save(); ctx.translate(x, y + bob); ctx.scale(vira, 1); x0, y0 = 0, 0
    lw = max(6, s * .022)
    # pernas
    for dx in (-.09, .09):
        ctx.move_to(x0 + dx * s, y0 - .3 * s); ctx.line_to(x0 + dx * s * 1.2, y0); preencher(ctx, None, lw=s * .07)
        ctx.move_to(x0 + dx * s, y0 - .3 * s); ctx.line_to(x0 + dx * s * 1.2, y0); preencher(ctx, None, lw=s * .045, stroke=cor('azul'))
    # corpo
    ret_arredondado(ctx, x0 - .17 * s, y0 - .62 * s, .34 * s, .36 * s, .12 * s); preencher(ctx, cor_corpo, lw=lw)
    # braços conforme a ação
    ombro_y = y0 - .55 * s
    if acao == 'tapa_nariz':
        bracos = [((-.16, 0), (-.28, .18)), ((.16, 0), (.05, -.27))]
    elif acao == 'segura_copo':
        bracos = [((-.16, 0), (-.27, .2)), ((.16, 0), (.3, -.05))]
    elif acao == 'aponta':
        bracos = [((-.16, 0), (-.27, .2)), ((.16, 0), (.42, -.12))]
    elif acao == 'comemora':
        bracos = [((-.16, 0), (-.3, -.3 - .04 * math.sin(t * 9))), ((.16, 0), (.3, -.3 - .04 * math.cos(t * 9)))]
    elif acao == 'derrota':
        bracos = [((-.16, 0), (-.2, .26)), ((.16, 0), (.2, .26))]
    else:
        bracos = [((-.16, 0), (-.27, .2 + .03 * math.sin(t * 4))), ((.16, 0), (.27, .2 + .03 * math.cos(t * 4)))]
    for (ax, ay), (bx, by) in bracos:
        ctx.move_to(x0 + ax * s, ombro_y + ay * s); ctx.line_to(x0 + bx * s, ombro_y + by * s); preencher(ctx, None, lw=s * .06)
        ctx.move_to(x0 + ax * s, ombro_y + ay * s); ctx.line_to(x0 + bx * s, ombro_y + by * s); preencher(ctx, None, lw=s * .036, stroke=cor(cor_corpo))
        ctx.arc(x0 + bx * s, ombro_y + by * s, .04 * s, 0, 2 * math.pi); preencher(ctx, 'pele', lw=lw * .8)
    # cabeça
    hy = y0 - .8 * s
    ctx.arc(x0, hy, .2 * s, 0, 2 * math.pi); preencher(ctx, 'pele', lw=lw)
    olhos(ctx, x0, hy - .02 * s, s, expressao, t)
    boca(ctx, x0, hy + .09 * s, s, expressao, t)
    if epi:      # capacete e faixas refletivas do colete
        for dy in (-.5, -.38):
            ctx.rectangle(x0 - .165 * s, y0 + dy * s, .33 * s, .035 * s); preencher(ctx, 'amarelo', lw=0)
        ctx.new_path(); ctx.arc(x0, hy - .09 * s, .2 * s, math.pi, 2 * math.pi); ctx.close_path(); preencher(ctx, 'amarelo', lw=lw)
        ret_arredondado(ctx, x0 - .24 * s, hy - .11 * s, .48 * s, .045 * s, .02 * s); preencher(ctx, 'amarelo', lw=lw * .8)
    if acao == 'tapa_nariz':
        ctx.arc(x0 + .05 * s, hy + .03 * s, .045 * s, 0, 2 * math.pi); preencher(ctx, 'pele', lw=lw * .8)
    if acao == 'segura_copo':
        copo(ctx, x0 + .3 * s, ombro_y - .12 * s, s * .32, nivel=0.25)
    ctx.restore()


def copo(ctx, x, y, s, nivel=0.5, c_liq='verde'):
    """Copinho de café; (x, y) = centro; s = altura."""
    w1, w2, h = s * .62, s * .44, s
    ctx.move_to(x - w1 / 2, y - h / 2); ctx.line_to(x + w1 / 2, y - h / 2); ctx.line_to(x + w2 / 2, y + h / 2); ctx.line_to(x - w2 / 2, y + h / 2); ctx.close_path()
    preencher(ctx, 'branco', lw=max(5, s * .05))
    if nivel > 0:
        top = y + h / 2 - h * nivel * .9
        wt = w2 + (w1 - w2) * (nivel * .9)
        ctx.move_to(x - wt / 2, top); ctx.line_to(x + wt / 2, top); ctx.line_to(x + w2 / 2 - 3, y + h / 2 - 3); ctx.line_to(x - w2 / 2 + 3, y + h / 2 - 3); ctx.close_path()
        set_cor(ctx, cor(c_liq, .85)); ctx.fill()


def terra(ctx, x, y, r, rot=0.0, lw=10):
    ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip_preserve()
    set_cor(ctx, 'oceano'); ctx.fill()
    rnd = random.Random(11)
    for i in range(9):
        cx = ((rnd.uniform(0, 2) + rot) % 2.4 - 1.2) * r * 1.2 + x
        cy = y + rnd.uniform(-.75, .75) * r
        for j in range(5):
            ctx.arc(cx + rnd.uniform(-.25, .25) * r, cy + rnd.uniform(-.15, .15) * r, r * rnd.uniform(.1, .2), 0, 2 * math.pi); ctx.new_sub_path()
        set_cor(ctx, 'terra_verde'); ctx.fill()
    g = cairo.RadialGradient(x - r * .4, y - r * .4, r * .1, x, y, r * 1.1)
    g.add_color_stop_rgba(0, 1, 1, 1, .25); g.add_color_stop_rgba(1, 0, 0, .1, .35)
    ctx.set_source(g); ctx.paint(); ctx.restore()
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, None, lw=lw)


def vaca(ctx, x, y, s, t=0.0, boca_aberta=False, vira=1):
    """(x, y) = pés; s = comprimento do corpo."""
    ctx.save(); ctx.translate(x, y); ctx.scale(vira, 1)
    lw = max(6, s * .025); bob = math.sin(t * 3) * s * .01
    for dx in (-.32, -.18, .18, .32):
        ret_arredondado(ctx, dx * s - .045 * s, -.3 * s, .09 * s, .3 * s, .03 * s); preencher(ctx, 'branco', lw=lw)
    ret_arredondado(ctx, -.45 * s, -.72 * s + bob, .9 * s, .48 * s, .2 * s); preencher(ctx, 'branco', lw=lw)
    rnd = random.Random(3)
    ctx.save(); ret_arredondado(ctx, -.45 * s, -.72 * s + bob, .9 * s, .48 * s, .2 * s); ctx.clip()
    for _ in range(5):
        ctx.arc(rnd.uniform(-.4, .4) * s, rnd.uniform(-.66, -.3) * s + bob, rnd.uniform(.06, .11) * s, 0, 2 * math.pi); set_cor(ctx, CONTORNO); ctx.fill()
    ctx.restore()
    # cabeça
    hx, hy = .5 * s, -.72 * s + bob
    for dx in (-.1, .1):
        ctx.move_to(hx + dx * s, hy - .14 * s); ctx.line_to(hx + dx * s * 1.6, hy - .25 * s); preencher(ctx, None, lw=s * .04, stroke=cor('amarelo'))
    ret_arredondado(ctx, hx - .16 * s, hy - .17 * s, .32 * s, .34 * s, .12 * s); preencher(ctx, 'branco', lw=lw)
    ret_arredondado(ctx, hx - .13 * s, hy + .04 * s, .26 * s, .14 * s, .06 * s); preencher(ctx, 'rosa', lw=lw)
    for dx in (-.06, .06):
        ctx.arc(hx + dx * s, hy - .06 * s, .025 * s, 0, 2 * math.pi); set_cor(ctx, CONTORNO); ctx.fill()
    if boca_aberta:
        ctx.save(); ctx.translate(hx, hy + .2 * s); ctx.scale(1.4, 1); ctx.arc(0, 0, .04 * s, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#7A1E3A', lw=lw * .8)
    ctx.restore()


def predio(ctx, x, y_base, w, h, andares=20, c='cinza'):
    ctx.rectangle(x - w / 2, y_base - h, w, h); preencher(ctx, c, lw=8)
    if andares:
        hf = h / andares
        for i in range(andares):
            for j in range(3):
                ww = w / 3
                ctx.rectangle(x - w / 2 + j * ww + ww * .2, y_base - h + i * hf + hf * .22, ww * .6, hf * .56)
                set_cor(ctx, cor('amarelo') if (i * 3 + j) % 5 == 0 else cor('azul', .55)); ctx.fill()


def cubo_iso(ctx, x, y_base, lado, c='verde', alfa=0.92):
    """Cubo isométrico; o vértice de baixo da frente fica em (x, y_base); lado = largura em px."""
    dx, dy, ev = lado * .5, lado * .29, lado * .58
    top = y_base - 2 * dy - ev
    T0, T1, T2, T3 = (x, top), (x + dx, top + dy), (x, top + 2 * dy), (x - dx, top + dy)
    B1, B2, B3 = (x + dx, top + dy + ev), (x, top + 2 * dy + ev), (x - dx, top + dy + ev)
    base = cor(c)
    for pts, k in (([T3, T2, B2, B3], .78), ([T2, T1, B1, B2], .58), ([T0, T1, T2, T3], 1.0)):
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        preencher(ctx, (base[0] * k, base[1] * k, base[2] * k, alfa), lw=7)
    return top


def seta(ctx, x1, y1, x2, y2, c='amarelo', lw=14):
    ang = math.atan2(y2 - y1, x2 - x1); L = lw * 2.2
    ctx.move_to(x1, y1); ctx.line_to(x2 - L * .6 * math.cos(ang), y2 - L * .6 * math.sin(ang)); preencher(ctx, None, lw=lw + 8)
    ctx.move_to(x1, y1); ctx.line_to(x2 - L * .6 * math.cos(ang), y2 - L * .6 * math.sin(ang)); preencher(ctx, None, lw=lw, stroke=cor(c))
    ctx.move_to(x2, y2)
    ctx.line_to(x2 - L * math.cos(ang - .5), y2 - L * math.sin(ang - .5))
    ctx.line_to(x2 - L * math.cos(ang + .5), y2 - L * math.sin(ang + .5)); ctx.close_path()
    preencher(ctx, c, lw=6)


def chama(ctx, x, y, s, t=0.0):
    for k, (c, f) in enumerate((('vermelho', 1.0), ('laranja', .72), ('amarelo', .45))):
        h = s * f * (1 + .08 * math.sin(t * 13 + k)); w = h * .55
        ctx.move_to(x, y)
        ctx.curve_to(x - w, y - h * .2, x - w * .4, y - h * .7, x + w * .05 * math.sin(t * 9), y - h)
        ctx.curve_to(x + w * .45, y - h * .65, x + w, y - h * .25, x, y)
        preencher(ctx, c, lw=7 if k == 0 else 0)


def raiox_fundo(ctx, w, h, t=0.0):
    g = cairo.RadialGradient(w / 2, h * .45, 50, w / 2, h * .45, h * .8)
    g.add_color_stop_rgb(0, *cor('raiox2')); g.add_color_stop_rgb(1, *cor('raiox1'))
    ctx.set_source(g); ctx.paint()
    # linhas de varredura
    yy = (t * 420) % h
    for k in range(40):
        set_cor(ctx, (0.37, .96, 1, .03)); ctx.rectangle(0, k * h / 40, w, 2); ctx.fill()
    g2 = cairo.LinearGradient(0, yy - 80, 0, yy + 10)
    g2.add_color_stop_rgba(0, .37, .96, 1, 0); g2.add_color_stop_rgba(1, .37, .96, 1, .25)
    ctx.set_source(g2); ctx.rectangle(0, yy - 80, w, 90); ctx.fill()


def caixa_agua(ctx, x, y_base, largura_base, c='#2F7BF5', alfa=1.0):
    """Caixa-d'água de polietileno (tronco de cone) com tampa; proporções da 1000 L (base 1,16 m, topo 1,52 m, altura 0,97 m)."""
    wb = largura_base; wt = wb * 1.52 / 1.16; h = wb * .76 / 1.16; ht = wb * .21 / 1.16
    ctx.move_to(x - wb / 2, y_base); ctx.line_to(x + wb / 2, y_base); ctx.line_to(x + wt / 2, y_base - h); ctx.line_to(x - wt / 2, y_base - h); ctx.close_path()
    preencher(ctx, cor(c, alfa) if isinstance(c, str) else c, lw=max(5, wb * .03))
    for k in (.3, .62):   # frisos
        yy = y_base - h * k; ww = wb + (wt - wb) * k
        ctx.move_to(x - ww / 2 + 4, yy); ctx.line_to(x + ww / 2 - 4, yy); preencher(ctx, None, lw=max(3, wb * .012), stroke=(0.08, 0.07, 0.16, .5 * alfa))
    ctx.save(); ctx.translate(x, y_base - h); ctx.scale(1, ht / (wt * .5)); ctx.arc(0, 0, wt * .5, math.pi, 2 * math.pi); ctx.restore()
    preencher(ctx, cor('#1E5BC6', alfa), lw=max(5, wb * .03))
    return y_base - h - ht
