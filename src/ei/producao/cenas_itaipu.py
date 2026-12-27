"""Itaipu despeja quantas piscinas por segundo (EI-053, F1 caso real).

Compõe componentes.py, mascote.py (Capitão Prancheta) e ritual.py
(abertura com bordão na cena 0, fechamento com veredito e loop na
última). Desenho bespoke só da barragem/vertedouro e da piscina;
números na tela vêm do visual do roteiro (conferidos por fatos).
"""
import math

from . import componentes as C
from . import ritual
from .desenho import clamp, ease_out_cubic, preencher, ret_arredondado, seta, texto
from .mascote import mascote

CX = 540


def _barragem(ctx, t, fluxo=1.0, y=560):
    """Barragem esquemática com calhas do vertedouro e cascata animada."""
    ctx.rectangle(0, y - 170, 1080, 170); preencher(ctx, 'oceano', lw=0)
    for i in range(5):                            # ondinhas do reservatório
        yy = y - 140 + i * 30
        ctx.new_path()
        for j in range(25):
            x = j * 45
            wy = yy + 6 * math.sin(t * 2.6 + j * .8 + i)
            ctx.move_to(x, wy) if j == 0 else ctx.line_to(x, wy)
        preencher(ctx, None, lw=5, stroke=(1, 1, 1, .4))
    ctx.move_to(60, y); ctx.line_to(1020, y)      # crista da barragem
    ctx.line_to(920, y + 430); ctx.line_to(160, y + 430); ctx.close_path()
    preencher(ctx, '#8A93B8', lw=11)
    for i in range(3):                            # calhas do vertedouro
        x = 300 + i * 240
        ctx.move_to(x - 78, y + 26); ctx.line_to(x + 78, y + 26)
        ctx.line_to(x + 52, y + 400); ctx.line_to(x - 52, y + 400)
        ctx.close_path(); preencher(ctx, '#5A6FA8', lw=8)
        if fluxo > 0:                             # cascata descendo a calha
            for j in range(7):
                tt = (t * 1.5 + j / 7 + i * .2) % 1
                yy = y + 50 + tt * 350
                larg = (66 - tt * 22) * fluxo
                ret_arredondado(ctx, x - larg, yy, 2 * larg, 34, 16)
                preencher(ctx, (0.45, 0.85, 1.0, .35 + .55 * fluxo), lw=0)
    ctx.rectangle(0, y + 430, 1080, 1180 - y - 430)   # rio embaixo
    preencher(ctx, 'oceano', lw=0)
    if fluxo > .4:                                # espuma ao pé do vertedouro
        for i in range(9):
            x = 180 + i * 92 + 18 * math.sin(t * 5 + i)
            ctx.arc(x, y + 452 + 10 * math.sin(t * 7 + i * 2), 34 + 10 * math.sin(t * 6 + i),
                    0, 2 * math.pi)
            preencher(ctx, (1, 1, 1, .75), lw=0)


def _piscina(ctx, t, x=CX, y=760, larg=760, fundura=230, rotulo=''):
    """Piscina olímpica esquemática: borda, água e raias."""
    k = ease_out_cubic(clamp(t / .8))
    ret_arredondado(ctx, x - larg / 2, y - fundura / 2, larg, fundura, 30)
    preencher(ctx, 'branco', lw=11)
    ret_arredondado(ctx, x - larg / 2 + 26, y - fundura / 2 + 26,
                    larg - 52, fundura - 52, 22)
    preencher(ctx, 'ciano', lw=0)
    for i in range(1, 6):                         # raias
        yy = y - fundura / 2 + 26 + i * (fundura - 52) / 6
        ctx.move_to(x - larg / 2 + 60, yy)
        ctx.line_to(x - larg / 2 + 60 + (larg - 120) * k, yy)
        preencher(ctx, None, lw=7, stroke=(0.05, 0.25, 0.65, .8))
    if rotulo:
        texto(ctx, rotulo, x, y, 62, 'branco', contorno=14)


def _balde(ctx, x, y, s, t):
    ctx.move_to(x - s / 2, y - s * .42); ctx.line_to(x + s / 2, y - s * .42)
    ctx.line_to(x + s * .38, y + s * .42); ctx.line_to(x - s * .38, y + s * .42)
    ctx.close_path(); preencher(ctx, 'laranja', lw=9)
    ctx.save(); ctx.translate(x, y - s * .42); ctx.scale(1, .2)
    ctx.arc(0, 0, s / 2, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, 'ciano', lw=7)


