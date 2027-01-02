"""Escada rolante (EI-055) — direção prova-rigor.

Objeto pela geometria real: banda diagonal de degraus metálicos com
piso ranhurado, espelho curvo e faixa amarela de demarcação nas bordas,
balaustrada de vidro com corrimão preto em laço, placas de pente com
dentes nos patamares e treliça sob a banda. Raio-x mostra a corrente
fechada, as duas trilhas com rodinhas e o retorno por baixo de cabeça
pra baixo. Número na tela vem do visual do roteiro.
"""
import math

import cairocffi as cairo

from . import W, rigor as R, rigor_abertura as A, rigor_livre as L
from .desenho import cor, preencher, ret_arredondado, set_cor, seta, texto
from .humor import desenhar_reacao

CX = 540
CHAO = 1240
REGUA, CLARA = '#5B7189', '#B9C9DA'
VERMELHO, AZUL, VERDE = '#B3371F', '#2456C8', '#0E7A5F'
METAL, METAL_E, METAL_S = '#C9CFDD', '#9AA3B8', '#6E7890'
AMARELO = '#FFD23F'

SEQ = {
    'abertura': (1, 'a pergunta', 'O DEGRAU SOME?', VERMELHO, 'aposta'),
    'contexto': (2, 'o spoiler', 'VOLTA POR BAIXO', AZUL, 'ironia'),
    'aposta': (3, 'a aposta', 'PRA ONDE ELE VAI?', AZUL, 'aposta'),
    'pausa': (4, 'pausa e comenta', 'SEU CHUTE?', AZUL, 'aposta'),
    'corrente': (5, 'raio-x', 'CORRENTE FECHADA', AZUL, 'neutro'),
    'trilhas': (6, 'raio-x', 'DUAS TRILHAS', AZUL, 'neutro'),
    'velocidade': (7, 'a conta', '0,5 M POR SEGUNDO', AZUL, 'neutro'),
    'passo': (8, 'a conta', 'PASSO DE 40 CM', AZUL, 'neutro'),
    'conta': (9, 'a conta', 'PISCOU, PASSOU', VERMELHO, 'espanto'),
    'payoff': (10, 'o ritmo', '75 POR MINUTO!', VERMELHO, 'susto'),
    'cta': (11, 'segue aí', 'PRÓXIMO RAIO-X', AZUL, 'veredito'),
    'achata': (12, 'no patamar', 'ELE ACHATA', AZUL, 'espanto'),
    'pente': (13, 'no patamar', 'SOME NO PENTE', AZUL, 'espanto'),
    'retorno': (14, 'por baixo', 'DE CABEÇA PRA BAIXO', AZUL, 'ironia'),
    'callback': (15, 'de novo?!', 'TRUQUE NO APOIO', AZUL, 'ironia'),
    'corrimao': (16, 'sincronizado', 'CORRIMÃO JUNTO', VERDE, 'neutro'),
    'opiniao': (17, 'eu acho', 'ACHATA SEM VER', VERDE, 'ironia'),
    'ressalva': (18, 'ressalva honesta', 'VARIA POR MODELO', VERMELHO, 'neutro'),
    'fechamento': (19, 'veredito', 'VOLTA POR BAIXO', VERDE, 'veredito'),
}

# banda: patamar de baixo (esquerda) → patamar de cima (direita)
X0, Y0, X1, Y1 = 230, 1110, 800, 640


