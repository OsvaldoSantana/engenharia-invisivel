"""Piscina olímpica e baldes (EI-050, F6).

Compõe componentes.py, mascote.py (Capitão Prancheta) e ritual.py
(abertura com bordão e fechamento com veredito/loop). Desenho bespoke
só da piscina e do balde. Número na tela vem do visual do roteiro;
constante aqui é só proporção de desenho.
"""
import math

from . import componentes as C
from . import ritual
from .desenho import cor, preencher, ret_arredondado, seta, texto
from .mascote import mascote

CX = 540


def _piscina(ctx, t, y=820, nivel=1.0):
    """Piscina em perspectiva leve: borda, água com ondas e raias."""
    # borda/deck
    ctx.move_to(90, y + 300); ctx.line_to(990, y + 300)
    ctx.line_to(900, y - 60); ctx.line_to(180, y - 60); ctx.close_path()
    preencher(ctx, '#E8E4D8', lw=10)
    # água (nível sobe com a cena quando nivel < 1 anima o enchimento)
    k = max(.06, min(1.0, nivel))
    topo = y + 270 - 300 * k
    ctx.move_to(150, y + 270); ctx.line_to(930, y + 270)
    ctx.line_to(930 - 55 * k, topo); ctx.line_to(150 + 55 * k, topo)
    ctx.close_path()
    preencher(ctx, '#1E9BD8', lw=9)
    # raias longitudinais em perspectiva
    for i in range(5):
        fx = .12 + i * .19
        x0 = 150 + 780 * fx
        x1 = 205 + 670 * fx
        ctx.move_to(x0, y + 262); ctx.line_to(x1, topo + 8)
        preencher(ctx, None, lw=7, stroke=cor('branco', .65))
    # ondas viajando na superfície
    for i in range(4):
        wx = 240 + i * 190 + 26 * math.sin(t * 2.4 + i * 1.7)
        ctx.arc(wx, topo + 26 + 8 * math.sin(t * 3 + i), 42, math.pi * 1.08,
                math.pi * 1.92)
        preencher(ctx, None, lw=8, stroke=cor('branco', .8))


def _balde(ctx, x, y, s, t, cheio=True):
    """Balde com alça; (x, y) = base, s = altura."""
    bob = 6 * math.sin(t * 3.2 + x * .01)
    ctx.save(); ctx.translate(x, y + bob)
    ctx.move_to(-.42 * s, -s); ctx.line_to(.42 * s, -s)
    ctx.line_to(.32 * s, 0); ctx.line_to(-.32 * s, 0); ctx.close_path()
    preencher(ctx, 'laranja', lw=10)
    if cheio:  # água rente à boca, tremendo
        ctx.save(); ctx.translate(0, -s + 8); ctx.scale(1, .2)
        ctx.arc(0, 0, .4 * s, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, 'ciano', lw=7)
    ctx.arc(0, -s, .44 * s, math.pi * 1.05, math.pi * 1.95)  # alça
    preencher(ctx, None, lw=11, stroke=cor('cinza'))
    ctx.restore()


def _mascote_se(ctx, t, v, x=875, s=350):
    if v.get('mascote'):
        mascote(ctx, x, 1180, s, t, expressao=v['mascote'], vira=-1)


def piscina(ctx, t, dur, v):
    m = v.get('modo', 'contexto')
    if m == 'abertura':
        C.cenario(ctx, t, 'normal', chao=1180)
        _piscina(ctx, t, y=900)
        # hook (visual.tela) desde t=0 + bordão no balão do ritual
        ritual.abertura(ctx, t, titulo=v.get('tela', ''), fundo_cena=False)
        return
    if m == 'fechamento':
        C.cenario(ctx, t, 'normal', chao=1180)
        _piscina(ctx, t, y=920)
        ritual.fechamento(ctx, t, v.get('texto', ''), fundo_cena=False)
        return
    raiox = m in ('conta', 'litros', 'payoff', 'sensibilidade')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal',
              chao=None if raiox or m in ('aposta', 'pausa') else 1180)
    if m == 'aposta':
        C.pausa_binaria(ctx, t, [tuple(o) for o in v.get(
            'opcoes', [['MAIS', 'vermelho'], ['MENOS', 'ciano']])],
            pergunta=v.get('pergunta', ''), pausa=False)
        _mascote_se(ctx, t, v, x=CX, s=380)
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [tuple(o) for o in v.get(
            'opcoes', [['MAIS', 'vermelho'], ['MENOS', 'ciano']])], y=560)
    elif m == 'conta':
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador='×', resultado=v.get('resultado', ''),
                        y=600, nota=v.get('nota', ''))
    elif m == 'veredito':
        _piscina(ctx, t, y=880)
        C.veredito(ctx, t, v.get('texto', ''), y=560)
        _mascote_se(ctx, t, v, x=215, s=400)
    elif m == 'callback':
        # telha do episódio anterior encostada no balde: água de novo
        _piscina(ctx, t, y=900)
        ctx.save(); ctx.translate(300, 700); ctx.rotate(-.18 + .03 * math.sin(t * 2))
        ret_arredondado(ctx, -170, -60, 340, 120, 40)
        preencher(ctx, 'vermelho', lw=10)
        for dx in (-110, 0, 110):
            ctx.arc(dx, 0, 46, math.pi, 2 * math.pi)
            preencher(ctx, None, lw=9, stroke=cor('branco', .7))
        ctx.restore()
        _balde(ctx, 640, 1010, 300, t)
        _mascote_se(ctx, t, v)
    elif m in ('balde', 'ritmo'):
        _piscina(ctx, t, y=920, nivel=.35 + .1 * math.sin(t * 1.6))
        _balde(ctx, 330, 1010, 340, t)
        if m == 'ritmo':  # fila de baldes esperando a vez
            for i in range(3):
                _balde(ctx, 560 + i * 170, 1010, 210 - i * 28, t + i * .4)
        if v.get('valor'):
            C.cartao(ctx, CX, 430, 720, 170, v['valor'], 'amarelo', tam=76, t=t)
        _mascote_se(ctx, t, v)
    elif m == 'cta':
        _piscina(ctx, t, y=900)
        C.cartao(ctx, CX, 520, 820, 190, v.get('texto', ''), 'verde',
                  tam=72, t=t)
        _mascote_se(ctx, t, v, x=215, s=420)
    else:  # contexto, medida, litros, payoff, dias, ressalva, opiniao...
        nivel = .25 + .75 * min(1.0, t / max(dur, .1)) if m == 'dias' else 1.0
        _piscina(ctx, t, y=770, nivel=nivel)
        if m == 'medida':
            C.cota(ctx, 180, 900, 470, rotulo=v.get('valor', ''))
            if v.get('nota'):
                texto(ctx, v['nota'], CX, 620, 54, 'branco', contorno=12,
                      largura_max=900)
        elif v.get('valor'):
            C.cartao(ctx, CX, 430, 860, 180, v['valor'],
                      'vermelho' if m == 'payoff' else 'amarelo',
                      tam=80, t=t)
            if v.get('nota'):
                texto(ctx, v['nota'], CX, 580, 52, 'branco', contorno=11,
                      largura_max=920)
        if m == 'payoff':  # baldes chovendo de leve sobre a piscina
            for i in range(3):
                yy = 640 + ((t * 130 + i * 150) % 260)
                _balde(ctx, 300 + i * 240, yy, 130, t + i)
        _mascote_se(ctx, t, v)
    C.tela(ctx, v, t, y=290)
