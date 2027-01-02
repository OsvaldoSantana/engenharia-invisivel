"""E se todo mundo ligasse o chuveiro junto (EI-044, escala absurda).

Compõe componentes.py; desenho bespoke só do objeto central (chuveiro,
grade de casas e torre de transmissão esquemática). Número na tela vem
do visual do roteiro; constante aqui é só proporção de desenho.
"""
import math

from . import componentes as C
from .desenho import cor, preencher, ret_arredondado, seta, texto

CX = 540


def _chuveiro(ctx, t, x=330, y=520, s=1.0, agua=True):
    ctx.move_to(x - 160 * s, y - 220 * s); ctx.line_to(x - 160 * s, y - 60 * s)
    ctx.line_to(x, y - 60 * s)
    preencher(ctx, None, lw=int(30 * s), stroke=cor('cinza'))
    ctx.move_to(x - 130 * s, y); ctx.line_to(x + 130 * s, y)
    ctx.line_to(x + 86 * s, y - 78 * s); ctx.line_to(x - 86 * s, y - 78 * s)
    ctx.close_path(); preencher(ctx, '#D8DEEC', lw=10)
    if agua:
        for i in range(7):
            xx = x + (i - 3) * 34 * s
            for k in range(3):
                yy = y + 40 + ((t * 520 + k * 150 + i * 37) % 430) * s
                ctx.move_to(xx, yy); ctx.line_to(xx, yy + 52 * s)
                preencher(ctx, None, lw=int(11 * s), stroke=cor('ciano', .85))


def _casas(ctx, t, acesas=1.0):
    for lin in range(3):
        for col in range(4):
            x, y = 190 + col * 235, 560 + lin * 215
            acesa = (lin * 4 + col) / 12 < acesas
            ctx.move_to(x - 86, y); ctx.line_to(x, y - 92); ctx.line_to(x + 86, y)
            ctx.close_path(); preencher(ctx, 'vermelho' if acesa else '#5A6078', lw=8)
            ret_arredondado(ctx, x - 66, y, 132, 104, 10)
            preencher(ctx, '#D8DEEC' if acesa else '#3A4060', lw=8)
            ret_arredondado(ctx, x - 26, y + 26, 52, 52, 8)
            preencher(ctx, 'amarelo' if acesa else '#2A2450', lw=6)
            if acesa:                            # vapor do banho subindo
                tt = (t * .6 + (lin * 4 + col) / 12) % 1
                ctx.arc(x + 40, y - 110 - tt * 90, 18 + 22 * tt, 0, 2 * math.pi)
                preencher(ctx, (1, 1, 1, .35 * (1 - tt)), lw=0)


def _torre(ctx, t):
    for dx in (-150, 150):
        ctx.move_to(CX + dx, 1180); ctx.line_to(CX + dx * .28, 470)
        preencher(ctx, None, lw=20, stroke=cor('cinza'))
    for y, w in ((560, 330), (760, 250), (960, 180)):
        ctx.move_to(CX - w, y); ctx.line_to(CX + w, y)
        preencher(ctx, None, lw=16, stroke=cor('cinza'))
    for i, dx in enumerate((-330, 0, 330)):       # raios de energia nos cabos
        xx = CX + dx + 26 * math.sin(t * 9 + i * 2)
        ctx.move_to(xx, 500); ctx.line_to(xx - 34, 620); ctx.line_to(xx + 6, 620)
        ctx.line_to(xx - 30, 750)
        preencher(ctx, None, lw=15, stroke=cor('amarelo'))


def chuveirao(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    raiox = m in ('conta', 'comparador')
    C.cenario(ctx, t, 'alerta' if m in ('gancho', 'todos') else 'raiox' if raiox else 'normal',
              chao=None if raiox or m in ('barra', 'aposta', 'pausa') else 1180)
    if m == 'gancho':
        _casas(ctx, t, acesas=1.0)
        _chuveiro(ctx, t, x=895, y=565, s=.75)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('AGUENTA', 'verde'), ('NÃO AGUENTA', 'vermelho')],
                        pergunta='A REDE DO PAÍS AGUENTA?', pausa=False)
        C.personagem(ctx, CX, 1180, 400, t, expressao='surpreso')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('AGUENTA', 'verde'), ('NÃO AGUENTA', 'vermelho')], y=560)
    elif m == 'chuveiro':
        _chuveiro(ctx, t, x=400, y=560, s=1.25)
        C.personagem(ctx, 830, 1180, 400, t, expressao='feliz')
        if v.get('valor'):
            C.cartao(ctx, CX, 400, 640, 170, v['valor'], 'amarelo', tam=88, t=t)
    elif m in ('casas', 'metade', 'todos'):
        _casas(ctx, t, acesas=.5 if m == 'metade' else 1.0)
        if v.get('valor'):
            C.cartao(ctx, CX, 400, 760, 170, v['valor'], 'amarelo', tam=80, t=t)
    elif m == 'conta':
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador='×', resultado=v.get('resultado', ''), y=600,
                        nota=v.get('nota', ''))
    elif m == 'comparador':
        valores = v.get('valores', ['0', '0'])
        def num(s):
            return float(str(s).replace('.', '').replace(',', '.').split()[0])
        # Unidade comprida igual nas duas barras ('199 MILHÕES DE kW') faz um
        # texto passar por cima do outro: ela sai do topo e abre a nota.
        textos, nota = list(valores), v.get('nota', '')
        unidades = [str(x).partition(' ')[2] for x in valores]
        if unidades[0] and unidades[0] == unidades[1]:
            textos = [str(x).split()[0] for x in valores]
            nota = ' · '.join(x for x in ('em ' + unidades[0].replace('MILHÕES DE', 'milhões de'), nota) if x)
        C.comparador_escala(ctx, t, [
            {'rotulo': 'CHUVEIROS', 'valor': num(valores[0]), 'texto': textos[0], 'cor': 'vermelho'},
            {'rotulo': 'CAPACIDADE', 'valor': num(valores[1]), 'texto': textos[1], 'cor': 'verde'}],
            nota=nota)
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=v.get('amp', 0) * 100, maximo=100,
                      marca=v.get('_marca_amp', 0) * 100,
                      marca_rotulo=v.get('marca_rotulo', ''),
                      rotulo=v.get('valor', ''), titulo=v.get('titulo', ''), y=440)
        C.personagem(ctx, CX, 1210, 320, t, expressao='surpreso')
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'QUASE TUDO'))
    elif m == 'ressalva':
        _torre(ctx, t)
        C.cartao(ctx, CX, 400, 820, 170, v.get('texto', 'HIPÓTESE EXTREMA'), 'amarelo', tam=76, t=t)
    elif m == 'resumo':
        _casas(ctx, t, acesas=.5)
        C.personagem(ctx, 920, 1180, 340, t, expressao='feliz')
    C.tela(ctx, v, t, y=290)