def _degrau(ctx, x, y, s=1.0, achatado=0.0, invertido=False,
            destaque=False):
    """Degrau real: piso ranhurado + espelho curvo + demarcação amarela.
    ``achatado`` 0..1 achata o espelho (patamar); invertido = retorno."""
    sinal = -1 if invertido else 1
    larg, esp = 118 * s, 30 * s
    alt = 78 * s * (1 - achatado) * sinal
    corpo = '#F2A878' if destaque else METAL
    # espelho curvo (atrás, à direita do piso na subida)
    if abs(alt) > 6:
        ctx.move_to(x + larg - 34 * s, y + sinal * esp / 2)
        ctx.curve_to(x + larg + 6 * s, y + alt * .45,
                     x + larg + 2 * s, y + alt * .8,
                     x + larg - 16 * s, y + alt)
        ctx.line_to(x + larg - 52 * s, y + alt)
        ctx.curve_to(x + larg - 34 * s, y + alt * .6,
                     x + larg - 58 * s, y + sinal * esp / 2,
                     x + larg - 34 * s, y + sinal * esp / 2)
        ctx.close_path()
        preencher(ctx, METAL_E if not destaque else '#E88A5F', lw=6)
        for i in range(3):                     # ranhuras do espelho
            gx = x + larg - 44 * s + i * 14 * s
            ctx.move_to(gx, y + sinal * esp / 2 + alt * .12)
            ctx.line_to(gx + 8 * s, y + alt * .9)
            set_cor(ctx, (0.25, .3, .42, .5))
            ctx.set_line_width(4)
            ctx.stroke()
    # piso
    ret_arredondado(ctx, x, y - esp / 2, larg, esp, 8 * s)
    preencher(ctx, corpo, lw=6)
    for i in range(6):                         # ranhuras do piso
        gx = x + (14 + i * 18) * s
        ctx.move_to(gx, y - esp / 2 + 5)
        ctx.line_to(gx, y + esp / 2 - 5)
        set_cor(ctx, (0.25, .3, .42, .55))
        ctx.set_line_width(4)
        ctx.stroke()
    # demarcação amarela nas bordas do piso (como na escada real)
    for gx in (x + 4 * s, x + larg - 14 * s):
        ctx.rectangle(gx, y - esp / 2 + 3, 10 * s, esp - 6)
        preencher(ctx, AMARELO, lw=3)


def _pente(ctx, x, y, s=1.0, dentes=7):
    """Placa de pente do patamar: dentes metálicos encaixando no degrau."""
    ret_arredondado(ctx, x, y - 16 * s, 190 * s, 34 * s, 10 * s)
    preencher(ctx, '#E4E9F2', lw=7)
    for i in range(dentes):
        dx = x + (16 + i * 26) * s
        ctx.move_to(dx, y - 16 * s)
        ctx.line_to(dx + 10 * s, y - 16 * s)
        ctx.line_to(dx + 5 * s, y + 26 * s)
        ctx.close_path()
        preencher(ctx, METAL_E, lw=4)
    for i in range(4):                         # parafusos da placa
        ctx.arc(x + (28 + i * 46) * s, y + 2 * s, 6 * s, 0, 2 * math.pi)
        set_cor(ctx, METAL_S)
        ctx.fill()


def _balaustrada(ctx, t, corrimao_destaque=False):
    """Vidro + corrimão preto em laço sobre a banda."""
    # vidro (painel translúcido seguindo a diagonal)
    ctx.move_to(X0 - 120, Y0 - 210)
    ctx.line_to(X1 + 90, Y1 - 210)
    ctx.line_to(X1 + 90, Y1 - 30)
    ctx.line_to(X0 - 120, Y0 - 30)
    ctx.close_path()
    set_cor(ctx, (0.62, .85, .95, .34))
    ctx.fill_preserve()
    set_cor(ctx, (0.3, .5, .68, .8))
    ctx.set_line_width(6)
    ctx.stroke()
    for u in (.25, .5, .75):                   # montantes do vidro
        x = X0 - 120 + (X1 - X0 + 210) * u
        y = Y0 - 210 + (Y1 - Y0) * u
        ctx.move_to(x, y)
        ctx.line_to(x, y + 180)
        set_cor(ctx, (0.3, .5, .68, .55))
        ctx.set_line_width(7)
        ctx.stroke()
    # corrimão: laço preto com retorno por baixo do vidro
    ctx.move_to(X0 - 150, Y0 - 196)
    ctx.curve_to(X0 - 196, Y0 - 196, X0 - 196, Y0 - 96, X0 - 140, Y0 - 84)
    ctx.line_to(X1 + 96, Y1 - 84)
    ctx.curve_to(X1 + 152, Y1 - 96, X1 + 152, Y1 - 196, X1 + 104, Y1 - 208)
    ctx.line_to(X0 - 150, Y0 - 196)
    ctx.close_path()
    set_cor(ctx, (0.09, .07, .16, .0))
    ctx.set_line_width(30 if corrimao_destaque else 24)
    set_cor(ctx, VERMELHO if corrimao_destaque else '#23202E')
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    if corrimao_destaque:                      # setas do movimento
        for u in (.2, .5, .8):
            x = X0 - 60 + (X1 - X0) * u
            y = Y0 - 202 + (Y1 - Y0) * u
            seta(ctx, x - 34, y + 28, x + 40, y - 32, VERMELHO, lw=16)


