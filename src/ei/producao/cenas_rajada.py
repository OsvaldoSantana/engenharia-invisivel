"""Caixa d'água e rajada de vento (EI-039, F1). Só componentes.py + torre bespoke mínima."""
import math

from . import componentes as C

CX = 540


def _cor(ctx, hexs, a=1.0):
    h = hexs.lstrip('#')
    ctx.set_source_rgba(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)), a)


def _torre(ctx, t, vento=0.0, nivel=.8, rotulo=''):
    balanco = vento * 14 * math.sin(t * 2.6)
    # treliça
    _cor(ctx, '#9AA3B8'); ctx.set_line_width(20); ctx.set_line_cap(1)
    for x0, x1 in ((400, 470), (680, 610)):
        ctx.move_to(x0, 1180); ctx.line_to(x1 + balanco, 620)
    for i in range(5):
        y0, y1 = 1180 - i * 112, 1180 - (i + 1) * 112
        xa = 400 + (70 * (1180 - y0) / 560); xb = 680 - (70 * (1180 - y0) / 560)
        xc = 400 + (70 * (1180 - y1) / 560); xd = 680 - (70 * (1180 - y1) / 560)
        ctx.move_to(xa, y0); ctx.line_to(xd + balanco * (1180 - y1) / 560, y1)
        ctx.move_to(xb, y0); ctx.line_to(xc + balanco * (1180 - y1) / 560, y1)
    ctx.stroke()
    # caixa cilíndrica com nível de água
    x, y, w, h = CX - 230 + balanco, 330, 460, 290
    ctx.rectangle(x, y, w, h)
    _cor(ctx, '#E8EEF7'); ctx.fill_preserve()
    _cor(ctx, '#0B1030'); ctx.set_line_width(11); ctx.stroke()
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    ctx.rectangle(x, y + h * (1 - nivel) + 8 * math.sin(t * 3), w, h)
    _cor(ctx, '#1E7FD9', .9); ctx.fill(); ctx.restore()
    ctx.save(); ctx.translate(CX + balanco, y); ctx.scale(1, .2)
    ctx.arc(0, 0, 230, 0, 2 * math.pi); ctx.restore()
    _cor(ctx, '#C7D2E4'); ctx.fill_preserve()
    _cor(ctx, '#0B1030'); ctx.set_line_width(10); ctx.stroke()
    if vento:  # rajadas correndo
        _cor(ctx, '#BFE6FF', .85); ctx.set_line_width(13)
        for i in range(5):
            yy = 400 + i * 150
            xx = (t * 700 + i * 260) % 1300 - 260
            ctx.move_to(xx, yy); ctx.line_to(xx + 190, yy)
            ctx.line_to(xx + 150, yy - 26)
        ctx.stroke()
    if rotulo:
        C.cartao(ctx, CX, 1080, 760, 150, rotulo, 'amarelo', tam=62, t=t)


def rajada(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    raiox = m in ('corte', 'conta', 'comparador', 'barra')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal', chao=None if raiox else 1180)
    if m == 'gancho':
        _torre(ctx, t, vento=1.0)
        C.personagem(ctx, 150, 1180, 330, t, expressao='surpreso')
    elif m == 'contexto':
        _torre(ctx, t, vento=.7)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('VENTO', 'ciano'), ('ÁGUA', 'rosa')],
                        pergunta='QUEM GANHA NO TOMBAMENTO?', pausa=False)
        C.personagem(ctx, CX, 1180, 400, t, expressao='surpreso')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('VENTO', 'ciano'), ('ÁGUA', 'rosa')], y=560)
    elif m == 'vento':
        _torre(ctx, t, vento=1.0, nivel=v.get('_nivel', .8))
        C.cartao(ctx, CX, 250, 800, 150, v.get('texto', ''), 'ciano', tam=72, t=t)
    elif m == 'corte':
        C.corte_transversal(ctx, t, [
            {'rotulo': 'rajada empurra', 'fracao': .34, 'cor': 'ciano'},
            {'rotulo': 'água pesa', 'fracao': .33, 'cor': '#1E7FD9'},
            {'rotulo': 'torre e ligações', 'fracao': .33, 'cor': 'cinza', 'hachura': True}],
            titulo='O RAIO-X DA RAJADA')
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'ciano'), (v['valores'][1], 'verde')],
                        operador=v.get('operador', '='), resultado=v.get('resultado', ''),
                        y=600, nota=v.get('nota', ''))
    elif m == 'comparador':
        C.comparador_escala(ctx, t, [
            {'rotulo': 'VENTO', 'valor': 21, 'texto': v['valores'][0], 'cor': 'vermelho'},
            {'rotulo': 'PESO DA ÁGUA', 'valor': 100, 'texto': v['valores'][1], 'cor': 'verde'}],
            nota='momentos do exemplo, mesma escala')
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=21, maximo=100, marca=100, marca_rotulo='MOMENTO DO PESO = 100%',
                      rotulo=v.get('valor', ''), titulo='TOMBAMENTO COM A CAIXA CHEIA', y=440)
        C.personagem(ctx, CX, 1210, 330, t, expressao='surpreso')
    elif m == 'ligacao':
        _torre(ctx, t, vento=.5, rotulo='LIGAÇÃO IMPORTA')
    elif m == 'defesa':
        _torre(ctx, t, vento=.25, rotulo='INSPEÇÃO E ANCORAGEM')
        C.personagem(ctx, 920, 1180, 330, t, expressao='feliz', epi=True, vira=-1)
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'RAJADA'))
    elif m == 'ressalva':
        _torre(ctx, t, vento=.4)
        C.cartao(ctx, CX, 250, 840, 160, 'EXEMPLO NÃO É LAUDO', 'amarelo', tam=62, t=t)
    C.tela(ctx, v, t, y=290)
