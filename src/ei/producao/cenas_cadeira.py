"""Cadeira plástica de festa (EI-054, Isso aguenta?).

Compõe componentes.py + Capitão Prancheta (mascote.py) reagindo, ritual
de abertura/fechamento, reação do humor no payoff e os quadros opt-in de
vulnerabilidade/opinião. Desenho bespoke só do objeto central: cadeira
monobloco em vista lateral, com pessoa sentada. Número na tela vem do
visual do roteiro; constante aqui é só proporção de desenho.
"""
import math

from . import componentes as C
from . import W
from . import humor, ritual, vulnerabilidade
from .desenho import cor, preencher, ret_arredondado, seta, texto
from .mascote import mascote

CX = 540
CHAO = 1180


def _cadeira(ctx, t, x=600, chao=CHAO, s=1.0, inclina=0.0, pessoa=False,
             rachada=False, flexao=0.0, setas=False):
    """Vista lateral; origem no pé da perna de trás. ``inclina`` gira pra
    trás em volta desse pé (pernas da frente saem do chão)."""
    balanco = inclina * .012 * math.sin(t * 5) if inclina else 0.0
    ctx.save()
    ctx.translate(x, chao)
    ctx.rotate(-(inclina + balanco))
    ctx.scale(s, s)
    plastico = '#D8D2C4' if rachada else '#F2EEE2'
    longe = '#B9B2A0'
    # pernas do fundo (deslocadas, mais escuras): dão o volume monobloco
    for px, topo in ((46, -300), (306, -300)):
        ctx.move_to(px, topo); ctx.line_to(px + 14, 0)
        preencher(ctx, None, lw=30, stroke=cor(longe))
        ctx.move_to(px, topo); ctx.line_to(px + 14, 0)
        preencher(ctx, None, lw=7, stroke=cor('#14102A'))
    # encosto inclinado com ripas
    ctx.move_to(-6, -306); ctx.line_to(-84, -586)
    preencher(ctx, None, lw=118, stroke=cor(plastico))
    ctx.move_to(-6, -306); ctx.line_to(-84, -586)
    preencher(ctx, None, lw=8, stroke=cor('#14102A'))
    for k in (.28, .52, .76):                    # ripas do encosto
        ex, ey = -6 - 78 * k, -306 - 280 * k
        ctx.move_to(ex - 52, ey + 10); ctx.line_to(ex + 52, ey - 10)
        preencher(ctx, None, lw=9, stroke=cor('#14102A', .45))
    # assento
    ret_arredondado(ctx, -44, -344, 392, 52, 22)
    preencher(ctx, plastico, lw=9)
    # perna da frente
    ctx.move_to(286, -306); ctx.line_to(306, 0)
    preencher(ctx, None, lw=48, stroke=cor(plastico))
    ctx.move_to(286, -306); ctx.line_to(306, 0)
    preencher(ctx, None, lw=8, stroke=cor('#14102A'))
    # perna de trás (a que cobra o pedágio; entorta no modo flexão)
    if flexao:
        dobra = 46 * flexao * (1 + .08 * math.sin(t * 7))
        ctx.move_to(8, -306)
        ctx.curve_to(8 + dobra, -200, 8 + dobra, -110, 14, 0)
    else:
        ctx.move_to(8, -306); ctx.line_to(14, 0)
    preencher(ctx, None, lw=50,
              stroke=cor('vermelho') if flexao else cor(plastico))
    if flexao:
        ctx.move_to(8, -306)
        ctx.curve_to(8 + dobra, -200, 8 + dobra, -110, 14, 0)
    else:
        ctx.move_to(8, -306); ctx.line_to(14, 0)
    preencher(ctx, None, lw=8, stroke=cor('#14102A'))
    if rachada:                                  # trinca do plástico velho
        ctx.move_to(120, -330)
        for dx, dy in ((34, 40), (-22, 44), (36, 40), (-18, 46)):
            ctx.rel_line_to(dx, dy)
        preencher(ctx, None, lw=7, stroke=cor('vermelho'))
    if pessoa:                                   # sentado, perfil simples
        ctx.move_to(96, -352); ctx.line_to(52, -566)          # tronco
        preencher(ctx, None, lw=52, stroke=cor('ciano'))
        ctx.move_to(96, -352); ctx.line_to(268, -352)         # coxa
        preencher(ctx, None, lw=44, stroke=cor('#3155A4'))
        ctx.move_to(268, -352); ctx.line_to(272, -52)         # canela
        preencher(ctx, None, lw=50, stroke=cor('#3155A4'))
        ctx.move_to(272, -40); ctx.line_to(330, -40)          # pé
        preencher(ctx, None, lw=26, stroke=cor('#14102A'))
        ctx.arc(44, -616, 56, 0, 2 * math.pi)                 # cabeça
        preencher(ctx, '#F2C49B', lw=8)
        ctx.move_to(66, -520); ctx.line_to(196, -392)         # braço
        preencher(ctx, None, lw=32, stroke=cor('ciano'))
    if setas:                                    # peso descendo no assento
        pulso = 1 + .12 * math.sin(t * 6)
        seta(ctx, 176, -790, 176, -430, 'vermelho', lw=int(24 * pulso))
    ctx.restore()