def _trelica(ctx, fundo=176):
    """Estrutura sob a banda: treliça metálica. ``fundo`` maior guarda
    dentro dela a fileira de degraus que volta (raio-x)."""
    ctx.move_to(X0 - 130, Y0 + 66)
    ctx.line_to(X1 + 130, Y1 + 66)
    ctx.line_to(X1 + 130, Y1 + fundo)
    ctx.line_to(X0 - 130, Y0 + fundo)
    ctx.close_path()
    preencher(ctx, '#454E6B', lw=8)
    for i in range(9):
        u = i / 8
        x = X0 - 110 + (X1 - X0 + 220) * u
        y = Y0 + 66 + (Y1 - Y0) * u
        ctx.move_to(x, y + 8)
        ctx.line_to(x + 44, y + 102)
        set_cor(ctx, (1, 1, 1, .28))
        ctx.set_line_width(9)
        ctx.stroke()
        ctx.move_to(x + 44, y + 8)
        ctx.line_to(x, y + 102)
        ctx.stroke()


def _balaustrada_longe(ctx):
    """Balaustrada do outro lado, deslocada pra trás (declarado:
    fechada dos dois lados)."""
    dx, dy = -52, -64
    ctx.move_to(X0 - 120 + dx, Y0 - 210 + dy)
    ctx.line_to(X1 + 90 + dx, Y1 - 210 + dy)
    ctx.line_to(X1 + 90 + dx, Y1 - 30 + dy)
    ctx.line_to(X0 - 120 + dx, Y0 - 30 + dy)
    ctx.close_path()
    set_cor(ctx, (0.62, .85, .95, .20))
    ctx.fill_preserve()
    set_cor(ctx, (0.3, .5, .68, .55))
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.move_to(X0 - 150 + dx, Y0 - 196 + dy)
    ctx.line_to(X1 + 104 + dx, Y1 - 208 + dy)
    set_cor(ctx, (0.14, .13, .18, .75))
    ctx.set_line_width(20)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def _escada(ctx, t, achata_topo=False, retorno=False, pessoa=False,
            corrimao=False, destaque_u=None):
    _balaustrada_longe(ctx)
    _trelica(ctx, 352 if retorno else 176)
    if retorno:                                # banda de retorno por baixo
        fase = (t * .5) % 1.0
        for i in range(7):
            u = (i + fase) / 7
            x = X1 - (X1 - X0) * u - 40
            y = Y1 + 236 + (Y0 - Y1) * u
            _degrau(ctx, x, y, s=.92, invertido=True,
                    destaque=(i == 3))
    # degraus subindo (animados), achatando perto do patamar de cima
    fase = (t * .55) % 1.0
    n = 8
    for i in range(n):
        u = (i + fase) / n
        x = X0 + (X1 - X0) * u
        y = Y0 + (Y1 - Y0) * u
        ach = 0.0
        if achata_topo:
            ach = max(0.0, (u - .62) / .38)
        _degrau(ctx, x - 40, y, achatado=ach,
                destaque=(destaque_u is not None
                          and abs(u - destaque_u) < .09))
    _pente(ctx, X0 - 196, Y0 + 18)
    _pente(ctx, X1 + 56, Y1 + 18)
    _balaustrada(ctx, t, corrimao_destaque=corrimao)
    if pessoa:
        _pessoa_degrau(ctx, t)


