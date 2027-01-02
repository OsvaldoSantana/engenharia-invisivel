"""Gelo boia, pedra afunda (EI-057) — direção prova-rigor.

Objeto pela geometria real: copo de vidro com água e cubo de gelo
translúcido cruzando a linha d'água (só a pontinha fora: 91,7%
submerso), pedra de granito facetada afundando com bolhas, e iceberg
com a parte submersa desenhada sob a superfície do mar. Número na tela
vem do visual do roteiro; valores são de tabela (OpenStax).
"""
import math
import random

import cairocffi as cairo

from . import rigor as R, rigor_abertura as A, rigor_livre as L
from .desenho import cor, preencher, ret_arredondado, set_cor, seta, texto
from .humor import desenhar_reacao

CX = 540
CHAO = 1240
REGUA, CLARA = '#1E7FB8', '#8FD0F2'
VERMELHO, AZUL, VERDE = '#B3371F', '#2456C8', '#0E7A5F'
AGUA, AGUA_E = '#2FA8E0', '#1668A0'

SEQ = {
    'abertura': (1, 'a pergunta', 'GELO BOIA?', VERMELHO, 'aposta'),
    'confissao': (2, 'eu apostei', 'ACHEI LEVEZA', AZUL, 'duvida'),
    'aposta': (3, 'a aposta', 'DENTRO OU FORA?', AZUL, 'aposta'),
    'pausa': (4, 'pausa e comenta', 'SEU CHUTE?', AZUL, 'aposta'),
    'agua': (6, 'a tabela', 'ÁGUA: 1.000', AZUL, 'neutro'),
    'pedra': (7, 'a tabela', 'GRANITO: 2.700', VERMELHO, 'espanto'),
    'mecanismo': (8, 'o mecanismo', 'DENSIDADE MANDA', AZUL, 'neutro'),
    'conta': (9, 'a conta', 'DIVIDE AÍ', AZUL, 'neutro'),
    'payoff': (10, 'o truque', 'SÓ 8,3% FORA!', VERMELHO, 'susto'),
    'iceberg': (11, 'escala maior', 'ICEBERG IGUAL', AZUL, 'espanto'),
    'mar': (12, 'água do mar', 'APARECE MAIS', VERDE, 'ironia'),
    'callback': (14, 'de novo?!', 'ÁGUA ESCONDE', AZUL, 'ironia'),
    'correcao': (15, 'a correção', 'A CONTA VENCEU', VERDE, 'vitoria'),
    'ressalva': (16, 'ressalva honesta', 'VALOR DE TABELA', VERMELHO, 'neutro'),
    'opiniao': (17, 'eu acho', 'DESCONFIO DO BONITO', VERDE, 'ironia'),
    'veredito': (18, 'veredito', 'MENOS DENSO, BOIA', VERDE, 'veredito'),
    'fechamento': (19, 'veredito', 'MENOS DENSO, BOIA', VERDE, 'veredito'),
}


def _seq(v):
    m = v.get('modo', 'abertura')
    if m == 'gelo':
        return ((13, 'segue aí', 'PRÓXIMO RAIO-X', AZUL, 'veredito')
                if v.get('tela') else
                (5, 'a tabela', 'GELO: 917', AZUL, 'neutro'))
    return SEQ.get(m, SEQ['abertura'])


def _area(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1]
                   for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def _acima(pts, y):
    """Parte do contorno acima da linha y (y cresce para baixo)."""
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if a[1] <= y:
            out.append(a)
        if (a[1] - y) * (b[1] - y) < 0:
            k = (y - a[1]) / (b[1] - a[1])
            out.append((a[0] + k * (b[0] - a[0]), y))
    return out


def _mergulho(lado, giro, fora=.083):
    """Quanto o centro do cubo fica abaixo da água para ``fora`` da
    silhueta desenhada aparecer: o desenho obedece ao número falado."""
    m, d = lado / 2, lado * .22
    c, s = math.cos(giro), math.sin(giro)
    cont = [(x * c - y * s, x * s + y * c) for x, y in
            ((-m, m), (-m, -m), (-m + d, -m - d), (m + d, -m - d),
             (m + d, m - d), (m, m))]
    topo, fundo = min(p[1] for p in cont), max(p[1] for p in cont)
    total = _area(cont)
    for _ in range(30):
        y = (topo + fundo) / 2
        if _area(_acima(cont, y)) > fora * total:
            fundo = y
        else:
            topo = y
    return -y


