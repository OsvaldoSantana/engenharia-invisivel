"""Escada rolante (EI-055, Como o degrau some?).

Compõe componentes.py + Capitão Prancheta (mascote.py) reagindo, ritual
de abertura/fechamento, reação do humor no payoff e o quadro opt-in de
opinião. Desenho bespoke só do objeto central: banda de degraus na
diagonal, achatando no patamar, pente e retorno por baixo. Número na
tela vem do visual do roteiro; constante aqui é só proporção de desenho.
"""
import math

from . import componentes as C
from . import W
from . import humor, ritual
from .desenho import cor, preencher, ret_arredondado, seta, texto
from .mascote import mascote

CX = 540
CHAO = 1180
# banda inclinada: do patamar de baixo (esquerda) ao de cima (direita)
X0, Y0, X1, Y1 = 210, 1040, 840, 470


def _degrau(ctx, x, y, s=1.0, riser=1.0, cor_degrau='#9AA3B8', invertido=False):
    """Degrau em L: piso horizontal + espelho; ``riser`` 0 = achatado."""
    sinal = -1 if invertido else 1
    ret_arredondado(ctx, x, y - 16 * s, 96 * s, 32 * s, 8 * s)
    preencher(ctx, cor_degrau, lw=7)
    if riser > .05:
        ret_arredondado(ctx, x + 66 * s, y + sinal * 8 * s, 30 * s,
                        sinal * 62 * s * riser, 8 * s)
        preencher(ctx, cor_degrau, lw=7)
    for i in range(4):                           # ranhuras do piso
        gx = x + (16 + i * 22) * s
        ctx.move_to(gx, y - 12 * s); ctx.line_to(gx, y + 12 * s)
        preencher(ctx, None, lw=4, stroke=cor('#14102A', .4))


def _banda(ctx, t, achata_topo=False, corrimao=False, retorno=False):
    """Degraus subindo a diagonal (animados), balaustrada e patamares."""
    # estrutura sob a banda
    ctx.move_to(X0 - 90, Y0 + 130); ctx.line_to(X1 + 90, Y1 + 130)
    ctx.line_to(X1 + 90, Y1 + 190); ctx.line_to(X0 - 90, Y0 + 190)
    ctx.close_path()
    preencher(ctx, '#3A4066', lw=9)
    # patamares com pente nas pontas
    for px, py in ((X0 - 150, Y0), (X1 + 40, Y1)):
        ret_arredondado(ctx, px, py - 14, 190, 30, 10)
        preencher(ctx, '#C9CFDD', lw=8)
        for i in range(6):
            ctx.move_to(px + 18 + i * 30, py - 14)
            ctx.line_to(px + 18 + i * 30, py + 16)
            preencher(ctx, None, lw=5, stroke=cor('#14102A', .55))
    fase = (t * .55) % 1.0
    n = 8
    for i in range(n):
        u = (i + fase) / n
        x = X0 + (X1 - X0) * u
        y = Y0 + (Y1 - Y0) * u
        riser = 1.0
        if achata_topo:                          # achata perto do patamar
            riser = max(0.0, min(1.0, (0.97 - u) / .22))
        _degrau(ctx, x - 70, y, s=1.45, riser=riser)
    if retorno:                                  # volta por baixo, invertido
        for i in range(n):
            u = (i + 1 - fase) / n
            x = X0 + (X1 - X0) * u
            y = Y0 + (Y1 - Y0) * u + 205
            _degrau(ctx, x - 70, y, s=1.45, riser=.8,
                    cor_degrau='#AEB8CC', invertido=True)
    # balaustrada + corrimão (anda junto: tracejado deslizando)
    ctx.move_to(X0 - 60, Y0 - 210); ctx.line_to(X1 + 90, Y1 - 210)
    preencher(ctx, None, lw=16, stroke=cor('#8FD8E8', .75))
    ctx.move_to(X0 - 60, Y0 - 238); ctx.line_to(X1 + 90, Y1 - 238)
    preencher(ctx, None, lw=30 if corrimao else 20,
              stroke=cor('vermelho' if corrimao else '#14102A'))
    if corrimao:
        for i in range(7):
            u = (i / 7 + (t * .16) % (1 / 7))
            x = X0 - 60 + (X1 - X0 + 150) * u
            y = Y0 - 238 + (Y1 - Y0) * u
            ctx.arc(x, y, 13, 0, 2 * math.pi)
            preencher(ctx, 'amarelo', lw=5)


def _loop(ctx, t):
    """Raio-x do circuito fechado: sobe por cima, volta por baixo."""
    _banda(ctx, t, achata_topo=True, retorno=True)
    pulso = 1 + .1 * math.sin(t * 6)
    seta(ctx, 430, 660, 620, 520, 'amarelo', lw=int(18 * pulso))
    seta(ctx, 650, 1010, 460, 1150, 'ciano', lw=int(18 * pulso))


def _trilhas(ctx, t):
    """Zoom de um degrau: rodinhas em duas trilhas mandando na postura."""
    for y, rotulo in ((560, 'TRILHA DA CORRENTE'), (940, 'TRILHA GUIA')):
        ctx.move_to(170, y); ctx.line_to(950, y)
        preencher(ctx, None, lw=14, stroke=cor('ciano'))
        texto(ctx, rotulo, 300, y - 56, 46, 'ciano', ancora='esquerda',
              contorno=11)
    _degrau(ctx, 360, 660, s=3.0, riser=1.0)
    for wx, wy in ((450, 560), (720, 940)):
        giro = t * 4
        ctx.arc(wx, wy, 46, 0, 2 * math.pi)
        preencher(ctx, 'amarelo', lw=9)
        ctx.move_to(wx - 36 * math.cos(giro), wy - 36 * math.sin(giro))
        ctx.line_to(wx + 36 * math.cos(giro), wy + 36 * math.sin(giro))
        preencher(ctx, None, lw=8, stroke=cor('#14102A'))
    ctx.move_to(450, 560); ctx.line_to(720, 940)
    preencher(ctx, None, lw=12, stroke=cor('branco', .7))
    ctx.move_to(450, 560); ctx.line_to(500, 660)
    preencher(ctx, None, lw=12, stroke=cor('branco', .7))


