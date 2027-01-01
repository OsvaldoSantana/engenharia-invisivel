"""Suporte da condensadora do split na parede (EI-043, montagem passo a passo).

Compõe componentes.py; desenho bespoke só do objeto central (parede,
suportes em L e condensadora em vista lateral). Passos esquemáticos do
serviço do técnico, sem ensinar a executar. Número na tela vem do visual.
"""
import math

from . import componentes as C
from .desenho import cor, preencher, ret_arredondado, seta, texto

CX = 540


def _parede(ctx, x=230):
    ctx.rectangle(x - 120, 340, 120, 840)
    preencher(ctx, '#5A6078', lw=9)
    for y in range(450, 1180, 122):
        ctx.move_to(x - 120, y); ctx.line_to(x, y)
        preencher(ctx, None, lw=5, stroke=cor('cinza', .55))


def _suporte(ctx, t, caixa=True, setas=False, sobe=0.0):
    """Vista lateral: parede à esquerda, suporte em L, condensadora em cima."""
    _parede(ctx)
    vibra = 3 * math.sin(t * 18) if caixa and not sobe else 0
    # suporte: placa vertical na parede + braço horizontal + diagonal
    ret_arredondado(ctx, 230, 640, 46, 380, 14)
    preencher(ctx, 'cinza', lw=9)
    ret_arredondado(ctx, 230, 640 + 300, 560, 44, 14)
    preencher(ctx, 'cinza', lw=9)
    ctx.move_to(276, 660); ctx.line_to(700, 940)
    preencher(ctx, None, lw=30, stroke=cor('cinza'))
    ctx.move_to(276, 660); ctx.line_to(700, 940)
    preencher(ctx, None, lw=8, stroke=cor('#14102A'))
    for py in (700, 940):                        # parafusos de cima e de baixo
        ctx.arc(253, py, 25, 0, 2 * math.pi)
        preencher(ctx, 'amarelo', lw=8)
    if caixa:                                    # condensadora sobre os braços
        y = 940 - 430 - sobe * 260 + vibra
        ret_arredondado(ctx, 300, y, 560, 430, 36)
        preencher(ctx, '#D8DEEC', lw=11)
        ctx.arc(580, y + 215, 150, 0, 2 * math.pi)   # grade do ventilador
        preencher(ctx, '#8FA3C8', lw=9)
        for k in range(3):                       # hélice girando
            a = t * 7 + k * 2.1
            ctx.move_to(580, y + 215)
            ctx.line_to(580 + 128 * math.cos(a), y + 215 + 128 * math.sin(a))
            preencher(ctx, None, lw=26, stroke=cor('#3A4A6B'))
        ctx.arc(580, y + 215, 34, 0, 2 * math.pi)
        preencher(ctx, 'cinza', lw=8)
        for px in (360, 800):                    # pés com coxim
            ret_arredondado(ctx, px - 34, 940 - 26 - sobe * 260, 68, 28, 10)
            preencher(ctx, '#14102A', lw=6)
    if setas:                                    # peso longe da parede + tração no topo
        pulso = 1 + .12 * math.sin(t * 6)
        seta(ctx, 580, 380, 580, 500, 'vermelho', lw=int(20 * pulso))
        seta(ctx, 330, 700, 520, 700, 'vermelho', lw=int(18 * pulso))
        seta(ctx, 330, 940, 180, 940, 'verde', lw=16)
    return 940


def suporte(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    raiox = m in ('corte', 'conta', 'braco')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal',
              chao=None if raiox or m in ('barra', 'aposta', 'pausa') else 1180)
    if m == 'gancho':
        _suporte(ctx, t)
        C.personagem(ctx, 150, 1180, 340, t, expressao='surpreso', epi=True)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('PRA FORA', 'vermelho'), ('PRA DENTRO', 'ciano')],
                        pergunta='O PARAFUSO DE CIMA É PUXADO?', pausa=False)
        C.personagem(ctx, CX, 1180, 400, t, expressao='surpreso', epi=True)
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('PRA FORA', 'vermelho'), ('PRA DENTRO', 'ciano')], y=560)
    elif m.startswith('passo'):
        etapa = {'passo_local': 0, 'passo_marca': 1, 'passo_fixa': 2,
                 'passo_apoia': 3, 'passo_liga': 4, 'passo_testa': 5}.get(m, 0)
        _suporte(ctx, t, caixa=etapa >= 3, sobe=.55 if etapa == 3 else 0.0)
        if etapa == 1:                           # nível sobre o suporte
            ret_arredondado(ctx, 330, 560, 420, 54, 24)
            preencher(ctx, 'verde', lw=9)
            ctx.arc(540 + 60 * math.sin(t * 2.4), 587, 20, 0, 2 * math.pi)
            preencher(ctx, 'amarelo', lw=6)
        if etapa == 4:                           # tubulação e cabos esquemáticos
            for dy, c in ((0, 'laranja'), (52, 'ciano'), (104, 'rosa')):
                ctx.move_to(860, 620 + dy)
                ctx.curve_to(960, 700 + dy, 900, 900 + dy, 990, 1010 + dy)
                preencher(ctx, None, lw=16, stroke=cor(c))
        if etapa == 5:                           # vento saindo da condensadora
            for i in range(3):
                xx = 900 + ((t * 260 + i * 90) % 150)
                seta(ctx, xx, 620 + i * 130, xx + 90, 620 + i * 130, 'ciano', lw=14)
        C.personagem(ctx, 150, 1180, 340, t, expressao='feliz', acao='aponta', epi=True)
        if v.get('valor'):
            C.cartao(ctx, CX, 430, 760, 160, v['valor'], 'ciano', tam=72, t=t)
    elif m in ('peso', 'resumo'):
        _suporte(ctx, t)
        if v.get('valor'):
            C.cartao(ctx, CX, 400, 620, 170, v['valor'], 'amarelo', tam=84, t=t)
    elif m == 'corte':
        _suporte(ctx, t, setas=True)
        texto(ctx, 'O PESO MORA LONGE DA PAREDE', CX, 300, 56, 'branco', contorno=12) if not v.get('tela') else None
    elif m == 'braco':
        _suporte(ctx, t)
        # a folga fica à esquerda da caixa: 36 cm é a caixa; 28 cm vai da parede ao centro dela
        ini, fim = (230, 580) if '28' in v.get('valor', '') else (300, 860)
        C.cota(ctx, ini, fim, 1245, rotulo=v.get('valor', ''))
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
        C.personagem(ctx, CX, 1210, 320, t, expressao='surpreso', epi=True)
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'TRAÇÃO NO TOPO'))
    elif m == 'ressalva':
        _suporte(ctx, t)
        C.cartao(ctx, CX, 400, 820, 170, 'SERVIÇO DE TÉCNICO', 'amarelo', tam=72, t=t)
        C.personagem(ctx, 150, 1180, 340, t, expressao='feliz', epi=True)
    C.tela(ctx, v, t, y=290)