def _escada_em(ctx, t, topo, **kw):
    """A mesma escada, menor, do fim da faixa de texto até o chão."""
    with L.encaixe(ctx, topo, 345, 1476 if kw.get('retorno') else 1292,
                   xc=532):
        _escada(ctx, t, **kw)


def _pessoa_degrau(ctx, t):
    """Passageiro em pé num degrau: sobe junto com ele, mão no corrimão."""
    u = (1 + .55 * t) / 8                      # o mesmo passo de _escada
    x = X0 + (X1 - X0) * u + 12
    y = Y0 + (Y1 - Y0) * u - 16
    bob = 3 * math.sin(t * 2.4)
    for dx in (-26, 30):                       # pernas
        ctx.move_to(x + dx, y - 190 + bob)
        ctx.line_to(x + dx + 4, y)
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(52)
        ctx.stroke()
        ctx.move_to(x + dx, y - 190 + bob)
        ctx.line_to(x + dx + 4, y)
        set_cor(ctx, '#3155A4')
        ctx.set_line_width(38)
        ctx.stroke()
        ret_arredondado(ctx, x + dx - 22, y - 8, 76, 30, 13)
        preencher(ctx, '#2B2440', lw=6)
    ctx.move_to(x - 58, y - 196 + bob)         # tronco
    ctx.curve_to(x - 66, y - 300, x - 44, y - 356, x - 28, y - 380 + bob)
    ctx.line_to(x + 44, y - 380 + bob)
    ctx.curve_to(x + 62, y - 320, x + 60, y - 260, x + 54, y - 196 + bob)
    ctx.close_path()
    preencher(ctx, '#E63946', lw=8)
    # braço até o corrimão da frente, na altura dele
    mx = x + 104
    my = Y0 - 196 + (mx - X0 + 150) * (Y1 - Y0 - 12) / (X1 - X0 + 254)
    for c, lw in ((R.TINTA, 46), ('#E63946', 32)):
        ctx.move_to(x + 28, y - 342 + bob)
        ctx.curve_to(x + 44, y - 286, x + 66, my + 26, mx - 8, my + 2)
        set_cor(ctx, c)
        ctx.set_line_width(lw)
        ctx.stroke()
    ctx.arc(mx, my, 24, 0, 2 * math.pi)
    preencher(ctx, '#F2C49B', lw=6)
    ctx.arc(x + 6, y - 452 + bob, 56, 0, 2 * math.pi)   # cabeça
    preencher(ctx, '#F2C49B', lw=8)
    ctx.save()
    ctx.arc(x + 6, y - 452 + bob, 56, math.pi * 1.02, math.pi * 1.98)
    ctx.line_to(x + 6, y - 452 + bob)
    ctx.close_path()
    preencher(ctx, '#3A2A1E', lw=0)
    ctx.restore()
    for dx in (-20, 20):
        ctx.arc(x + 6 + dx, y - 456 + bob, 6, 0, 2 * math.pi)
        set_cor(ctx, R.TINTA)
        ctx.fill()