def _cubo_gelo(ctx, cx, cy, lado, giro=0.0, alfa=1.0, seed=3):
    """Cubo de gelo translúcido: faces, arestas, bolhas internas, brilho."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(giro)
    d = lado * .22                             # deslocamento da face trás
    frente = [(-lado / 2, -lado / 2), (lado / 2, -lado / 2),
              (lado / 2, lado / 2), (-lado / 2, lado / 2)]
    tras = [(x + d, y - d) for x, y in frente]
    for pts, c, a in ((tras, '#BFE3F5', .55),
                      ([frente[0], tras[0], tras[1], frente[1]],
                       '#E8F6FD', .8),
                      ([frente[1], tras[1], tras[2], frente[2]],
                       '#A8D8F0', .7),
                      (frente, '#DFF2FC', .62)):
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        set_cor(ctx, (*cor(c), a * alfa))
        ctx.fill_preserve()
        set_cor(ctx, (0.1, .42, .68, .9 * alfa))
        ctx.set_line_width(6)
        ctx.stroke()
    rnd = random.Random(seed)                  # bolhas de ar no gelo
    for _ in range(16):
        x = rnd.uniform(-lado / 2 + 18, lado / 2 - 18)
        y = rnd.uniform(-lado / 2 + 18, lado / 2 - 18)
        ctx.arc(x, y, rnd.uniform(3, 9), 0, 2 * math.pi)
        set_cor(ctx, (1, 1, 1, .75 * alfa))
        ctx.fill()
    ctx.move_to(-lado / 2 + 26, -lado / 2 + 60)   # brilho diagonal
    ctx.line_to(-lado / 2 + 86, -lado / 2 + 18)
    set_cor(ctx, (1, 1, 1, .9 * alfa))
    ctx.set_line_width(13)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    ctx.restore()


def _copo(ctx, t, cx=540, base=1240, w=560, h=680, gelo=True,
          pedra=False, nivel=.78, k_gelo=None):
    """Copo de vidro: parede dupla, água com superfície ondulada, gelo
    na linha d'água (8,3% fora) e/ou pedra no fundo."""
    topo = base - h
    # água
    agua_y = base - h * nivel
    ctx.move_to(cx - w / 2 + 26, agua_y)
    for i in range(13):
        x = cx - w / 2 + 26 + (w - 52) * i / 12
        ctx.line_to(x, agua_y + 7 * math.sin(t * 3 + i * 1.1))
    ctx.line_to(cx + w / 2 - 52, base - 34)
    ctx.line_to(cx - w / 2 + 52, base - 34)
    ctx.close_path()
    g = cairo.LinearGradient(0, agua_y, 0, base)
    g.add_color_stop_rgba(0, *cor(AGUA), .55)
    g.add_color_stop_rgba(1, *cor(AGUA_E), .8)
    ctx.set_source(g)
    ctx.fill()
    if pedra:
        _pedra(ctx, cx + 90, base - 130, 210, giro=.4)
        _bolhas(ctx, t, cx + 90, base - 240, n=7)
    if gelo:
        bob = 2 * math.sin(t * 1.8)
        # cubos cruzando a superfície: só a pontinha (8,3%) fora
        k = k_gelo or .8 * w / 560             # o gelo cabe no copo
        _cubo_gelo(ctx, cx - 82 * k, agua_y + _mergulho(300 * k, -.06) + bob, 300 * k,
                   giro=-.06)
        _cubo_gelo(ctx, cx + 142 * k, agua_y + _mergulho(180 * k, .14) - bob, 180 * k,
                   giro=.14, seed=9)
        # água translúcida por cima da parte submersa do gelo
        ctx.move_to(cx - w / 2 + 26, agua_y)
        for i in range(13):
            x = cx - w / 2 + 26 + (w - 52) * i / 12
            ctx.line_to(x, agua_y + 7 * math.sin(t * 3 + i * 1.1))
        ctx.line_to(cx + w / 2 - 52, base - 34)
        ctx.line_to(cx - w / 2 + 52, base - 34)
        ctx.close_path()
        set_cor(ctx, (*cor(AGUA), .34))
        ctx.fill()
        # linha d'água destacada
        ctx.move_to(cx - w / 2 + 10, agua_y)
        ctx.line_to(cx + w / 2 - 10, agua_y)
        set_cor(ctx, (1, 1, 1, .85))
        ctx.set_line_width(6)
        ctx.set_dash([22, 16], 0)
        ctx.stroke()
        ctx.set_dash([])
    # vidro (parede + fundo grosso + borda)
    ctx.move_to(cx - w / 2, topo)
    ctx.line_to(cx - w / 2 + 52, base)
    ctx.line_to(cx + w / 2 - 52, base)
    ctx.line_to(cx + w / 2, topo)
    set_cor(ctx, (0.35, .55, .72, .9))
    ctx.set_line_width(13)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.move_to(cx - w / 2 + 52, base - 40)
    ctx.line_to(cx + w / 2 - 52, base - 40)
    set_cor(ctx, (0.35, .55, .72, .55))
    ctx.set_line_width(9)
    ctx.stroke()
    ctx.save()                                 # brilho do vidro
    ctx.translate(cx - w / 2 + 74, topo + 120)
    ctx.rotate(.06)
    ret_arredondado(ctx, -13, 0, 26, h - 300, 13)
    set_cor(ctx, (1, 1, 1, .5))
    ctx.fill()
    ctx.restore()
    R.sombra_chao(ctx, cx, base + 14, w * .52)
    return agua_y