def _sol(ctx, t, x=920, y=580):
    ctx.arc(x, y, 74, 0, 2 * math.pi)
    preencher(ctx, 'amarelo', lw=9)
    for i in range(8):
        a = i * math.pi / 4 + t * .25
        ctx.move_to(x + 96 * math.cos(a), y + 96 * math.sin(a))
        ctx.line_to(x + 138 * math.cos(a), y + 138 * math.sin(a))
        preencher(ctx, None, lw=12, stroke=cor('laranja'))


def _opcoes(v):
    return [(o[0], o[1]) for o in v.get('opcoes', [])]



def _opiniao(ctx, t, texto_op):
    """Quadro da opinião com o nome atual do mascote (o selo de
    opiniao.desenhar ainda diz o nome provisório antigo)."""
    C.cartao(ctx, CX, 330, 760, 140, 'OPINIÃO DO CAPITÃO', 'amarelo',
             tam=64, t=t)
    palavras, linhas, atual = texto_op.split(), [], ''
    for p in palavras:
        cand = (atual + ' ' + p).strip()
        if atual and len(cand) > 24:
            linhas.append(atual); atual = p
        else:
            atual = cand
    if atual:
        linhas.append(atual)
    h = len(linhas) * 74 + 56
    ret_arredondado(ctx, CX - 340, 620 - h / 2, 800, h, 44)
    preencher(ctx, 'branco', lw=9)
    for i, l in enumerate(linhas):
        texto(ctx, l, CX + 60, 620 + (i - (len(linhas) - 1) / 2) * 74, 52,
              '#14102A', contorno=0)
    mascote(ctx, 200, CHAO, 380, t, expressao='ironia')
    texto(ctx, 'discorda? conta aí nos comentários', CX + 130, 1280, 50,
          'branco', contorno=12, largura_max=W - 420)

