"""Colher de metal ou de pau na sopa (EI-037, prova da biblioteca Fase 3).

Episódio produzido SÓ com componentes.py: este módulo não desenha nada por
conta própria, só compõe componentes parametrizados por modo. É a prova de
ganho medida em docs/FASE3_BIBLIOTECA.md. Fora da fila e do estoque.
"""
from . import componentes as C

CX = 540
CURVAS = [
    {'rotulo': 'METAL', 'cor': 'vermelho',
     'pontos': [(i / 20, 1 - .82 * .72 ** i) for i in range(21)]},
    {'rotulo': 'MADEIRA', 'cor': 'verde',
     'pontos': [(i / 20, .18 + .10 * (1 - .94 ** i)) for i in range(21)]},
]


def _duas(ctx, t, calor_metal=0.0, calor_pau=0.0):
    C.panela(ctx, CX, 790, 560, t, rotulo='SOPA')
    C.colher(ctx, 90, 650, 760, t, cor_colher='cinza', calor=calor_metal, rotulo='METAL')
    C.colher(ctx, 990, 1010, 760, t, cor_colher='#C98B4E', calor=calor_pau, rotulo='MADEIRA', vira=-1)


def colher(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    C.cenario(ctx, t, 'raiox' if m in ('corte', 'conta', 'comparador') else 'normal',
              chao=1180 if m not in ('corte', 'conta', 'comparador', 'grafico') else None)
    if m == 'gancho':
        _duas(ctx, t, calor_metal=1.0)
        C.personagem(ctx, 920, 1180, 360, t, expressao='surpreso')
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('METAL', 'ciano'), ('MADEIRA', 'rosa')],
                        pergunta='QUAL ESQUENTA A MÃO?', pausa=False)
        C.personagem(ctx, CX, 1180, 420, t, expressao='surpreso')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('METAL', 'ciano'), ('MADEIRA', 'rosa')], y=560)
    elif m == 'duas':
        _duas(ctx, t, calor_metal=.5)
    elif m == 'metal':
        C.panela(ctx, CX, 840, 620, t, rotulo='SOPA')
        C.colher(ctx, 80, 680, 820, t, cor_colher='cinza', calor=1.0, rotulo='INOX')
        C.personagem(ctx, 150, 1180, 380, t, expressao='surpreso', acao='aponta')
    elif m == 'pau':
        C.panela(ctx, CX, 840, 620, t, rotulo='SOPA')
        C.colher(ctx, 1000, 680, 820, t, cor_colher='#C98B4E', calor=.12, rotulo='MADEIRA', vira=-1)
        C.personagem(ctx, 930, 1180, 380, t, expressao='feliz', vira=-1)
    elif m == 'corte':
        C.corte_transversal(ctx, t, [
            {'rotulo': 'sopa quente', 'fracao': .3, 'cor': 'laranja'},
            {'rotulo': 'cabo de inox', 'fracao': .35, 'cor': 'cinza', 'hachura': True},
            {'rotulo': 'sua mão', 'fracao': .35, 'cor': 'pele'}],
            titulo='O CALOR ATRAVESSA O CABO')
        C.cota(ctx, 150, 710, 1080, rotulo='mesmo caminho')
    elif m == 'comparador':
        valores = v.get('valores', ['16', '0,17'])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'INOX', 'valor': 16, 'texto': valores[0], 'cor': 'vermelho'},
            {'rotulo': 'CARVALHO', 'valor': .17, 'texto': valores[1], 'cor': 'verde'}],
            escala='raiz', nota='condutividade térmica · barras em escala de raiz')
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'vermelho'), (v['valores'][1], 'verde')],
                        operador='÷', resultado=v.get('resultado', ''), y=640,
                        nota='mesma sopa, mesmo cabo: muda o material')
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=94, maximo=100, marca=1, marca_rotulo='MADEIRA = 1',
                      rotulo=v.get('valor', ''), titulo='FLUXO DE CALOR NO CABO', y=520)
        C.personagem(ctx, CX, 1210, 340, t, expressao='surpreso')
    elif m == 'grafico':
        C.grafico_sensibilidade(ctx, t, CURVAS, eixo_x='tempo na sopa →',
                                eixo_y='calor na ponta do cabo',
                                nota='desenho sem escala: a forma, não a medida')
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'CONDUTIVIDADE'))
    elif m == 'ressalva':
        _duas(ctx, t, calor_metal=.6, calor_pau=.2)
        C.cartao(ctx, CX, 430, 760, 170, 'DEPENDE DO MATERIAL', 'amarelo', tam=64, t=t)
    C.tela(ctx, v, t, y=290)