def _corrente(ctx, t):
    """Raio-x: laço da corrente fechada com degraus presos e engrenagens."""
    # laço: topo diagonal, retorno diagonal, voltas nas pontas
    pts_top = [(X0 - 40, Y0 - 6), (X1 + 60, Y1 - 6)]
    pts_bot = [(X1 + 60, Y1 + 252), (X0 - 40, Y0 + 252)]
    ctx.move_to(*pts_top[0])
    ctx.line_to(*pts_top[1])
    ctx.arc(X1 + 60, Y1 + 123, 129, -math.pi / 2, math.pi / 2)
    ctx.line_to(*pts_bot[0])
    ctx.line_to(*pts_bot[1])
    ctx.arc(X0 - 40, Y0 + 123, 129, math.pi / 2, math.pi * 1.5)
    ctx.close_path()
    set_cor(ctx, (0.14, .34, .78, .10))
    ctx.fill_preserve()
    set_cor(ctx, AZUL)
    ctx.set_line_width(10)
    ctx.set_dash([26, 18], -t * 90)
    ctx.stroke()
    ctx.set_dash([])
    for gx, gy in ((X0 - 40, Y0 + 123), (X1 + 60, Y1 + 123)):
        for i in range(10):                    # engrenagem
            a = i * math.pi / 5 + t * .9
            ctx.move_to(gx + 62 * math.cos(a), gy + 62 * math.sin(a))
            ctx.line_to(gx + 88 * math.cos(a), gy + 88 * math.sin(a))
            set_cor(ctx, METAL_S)
            ctx.set_line_width(20)
            ctx.stroke()
        ctx.arc(gx, gy, 66, 0, 2 * math.pi)
        preencher(ctx, METAL, lw=8)
        ctx.arc(gx, gy, 22, 0, 2 * math.pi)
        preencher(ctx, METAL_S, lw=6)
    fase = (t * .55) % 1.0
    for i in range(7):
        u = (i + fase) / 7
        _degrau(ctx, X0 + (X1 - X0) * u - 40, Y0 + (Y1 - Y0) * u,
                destaque=(i == 3))
        x = X1 - (X1 - X0) * u - 40
        y = Y1 + 252 + (Y0 - Y1) * u
        _degrau(ctx, x, y, s=.92, invertido=True, destaque=(i == 3))


def _trilhas(ctx, t):
    """Zoom num degrau: duas rodinhas em duas trilhas."""
    # trilhas (dois perfis metálicos)
    for dy, rot in ((0, 'trilha da frente'), (150, 'trilha de trás')):
        ctx.move_to(90, 900 + dy)
        ctx.line_to(990, 700 + dy)
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(34)
        ctx.stroke()
        ctx.move_to(90, 900 + dy)
        ctx.line_to(990, 700 + dy)
        set_cor(ctx, METAL_E)
        ctx.set_line_width(22)
        ctx.stroke()
        ctx.save()                             # o nome corre junto do trilho
        ctx.translate(262, 916 + dy)
        ctx.rotate(-math.atan2(200, 900))
        texto(ctx, rot, 0, 0, 42, R.TEXTO_SUAVE, contorno=0)
        ctx.restore()
    # degrau grande com rodinhas
    bx, by = 430, 700
    _degrau(ctx, bx, by, s=2.1, destaque=True)
    for rx, ry in ((bx + 60, by + 118), (bx + 218, by + 232)):
        ctx.move_to(rx, by + 30)
        ctx.line_to(rx, ry)
        set_cor(ctx, METAL_S)
        ctx.set_line_width(22)
        ctx.stroke()
        ctx.arc(rx, ry, 52, 0, 2 * math.pi)
        preencher(ctx, '#23202E', lw=8)
        ctx.arc(rx, ry, 20, 0, 2 * math.pi)
        preencher(ctx, METAL, lw=6)
        for i in range(4):
            a = i * math.pi / 2 + t * 2.2
            ctx.move_to(rx, ry)
            ctx.line_to(rx + 44 * math.cos(a), ry + 44 * math.sin(a))
            set_cor(ctx, METAL)
            ctx.set_line_width(9)
            ctx.stroke()
    L.rotulo(ctx, 800, 500, ['rodinhas', 'mandam na postura'],
             alvo=(bx + 218, by + 232))