def cadeira(ctx, t, dur, v):
    m = v.get('modo', 'contexto')
    raiox = m in ('conta', 'inclinada_conta', 'flexao')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal',
              chao=None if m in ('aposta', 'pausa', 'comparador') else CHAO)
    if m == 'abertura':
        _cadeira(ctx, t, x=770, s=.85, pessoa=True, inclina=.10)
        ritual.abertura(ctx, t, titulo=v.get('tela', 'ISSO AGUENTA?'),
                        bordao=ritual.BORDAO_PROVISORIO, fundo_cena=False)
    elif m == 'contexto':
        _cadeira(ctx, t, x=560, pessoa=True, inclina=.13)
        mascote(ctx, 215, CHAO, 380, t, expressao='espanto')
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, _opcoes(v), pergunta=v.get('pergunta'),
                        pausa=False)
        mascote(ctx, CX, CHAO, 360, t, expressao='aposta')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, _opcoes(v), y=560)
        mascote(ctx, CX, CHAO, 320, t, expressao='aposta')
    elif m == 'vulnerabilidade':
        vulnerabilidade.desenhar(
            ctx, t, {'padrao': 'aposta_errada', 'texto': v.get('texto', ''),
                     'correcao': v.get('correcao', '')},
            fase=v.get('fase', 'correcao'), fundo_cena=False)
    elif m == 'exemplo':
        _cadeira(ctx, t, x=560, pessoa=True, setas=True)
        mascote(ctx, 215, CHAO, 380, t, expressao='neutro')
        if v.get('valor'):
            C.cartao(ctx, 760, 430, 420, 160, v['valor'], 'amarelo',
                     tam=88, t=t)
    elif m in ('conta', 'inclinada_conta'):
        if m == 'inclinada_conta':
            _cadeira(ctx, t, x=640, s=.44, pessoa=True, inclina=.16)
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador=v.get('operador', '÷'),
                        resultado=v.get('resultado', ''), y=470,
                        nota=v.get('nota', ''))
        mascote(ctx, 150, CHAO, 260, t,
                expressao='espanto' if m == 'inclinada_conta' else 'neutro')
    elif m == 'resultado':
        _cadeira(ctx, t, x=560, pessoa=True)
        for px in (574, 880):                    # força em cada perna
            seta(ctx, px, 760, px, 1010, 'verde', lw=20)
        mascote(ctx, 215, CHAO, 380, t, expressao='neutro')
        if v.get('valor'):
            C.cartao(ctx, 720, 430, 620, 160, v['valor'] + ' POR PERNA',
                     'verde', tam=72, t=t)
    elif m == 'payoff':
        _cadeira(ctx, t, x=620, pessoa=True, inclina=.17)
        seta(ctx, 640, 700, 640, 1010, 'vermelho', lw=26)
        humor.desenhar_reacao(ctx, t, v.get('reacao', 'capacete_cai'),
                              x=230, y=CHAO, s=430)
        if v.get('valor'):
            C.cartao(ctx, 730, 400, 620, 160, v['valor'] + ' POR PERNA',
                     'vermelho', tam=72, t=t)
    elif m == 'cta':
        _cadeira(ctx, t, x=600, pessoa=True)
        mascote(ctx, 215, CHAO, 400, t, expressao='veredito')
    elif m == 'comparador':
        valores = v.get('valores', ['0', '0', '0'])
        rotulos = ['EXEMPLO', 'CLASSE A', 'CLASSE B']
        cores = ['ciano', 'amarelo', 'verde']
        destaque = {'a': 1, 'b': 2}.get(v.get('destaque'), 0)
        itens = [{'rotulo': rotulos[i],
                  'valor': float(str(valores[i]).split()[0].replace(',', '.')),
                  'texto': valores[i],
                  'cor': cores[i] if i == destaque or i == 0 else 'cinza'}
                 for i in range(3)]
        C.comparador_escala(ctx, t, itens, nota=v.get('nota', ''))
        texto(ctx, 'ENSAIO DO INMETRO', CX, 232, 64, 'branco', contorno=13)
    elif m == 'flexao':
        _cadeira(ctx, t, x=560, pessoa=True, inclina=.15, flexao=1.0)
        mascote(ctx, 215, CHAO, 380, t, expressao='espanto')
    elif m == 'callback':
        _cadeira(ctx, t, x=600, pessoa=True, inclina=.12)
        mascote(ctx, 215, CHAO, 400, t, expressao='ironia')
    elif m == 'opiniao':
        _opiniao(ctx, t, v.get('texto', ''))
    elif m == 'ressalva':
        _sol(ctx, t)
        _cadeira(ctx, t, x=520, rachada=True)
        mascote(ctx, 215, CHAO, 380, t, expressao='neutro')
        if v.get('cartao'):
            C.cartao(ctx, CX, 430, 820, 160, v['cartao'], 'amarelo',
                     tam=64, t=t)
    elif m == 'fechamento':
        _cadeira(ctx, t, x=740, s=.72, pessoa=True)
        ritual.fechamento(ctx, t, veredito=v.get('veredito', ''),
                          cta=ritual.CTA_PADRAO, fundo_cena=False)
    C.tela(ctx, v, t, y=290)
