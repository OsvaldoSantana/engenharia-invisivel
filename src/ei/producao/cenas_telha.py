"""Telha de barro na chuva (EI-049, montagem passo a passo).

Compõe componentes.py + Capitão Prancheta (mascote.py) + ritual.py
(abertura com bordão na cena 0, fechamento com veredito e eco do bordão
na última). Desenho bespoke só do objeto central: telhado inclinado com
fileiras de telhas sobrepostas, chuva e água escorrendo até a calha.
Número na tela vem do visual do roteiro; constante aqui é só proporção
de desenho.
"""
import math

from . import componentes as C
from . import ritual
from .desenho import cor, preencher, ret_arredondado, seta, texto
from .mascote import mascote

CX = 540
# Água do telhado: cumeeira (topo esquerdo) -> beiral (baixo direito)
CUMEEIRA, BEIRAL = (170, 520), (910, 880)


def _ponto(u, desloc=0):
    x = CUMEEIRA[0] + u * (BEIRAL[0] - CUMEEIRA[0])
    y = CUMEEIRA[1] + u * (BEIRAL[1] - CUMEEIRA[1]) + desloc
    return x, y


def _chuva(ctx, t, n=26, forte=1.0):
    for i in range(n):
        x = 90 + (i * 173) % 920
        y = 300 + ((t * 620 * forte + i * 211) % 620)
        ctx.move_to(x, y); ctx.line_to(x - 16, y + 58)
        preencher(ctx, None, lw=7, stroke=cor('ciano', .75))


def _telhado(ctx, t, fileiras=6, chuva=True, escorre=True, raso=False,
             goteira=False):
    cum, bei = ((170, 700), (910, 880)) if raso else (CUMEEIRA, BEIRAL)
    # parede e interior da casa
    ctx.rectangle(240, 880, 600, 300)
    preencher(ctx, '#5A6078', lw=9)
    ret_arredondado(ctx, 470, 960, 140, 220, 14)
    preencher(ctx, '#C98B4E', lw=8)
    # ripas inclinadas sob as telhas
    ctx.move_to(*cum); ctx.line_to(*bei)
    preencher(ctx, None, lw=20, stroke=cor('#8A5A33'))
    # fileiras de telhas: faixa grossa ao longo da inclinação, cada uma
    # cobrindo a borda da de baixo (escama)
    dx, dy = bei[0] - cum[0], bei[1] - cum[1]
    comp = math.hypot(dx, dy)
    nx, ny = dy / comp, -dx / comp           # normal apontando pra cima
    for f in range(fileiras):
        u0, u1 = f / fileiras, (f + 1.3) / fileiras
        x0, y0 = cum[0] + u0 * dx, cum[1] + u0 * dy
        x1, y1 = cum[0] + u1 * dx, cum[1] + u1 * dy
        esp = 125
        ctx.move_to(x0, y0); ctx.line_to(x1, y1)
        ctx.line_to(x1 + nx * esp, y1 + ny * esp)
        ctx.line_to(x0 + nx * esp, y0 + ny * esp); ctx.close_path()
        preencher(ctx, '#C65A3A' if f % 2 else '#D96F45', lw=7)
        for k in range(1, 4):                # canais descendo a inclinação
            fr = k / 4
            ctx.move_to(x0 + nx * esp * fr, y0 + ny * esp * fr)
            ctx.line_to(x1 + nx * esp * fr, y1 + ny * esp * fr)
            preencher(ctx, None, lw=5, stroke=cor('#8F3B22', .8))
    # calha no beiral
    ret_arredondado(ctx, bei[0] - 30, bei[1] + 16, 120, 42, 18)
    preencher(ctx, 'cinza', lw=8)
    if chuva:
        _chuva(ctx, t)
    if escorre:                              # água descendo por cima
        for k in range(4):
            u = ((t * .45 + k / 4) % 1)
            x = cum[0] + u * (bei[0] - cum[0]); y = cum[1] + u * (bei[1] - cum[1])
            ctx.arc(x, y - 118, 16, 0, 2 * math.pi)
            preencher(ctx, 'ciano', lw=5)
    if goteira:                              # água voltando pela fresta
        pulso = 1 + .12 * math.sin(t * 6)
        seta(ctx, 700, 900, 560, 790, 'vermelho', lw=int(18 * pulso))
        tt = (t * .8) % 1
        ctx.arc(540, 900 + tt * 180, 14, 0, 2 * math.pi)
        preencher(ctx, 'ciano', lw=5)


def _num(s):
    return float(str(s).replace('.', '').replace(',', '.').split()[0])