def _pedra(ctx, cx, cy, s, giro=0.0):
    """Granito facetado com pintas de quartzo/feldspato."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(giro)
    pts = [(-.5, -.18), (-.34, -.46), (.08, -.52), (.44, -.3),
           (.52, .08), (.3, .44), (-.12, .52), (-.46, .3)]
    ctx.move_to(pts[0][0] * s, pts[0][1] * s)
    for x, y in pts[1:]:
        ctx.line_to(x * s, y * s)
    ctx.close_path()
    g = cairo.LinearGradient(-s / 2, -s / 2, s / 2, s / 2)
    g.add_color_stop_rgb(0, *cor('#8A8FA3'))
    g.add_color_stop_rgb(1, *cor('#4A4E63'))
    ctx.set_source(g)
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(8)
    ctx.stroke()
    for a, b in (((-.34, -.46), (-.05, -.05)), ((.44, -.3), (-.05, -.05)),
                 ((-.05, -.05), (.3, .44)), ((-.05, -.05), (-.46, .3))):
        ctx.move_to(a[0] * s, a[1] * s)
        ctx.line_to(b[0] * s, b[1] * s)
        set_cor(ctx, (0.12, .13, .22, .55))
        ctx.set_line_width(5)
        ctx.stroke()
    rnd = random.Random(21)
    for _ in range(46):                        # pintas do granito
        x, y = rnd.uniform(-.42, .42) * s, rnd.uniform(-.42, .42) * s
        ctx.arc(x, y, rnd.uniform(2.5, 6.5), 0, 2 * math.pi)
        set_cor(ctx, (1, .92, .85, rnd.uniform(.35, .8)))
        ctx.fill()
    ctx.restore()


def _bolhas(ctx, t, x, y_base, n=8, altura=340):
    rnd = random.Random(5)
    for i in range(n):
        bx = x + rnd.uniform(-70, 70)
        y = y_base - ((t * 150 + i * altura / n) % altura)
        ctx.arc(bx + 8 * math.sin(t * 4 + i), y, rnd.uniform(7, 17),
                0, 2 * math.pi)
        set_cor(ctx, (1, 1, 1, .28))
        ctx.fill_preserve()
        set_cor(ctx, (1, 1, 1, .8))
        ctx.set_line_width(3.5)
        ctx.stroke()


def _mar(ctx, t, y=760, cor_mar=AGUA):
    """Superfície do mar com ondas, da linha d'água pra baixo."""
    ctx.move_to(0, y)
    for i in range(25):
        x = W_ * i / 24
        ctx.line_to(x, y + 10 * math.sin(t * 2.2 + i * 1.3))
    ctx.line_to(W_, CHAO + 60)
    ctx.line_to(0, CHAO + 60)
    ctx.close_path()
    g = cairo.LinearGradient(0, y, 0, CHAO + 60)
    g.add_color_stop_rgba(0, *cor(cor_mar), .5)
    g.add_color_stop_rgba(1, *cor(AGUA_E), .88)
    ctx.set_source(g)
    ctx.fill()
    ctx.move_to(0, y)                          # linha d'água
    for i in range(25):
        x = W_ * i / 24
        ctx.line_to(x, y + 10 * math.sin(t * 2.2 + i * 1.3))
    set_cor(ctx, (1, 1, 1, .9))
    ctx.set_line_width(7)
    ctx.stroke()


W_ = 1080


# contorno do iceberg: a parte de baixo é fixa e a de cima tem a altura que
# faz a área de fora ser a fração falada (8,3% na água doce, 10,5% no mar)
BAIXO = [(-150, 0), (-310, 95), (-290, 250), (-170, 370), (20, 440),
         (190, 340), (300, 190), (270, 70), (150, 0)]
