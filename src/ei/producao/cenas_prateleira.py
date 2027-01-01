"""Prateleira de livros na parede (EI-042, Isso aguenta?).

Compõe componentes.py; desenho bespoke só do objeto central (parede,
prateleira, livros e mão francesa em vista lateral). Número na tela vem
do visual do roteiro; constante aqui é só proporção de desenho.
"""
import math

from . import componentes as C
from .desenho import cor, preencher, ret_arredondado, seta, texto

CX = 540
CORES_LIVRO = ['vermelho', 'ciano', 'amarelo', 'verde', 'rosa', 'laranja']


def _parede(ctx, x=210, rachada=False):
    ctx.rectangle(x - 110, 360, 110, 820)
    preencher(ctx, '#5A6078', lw=9)
    for y in range(460, 1180, 120):
        ctx.move_to(x - 110, y); ctx.line_to(x, y)
        preencher(ctx, None, lw=5, stroke=cor('cinza', .55))
    if rachada:
        ctx.move_to(x - 18, 600)
        for dx, dy in ((-38, 54), (30, 62), (-42, 58), (26, 70)):
            ctx.rel_line_to(dx, dy)
        preencher(ctx, None, lw=8, stroke=cor('vermelho'))


def _prateleira(ctx, t, flecha=0.0, livros=9, mao=True, setas=False):
    """Vista lateral: parede à esquerda, tábua saindo pra direita, livros em cima."""
    _parede(ctx, rachada=flecha > .6)
    y = 760 + flecha * 26 * (1 + .15 * math.sin(t * 7))
    ctx.save(); ctx.translate(210, y); ctx.rotate(flecha * .045)
    ret_arredondado(ctx, 0, -26, 660, 52, 18)
    preencher(ctx, '#C98B4E', lw=10)
    for i in range(livros):                      # livros em pé sobre a tábua
        x = 36 + i * 66
        h = 210 + (i % 3) * 34
        ret_arredondado(ctx, x, -26 - h, 54, h, 10)
        preencher(ctx, CORES_LIVRO[i % len(CORES_LIVRO)], lw=8)
        ctx.move_to(x + 12, -26 - h + 34); ctx.line_to(x + 42, -26 - h + 34)
        preencher(ctx, None, lw=6, stroke=cor('branco', .75))
    if mao:                                      # mão francesa: vertical + diagonal
        ret_arredondado(ctx, 6, 26, 44, 300, 14)
        preencher(ctx, 'cinza', lw=9)
        ctx.move_to(50, 300); ctx.line_to(470, 40)
        preencher(ctx, None, lw=34, stroke=cor('cinza'))
        ctx.move_to(50, 300); ctx.line_to(470, 40)
        preencher(ctx, None, lw=9, stroke=cor('#14102A'))
        for py in (86, 262):                     # parafusos de cima e de baixo
            ctx.arc(28, py, 24, 0, 2 * math.pi)
            preencher(ctx, 'amarelo', lw=8)
    ctx.restore()
    if setas:                                    # peso no centro + arrancamento no topo
        pulso = 1 + .12 * math.sin(t * 6)
        seta(ctx, 915, 540, 915, 715, 'vermelho', lw=int(22 * pulso))
        seta(ctx, 265, 846, 500, 846, 'vermelho', lw=int(20 * pulso))
        seta(ctx, 300, 1022, 150, 1022, 'verde', lw=16)
    return y


def _num(s):
    return float(str(s).replace('.', '').replace(',', '.').split()[0])


def prateleira(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    raiox = m in ('corte', 'conta', 'comparador', 'braco')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal',
              chao=None if raiox or m in ('barra', 'aposta', 'pausa') else 1180)
    if m == 'gancho':
        _prateleira(ctx, t, flecha=.85)
        C.personagem(ctx, 920, 1180, 360, t, expressao='surpreso')
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('DE CIMA', 'vermelho'), ('DE BAIXO', 'ciano')],
                        pergunta='QUEM É PUXADO PRA FORA?', pausa=False)
        C.personagem(ctx, CX, 1180, 400, t, expressao='surpreso')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('DE CIMA', 'vermelho'), ('DE BAIXO', 'ciano')], y=560)
    elif m in ('livros', 'peso', 'resumo'):
        _prateleira(ctx, t, flecha=.25 if m == 'peso' else 0)
        if v.get('valor'):
            C.cartao(ctx, CX, 430, 560, 170, v['valor'], 'amarelo', tam=84, t=t)
    elif m == 'corte':
        _prateleira(ctx, t, setas=True)
        texto(ctx, 'PESO LONGE DA PAREDE', CX, 430, 62, 'branco', contorno=13)
    elif m == 'braco':
        _prateleira(ctx, t)
        fim = 375 if '12,5' in v.get('valor', '') else 540  # centro do peso = meia profundidade
        C.cota(ctx, 210, fim, 1245, rotulo=v.get('valor', ''))
    elif m == 'conta':
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador='×', resultado=v.get('resultado', ''), y=600,
                        nota=v.get('nota', ''))
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=v.get('amp', 0) * 100, maximo=100,
                      marca=v.get('_marca_amp', 0) * 100,
                      marca_rotulo=v.get('marca_rotulo', ''),
                      rotulo=v.get('valor', ''), titulo=v.get('titulo', ''), y=440)
        C.personagem(ctx, CX, 1210, 320, t, expressao='surpreso')
    elif m == 'comparador':
        valores = v.get('valores', ['0', '0'])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'TIJOLO OCO', 'valor': _num(valores[0]), 'texto': valores[0], 'cor': 'vermelho'},
            {'rotulo': 'CONCRETO', 'valor': _num(valores[1]), 'texto': valores[1], 'cor': 'verde'}],
            nota=v.get('nota', ''))
    elif m == 'ponta':
        _prateleira(ctx, t, flecha=.7)
        seta(ctx, 830, 520, 830, 700, 'vermelho', lw=22)
        if v.get('valor'):
            C.cartao(ctx, CX, 430, 620, 170, v['valor'], 'vermelho', tam=80, t=t)
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'O DE CIMA'))
    elif m == 'ressalva':
        _prateleira(ctx, t, flecha=.3)
        C.cartao(ctx, CX, 430, 800, 170, 'DEPENDE DA PAREDE', 'amarelo', tam=68, t=t)
    C.tela(ctx, v, t, y=290)