def _pente(ctx, t):
    """Zoom do patamar de cima: degrau achatado deslizando sob o pente."""
    y = 800
    ret_arredondado(ctx, 600, y - 110, 460, 54, 14)
    preencher(ctx, '#C9CFDD', lw=9)
    for i in range(9):                           # dentes do pente
        ctx.move_to(632 + i * 48, y - 56); ctx.line_to(632 + i * 48, y + 36)
        preencher(ctx, None, lw=10, stroke=cor('#C9CFDD'))
    fase = (t * 140) % 200
    for i in range(5):
        _degrau(ctx, 40 + i * 200 + fase, y, s=2.0, riser=max(0.0, .9 - i * .3))
    seta(ctx, 280, 580, 620, 580, 'amarelo', lw=20)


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

def escada_rolante(ctx, t, dur, v):
    m = v.get('modo', 'contexto')
    raiox = m in ('corrente', 'trilhas', 'conta', 'retorno')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal',
              chao=None if m in ('aposta', 'pausa') else CHAO)
    if m == 'abertura':
        _banda(ctx, t, achata_topo=True)
        ritual.abertura(ctx, t, titulo=v.get('tela', 'O DEGRAU SOME?'),
                        bordao=ritual.BORDAO_PROVISORIO, fundo_cena=False)
    elif m == 'contexto':
        _banda(ctx, t, achata_topo=True)
        mascote(ctx, 215, CHAO, 380, t, expressao='espanto')
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, _opcoes(v), pergunta=v.get('pergunta'),
                        pausa=False)
        mascote(ctx, CX, CHAO, 360, t, expressao='aposta')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, _opcoes(v), y=560)
        mascote(ctx, CX, CHAO, 320, t, expressao='aposta')
    elif m == 'corrente':
        _loop(ctx, t)
        texto(ctx, 'CIRCUITO FECHADO', CX, 300, 64, 'amarelo', contorno=13)
        mascote(ctx, 180, CHAO, 320, t, expressao='neutro')
    elif m == 'trilhas':
        _trilhas(ctx, t)
        mascote(ctx, 200, CHAO, 340, t, expressao='neutro')
    elif m == 'velocidade':
        _banda(ctx, t, achata_topo=True)
        mascote(ctx, 215, CHAO, 380, t, expressao='neutro')
        if v.get('valor'):
            C.cartao(ctx, 730, 380, 480, 160, v['valor'], 'amarelo',
                     tam=84, t=t)
    elif m == 'passo':
        _banda(ctx, t, achata_topo=True)
        C.cota(ctx, 470, 650, 900, rotulo=v.get('valor', ''))
        mascote(ctx, 215, CHAO, 380, t, expressao='neutro')
    elif m == 'conta':
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador=v.get('operador', '÷'),
                        resultado=v.get('resultado', ''), y=490,
                        nota=v.get('nota', ''))
        mascote(ctx, 150, CHAO, 260, t, expressao='neutro')
    elif m == 'payoff':
        _banda(ctx, t, achata_topo=True)
        humor.desenhar_reacao(ctx, t, v.get('reacao', 'olho_arregalado'),
                              x=230, y=CHAO, s=430)
        if v.get('valor'):
            C.cartao(ctx, 720, 380, 640, 160, v['valor'], 'vermelho',
                     tam=72, t=t)
    elif m == 'cta':
        _banda(ctx, t, achata_topo=True)
        mascote(ctx, 215, CHAO, 400, t, expressao='veredito')
    elif m == 'achata':
        _banda(ctx, t, achata_topo=True)
        mascote(ctx, 215, CHAO, 380, t, expressao='espanto')
    elif m == 'pente':
        _pente(ctx, t)
        mascote(ctx, 215, CHAO, 380, t, expressao='espanto')
    elif m == 'retorno':
        _loop(ctx, t)
        texto(ctx, 'VOLTA POR BAIXO', CX, 300, 64, 'amarelo', contorno=13)
        mascote(ctx, 180, CHAO, 320, t, expressao='espanto')
    elif m == 'callback':
        _banda(ctx, t, achata_topo=True)
        mascote(ctx, 215, CHAO, 400, t, expressao='ironia')
    elif m == 'corrimao':
        _banda(ctx, t, achata_topo=True, corrimao=True)
        mascote(ctx, 215, CHAO, 380, t, expressao='neutro')
    elif m == 'opiniao':
        _opiniao(ctx, t, v.get('texto', ''))
    elif m == 'ressalva':
        _banda(ctx, t, achata_topo=True)
        mascote(ctx, 215, CHAO, 380, t, expressao='neutro')
        if v.get('cartao'):
            C.cartao(ctx, CX, 400, 760, 160, v['cartao'], 'amarelo',
                     tam=68, t=t)
    elif m == 'fechamento':
        _banda(ctx, t, achata_topo=True)
        ritual.fechamento(ctx, t, veredito=v.get('veredito', ''),
                          cta=ritual.CTA_PADRAO, fundo_cena=False)
    C.tela(ctx, v, t, y=290)