def _entra_no_pente(ctx, t):
    """Zoom no patamar de cima: a escadinha vai ficando plana, todos os pisos
    na mesma altura, e o degrau laranja passa por baixo da placa e some."""
    larg, plano, borda = 236, 800, 700

    def altura(x):                             # rampa que vira patamar
        k = max(0.0, 400 - x)
        return plano + (k * k / 320 if k < 160 else .5 * k + .0)

    fase = t * 190
    for i in range(-4, 5):
        x = 130 + fase - i * larg
        if not -larg < x < W:
            continue
        y, antes = altura(x + larg / 2), altura(x - larg / 2)
        laranja = i == 0
        # espelho: desce do piso até o piso do degrau de trás
        ctx.move_to(x + 6, y)
        ctx.curve_to(x + 26, y + (antes - y) * .4, x + 20,
                     y + (antes - y) * .8, x + 4, max(antes, y + 2) + 24)
        ctx.line_to(x + larg - 4, max(antes, y + 2) + 24)
        ctx.line_to(x + larg - 4, y)
        ctx.close_path()
        preencher(ctx, '#E88A5F' if laranja else METAL_E, lw=7)
        ret_arredondado(ctx, x, y - 24, larg - 4, 48, 12)
        preencher(ctx, '#F2A878' if laranja else METAL, lw=7)
        for j in range(8):                     # ranhuras do piso
            gx = x + 26 + j * 26
            ctx.move_to(gx, y - 17)
            ctx.line_to(gx, y + 17)
            set_cor(ctx, (0.25, .3, .42, .55))
            ctx.set_line_width(6)
            ctx.stroke()
        for gx in (x + 5, x + larg - 21):
            ctx.rectangle(gx, y - 18, 12, 36)
            preencher(ctx, AMARELO, lw=3)
    # piso do patamar: opaco, o degrau passa por trás dele
    ctx.rectangle(borda + 44, plano - 46, W - borda, 210)
    preencher(ctx, '#C9CFDD', lw=8)
    ctx.move_to(borda + 44, plano - 58)        # placa com os dentes do pente
    ctx.line_to(W + 20, plano - 58)
    ctx.line_to(W + 20, plano - 24)
    ctx.line_to(borda - 30, plano - 24)
    ctx.close_path()
    preencher(ctx, METAL_E, lw=7)
    for j in range(4):
        gx = borda - 24 + j * 26
        ctx.move_to(gx, plano - 26)
        ctx.line_to(gx + 20, plano - 26)
        ctx.line_to(gx + 8, plano + 4)
        ctx.close_path()
        preencher(ctx, METAL_S, lw=4)
    texto(ctx, 'placa de pente', 800, 530, 50, R.TINTA, contorno=0)
    seta(ctx, 850, 572, 850, 722, VERMELHO, lw=22)


