"""Obra de pilar dentro do rio, em corte. Uma cena que evolui: cada modo mostra uma etapa da ensecadeira."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_back, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
Y_RODAPE = 1200
AGUA, LEITO, CAVA, BASE = 640, 1010, 1110, 1290     # níveis em px
E0, E1 = 260, 820                                   # paredes de aço


def _agua(ctx, x0, x1, topo, fundo_y, t, c='#2F80ED', alfa=.85):
    ctx.move_to(x0, topo + 8 * math.sin(x0 / 60 + t * 2.4))
    x = x0
    while x < x1:
        x = min(x1, x + 16); ctx.line_to(x, topo + 8 * math.sin(x / 60 + t * 2.4))
    ctx.line_to(x1, fundo_y); ctx.line_to(x0, fundo_y); ctx.close_path(); preencher(ctx, cor(c, alfa), lw=0)


def rio(ctx, t, dur, v):
    """Modos: rio, cravar, cavar, selo, bombear, pressao, armar, subir, soltar, pronto."""
    from .cenas import _tela
    m = v.get('modo', 'rio'); k = ease_in_out(clamp(t / max(.8, dur * .75))); rx = m == 'pressao'
    ordem = ['rio', 'cravar', 'cavar', 'selo', 'bombear', 'pressao', 'armar', 'subir', 'soltar', 'pronto']; n = ordem.index(m)
    raiox_fundo(ctx, W, H, t) if rx else fundo(ctx, W, H, '#1C6FB8', '#9ADCFF', t=t, bolinhas=False)
    linha = cor('raiox_linha') if rx else (.08, .07, .16)
    ctx.rectangle(0, LEITO, W, H - LEITO); preencher(ctx, cor('laranja', .12) if rx else '#8A6239', lw=0)
    paredes = 1 <= n <= 8; dentro = {0: AGUA, 1: AGUA, 2: AGUA, 3: AGUA, 4: AGUA + (CAVA - 70 - AGUA) * k, 9: AGUA}.get(n)
    if n == 8:
        dentro = CAVA - 70 + (AGUA - CAVA + 70) * clamp(k * 2)
    cava = CAVA if n > 2 else LEITO + (CAVA - LEITO) * k if n == 2 else None
    if cava and n < 9:
        ctx.rectangle(E0, LEITO - 2, E1 - E0, cava - LEITO + 2); preencher(ctx, cor('raiox1') if rx else '#D9C7A4', lw=0)
        if not rx:
            ctx.rectangle(E0, AGUA, E1 - E0, cava - AGUA); preencher(ctx, '#CFE8F5', lw=0)
    agua = ('raiox_linha', .22) if rx else ('#2F80ED', .85)
    if paredes:
        _agua(ctx, 0, E0, AGUA, LEITO, t, *agua); _agua(ctx, E1, W, AGUA, LEITO, t, *agua)
        if dentro is not None and dentro < CAVA - 75:
            _agua(ctx, E0, E1, dentro, cava or LEITO, t, *agua)
    # estacas de fundação já cravadas no solo
    if n >= 3:
        for x in (400, CX, 680):
            ctx.rectangle(x - 22, CAVA - 90, 44, 270); preencher(ctx, cor('ciano', .3) if rx else '#8D93A8', lw=7, stroke=linha)
        alt = 70 * (k if n == 3 else 1)
        ctx.rectangle(E0 + 10, CAVA - alt, E1 - E0 - 20, alt); preencher(ctx, cor('verde', .4) if rx else '#A5A9B8', lw=7, stroke=linha)
    if v.get('_estacas'):
        for i, x in enumerate((400, CX, 680)):
            y = CAVA - 90 - 520 * (1 - ease_in_out(clamp((t - .15 * i) / max(.6, dur * .6)))); ctx.rectangle(x - 22, y, 44, 270); preencher(ctx, '#8D93A8', lw=7, stroke=linha)
        texto(ctx, 'ESTACAS', CX, 420, 84, 'amarelo', contorno=16)
    if n == 3:
        ctx.rectangle(CX - 24, 420, 48, CAVA - 440 - 20); preencher(ctx, 'amarelo', lw=8)
        ctx.move_to(CX - 90, 380); ctx.line_to(CX + 90, 380); ctx.line_to(CX + 24, 450); ctx.line_to(CX - 24, 450); ctx.close_path(); preencher(ctx, 'amarelo', lw=8)
    if n >= 6:
        ctx.rectangle(350, CAVA - 170, 380, 100); preencher(ctx, '#C7CBD8', lw=9)
        topo = {6: CAVA - 170, 7: CAVA - 170 - (CAVA - 170 - 470) * k}.get(n, 470)
        if n == 6:
            for i in range(7):
                x = 450 + i * 30; h = (CAVA - 170 - 560) * clamp(k * 1.5 - i * .06)
                ctx.move_to(x, CAVA - 170); ctx.line_to(x, CAVA - 170 - h); preencher(ctx, None, lw=9, stroke=cor('#9A4A2A'))
            for j in range(6):
                y = CAVA - 200 - j * 55
                if k > .3 + j * .09:
                    ctx.move_to(440, y); ctx.line_to(640, y); preencher(ctx, None, lw=7, stroke=cor('#C2683C'))
        else:
            ctx.rectangle(440, topo, 200, CAVA - 170 - topo); preencher(ctx, '#D9DCE6', lw=9)
    if n == 9:
        _agua(ctx, 0, W, AGUA, LEITO, t, '#2F80ED', .62)
        ctx.rectangle(-20, 400, W + 40, 74); preencher(ctx, '#B9BED1', lw=9)
        from .cenas_junta import carro
        carro(ctx, -150 + (t * 420) % (W + 300), 400, 230)
    if n == 0:
        _agua(ctx, 0, W, AGUA, LEITO, t)
        for i in range(4):
            x = (i * 300 + t * 170) % (W + 200) - 100; seta(ctx, x, 780 + 60 * (i % 2), x + 110, 780 + 60 * (i % 2), 'branco', lw=9)
        texto(ctx, '?', CX, 480, 200 * pop(t, .4), 'amarelo', contorno=26)
    if paredes:
        sobe = {1: -620 * (1 - ease_out_back(clamp(t / .9), .6)), 8: -760 * clamp((k - .55) / .45)}.get(n, 0)
        for x in (E0, E1):
            ctx.rectangle(x - 20, 540 + sobe, 40, BASE - 540); preencher(ctx, cor('raiox_linha', .3) if rx else '#59607A', lw=9, stroke=linha)
        if 4 <= n <= 8:      # as escoras só saem com a água igual dos dois lados
            for y in (690, 850):
                if n < 8 or k < .5:
                    ctx.rectangle(E0 + 20, y, E1 - E0 - 40, 24); preencher(ctx, cor('raiox_linha', .3) if rx else 'amarelo', lw=7, stroke=linha)
    if n == 4:
        ctx.move_to(700, dentro + 30); ctx.line_to(700, 500); ctx.line_to(960, 500); ctx.line_to(960, 610); preencher(ctx, None, lw=44); ctx.move_to(700, dentro + 30)
        ctx.line_to(700, 500); ctx.line_to(960, 500); ctx.line_to(960, 610); preencher(ctx, None, lw=28, stroke=cor('laranja'))
    if rx:
        for i in range(5):
            y = AGUA + 40 + i * 75; f = (i + 1) * 34 * (1 + .06 * math.sin(t * 6 + i))
            seta(ctx, E0 - 26 - f, y, E0 - 24, y, 'vermelho', lw=14); seta(ctx, E1 + 26 + f, y, E1 + 24, y, 'vermelho', lw=14)
        q = pop(t - .3, .4)
        if q > 0 and not v.get('tela'):
            texto(ctx, v.get('valor', '5 TONELADAS'), CX, 420, 120 * q, 'amarelo', contorno=20); texto(ctx, v.get('rotulo', 'POR METRO QUADRADO, NO FUNDO'), CX, 510, 54, 'branco', contorno=12)
    if n in (6, 7):
        boneco(ctx, 330, CAVA - 70, 190, 'feliz', 'aponta', t, cor_corpo='laranja', epi=True)
    if v.get('rodape'):      # acima da legenda, com folga para acento
        texto(ctx, v['rodape'], CX, Y_RODAPE, 44, 'branco', contorno=10)
    _tela(ctx, {**v, 'rodape': None}, t, y=270, tam=96)
