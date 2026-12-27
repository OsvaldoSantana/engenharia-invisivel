"""Por que o gelo boia e a pedra afunda (EI-057, por que isso acontece).

Compõe componentes.py, o Capitão Prancheta (mascote.py), o ritual de
abertura/fechamento (ritual.py) e a reação do humor no payoff
(humor.py). Número na tela vem do visual do roteiro; a fração
submersa do desenho é proporção ilustrativa, não medição.
"""
import math

from . import componentes as C
from . import humor, ritual
from .desenho import cor, preencher, ret_arredondado, seta, texto
from .mascote import mascote

CX = 540
AGUA_Y = 760          # linha da água no tanque
FUNDO_Y = 1180


def _tanque(ctx, t, x0=150, x1=930):
    """Tanque de vidro com água e ondinhas na superfície."""
    ctx.rectangle(x0, AGUA_Y, x1 - x0, FUNDO_Y - AGUA_Y)
    preencher(ctx, cor('oceano', .75), lw=0)
    for i in range(3):                           # faixas de profundidade
        yy = AGUA_Y + 110 + i * 120 + 10 * math.sin(t * 2 + i * 1.7)
        ctx.move_to(x0 + 30, yy)
        for x in range(x0 + 30, x1 - 30, 60):
            ctx.line_to(x + 30, yy + 12 * math.sin(t * 3 + x / 70 + i))
        preencher(ctx, None, lw=6, stroke=cor('ciano', .45))
    ctx.move_to(x0, AGUA_Y)
    for x in range(x0, x1, 52):                  # superfície ondulando
        ctx.line_to(x + 26, AGUA_Y + 9 * math.sin(t * 3.4 + x / 65))
    preencher(ctx, None, lw=10, stroke=cor('ciano'))
    for x in (x0, x1):                           # paredes do tanque
        ctx.move_to(x, AGUA_Y - 190); ctx.line_to(x, FUNDO_Y)
        preencher(ctx, None, lw=13, stroke=cor('branco', .8))


def _gelo(ctx, t, x=CX, s=330):
    """Cubo de gelo flutuando: só a pontinha fora da água (desenho)."""
    bob = 10 * math.sin(t * 2.2)
    topo = AGUA_Y - .14 * s + bob                # quase tudo submerso
    ctx.save(); ctx.translate(x, topo + s / 2)
    ctx.rotate(.05 * math.sin(t * 1.8))
    ret_arredondado(ctx, -s / 2, -s / 2, s, s, 34)
    preencher(ctx, (0.78, 0.93, 1.0, .92), lw=10)
    ctx.move_to(-s / 2 + 24, -s / 6); ctx.line_to(s / 6, s / 3)
    ctx.line_to(s / 2 - 30, -s / 4)             # trinca interna
    preencher(ctx, None, lw=6, stroke=(1, 1, 1, .75))
    for dx, dy in ((-0.28, 0.18), (0.05, 0.34), (0.3, 0.05)):   # bolhas
        ctx.arc(dx * s, dy * s + 6 * math.sin(t * 3 + dx * 9), 13, 0, 2 * math.pi)
        preencher(ctx, (1, 1, 1, .65), lw=4)
    ctx.restore()


def _pedra(ctx, t, x=CX, y=FUNDO_Y - 92, s=210):
    """Pedra de granito no fundo do tanque, com bolhinhas subindo."""
    ctx.move_to(x - s / 2, y + s * .42)
    for dx, dy in ((-0.42, -0.1), (-0.15, -0.44), (0.22, -0.4), (0.48, -0.05),
                   (0.4, 0.42)):
        ctx.line_to(x + dx * s, y + dy * s)
    ctx.close_path()
    preencher(ctx, '#6E7488', lw=10)
    for dx, dy in ((-0.2, 0.05), (0.12, -0.18), (0.28, 0.16)):  # pintas do granito
        ctx.arc(x + dx * s, y + dy * s, 11, 0, 2 * math.pi)
        preencher(ctx, '#3A3F52', lw=0)
    for i in range(3):
        yy = y - 60 - ((t * 150 + i * 140) % 300)
        ctx.arc(x - 60 + i * 60, yy, 12 + 4 * math.sin(t * 5 + i), 0, 2 * math.pi)
        preencher(ctx, (1, 1, 1, .55), lw=4)