def escada_rolante(ctx, t, dur, v):
    m = v.get('modo', 'contexto')
    if A.limpa(v):
        A.palco(ctx, v)
        _escada(ctx, t * 1.6, pessoa=True, destaque_u=.85)
        A.titulo(ctx, v, t)
        return
    seq = SEQ.get(m, SEQ['contexto'])
    R.cena_base(ctx, t, seq, REGUA, CLARA)
    R.chao(ctx, CHAO)
    if m == 'abertura':
        _escada(ctx, t, pessoa=True, destaque_u=.85)
        R.etiqueta(ctx, 880, 620, 700, 470, ['pente', 'o degrau some aqui'])
    elif m == 'contexto':
        texto(ctx, 'retorno escondido na estrutura', CX, 384, 46,
              R.TEXTO_SUAVE, contorno=0)
        _escada_em(ctx, t, 440, achata_topo=True, retorno=True)
    elif m in ('aposta', 'pausa'):
        fim = L.opcoes(ctx, v.get('opcoes', []), pausa=m == 'pausa')
        _escada_em(ctx, t, fim, achata_topo=True)
    elif m == 'corrente':
        with L.encaixe(ctx, 520, 570, 1375, xc=515):
            _corrente(ctx, t)
            alvo = ctx.user_to_device(430, 909)
        L.rotulo(ctx, 300, 430, ['corrente fechada', 'sem fim'],
                 alvo=ctx.device_to_user(*alvo))
    elif m == 'trilhas':
        _trilhas(ctx, t)
    elif m == 'velocidade':
        if v.get('valor'):
            L.placa(ctx, CX, 424, v['valor'], tam=72, cor_fundo='#FFD23F',
                    nota='velocidade típica')
        with L.encaixe(ctx, 530, 345, 1292, xc=532):
            _escada(ctx, t, pessoa=True)
            seta(ctx, 640, 1200, 880, 1002, VERMELHO, lw=28)
    elif m == 'passo':
        if v.get('valor'):
            L.placa(ctx, CX, 424, v['valor'], tam=72, cor_fundo='#FFD23F',
                    nota='de degrau pra degrau')
        with L.encaixe(ctx, 530, 345, 1292, xc=532):
            _escada(ctx, t)
            # cota entre dois degraus vizinhos
            x1, y1, x2, y2 = 470, 840, 588, 772
            ctx.move_to(x1, y1)
            ctx.line_to(x2, y2)
            set_cor(ctx, VERMELHO)
            ctx.set_line_width(13)
            ctx.stroke()
            for x, y in ((x1, y1), (x2, y2)):
                ctx.move_to(x, y - 30)
                ctx.line_to(x, y + 30)
                ctx.stroke()
    elif m == 'conta':
        fim = L.conta(ctx, v.get('valores', ['', '']),
                      v.get('operador', '÷'), v.get('resultado', ''),
                      nota=v.get('nota', ''), cor_resultado=VERMELHO, t=t)
        _escada_em(ctx, t, fim, achata_topo=True, destaque_u=.9)
    elif m == 'payoff':
        if v.get('valor'):
            L.placa(ctx, CX, 416, v['valor'], tam=80, cor_fundo=VERMELHO,
                    cor_texto='branco', giro=-.02)
        _escada_em(ctx, t, 530, achata_topo=True, pessoa=True,
                   destaque_u=.9)
        desenhar_reacao(ctx, t, v.get('reacao', 'olho_arregalado'),
                        x=850, y=CHAO - 6, s=230)
    elif m == 'cta':
        R.placa(ctx, CX, 404, 'SEGUE AÍ →', tam=64, cor_fundo=AZUL,
                cor_texto='branco')
        _escada_em(ctx, t, 500, pessoa=True)
    elif m == 'achata':
        with L.encaixe(ctx, 500, 345, 1292, xc=532) as s:
            _escada(ctx, t, achata_topo=True, destaque_u=.95)
            alvo = ctx.user_to_device(830, 640)
        L.rotulo(ctx, 700, 384, ['trilhas se aproximam', 'o degrau achata'],
                 alvo=ctx.device_to_user(*alvo))
    elif m == 'pente':
        _entra_no_pente(ctx, t)
    elif m == 'retorno':
        texto(ctx, 'retorno escondido na estrutura', CX, 384, 46,
              R.TEXTO_SUAVE, contorno=0)
        _escada_em(ctx, t, 440, retorno=True, achata_topo=True)
    elif m == 'callback':
        R.placa(ctx, 720, 410, 'DE NOVO?!', tam=72, cor_fundo='#FFD23F',
                giro=.03)
        _escada_em(ctx, t, 510, achata_topo=True, retorno=True)
    elif m == 'corrimao':
        texto(ctx, 'mão e pé na mesma velocidade', CX, 384, 46,
              R.TEXTO_SUAVE, contorno=0)
        _escada_em(ctx, t, 440, pessoa=True, corrimao=True)
    elif m == 'opiniao':
        L.placa(ctx, CX, 404, 'OPINIÃO DO CAPITÃO', tam=60,
                cor_fundo='#FFD23F')
        _escada_em(ctx, t, 500, pessoa=True)
    elif m == 'ressalva':
        if v.get('cartao'):
            L.placa(ctx, CX, 424, v['cartao'], tam=60, cor_fundo='#FFD23F',
                    nota='velocidade e passo variam')
        _escada_em(ctx, t, 540)
    elif m == 'fechamento':
        L.placa(ctx, CX, 408, v.get('veredito', ''), tam=62,
                cor_fundo=VERDE, cor_texto='branco', giro=-.015)
        _escada_em(ctx, t, 510, achata_topo=True, retorno=True, pessoa=True)
    # no payoff quem pula é o Capitão da cena; o da faixa já começa pousado,
    # senão o salto dele encosta na legenda falada
    R.fechar(ctx, t + (.55 if m == 'payoff' else 0), seq, REGUA, CLARA)