CIMA = [(-150, 0), (-96, .62), (-30, 1), (48, .74), (150, 0)]


def _iceberg(ctx, t, cx=540, y_agua=760, s=1.0, fracao_fora=.083):
    """Iceberg: pontinha facetada fora, massa enorme submersa (raio-x)."""
    bob = 3 * math.sin(t * 1.4)
    alt = (_area(BAIXO) * fracao_fora / (1 - fracao_fora)
           / _area(CIMA))
    ctx.save()
    ctx.translate(cx, y_agua + bob)
    ctx.scale(s, s)
    ctx.move_to(*BAIXO[0])
    for p in BAIXO[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    preencher(ctx, '#A8D8F0', lw=8)
    for a, b in (((-150, 0), (-60, 200)), ((-60, 200), (20, 440)),
                 ((-60, 200), (-290, 250)), ((150, 0), (110, 210)),
                 ((110, 210), (20, 440)), ((110, 210), (300, 190))):
        ctx.move_to(*a)
        ctx.line_to(*b)
        set_cor(ctx, (0.35, .62, .85, .5))
        ctx.set_line_width(5)
        ctx.stroke()
    ctx.move_to(*CIMA[0])
    for x, y in CIMA[1:]:
        ctx.line_to(x, -y * alt)
    ctx.close_path()
    g = cairo.LinearGradient(-150, 0, 150, 0)
    g.add_color_stop_rgb(0, *cor('#DFF2FC'))
    g.add_color_stop_rgb(.55, *cor('#FFFFFF'))
    g.add_color_stop_rgb(1, *cor('#BFE3F5'))
    ctx.set_source(g)
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(8)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.move_to(-30, -alt)
    ctx.line_to(10, 0)
    set_cor(ctx, (0.35, .62, .85, .6))
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()


def gelo_boia(ctx, t, dur, v):
    m = v.get('modo', 'abertura')
    if A.limpa(v):
        A.palco(ctx, v)
        cai = min(1.0, max(0.0, t - .1) / .9) ** 2      # a pedra afunda enquanto o gelo fica
        _copo(ctx, t * 1.8, cx=CX, w=620, h=720, k_gelo=1.0)
        _pedra(ctx, CX + 20, 480 + 630 * cai, 210, giro=.4 + cai)
        A.titulo(ctx, v, t)
        return
    seq = _seq(v)
    R.cena_base(ctx, t, seq, REGUA, CLARA)
    R.chao(ctx, CHAO)
    if m == 'abertura':
        _copo(ctx, t, cx=430, pedra=True)
        R.etiqueta(ctx, 370, 640, 220, 470,
                   ['gelo na linha d’água', 'pedra no fundo'])
    elif m == 'confissao':
        R.placa(ctx, CX, 408, 'EU APOSTEI:', tam=64, cor_fundo='#FFD23F')
        texto(ctx, 'gelo é leve, e pronto', CX, 516, 50, R.TEXTO_SUAVE,
              contorno=0)
        _copo(ctx, t, cx=CX, w=540, h=650, base=1236)
    elif m in ('aposta', 'pausa'):
        fim = L.opcoes(ctx, [('QUASE TUDO DENTRO', 'ciano'),
                             ('QUASE TUDO FORA', 'vermelho')],
                       pausa=m == 'pausa')
        _copo(ctx, t, cx=CX, w=500, h=1236 - fim - 10, base=1236)
    elif m == 'gelo':
        _copo(ctx, t, cx=CX, pedra=False, base=1236)
        if v.get('tela'):
            R.placa(ctx, CX, 412, 'SEGUE AÍ →', tam=64, cor_fundo=AZUL,
                    cor_texto='branco')
        elif v.get('valor'):
            L.placa(ctx, CX, 428, v['valor'], tam=72, cor_fundo='#DFF2FC',
                    nota=v.get('nota', ''))
    elif m == 'agua':
        _copo(ctx, t, cx=CX, gelo=False, pedra=False, base=1236)
        _bolhas(ctx, t, CX, 1120, n=6, altura=400)
        if v.get('valor'):
            L.placa(ctx, CX, 428, v['valor'], tam=72, cor_fundo=AZUL,
                    cor_texto='branco', nota=v.get('nota', ''))
    elif m == 'pedra':
        _copo(ctx, t, cx=470, gelo=False, pedra=True, base=1236)
        seta(ctx, 860, 640, 860, 1000, VERMELHO, lw=26)
        if v.get('valor'):
            L.placa(ctx, CX, 428, v['valor'], tam=72, cor_fundo='#4A4E63',
                    cor_texto='branco', nota=v.get('nota', ''))
    elif m == 'mecanismo':
        texto(ctx, 'menos denso sobe', 320, 520, 46, VERDE, contorno=0)
        _copo(ctx, t, cx=320, w=460, h=640, base=1236, pedra=True)
        seta(ctx, 300, 960, 300, 710, VERDE, lw=24)     # empuxo sobe
        _pedra(ctx, 800, 620, 170, giro=.3)
        seta(ctx, 800, 730, 800, 980, VERMELHO, lw=24)  # peso desce
        texto(ctx, 'mais denso desce', 790, 1050, 46, VERMELHO, contorno=0)
    elif m == 'conta':
        fim = L.conta(ctx, v.get('valores', ['', '']), '÷',
                      v.get('resultado', ''), nota=v.get('nota', ''),
                      cor_resultado=AZUL, t=t)
        _copo(ctx, t, cx=CX, w=460, h=1236 - fim - 14, base=1236)
    elif m == 'payoff':
        if v.get('valor'):
            L.placa(ctx, CX, 416, v['valor'], tam=84, cor_fundo=VERMELHO,
                    cor_texto='branco', giro=-.02)
        agua_y = _copo(ctx, t, cx=340, w=540, h=660, base=1236)
        # régua da fração fora × dentro
        x = 680
        ctx.rectangle(x, agua_y - 36, 54, 36)       # 36 de 434 = 8,3%
        preencher(ctx, '#FFFFFF', lw=6)
        ctx.rectangle(x, agua_y, 54, 398)
        preencher(ctx, AGUA, lw=6)
        texto(ctx, 'fora', x + 27, agua_y - 76, 44, R.TINTA, contorno=0)
        texto(ctx, 'dentro', x + 27, agua_y + 444, 44, R.TEXTO_SUAVE,
              contorno=0)
        desenhar_reacao(ctx, t, v.get('reacao', 'freeze'),
                        x=900, y=CHAO - 6, s=250)
    elif m in ('iceberg', 'mar', 'callback'):
        _iceberg(ctx, t, fracao_fora=.105 if m == 'mar' else .083)
        _mar(ctx, t, y=760, cor_mar='#1E7FB8' if m == 'mar' else AGUA)
        if m == 'iceberg':
            L.rotulo(ctx, 838, 1186, ['a maior parte', 'escondida embaixo'],
                     alvo=(600, 960), claro=True)
        elif m == 'mar':
            L.placa(ctx, CX, 400, '10,5% FORA NO MAR', tam=62,
                    cor_fundo=VERDE, cor_texto='branco')
            texto(ctx, 'água do mar é mais densa: 1.025 kg/m³', CX, 504,
                  44, R.TEXTO_SUAVE, contorno=0)
        else:
            R.placa(ctx, 720, 420, 'DE NOVO?!', tam=72,
                    cor_fundo='#FFD23F', giro=.03)
    elif m == 'correcao':
        L.placa(ctx, CX, 420, 'QUASE TUDO SUBMERSO', tam=60,
                cor_fundo=VERDE, cor_texto='branco')
        _copo(ctx, t, cx=CX, base=1236)
    elif m == 'ressalva':
        L.placa(ctx, CX, 408, v.get('texto', ''), tam=62,
                cor_fundo='#FFD23F', giro=-.015)
        texto(ctx, 'bolha e temperatura mexem', CX, 516, 48, R.TEXTO_SUAVE,
              contorno=0)
        _copo(ctx, t, cx=CX, w=540, h=650, base=1236, pedra=False)
    elif m == 'opiniao':
        L.placa(ctx, CX, 420, 'OPINIÃO DO CAPITÃO', tam=60,
                cor_fundo='#FFD23F')
        _copo(ctx, t, cx=CX, base=1236, pedra=True)
    elif m in ('veredito', 'fechamento'):
        _iceberg(ctx, t, cx=CX, s=.92)
        _mar(ctx, t, y=760)
        L.placa(ctx, CX, 400, v.get('texto', 'MENOS DENSO, BOIA'), tam=60,
                cor_fundo=VERDE, cor_texto='branco', giro=-.015)
        if v.get('cta'):
            texto(ctx, 'manda foto ou pergunta', CX, 514, 48,
                  R.TEXTO_SUAVE, contorno=0)
    # no payoff quem pula é o Capitão da cena; o da faixa já começa pousado,
    # senão o salto dele encosta na legenda falada
    R.fechar(ctx, t + (.55 if m == 'payoff' else 0), seq, REGUA, CLARA)