def telha(ctx, t, dur, v):
    m = v.get('modo', 'abertura')
    raiox = m in ('conta', 'comparador', 'sobreposicao')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal',
              chao=None if raiox or m in ('barra', 'aposta', 'pausa') else 1180)
    if m == 'abertura':                      # ritual: hook desde t=0 + bordão
        _telhado(ctx, t)
        ritual.abertura(ctx, t, titulo=v.get('tela', 'TELHA NÃO VAZA?'),
                        fundo_cena=False)
        return
    if m == 'fechamento':                    # veredito + eco do bordão (loop)
        _telhado(ctx, t)
        ritual.fechamento(ctx, t, v.get('texto', 'ESCORRE POR CIMA'),
                          fundo_cena=False)
        return
    if m == 'aposta':
        C.pausa_binaria(ctx, t, [('ATRAVESSA', 'vermelho'),
                                 ('ESCORRE POR CIMA', 'ciano')],
                        pergunta='A ÁGUA FAZ O QUÊ?', pausa=False)
        mascote(ctx, 215, 1180, 360, t, expressao='aposta')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('ATRAVESSA', 'vermelho'),
                                 ('ESCORRE POR CIMA', 'ciano')], y=560)
        mascote(ctx, 215, 1180, 360, t, expressao='aposta')
    elif m in ('montagem', 'fileiras', 'chuva', 'area', 'inclinacao',
               'callback', 'opiniao', 'ressalva', 'resumo'):
        _telhado(ctx, t, chuva=m in ('chuva', 'area', 'resumo'),
                 fileiras=3 if m == 'montagem' else 6)
        expr = {'opiniao': 'ironia', 'callback': 'ironia',
                'resumo': 'veredito'}.get(m, 'neutro')
        mascote(ctx, 215, 1180, 400, t, expressao=expr)
        rotulo = v.get('valor') or {'callback': 'DE NOVO?!',
                                    'opiniao': 'EU ACHO:',
                                    'ressalva': 'TELHA QUEBRADA VAZA',
                                    'fileiras': 'DO BEIRAL PRA CUMEEIRA',
                                    'montagem': 'RIPAS INCLINADAS'}.get(m, '')
        if rotulo:
            C.cartao(ctx, 660, 410, 640, 165, rotulo, 'amarelo', tam=68, t=t)
        if m == 'inclinacao':
            C.cota(ctx, 170, 910, 1245, rotulo='')
    elif m == 'sobreposicao':                # zoom: escama de telhas
        for f in range(4):
            x, y = 300 + f * 90, 470 + f * 130
            ctx.move_to(x, y); ctx.line_to(x + 430, y + 110)
            ctx.line_to(x + 430, y + 190); ctx.line_to(x, y + 80)
            ctx.close_path()
            preencher(ctx, '#C65A3A' if f % 2 else '#D96F45', lw=9)
        pulso = 1 + .1 * math.sin(t * 6)
        seta(ctx, 380, 430, 760, 900, 'ciano', lw=int(20 * pulso))
        texto(ctx, 'POR CIMA, COMO ESCAMA', CX, 380, 62, 'branco',
              contorno=13, largura_max=940)
        mascote(ctx, 215, 1180, 360, t, expressao='neutro')
    elif m == 'conta':
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador=v.get('operador', '×'),
                        resultado=v.get('resultado', ''), y=560,
                        nota=v.get('nota', ''))
        mascote(ctx, 215, 1180, 360, t, expressao='neutro')
    elif m == 'barra':                       # payoff: reação de espanto
        C.barra_carga(ctx, t, valor=v.get('amp', 0) * 100, maximo=100,
                      marca=v.get('_marca_amp', 0) * 100,
                      marca_rotulo=v.get('marca_rotulo', ''),
                      rotulo=v.get('valor', ''), titulo=v.get('titulo', ''),
                      y=440)
        mascote(ctx, CX, 1210, 380, t, expressao='espanto')
    elif m == 'comparador':
        valores = v.get('valores', ['0', '0'])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'POR METRO QUADRADO', 'valor': _num(valores[0]),
             'texto': valores[0], 'cor': 'ciano'},
            {'rotulo': 'TELHADO INTEIRO', 'valor': _num(valores[1]),
             'texto': valores[1], 'cor': 'vermelho'}],
            nota=v.get('nota', ''), escala='raiz')
    elif m == 'capilaridade':
        _telhado(ctx, t, raso=True, goteira=True, escorre=False)
        C.cartao(ctx, 660, 410, 640, 165, 'CAIMENTO FRACO: VOLTA',
                 'vermelho', tam=64, t=t)
        mascote(ctx, 215, 1180, 400, t, expressao='espanto')
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'ESCORRE POR CIMA'))
        mascote(ctx, 215, 1180, 400, t, expressao='veredito')
    else:
        _telhado(ctx, t)
        mascote(ctx, 215, 1180, 400, t, expressao='neutro')
    C.tela(ctx, v, t, y=290)