def _iceberg(ctx, t, mar=False):
    """Iceberg: pontinha fora, montanha escondida embaixo da linha."""
    bob = 8 * math.sin(t * 1.9)
    ctx.move_to(300, AGUA_Y + bob); ctx.line_to(430, AGUA_Y - 230 + bob)
    ctx.line_to(560, AGUA_Y - 120 + bob); ctx.line_to(700, AGUA_Y - 260 + bob)
    ctx.line_to(800, AGUA_Y + bob); ctx.close_path()
    preencher(ctx, (0.85, 0.95, 1.0, .95), lw=10)
    ctx.move_to(300, AGUA_Y + bob); ctx.line_to(430, AGUA_Y + 300 + bob)
    ctx.line_to(620, AGUA_Y + 380 + bob); ctx.line_to(800, AGUA_Y + bob)
    ctx.close_path()
    preencher(ctx, (0.55, 0.8, 1.0, .8), lw=10)
    if mar:                                      # ondas do mar, maiores
        for i in range(5):
            x = 320 + i * 160
            yy = AGUA_Y + 16 * math.sin(t * 3.6 + i * 1.4)
            ctx.arc(x, yy, 62, math.pi, 2 * math.pi)
            preencher(ctx, None, lw=10, stroke=cor('ciano', .85))


def _nota(ctx, v):
    if v.get('nota'):
        texto(ctx, v['nota'], CX, 1252, 44, 'branco', contorno=10,
              largura_max=940)


def _cartao_valor(ctx, t, v, tam=84):
    if v.get('valor'):
        C.cartao(ctx, CX, 400, 800, 175, v['valor'], 'amarelo', tam=tam, t=t)
    _nota(ctx, v)


def gelo_boia(ctx, t, dur, v):
    m = v.get('modo', 'gelo')
    expr = v.get('expressao', 'neutro')
    if m == 'fechamento':
        ritual.fechamento(ctx, t, v.get('texto', 'MENOS DENSO, BOIA'),
                          cta=v.get('cta', ritual.CTA_PADRAO))
        return
    raiox = m == 'conta'
    C.cenario(ctx, t, 'raiox' if raiox else 'alerta' if m == 'payoff' else 'normal',
              chao=None if raiox or m in ('aposta', 'pausa') else 1180)
    if m == 'abertura':
        _tanque(ctx, t)
        _gelo(ctx, t, x=380, s=270)
        _pedra(ctx, t, x=720, s=180)
        ritual.abertura(ctx, t, titulo=v.get('tela', ''), fundo_cena=False)
        return
    if m == 'aposta':
        C.pausa_binaria(ctx, t, [('DENTRO', 'ciano'), ('FORA', 'amarelo')],
                        pergunta='QUASE TODO DENTRO OU FORA?', pausa=False)
        mascote(ctx, CX, 1180, 380, t, expressao='aposta')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('DENTRO', 'ciano'), ('FORA', 'amarelo')], y=560)
        mascote(ctx, 170, 1180, 320, t, expressao='aposta')
    elif m in ('gelo', 'agua', 'pedra'):
        _tanque(ctx, t, x0=130, x1=800)
        if m == 'gelo':
            _gelo(ctx, t)
        elif m == 'pedra':
            _pedra(ctx, t)
        mascote(ctx, 935, 1180, 330, t, expressao=expr)
        _cartao_valor(ctx, t, v)
    elif m == 'mecanismo':
        _tanque(ctx, t)
        _gelo(ctx, t, x=360, s=260)
        _pedra(ctx, t, x=720, y=930 + 40 * math.sin(t * 2.6), s=190)
        seta(ctx, 360, 560, 360, 440, 'verde', lw=16)     # gelo sobe
        seta(ctx, 720, 700, 720, 820, 'vermelho', lw=16)  # pedra desce
        mascote(ctx, 120, 1180, 300, t, expressao=expr)
    elif m == 'conta':
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador='÷', resultado=v.get('resultado', ''), y=600,
                        nota=v.get('nota', ''))
    elif m == 'payoff':
        _tanque(ctx, t, x0=110, x1=620)
        _gelo(ctx, t, x=360, s=300)
        humor.desenhar_reacao(ctx, t, v.get('reacao', 'freeze'),
                              x=820, y=1180, s=430)
        _cartao_valor(ctx, t, v, tam=80)
    elif m in ('iceberg', 'mar'):
        _tanque(ctx, t, x0=250, x1=990)
        _iceberg(ctx, t, mar=m == 'mar')
        mascote(ctx, 150, 1180, 330, t, expressao=expr)
    elif m == 'ressalva':
        _tanque(ctx, t, x0=130, x1=800)
        _gelo(ctx, t)
        C.cartao(ctx, CX, 430, 820, 180, v.get('texto', 'VALOR DE TABELA'),
                 'amarelo', tam=74, t=t)
        mascote(ctx, 935, 1180, 330, t, expressao=expr)
    elif m in ('confissao', 'correcao', 'callback', 'opiniao'):
        _tanque(ctx, t, x0=440, x1=990)
        _gelo(ctx, t, x=720, s=260)
        mascote(ctx, 230, 1180, 440, t, expressao=expr)
    elif m == 'veredito':
        _tanque(ctx, t, x0=110, x1=680)
        _gelo(ctx, t, x=360, s=300)
        C.veredito(ctx, t, v.get('texto', 'MENOS DENSO, BOIA'), y=520)
        mascote(ctx, 880, 1180, 360, t, expressao='veredito')
    C.tela(ctx, v, t, y=290)