def itaipu(ctx, t, dur, v):
    m = v.get('modo', 'barragem')
    raiox = m in ('conta',)
    C.cenario(ctx, t, 'raiox' if raiox else 'normal',
              chao=None if raiox else 1180)
    if m == 'abertura':
        _barragem(ctx, t, fluxo=.9, y=820)
        ritual.abertura(ctx, t, titulo=v.get('tela', ''), fundo_cena=False)
        return
    if m == 'fechamento':
        _barragem(ctx, t, fluxo=.7, y=800)
        ritual.fechamento(ctx, t, v.get('texto', 'piscina atrás de piscina'),
                          fundo_cena=False)
        return
    if m == 'barragem':
        _barragem(ctx, t, fluxo=.8)
        _piscina(ctx, t, x=760, y=1080, larg=520, fundura=150)
        mascote(ctx, 215, 1180, 400, t, expressao='aposta')
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('PISCINA ATRÁS DE PISCINA', 'ciano'),
                                 ('SÓ UM FIOZINHO', 'rosa')],
                        pergunta='O VERTEDOURO DESPEJA...?', pausa=False)
        _barragem(ctx, t, fluxo=.6, y=900)
        mascote(ctx, 905, 1180, 320, t, expressao='aposta', vira=-1)
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('PISCINA ATRÁS DE PISCINA', 'ciano'),
                                 ('SÓ UM FIOZINHO', 'rosa')], y=600)
        _barragem(ctx, t, fluxo=.6, y=920)
    elif m == 'vertedouro':
        _barragem(ctx, t, fluxo=1.0)
        mascote(ctx, 215, 1180, 400, t, expressao='neutro')
        texto(ctx, 'ÁGUA QUE NÃO VIRA ENERGIA', CX, 330, 58, 'branco', contorno=13)
    elif m == 'vazao':
        _barragem(ctx, t, fluxo=1.0, y=640)
        mascote(ctx, 905, 1180, 330, t, expressao='espanto', vira=-1)
    elif m == 'cataratas':
        _barragem(ctx, t, fluxo=1.0, y=620)
        for i in range(3):                        # fiozinho das cataratas
            x = 130 + i * 44
            ret_arredondado(ctx, x, 880, 30, 190 + 14 * math.sin(t * 6 + i), 14)
            preencher(ctx, (0.45, 0.85, 1.0, .8), lw=0)
        texto(ctx, 'CATARATAS', 175, 830, 46, 'branco', contorno=11)
        mascote(ctx, 905, 1180, 330, t, expressao='espanto', vira=-1)
    elif m == 'piscina':
        _piscina(ctx, t, y=780, larg=820, fundura=380)
        C.cota(ctx, 150, 930, 540, rotulo='', tam=60)
        mascote(ctx, 215, 1180, 380, t, expressao='neutro')
    elif m == 'piscina_volume':
        _piscina(ctx, t, y=800, larg=820, fundura=340)
        seta(ctx, 960, 660, 960, 940, 'amarelo', lw=13)
        mascote(ctx, 215, 1180, 380, t, expressao='aposta')
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'ciano'), (v['valores'][1], 'laranja')],
                        operador='÷', resultado=v.get('resultado', ''), y=540,
                        nota=v.get('nota', ''))
        mascote(ctx, 925, 1180, 300, t, expressao='aposta', vira=-1)
    elif m == 'payoff':
        for i in range(25):                       # grade de piscinas acendendo
            x = 335 + (i % 5) * 145
            y = 500 + (i // 5) * 118
            acesa = clamp(t * 9 - i * .32)
            ret_arredondado(ctx, x - 62, y - 44, 124, 88, 18)
            preencher(ctx, 'ciano' if acesa > .5 else '#2A2450', lw=7)
            ctx.move_to(x - 44, y); ctx.line_to(x + 44, y)
            preencher(ctx, None, lw=5, stroke=(0.05, 0.25, 0.65, .8))
        mascote(ctx, 215, 1180, 400, t, expressao='espanto')
    elif m == 'cta':
        _barragem(ctx, t, fluxo=.8, y=700)
        mascote(ctx, 215, 1180, 430, t, expressao='veredito')
    elif m == 'calma':
        _barragem(ctx, t, fluxo=.18, y=640)
        C.cartao(ctx, CX, 430, 760, 170, 'NEM TODO DIA', 'amarelo', tam=76, t=t)
        mascote(ctx, 905, 1180, 330, t, expressao='neutro', vira=-1)
    elif m == 'comportas':
        _barragem(ctx, t, fluxo=.45 + .3 * math.sin(t * 1.6), y=640)
        mascote(ctx, 215, 1180, 400, t, expressao='neutro')
        texto(ctx, 'ABRE CONFORME O RIO', CX, 400, 60, 'branco', contorno=13)
    elif m == 'piscina_funda':
        _piscina(ctx, t, x=300, y=760, larg=440, fundura=210, rotulo='MÍNIMA')
        _piscina(ctx, t, x=790, y=800, larg=440, fundura=330, rotulo='MAIS FUNDA')
        mascote(ctx, 215, 1180, 360, t, expressao='neutro')
    elif m == 'callback':
        _piscina(ctx, t, x=680, y=900, larg=620, fundura=260)
        for i in range(3):
            _balde(ctx, 620 + i * 190, 600 + 16 * math.sin(t * 4 + i), 150, t)
        mascote(ctx, 215, 1180, 430, t, expressao='ironia')
    elif m == 'ressalva':
        _barragem(ctx, t, fluxo=.5, y=720)
        C.cartao(ctx, CX, 470, 860, 180, 'CAPACIDADE MÁXIMA', 'amarelo', tam=74, t=t)
        mascote(ctx, 215, 1180, 380, t, expressao='neutro')
    elif m == 'opiniao':
        _piscina(ctx, t, x=700, y=880, larg=640, fundura=280)
        mascote(ctx, 270, 1180, 500, t, expressao='ironia')
        C.cartao(ctx, 720, 560, 560, 200, 'RÉGUA HONESTA', 'verde', tam=70, t=t)
    elif m == 'veredito':
        _barragem(ctx, t, fluxo=.9, y=760)
        C.veredito(ctx, t, v.get('texto', 'PISCINA ATRÁS DE PISCINA'), y=560)
        mascote(ctx, 215, 1180, 400, t, expressao='veredito')
    C.tela(ctx, v, t, y=300)
