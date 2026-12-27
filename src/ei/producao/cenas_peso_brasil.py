"""Quanto pesam todos os brasileiros juntos (EI-056, escala absurda).

Compõe componentes.py, o Capitão Prancheta (mascote.py), o ritual de
abertura/fechamento (ritual.py) e a reação do humor no payoff
(humor.py). Número na tela vem do visual do roteiro; constante aqui é
só proporção de desenho.
"""
import math

from . import componentes as C
from . import humor, ritual
from .desenho import cor, preencher, ret_arredondado, texto
from .mascote import mascote

CX = 540


def _multidao(ctx, t, y=1180, linhas=2):
    """Grade de mascotes pequenos pulando fora de fase: a multidão."""
    for lin in range(linhas):
        for col in range(5):
            x = 150 + col * 195 + (60 if lin % 2 else 0)
            pulo = abs(math.sin(t * 3 + col * 1.3 + lin * 2.1)) * 26
            mascote(ctx, x, y - lin * 150 - pulo, 190, t + col + lin,
                    expressao='espanto' if (col + lin) % 3 == 0 else 'neutro')


def _barragem(ctx, t):
    """Parede de Itaipu esquemática: água represada à esquerda, vertedouro."""
    # água do reservatório com ondinhas
    ctx.rectangle(60, 700, 330, 480)
    preencher(ctx, cor('oceano', .85), lw=8)
    for i in range(3):
        yy = 760 + i * 130 + 12 * math.sin(t * 2.4 + i)
        ctx.move_to(90, yy)
        for x in range(90, 370, 40):
            ctx.line_to(x + 20, yy + 14 * math.sin(t * 3 + x / 60))
        preencher(ctx, None, lw=7, stroke=cor('ciano', .8))
    # parede de concreto em degraus (gravidade aliviada, desenho livre)
    ctx.move_to(390, 1180); ctx.line_to(390, 560); ctx.line_to(560, 560)
    ctx.line_to(640, 820); ctx.line_to(720, 820); ctx.line_to(800, 1180)
    ctx.close_path()
    preencher(ctx, '#9AA3BC', lw=10)
    for y in (700, 880, 1040):                   # juntas de concretagem
        ctx.move_to(398, y); ctx.line_to(760 - (y - 700) * .1, y)
        preencher(ctx, None, lw=5, stroke=(0.1, 0.1, 0.2, .35))
    # jato do vertedouro caindo à direita
    for i in range(4):
        xx = 830 + i * 44
        yy = 820 + ((t * 620 + i * 130) % 330)
        ctx.move_to(xx, yy); ctx.line_to(xx + 16, yy + 74)
        preencher(ctx, None, lw=11, stroke=cor('ciano', .85))


def _nota(ctx, v):
    if v.get('nota'):
        texto(ctx, v['nota'], CX, 1252, 44, 'branco', contorno=10,
              largura_max=940)


def _cartao_valor(ctx, t, v, tam=84):
    if v.get('valor'):
        C.cartao(ctx, CX, 400, 800, 175, v['valor'], 'amarelo', tam=tam, t=t)
    _nota(ctx, v)


def peso_brasil(ctx, t, dur, v):
    m = v.get('modo', 'multidao')
    expr = v.get('expressao', 'neutro')
    if m == 'fechamento':
        ritual.fechamento(ctx, t, v.get('texto', 'QUASE METADE'),
                          cta=v.get('cta', ritual.CTA_PADRAO))
        return
    raiox = m in ('conta', 'comparador')
    C.cenario(ctx, t, 'raiox' if raiox else 'alerta' if m == 'payoff' else 'normal',
              chao=None if raiox or m in ('aposta', 'pausa', 'barra') else 1180)
    if m == 'abertura':
        _multidao(ctx, t, linhas=1)
        ritual.abertura(ctx, t, titulo=v.get('tela', ''), fundo_cena=False)
        return
    if m == 'multidao':
        _multidao(ctx, t)
        mascote(ctx, 905, 1180, 380, t, expressao=expr)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('MAIS', 'verde'), ('MENOS', 'vermelho')],
                        pergunta='MAIS OU MENOS QUE METADE?', pausa=False)
        mascote(ctx, CX, 1180, 380, t, expressao='aposta')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('MAIS', 'verde'), ('MENOS', 'vermelho')], y=560)
        mascote(ctx, 170, 1180, 320, t, expressao='aposta')
    elif m == 'populacao':
        _multidao(ctx, t, linhas=2)
        _cartao_valor(ctx, t, v)
    elif m == 'exemplo':
        # balança de prato com o Capitão em cima: a massa de exemplo
        ctx.move_to(300, 1180); ctx.line_to(CX - 60, 900); ctx.line_to(780, 1180)
        preencher(ctx, None, lw=16, stroke=cor('cinza'))
        ret_arredondado(ctx, 240, 862, 600, 42, 20)
        preencher(ctx, 'vermelho', lw=9)
        mascote(ctx, CX, 862, 360, t, expressao=expr)
        _cartao_valor(ctx, t, v)
    elif m == 'densidade':
        C.corte_transversal(ctx, t, [
            {'rotulo': 'CONCRETO', 'fracao': 1.0, 'cor': '#9AA3BC',
             'hachura': True}], x=110, y=600, largura=400, altura=420)
        mascote(ctx, 905, 1180, 340, t, expressao=expr)
        _cartao_valor(ctx, t, v)
    elif m == 'ressalva':
        _multidao(ctx, t, linhas=1)
        C.cartao(ctx, CX, 520, 860, 185, v.get('texto', 'HIPÓTESE'), 'amarelo',
                 tam=74, t=t)
        mascote(ctx, CX, 1180, 400, t, expressao=expr)
    elif m == 'conta':
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador='×', resultado=v.get('resultado', ''), y=600,
                        nota=v.get('nota', ''))
    elif m == 'payoff':
        _multidao(ctx, t, linhas=1)
        humor.desenhar_reacao(ctx, t, v.get('reacao', 'capacete_cai'),
                              x=CX, y=1180, s=520)
        _cartao_valor(ctx, t, v, tam=80)
    elif m == 'itaipu':
        _barragem(ctx, t)
        _cartao_valor(ctx, t, v, tam=76)
    elif m == 'comparador':
        valores = v.get('valores', ['0', '0'])

        def num(s):
            return float(str(s).replace('.', '').replace(',', '.').split()[0])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'GENTE', 'valor': num(valores[0]), 'texto': valores[0],
             'cor': 'rosa'},
            {'rotulo': 'CONCRETO', 'valor': num(valores[1]), 'texto': valores[1],
             'cor': 'cinza'}], nota=v.get('nota', ''))
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=v.get('amp', 0) * 100, maximo=100,
                      marca=v.get('_marca_amp', 0) * 100,
                      marca_rotulo=v.get('marca_rotulo', ''),
                      rotulo=v.get('valor', ''), titulo=v.get('titulo', ''), y=440)
        mascote(ctx, CX, 1210, 360, t, expressao='espanto')
    elif m in ('callback', 'opiniao'):
        _barragem(ctx, t) if m == 'callback' else _multidao(ctx, t, linhas=1)
        mascote(ctx, 240, 1180, 430, t, expressao=expr)
    elif m == 'veredito':
        _multidao(ctx, t, linhas=1)
        C.veredito(ctx, t, v.get('texto', 'QUASE METADE'), y=620)
        mascote(ctx, 880, 1180, 360, t, expressao='veredito')
    C.tela(ctx, v, t, y=290)
