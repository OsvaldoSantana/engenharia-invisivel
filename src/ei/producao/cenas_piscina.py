"""Piscina olímpica e baldes (EI-050, F6) — direção prova-rigor.

Direção aprovada pelo titular em 30/12/2026 (prova-rigor do EI-049):
objeto desenhado pela geometria real, reconhecível em 1 s; fundo claro
quente de papel pautado; cena numerada com palavra gigante; placas de
projeto; assinatura de marca em faixa tinta com grade, Capitão
Prancheta Viva vazando da faixa e carimbo "a conta aparece".

A piscina olímpica entra pela geometria dela: 50 m de comprimento,
10 raias com cordas de boias, blocos de partida numerados,
bandeirinhas de costas a 5 m das pontas, escada de inox, deck e
parede de azulejos, linhas de fundo com T. O balde entra como balde:
tronco de cone com aro na boca, água rente tremendo, alça de arame
com pegador, nervuras e base. Cada modo é um plano de verdade
(geral oblíquo, planta, corte, close, comparação, caixa isométrica),
não o mesmo enquadramento com cartão trocado.

Números na tela vêm do visual do roteiro (palavra/valor/nota,
conferidos por fatos.conferir); constante aqui é só proporção de
desenho e numeração de raia/bloco. A placa tinta atrás da legenda
(y≈1262–1452) é o fundo de leitura da legenda palavra a palavra;
a faixa de assinatura fica em y=1612, como na prova.
"""
import math
import random

import cairocffi as cairo

from .desenho import (clamp, cor, ease_out_back, ease_out_cubic,
                      largura_texto, pop, preencher, ret_arredondado,
                      set_cor, texto)
from .mascote import mascote

W, H, CX = 1080, 1920, 540
PAPEL = '#FFF6E9'
TINTA = '#171233'
BARRO = '#C1502E'
BARRO_E = '#8F3418'
BARRO_C = '#E88A5F'
AZUL = '#2456C8'
AGUA = '#2FA8E0'
AGUA_E = '#14719E'
AGUA_C = '#8FD8F7'
AZULEJO = '#DCEBF2'
CREME = '#F3E3C2'
VERDE = '#0E7A5F'
VERMELHO = '#B3371F'
AMARELO = '#FFD23F'
MARROM_TXT = '#5A4A3A'

# (modo, palavra) -> (número da cena, cor da palavra, expressão do Capitão)
_CENAS = {
    ('abertura', 'QUANTOS BALDES?'): ('01', VERMELHO, 'aposta'),
    ('contexto', 'PASSA DE 100 MIL'): ('02', AZUL, 'ironia'),
    ('aposta', 'MAIS OU MENOS?'): ('03', VERMELHO, 'aposta'),
    ('pausa', 'PAUSA E COMENTA'): ('04', AZUL, 'duvida'),
    ('medida', '50 METROS'): ('05', AZUL, 'neutro'),
    ('medida', '25 METROS'): ('06', AZUL, 'neutro'),
    ('medida', '2 METROS'): ('07', VERDE, 'neutro'),
    ('conta', '2.500 m³'): ('08', AZUL, 'neutro'),
    ('litros', '2,5 MILHÕES'): ('09', AZUL, 'espanto'),
    ('balde', 'BALDE DE 10 L'): ('10', BARRO, 'neutro'),
    ('payoff', '250 MIL BALDES'): ('11', VERMELHO, 'espanto'),
    ('cta', 'SEGUE A CONTA'): ('12', VERDE, 'aposta'),
    ('ritmo', '1 POR MINUTO'): ('13', AZUL, 'neutro'),
    ('dias', '174 DIAS'): ('14', VERMELHO, 'espanto'),
    ('callback', 'DE NOVO?!'): ('15', BARRO, 'ironia'),
    ('contexto', 'RESSALVA HONESTA'): ('16', VERDE, 'duvida'),
    ('ressalva', '2,5 METROS'): ('17', VERDE, 'neutro'),
    ('sensibilidade', '312.500 BALDES'): ('18', VERMELHO, 'espanto'),
    ('veredito', 'VEREDITO'): ('19', VERMELHO, 'veredito'),
    ('opiniao', 'MANGUEIRA!'): ('20', AZUL, 'ironia'),
    ('fechamento', 'MANDA A PAUTA'): ('21', VERDE, 'vitoria'),
}


# ---------------------------------------------------------------- moldura
def _fundo(ctx):
    set_cor(ctx, PAPEL)
    ctx.paint()
    for gx in range(54, W, 108):  # papel pautado discreto
        set_cor(ctx, (0.55, .65, .95, .10))
        ctx.set_line_width(2)
        ctx.move_to(gx, 0)
        ctx.line_to(gx, 1612)
        ctx.stroke()


def _cabecalho(ctx, num, rotulo, palavra, cor_palavra):
    texto(ctx, f'// {num} — {rotulo}', 64, 92, 42, '#8A6A4F',
          ancora='esquerda', contorno=0)
    tam = 118
    larg = largura_texto(ctx, palavra, tam)
    # teto de 880: com o zoom de câmera da montagem, palavra mais
    # larga encosta nas margens de 5% do QA de texto
    if larg > 880:
        tam = tam * 880 / larg
    texto(ctx, palavra, 60, 232, tam, cor_palavra, ancora='esquerda',
          contorno=0)
    ctx.save()
    ctx.translate(66, 298)
    ctx.rotate(-.012)
    ret_arredondado(ctx, 0, 0, min(430, larg * tam / 118), 16, 8)
    preencher(ctx, BARRO, lw=0)
    ctx.restore()


def _placa(ctx, x, y, w, h, rotulo, fundo='branco', cor_txt=TINTA,
           tam=52, giro=0.0, sub=None):
    """Placa de projeto: papel branco, contorno tinta, sombra dura."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(giro)
    ret_arredondado(ctx, -w / 2 + 10, -h / 2 + 12, w, h, 22)
    preencher(ctx, (0.09, .07, .2, .20), lw=0)
    ret_arredondado(ctx, -w / 2, -h / 2, w, h, 22)
    preencher(ctx, fundo, lw=7)
    if sub:
        texto(ctx, rotulo, 0, -h / 4 + 4, tam, cor_txt, contorno=0,
              largura_max=w - 44)
        texto(ctx, sub, 0, h / 4 + 6, tam * .72, MARROM_TXT, contorno=0,
              largura_max=w - 44)
    else:
        texto(ctx, rotulo, 0, 0, tam, cor_txt, contorno=0,
              largura_max=w - 44)
    ctx.restore()


def _placa_legenda(ctx):
    """Placa tinta atrás da legenda (y 1350): leitura sobre o papel."""
    ret_arredondado(ctx, 70, 1262, W - 140, 190, 26)
    preencher(ctx, TINTA, lw=0)
    ctx.save()
    ret_arredondado(ctx, 70, 1262, W - 140, 190, 26)
    ctx.clip()
    set_cor(ctx, (0.45, .62, 1, .13))
    ctx.set_line_width(2)
    for gx in range(70, W - 70, 54):
        ctx.move_to(gx, 1262)
        ctx.line_to(gx, 1452)
        ctx.stroke()
    for gy in range(1262, 1453, 54):
        ctx.move_to(70, gy)
        ctx.line_to(W - 70, gy)
        ctx.stroke()
    ctx.restore()
    ctx.rectangle(70, 1262, W - 140, 10)
    preencher(ctx, BARRO, lw=0)


def _assinatura(ctx, t, expressao):
    y0 = 1612
    ctx.rectangle(0, y0, W, H - y0)
    preencher(ctx, TINTA, lw=0)
    set_cor(ctx, (0.45, .62, 1, .13))
    ctx.set_line_width(2)
    for gx in range(0, W + 1, 54):
        ctx.move_to(gx, y0)
        ctx.line_to(gx, H)
        ctx.stroke()
    for gy in range(y0, H + 1, 54):
        ctx.move_to(0, gy)
        ctx.line_to(W, gy)
        ctx.stroke()
    # régua de barro no topo da faixa, cor da conta
    ctx.rectangle(0, y0, W, 12)
    preencher(ctx, BARRO, lw=0)
    for gx in range(27, W, 54):
        ctx.rectangle(gx, y0, 4, 22)
        preencher(ctx, BARRO_C, lw=0)
    mascote(ctx, 178, 1912, 348, t, expressao=expressao, falando=True,
            olhar=(.55, -.5))
    texto(ctx, 'ENGENHARIA', 672, 1726, 82, 'branco', contorno=0)
    texto(ctx, 'INVISÍVEL', 672, 1814, 82, BARRO_C, contorno=0)
    ctx.save()
    ctx.translate(856, 1888)
    ctx.rotate(-.055)
    ret_arredondado(ctx, -196, -40, 392, 80, 14)
    set_cor(ctx, (*cor(BARRO), .16))
    ctx.fill_preserve()
    set_cor(ctx, BARRO_C)
    ctx.set_line_width(5)
    ctx.stroke()
    texto(ctx, 'a conta aparece', 0, 2, 44, '#FFD9C4', contorno=0)
    ctx.restore()
    texto(ctx, '@engenhariainvisivelraiox', 452, 1888, 26, '#9FB4E8',
          contorno=0)


def _etiqueta(ctx, x, y, rotulo, alvo_x, alvo_y, tam=38):
    """Etiqueta didática com linha até o ponto (capa/canal da prova)."""
    ctx.move_to(alvo_x, alvo_y)
    ctx.line_to(x, y + 26)
    set_cor(ctx, TINTA)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.arc(alvo_x, alvo_y, 8, 0, 2 * math.pi)
    set_cor(ctx, TINTA)
    ctx.fill()
    texto(ctx, rotulo, x, y, tam, TINTA, contorno=0)


def _cota_h(ctx, x1, x2, y, rotulo, cor_cota=AZUL, tam=64):
    for x, sgn in ((x1, 1), (x2, -1)):
        ctx.move_to(x, y - 26)
        ctx.line_to(x, y + 26)
        set_cor(ctx, cor_cota)
        ctx.set_line_width(6)
        ctx.stroke()
        ctx.move_to(x, y)
        ctx.line_to(x + sgn * 34, y - 15)
        ctx.line_to(x + sgn * 34, y + 15)
        ctx.close_path()
        preencher(ctx, cor_cota, lw=0)
    ctx.move_to(x1, y)
    ctx.line_to(x2, y)
    set_cor(ctx, cor_cota)
    ctx.set_line_width(7)
    ctx.stroke()
    if rotulo:
        _placa(ctx, (x1 + x2) / 2, y, 300, 96, rotulo, tam=tam)


def _cota_v(ctx, x, y1, y2, rotulo, cor_cota=VERDE, tam=60):
    for y, sgn in ((y1, 1), (y2, -1)):
        ctx.move_to(x - 26, y)
        ctx.line_to(x + 26, y)
        set_cor(ctx, cor_cota)
        ctx.set_line_width(6)
        ctx.stroke()
        ctx.move_to(x, y)
        ctx.line_to(x - 15, y + sgn * 34)
        ctx.line_to(x + 15, y + sgn * 34)
        ctx.close_path()
        preencher(ctx, cor_cota, lw=0)
    ctx.move_to(x, y1)
    ctx.line_to(x, y2)
    set_cor(ctx, cor_cota)
    ctx.set_line_width(7)
    ctx.stroke()
    if rotulo:
        _placa(ctx, x, (y1 + y2) / 2, 260, 96, rotulo, tam=tam)


# ------------------------------------------------------------------- balde
def _balde(ctx, x, y_base, s, t, cor_balde='#E86A17', cheio=True,
           rotulo=None, fase=0.0):
    """Balde de limpeza reconhecível: tronco de cone, aro na boca com
    elipse de água, alça de arame com pegador, nervuras, base.
    (x, y_base) = base; s = altura do corpo."""
    bob = 4 * math.sin(t * 3.1 + fase)
    ctx.save()
    ctx.translate(x, y_base + bob)
    # sombra
    ctx.save()
    ctx.translate(0, 6)
    ctx.scale(1, .16)
    ctx.arc(0, 0, .40 * s, 0, 2 * math.pi)
    ctx.restore()
    set_cor(ctx, (0.09, .07, .2, .20))
    ctx.fill()
    # alça de arame atrás da boca, com pegador no topo
    ctx.arc(0, -s, .47 * s, math.pi * 1.04, math.pi * 1.96)
    preencher(ctx, None, lw=max(5, s * .035), stroke=cor('#5B7189'))
    ret_arredondado(ctx, -.16 * s, -s - .50 * s, .32 * s, .09 * s,
                    .045 * s)
    preencher(ctx, '#33475E', lw=max(4, s * .02))
    # corpo tronco de cone com sombreamento lateral
    ctx.move_to(-.44 * s, -s)
    ctx.line_to(.44 * s, -s)
    ctx.line_to(.33 * s, 0)
    ctx.line_to(-.33 * s, 0)
    ctx.close_path()
    g = cairo.LinearGradient(-.44 * s, 0, .44 * s, 0)
    base = cor(cor_balde)
    g.add_color_stop_rgb(0, *(c * .62 for c in base))
    g.add_color_stop_rgb(.32, *base)
    g.add_color_stop_rgb(.55, *(min(1, c * 1.22) for c in base))
    g.add_color_stop_rgb(1, *(c * .7 for c in base))
    ctx.set_source(g)
    ctx.fill_preserve()
    set_cor(ctx, TINTA)
    ctx.set_line_width(max(5, s * .03))
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    # nervuras verticais seguindo o cone
    ctx.save()
    ctx.move_to(-.44 * s, -s)
    ctx.line_to(.44 * s, -s)
    ctx.line_to(.33 * s, 0)
    ctx.line_to(-.33 * s, 0)
    ctx.close_path()
    ctx.clip()
    for fx in (-.28, -.14, 0, .14, .28):
        ctx.move_to(fx * s * 1.25, -s)
        ctx.line_to(fx * s, 0)
        set_cor(ctx, (0, 0, 0, .16))
        ctx.set_line_width(max(3, s * .018))
        ctx.stroke()
    ctx.rectangle(-.44 * s, -.16 * s, .88 * s, .05 * s)  # aro da base
    set_cor(ctx, (0, 0, 0, .20))
    ctx.fill()
    ctx.restore()
    # boca: aro elíptico + água rente tremendo
    ctx.save()
    ctx.translate(0, -s)
    ctx.scale(1, .24)
    ctx.arc(0, 0, .44 * s, 0, 2 * math.pi)
    ctx.restore()
    preencher(ctx, cor_balde, lw=max(5, s * .03))
    if cheio:
        tremor = 1 + .03 * math.sin(t * 7 + fase)
        ctx.save()
        ctx.translate(0, -s)
        ctx.scale(tremor, .20 * tremor)
        ctx.arc(0, 0, .385 * s, 0, 2 * math.pi)
        ctx.restore()
        g2 = cairo.LinearGradient(-.4 * s, 0, .4 * s, 0)
        g2.add_color_stop_rgb(0, *cor(AGUA_E))
        g2.add_color_stop_rgb(.5, *cor(AGUA_C))
        g2.add_color_stop_rgb(1, *cor(AGUA))
        ctx.set_source(g2)
        ctx.fill()
        ctx.save()  # brilho na água
        ctx.translate(-.16 * s, -s - .02 * s)
        ctx.scale(1, .3)
        ctx.arc(0, 0, .13 * s, 0, 2 * math.pi)
        ctx.restore()
        set_cor(ctx, (1, 1, 1, .75))
        ctx.fill()
    if rotulo:
        _placa(ctx, 0, -.52 * s, .62 * s, .30 * s, rotulo,
               tam=.20 * s, giro=-.03)
    ctx.restore()


def _gota(ctx, x, y, r, alfa=.95):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(.78, 1.25)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    set_cor(ctx, (*cor(AGUA), alfa))
    ctx.fill()
    ctx.restore()
    ctx.arc(x - r * .3, y - r * .45, r * .28, 0, 2 * math.pi)
    set_cor(ctx, (1, 1, 1, .9 * alfa))
    ctx.fill()


# ----------------------------------------------------------------- piscina
def _trap(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lerp(a, b, k):
    return a + (b - a) * k


def _bandeirinhas(ctx, x1, x2, y, t, sag=34, n=13, escala=1.0):
    """Fio de bandeirinhas de costas atravessando a piscina."""
    ctx.move_to(x1, y)
    ctx.curve_to((x1 + x2) / 2, y + sag * 2, (x1 + x2) / 2, y + sag * 2,
                 x2, y)
    set_cor(ctx, TINTA)
    ctx.set_line_width(4 * escala)
    ctx.stroke()
    cores = ['#E63946', 'branco', AZUL, AMARELO]
    for i in range(n):
        k = (i + .5) / n
        x = _lerp(x1, x2, k)
        yy = y + sag * 4 * k * (1 - k) + 3 * math.sin(t * 5 + i * 1.3)
        w = 30 * escala
        h = 40 * escala
        ctx.move_to(x - w / 2, yy)
        ctx.line_to(x + w / 2, yy)
        ctx.line_to(x, yy + h)
        ctx.close_path()
        preencher(ctx, cores[i % 4], lw=3.5 * escala)


def _blocos(ctx, x1, x2, y, escala=1.0, numeros=True):
    """10 blocos de partida numerados na borda distante."""
    n = 10
    passo = (x2 - x1) / n
    for i in range(n):
        cx = x1 + (i + .5) * passo
        w, h = passo * .72, 52 * escala
        ctx.move_to(cx - w / 2, y)
        ctx.line_to(cx - w / 2, y - h)
        ctx.line_to(cx + w / 2, y - h * .72)  # topo inclinado p/ água
        ctx.line_to(cx + w / 2, y)
        ctx.close_path()
        preencher(ctx, '#E8EEF4', lw=5 * escala)
        ctx.rectangle(cx - w / 2, y - h, w, 12 * escala)
        preencher(ctx, AZUL, lw=0)
        if numeros:
            texto(ctx, str(i + 1), cx, y - h * .38, 30 * escala, TINTA,
                  contorno=0)


def _escada(ctx, x, y_deck, escala=1.0):
    """Escada de inox: dois corrimãos curvos + degraus p/ dentro."""
    for dx in (-46, 46):
        ctx.move_to(x + dx * escala, y_deck - 120 * escala)
        ctx.curve_to(x + dx * escala, y_deck - 170 * escala,
                     x + (dx - 70) * escala, y_deck - 150 * escala,
                     x + (dx - 78) * escala, y_deck + 60 * escala)
        preencher(ctx, None, lw=11 * escala, stroke=cor('#8FA6BC'))
    for i in range(3):
        yy = y_deck - 6 * escala + i * 44 * escala
        ret_arredondado(ctx, x - 118 * escala, yy, 92 * escala,
                        16 * escala, 7 * escala)
        preencher(ctx, '#B9C9DA', lw=4 * escala)


def _piscina_obliqua(ctx, t, nivel=1.0, blocos=True, bandeiras=True,
                     escada=True, y_frente=1180, y_fundo=590):
    """Piscina olímpica vista oblíqua ao longo dos 50 m: deck de
    azulejos, 10 raias com boias, blocos, bandeirinhas, escada."""
    deck = [(64, y_frente), (1016, y_frente), (856, y_fundo),
            (224, y_fundo)]
    _trap(ctx, deck)
    preencher(ctx, AZULEJO, lw=9)
    ctx.save()
    _trap(ctx, deck)
    ctx.clip()
    set_cor(ctx, (0.35, .55, .75, .28))
    ctx.set_line_width(3)
    for i in range(1, 9):  # juntas do azulejo do deck
        k = i / 9
        y = _lerp(y_frente, y_fundo, k)
        xl = _lerp(64, 224, k)
        xr = _lerp(1016, 856, k)
        ctx.move_to(xl, y)
        ctx.line_to(xr, y)
        ctx.stroke()
    for i in range(1, 12):
        k = i / 12
        ctx.move_to(_lerp(64, 1016, k), y_frente)
        ctx.line_to(_lerp(224, 856, k), y_fundo)
        ctx.stroke()
    ctx.restore()

    # água: trapézio interno; nível < 1 encurta p/ a frente (enchendo)
    k_nivel = clamp(nivel, .08, 1.0)
    y_agua_frente = _lerp(y_fundo + 46, y_frente - 64, k_nivel)
    x_af = _lerp(286, 140, k_nivel)
    agua = [(x_af, y_agua_frente), (1080 - x_af, y_agua_frente),
            (800, y_fundo + 46), (280, y_fundo + 46)]
    _trap(ctx, agua)
    g = cairo.LinearGradient(0, y_fundo, 0, y_frente)
    g.add_color_stop_rgb(0, *cor(AGUA_E))
    g.add_color_stop_rgb(.55, *cor(AGUA))
    g.add_color_stop_rgb(1, *cor('#57C4F2'))
    ctx.set_source(g)
    ctx.fill_preserve()
    set_cor(ctx, TINTA)
    ctx.set_line_width(9)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()

    ctx.save()
    _trap(ctx, agua)
    ctx.clip()
    # linhas de fundo azuis (centro de cada raia, com T na ponta)
    for i in range(10):
        fx = (i + .5) / 10
        x0 = _lerp(agua[0][0], agua[1][0], fx)
        x1 = _lerp(agua[3][0], agua[2][0], fx)
        ctx.move_to(x0, y_agua_frente - 26)
        ctx.line_to(x1, y_fundo + 72)
        set_cor(ctx, (0.05, .25, .65, .55))
        ctx.set_line_width(9)
        ctx.stroke()
        ctx.move_to(x1 - 16, y_fundo + 72)
        ctx.line_to(x1 + 16, y_fundo + 72)
        ctx.stroke()
    # cordas de boias das 10 raias: contas coloridas em perspectiva
    cores_boia = ['#E63946', 'branco', AZUL, 'branco']
    for i in range(11):
        fx = i / 10
        x0 = _lerp(agua[0][0], agua[1][0], fx)
        x1 = _lerp(agua[3][0], agua[2][0], fx)
        for j in range(15):
            k = j / 14
            x = _lerp(x0, x1, k)
            y = _lerp(y_agua_frente - 8, y_fundo + 52, k)
            y += 3.5 * math.sin(t * 3.4 + j * .9 + i)
            r = _lerp(15, 6, k)
            ctx.arc(x, y, r, 0, 2 * math.pi)
            preencher(ctx, cores_boia[(j + i) % 4], lw=2.5)
    # brilho viajando na superfície
    for i in range(5):
        k = ((t * .16 + i / 5) % 1)
        y = _lerp(y_agua_frente - 30, y_fundo + 70, k)
        xl = _lerp(agua[0][0] + 60, agua[3][0] + 40, k)
        xr = _lerp(agua[1][0] - 60, agua[2][0] - 40, k)
        ctx.move_to(xl, y)
        ctx.curve_to((xl + xr) / 2, y - 16, (xl + xr) / 2, y + 16, xr, y)
        set_cor(ctx, (1, 1, 1, .35 * (1 - k)))
        ctx.set_line_width(7)
        ctx.stroke()
    ctx.restore()

    # parede interna da frente (azulejo) quando o nível está baixo
    if nivel < .98:
        parede = [(140, y_frente - 64), (940, y_frente - 64),
                  (agua[1][0], y_agua_frente), (agua[0][0], y_agua_frente)]
        _trap(ctx, parede)
        preencher(ctx, '#BFE0EF', lw=7)
        ctx.save()
        _trap(ctx, parede)
        ctx.clip()
        set_cor(ctx, (0.3, .55, .75, .4))
        ctx.set_line_width(3)
        for gx in range(180, 941, 62):
            ctx.move_to(gx, y_agua_frente - 10)
            ctx.line_to(gx, y_frente - 60)
            ctx.stroke()
        ctx.restore()

    if blocos:
        _blocos(ctx, 280, 800, y_fundo + 8, escala=.92)
    if bandeiras:
        _bandeirinhas(ctx, 262, 818, y_fundo + 96, t, sag=26, escala=.8)
        _bandeirinhas(ctx, 150, 930, y_frente - 150, t + 2, sag=34,
                      escala=1.0)
    if escada:
        _escada(ctx, 948, y_frente - 40, escala=1.0)


def _piscina_planta(ctx, t, x=120, y=520, w=840, h=430, cota_largura=None):
    """Planta (vista de cima) 50×25: deck, 10 raias, blocos à esquerda,
    bandeirinhas perto das pontas, linhas de fundo com T."""
    ret_arredondado(ctx, x - 44, y - 44, w + 88, h + 88, 26)
    preencher(ctx, AZULEJO, lw=9)
    ctx.save()
    ret_arredondado(ctx, x - 44, y - 44, w + 88, h + 88, 26)
    ctx.clip()
    set_cor(ctx, (0.35, .55, .75, .25))
    ctx.set_line_width(3)
    for gx in range(int(x - 44), int(x + w + 45), 58):
        ctx.move_to(gx, y - 44)
        ctx.line_to(gx, y + h + 44)
        ctx.stroke()
    for gy in range(int(y - 44), int(y + h + 45), 58):
        ctx.move_to(x - 44, gy)
        ctx.line_to(x + w + 44, gy)
        ctx.stroke()
    ctx.restore()
    ctx.rectangle(x, y, w, h)
    g = cairo.LinearGradient(x, y, x + w, y + h)
    g.add_color_stop_rgb(0, *cor('#57C4F2'))
    g.add_color_stop_rgb(1, *cor(AGUA_E))
    ctx.set_source(g)
    ctx.fill_preserve()
    set_cor(ctx, TINTA)
    ctx.set_line_width(9)
    ctx.stroke()
    rh = h / 10
    for i in range(10):  # linhas de fundo + T nas duas pontas
        yy = y + (i + .5) * rh
        ctx.move_to(x + 54, yy)
        ctx.line_to(x + w - 54, yy)
        set_cor(ctx, (0.05, .25, .65, .6))
        ctx.set_line_width(7)
        ctx.stroke()
        for xe in (x + 54, x + w - 54):
            ctx.move_to(xe, yy - rh * .32)
            ctx.line_to(xe, yy + rh * .32)
            ctx.stroke()
    cores_boia = ['#E63946', 'branco', AZUL, 'branco']
    for i in range(11):  # cordas de boias
        yy = y + i * rh
        for j in range(26):
            xx = x + 16 + j * (w - 32) / 25
            ctx.arc(xx, yy + 2.5 * math.sin(t * 3.4 + j * .8 + i), 8.5,
                    0, 2 * math.pi)
            preencher(ctx, cores_boia[(j + i) % 4], lw=2)
    # blocos de partida na ponta esquerda, numerados
    for i in range(10):
        yy = y + (i + .5) * rh
        ret_arredondado(ctx, x - 96, yy - rh * .38, 52, rh * .76, 8)
        preencher(ctx, '#E8EEF4', lw=5)
        ctx.rectangle(x - 56, yy - rh * .38, 12, rh * .76)
        preencher(ctx, AZUL, lw=0)
        texto(ctx, str(i + 1), x - 76, yy, 26, TINTA, contorno=0)
    # bandeirinhas de costas: fios verticais perto das pontas
    for fx in (.1, .9):
        xx = x + fx * w
        ctx.move_to(xx, y - 30)
        ctx.line_to(xx, y + h + 30)
        set_cor(ctx, TINTA)
        ctx.set_line_width(4)
        ctx.stroke()
        cores = ['#E63946', 'branco', AZUL, AMARELO]
        for i in range(11):
            yy = y + (i + .5) * h / 11 + 3 * math.sin(t * 5 + i)
            ctx.move_to(xx, yy - 17)
            ctx.line_to(xx, yy + 17)
            ctx.line_to(xx + 34, yy)
            ctx.close_path()
            preencher(ctx, cores[i % 4], lw=3)
    if cota_largura:
        _cota_v(ctx, x + w + 118, y, y + h, None, cor_cota=AZUL)
        _placa(ctx, x + w / 2, y + h + 128, 340, 100, cota_largura,
               tam=62)


def _piscina_corte(ctx, t, rotulo_cota, nota, fundura=1.0,
                   linha_ref=None):
    """Corte transversal da fundura: deck, parede de azulejos, água,
    fundo com linha, escada e cota vertical."""
    x0, x1, y_deck, y_fundo = 150, 850, 560, 560 + 460 * fundura
    # deck
    ctx.rectangle(70, y_deck - 46, 940, 46)
    preencher(ctx, AZULEJO, lw=8)
    # caixa da piscina (parede + fundo de azulejo)
    ctx.rectangle(x0, y_deck, x1 - x0, y_fundo - y_deck + 40)
    preencher(ctx, '#BFE0EF', lw=9)
    ctx.save()
    ctx.rectangle(x0, y_deck, x1 - x0, y_fundo - y_deck + 40)
    ctx.clip()
    set_cor(ctx, (0.3, .55, .75, .45))
    ctx.set_line_width(3)
    for gx in range(x0 + 58, x1, 58):
        ctx.move_to(gx, y_deck)
        ctx.line_to(gx, y_fundo + 40)
        ctx.stroke()
    yy = y_deck + 58
    while yy < y_fundo + 40:
        ctx.move_to(x0, yy)
        ctx.line_to(x1, yy)
        ctx.stroke()
        yy += 58
    ctx.restore()
    # água
    ctx.rectangle(x0 + 6, y_deck + 26, x1 - x0 - 12, y_fundo - y_deck - 26)
    g = cairo.LinearGradient(0, y_deck, 0, y_fundo)
    g.add_color_stop_rgba(0, *cor(AGUA_C), .88)
    g.add_color_stop_rgba(1, *cor(AGUA_E), .92)
    ctx.set_source(g)
    ctx.fill()
    # superfície ondulando
    ctx.move_to(x0 + 6, y_deck + 26)
    for xx in range(x0 + 6, x1 - 5, 26):
        ctx.line_to(xx, y_deck + 26 + 7 * math.sin(t * 4 + xx * .02))
    set_cor(ctx, 'branco')
    ctx.set_line_width(7)
    ctx.stroke()
    # linha de fundo + bolhas subindo
    ctx.rectangle(x0 + 40, y_fundo - 16, x1 - x0 - 80, 16)
    preencher(ctx, (0.05, .25, .65, .8), lw=0)
    rnd = random.Random(4)
    for i in range(14):
        bx = rnd.uniform(x0 + 60, x1 - 60)
        by = y_fundo - ((t * 90 + i * 97) % max(60, y_fundo - y_deck - 80))
        ctx.arc(bx + 8 * math.sin(t * 3 + i), by, 7 + i % 5, 0,
                2 * math.pi)
        set_cor(ctx, (1, 1, 1, .55))
        ctx.fill()
    if linha_ref:  # fundura de referência tracejada (comparação)
        yr = y_deck + (y_fundo - y_deck) * linha_ref
        ctx.save()
        ctx.set_dash([26, 18], -t * 60)
        ctx.move_to(x0, yr)
        ctx.line_to(x1, yr)
        set_cor(ctx, VERMELHO)
        ctx.set_line_width(7)
        ctx.stroke()
        ctx.restore()
    _escada(ctx, x0 + 120, y_deck + 6, escala=1.05)
    _cota_v(ctx, 962, y_deck + 26, y_fundo, rotulo_cota)
    if nota:
        _placa(ctx, CX, 1160, 780, 104, nota, tam=46)


def _telha(ctx, cx, cy, w, h, t):
    """Telha portuguesa de barro pela geometria capa+canal (prova)."""
    perfil = [(0.00, '#7E2C12'), (0.10, '#A8431F'), (0.30, '#C65A33'),
              (0.48, '#D97A4C'), (0.58, '#B44A26'), (0.66, '#E88A5F'),
              (0.78, '#F2A878'), (0.90, '#C65A33'), (1.00, '#7E2C12')]
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2

    def forma(dy=0):
        ctx.move_to(x0 + 26, y0 + dy)
        ctx.line_to(x1 - 26, y0 + dy)
        ctx.curve_to(x1, y0 + dy, x1, y0 + 26 + dy, x1, y0 + 52 + dy)
        ctx.line_to(x1, y1 - 52 + dy)
        for i in range(61):
            p = i / 60
            prof = math.sin((p * 1.8 + .28) * 2 * math.pi)
            ctx.line_to(x1 - p * w, y1 - 22 + prof * 20 + dy)
        ctx.line_to(x0, y0 + 52 + dy)
        ctx.curve_to(x0, y0 + 26 + dy, x0, y0 + dy, x0 + 26, y0 + dy)
        ctx.close_path()

    forma(34)
    preencher(ctx, '#7E2C12', lw=8)
    ctx.save()
    forma(0)
    ctx.clip()
    for k, seed in enumerate((11, 12, 13)):
        ux = x0 - w * .28 + k * w * .56
        g = cairo.LinearGradient(ux, 0, ux + w * .56, 0)
        for p, c in perfil:
            g.add_color_stop_rgb(p, *cor(c))
        ctx.set_source(g)
        ctx.rectangle(ux, y0, w * .56, h)
        ctx.fill()
        rnd = random.Random(seed)
        for _ in range(40):
            ctx.arc(rnd.uniform(ux, ux + w * .56),
                    rnd.uniform(y0, y1), rnd.uniform(1.5, 4), 0,
                    2 * math.pi)
            set_cor(ctx, (0.35, .12, .05, .14))
            ctx.fill()
    ctx.restore()
    forma(0)
    preencher(ctx, None, lw=9)
    gx = cx - w * .06
    gy = y0 + 46 + ((t * .45) % 1) * (h - 120)
    _gota(ctx, gx, gy, 17)


def _multidao_balde(ctx, t, y_topo=600, fileiras=5):
    """Grade de baldes em perspectiva enchendo o quadro (payoff)."""
    cores = ['#E86A17', '#E63946', AZUL, '#2FA84F', AMARELO]
    for r in range(fileiras):
        k = r / max(1, fileiras - 1)
        y = _lerp(y_topo, 1210, k)
        s = _lerp(96, 215, k)
        n = 9 - r
        for i in range(n):
            x = CX + (i - (n - 1) / 2) * s * 1.02
            _balde(ctx, x, y, s, t, cor_balde=cores[(i + r) % 5],
                   fase=i * .7 + r)


def _balao(ctx, x, y, rotulo, t, tam=56):
    k = pop(t, .35)
    w = largura_texto(ctx, rotulo, tam) + 84
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    ctx.rotate(-.02)
    ctx.move_to(-w / 2 + 30, 34)
    ctx.line_to(-w / 2 - 90, 120)
    ctx.line_to(-w / 2 + 130, 40)
    ctx.close_path()
    preencher(ctx, 'branco', lw=7)
    ret_arredondado(ctx, -w / 2, -58, w, 116, 40)
    preencher(ctx, 'branco', lw=7)
    texto(ctx, rotulo, 0, 0, tam, TINTA, contorno=0)
    ctx.restore()


# ------------------------------------------------------------------- cenas
def piscina(ctx, t, dur, v):
    m = v.get('modo', 'contexto')
    palavra = v.get('palavra') or v.get('tela') or v.get('valor') or ''
    num, cor_palavra, expressao = _CENAS.get(
        (m, palavra), ('--', AZUL, v.get('mascote', 'neutro')))
    if v.get('mascote') in ('espanto', 'ironia', 'veredito', 'aposta'):
        expressao = v['mascote']
    _fundo(ctx)
    _cabecalho(ctx, num, v.get('rotulo', m), palavra, cor_palavra)

    if m == 'abertura':
        _piscina_obliqua(ctx, t)
        _balde(ctx, 858, 1218, 330, t, fase=1)
        _etiqueta(ctx, 300, 470, '10 raias', 430, 800)
        _etiqueta(ctx, 760, 470, 'blocos de partida', 700, 590)
        if t > .45:
            _balao(ctx, 690, 1520, 'Bora fazer a conta!', t - .45)
    elif m == 'contexto' and palavra == 'PASSA DE 100 MIL':
        _piscina_obliqua(ctx, t, y_frente=1080, y_fundo=520,
                         bandeiras=False)
        for i in range(5):  # fila de baldes fugindo p/ a piscina
            k = i / 4
            _balde(ctx, _lerp(150, 470, k), _lerp(1220, 1090, k),
                   _lerp(300, 150, k), t,
                   cor_balde=['#E86A17', '#E63946', AZUL, '#2FA84F',
                              AMARELO][i], fase=i)
        _placa(ctx, 760, 1160, 470, 120, 'e ainda sobra troco',
               tam=52, giro=-.03)
    elif m == 'aposta':
        _piscina_planta(ctx, t, x=150, y=470, w=780, h=390)
        _placa(ctx, 290, 1060, 420, 190, 'MAIS', fundo='#E63946',
               cor_txt='branco', tam=96, giro=-.04)
        _placa(ctx, 790, 1060, 420, 190, 'MENOS', fundo=AGUA,
               cor_txt='branco', tam=96, giro=.04)
        ctx.arc(CX, 1060, 72 + 6 * math.sin(t * 6), 0, 2 * math.pi)
        preencher(ctx, AMARELO, lw=8)
        texto(ctx, 'OU', CX, 1060, 64, TINTA, contorno=0)
    elif m == 'pausa':
        _piscina_planta(ctx, t, x=150, y=500, w=780, h=390)
        for dx in (-72, 72):  # símbolo de pausa sobre a planta
            pulso = 1 + .05 * math.sin(t * 7)
            ret_arredondado(ctx, CX + dx - 44 * pulso, 695 - 125 * pulso,
                            88 * pulso, 250 * pulso, 28)
            preencher(ctx, AMARELO, lw=9)
        _placa(ctx, 290, 1100, 380, 130, 'MAIS', fundo='#E63946',
               cor_txt='branco', tam=72, giro=-.03)
        _placa(ctx, 790, 1100, 380, 130, 'MENOS', fundo=AGUA,
               cor_txt='branco', tam=72, giro=.03)
        _placa(ctx, CX, 1196, 620, 92, 'comenta seu chute', tam=50)
    elif m == 'medida' and v.get('valor') == '50 m':
        _piscina_obliqua(ctx, t, y_frente=1120, y_fundo=540)
        _cota_h(ctx, 150, 930, 1196, v['valor'], tam=66)
        _placa(ctx, CX, 430, 560, 100, v.get('nota', ''), tam=54)
    elif m == 'medida' and v.get('valor') == '25 m':
        _piscina_planta(ctx, t, x=140, y=500, w=760, h=430,
                        cota_largura=v['valor'])
        _placa(ctx, CX, 430, 560, 100, v.get('nota', ''), tam=54)
        _etiqueta(ctx, 830, 1090, '10 raias de 2,5 m', 770, 930)
    elif m == 'medida':  # 2 m de fundura: corte
        _piscina_corte(ctx, t, v.get('valor', ''), v.get('nota', ''))
        _balde(ctx, 905, 560, 150, t, fase=2)
    elif m == 'conta':
        # caixa isométrica 50 × 25 × fundura: a piscina vira volume
        fx, fy = 210, 1010           # canto frontal inferior esquerdo
        dx, dy = 560, 0              # largura na tela
        ex, ey = 210, -300           # fuga do comprimento
        alt = 300 * ease_out_cubic(clamp(t / .9))
        def P(a, b, c):              # a: largura, b: comprimento, c: altura
            return (fx + a * dx + b * ex, fy + a * dy + b * ey - c * alt)
        faces = [([P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)],
                  (*cor(AGUA), .82)),
                 ([P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)],
                  (*cor(AGUA_E), .82)),
                 ([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)],
                  (*cor(AGUA_C), .9))]
        for pts, c in faces:
            _trap(ctx, pts)
            preencher(ctx, c, lw=8)
        # raias no topo da caixa
        for i in range(1, 10):
            a = i / 10
            ctx.move_to(*P(a, 0, 1))
            ctx.line_to(*P(a, 1, 1))
            set_cor(ctx, (1, 1, 1, .65))
            ctx.set_line_width(5)
            ctx.stroke()
        valores = v.get('valores', ['', ''])
        _placa(ctx, 300, 1096, 300, 110, valores[0], tam=64, giro=-.03)
        texto(ctx, '×', 490, 1096, 84, TINTA, contorno=0)
        _placa(ctx, 660, 1096, 300, 110, valores[1], tam=64, giro=.03)
        _placa(ctx, 880, 760, 380, 150, v.get('resultado', ''),
               fundo=AMARELO, tam=72, giro=-.04)
        if v.get('nota'):
            _placa(ctx, CX, 1200, 700, 84, v['nota'], tam=44)
    elif m == 'litros':
        _piscina_obliqua(ctx, t, y_frente=1160, y_fundo=600)
        for i in range(6):  # gotas subindo da piscina
            k = (t * .35 + i / 6) % 1
            _gota(ctx, 260 + i * 115 + 20 * math.sin(t * 3 + i),
                  980 - k * 420, 20 + 10 * k, alfa=1 - k * .6)
        _placa(ctx, CX, 452, 820, 130, v.get('valor', ''),
               fundo=AMARELO, tam=72, giro=-.02)
    elif m == 'balde':
        _balde(ctx, CX, 1200, 560, t, rotulo=v.get('valor', ''))
        _etiqueta(ctx, 190, 500, 'alça de arame', 340, 600)
        _etiqueta(ctx, 890, 500, 'boca cheia', 770, 640)
        _etiqueta(ctx, 880, 1100, 'base firme', 720, 1150)
        _gota(ctx, 770, 520 + ((t * 260) % 90), 16)
    elif m == 'payoff':
        _multidao_balde(ctx, t)
        _placa(ctx, CX, 470, 760, 130, 'enfileirados', tam=68,
               giro=-.02)
    elif m == 'cta':
        _piscina_obliqua(ctx, t, y_frente=1180, y_fundo=640,
                         bandeiras=False)
        mascote(ctx, 270, 1240, 560, t, expressao='aposta',
                falando=True, olhar=(.7, -.3))
        _placa(ctx, 700, 560, 640, 170, v.get('texto', ''),
               fundo='#2FA84F', cor_txt='branco', tam=62, giro=-.03)
    elif m == 'ritmo':
        _piscina_obliqua(ctx, t, y_frente=1100, y_fundo=560,
                         bandeiras=False)
        # relógio de parede: ponteiro de minutos girando
        ctx.arc(830, 520, 128, 0, 2 * math.pi)
        preencher(ctx, 'branco', lw=10)
        for i in range(12):
            a = i * math.pi / 6
            ctx.move_to(830 + 100 * math.sin(a), 520 - 100 * math.cos(a))
            ctx.line_to(830 + 116 * math.sin(a), 520 - 116 * math.cos(a))
            set_cor(ctx, TINTA)
            ctx.set_line_width(6)
            ctx.stroke()
        a = t * math.pi * 2 / 3.2  # 1 volta = 1 minuto da conta
        ctx.move_to(830, 520)
        ctx.line_to(830 + 92 * math.sin(a), 520 - 92 * math.cos(a))
        set_cor(ctx, VERMELHO)
        ctx.set_line_width(11)
        ctx.stroke()
        ctx.arc(830, 520, 15, 0, 2 * math.pi)
        preencher(ctx, TINTA, lw=0)
        for i in range(4):
            _balde(ctx, 210 + i * 215, 1210, 250 - i * 22, t,
                   cor_balde=['#E86A17', '#E63946', AZUL, '#2FA84F'][i],
                   fase=i * .8)
        _placa(ctx, 330, 520, 520, 120, v.get('valor', ''), tam=56,
               giro=-.03)
    elif m == 'dias':
        nivel = .18 + .82 * ease_out_cubic(clamp(t / max(dur, .1)))
        _piscina_obliqua(ctx, t, nivel=nivel, y_frente=1140, y_fundo=580)
        # sol e lua alternando: dia e noite sem parar
        k = (t * .5) % 1
        sx = _lerp(180, 900, k)
        sy = 480 - 90 * math.sin(math.pi * k)
        ctx.arc(sx, sy, 52, 0, 2 * math.pi)
        preencher(ctx, AMARELO, lw=7)
        for i in range(8):
            a = i * math.pi / 4 + t * .8
            ctx.move_to(sx + 66 * math.cos(a), sy + 66 * math.sin(a))
            ctx.line_to(sx + 88 * math.cos(a), sy + 88 * math.sin(a))
            set_cor(ctx, '#E8A317')
            ctx.set_line_width(8)
            ctx.stroke()
        _placa(ctx, CX, 1206, 700, 104, v.get('nota', ''), tam=52)
    elif m == 'callback':
        _telha(ctx, 360, 820, 480, 620, t)
        _etiqueta(ctx, 300, 420, 'telha de barro', 330, 530)
        _balde(ctx, 800, 1160, 380, t, fase=1)
        _gota(ctx, 620, 640 + ((t * 300) % 200), 18)
        _placa(ctx, 770, 440, 500, 116, 'a água de novo', tam=58,
               giro=.03)
    elif m == 'contexto':  # ressalva honesta
        _piscina_obliqua(ctx, t)
        _placa(ctx, CX, 470, 760, 126, 'a regra atual pede mais',
               tam=60, giro=-.02)
        _balde(ctx, 170, 1218, 270, t, fase=3)
    elif m == 'ressalva':
        _piscina_corte(ctx, t, v.get('valor', ''), v.get('nota', ''),
                       fundura=1.12, linha_ref=.8)
        _etiqueta(ctx, 300, 400, 'fundura do exemplo', 420, 930)
    elif m == 'sensibilidade':
        # fileiras de baldes: exemplo × regra atual (comparação)
        _placa(ctx, 557, 470, 420, 110, 'exemplo clássico', tam=50,
               giro=-.03)
        for i in range(4):
            _balde(ctx, 250 + i * 205, 820, 215, t,
                   cor_balde='#E86A17', fase=i)
        _placa(ctx, 570, 920, 420, 110, 'regra atual', fundo=AMARELO,
               tam=54, giro=.03)
        for i in range(5):
            _balde(ctx, 190 + i * 190, 1240, 200, t, cor_balde=AZUL,
                   fase=i + 2)
    elif m == 'veredito':
        _piscina_obliqua(ctx, t)
        k = ease_out_back(clamp(t / .4))
        ctx.save()
        ctx.translate(CX, 800)
        ctx.rotate(-.1)
        ctx.scale(k, k)
        ret_arredondado(ctx, -470, -150, 940, 300, 36)
        set_cor(ctx, (*cor(VERMELHO), .12))
        ctx.fill_preserve()
        set_cor(ctx, VERMELHO)
        ctx.set_line_width(24)
        ctx.stroke()
        texto(ctx, v.get('texto', ''), 0, 0, 116, VERMELHO, contorno=0,
              largura_max=880)
        ctx.restore()
    elif m == 'opiniao':
        _piscina_obliqua(ctx, t, y_frente=1140, y_fundo=700,
                         bandeiras=False)
        # mangueira enrolada jorrando na piscina × balde tombado
        for i, r in enumerate((138, 102, 68)):
            ctx.arc(252, 640, r, 0, 2 * math.pi)
            preencher(ctx, None, lw=32, stroke=cor('#2FA84F'))
        ctx.move_to(372, 560)
        ctx.curve_to(520, 470, 620, 560, 680, 760)
        preencher(ctx, None, lw=28, stroke=cor('#2FA84F'))
        for i in range(7):
            k = (t * 1.4 + i / 7) % 1
            _gota(ctx, 680 + k * 120, 760 + k * k * 200, 15,
                  alfa=1 - k * .5)
        ctx.save()
        ctx.translate(862, 1090)
        ctx.rotate(1.92)
        _balde(ctx, 0, 110, 235, t, cheio=False, fase=2)
        ctx.restore()
        _placa(ctx, 720, 460, 420, 116, v.get('tela', 'EU ACHO:'),
               tam=64, giro=-.04)
    elif m == 'fechamento':
        _piscina_obliqua(ctx, t, y_frente=1140, y_fundo=600)
        _placa(ctx, CX, 470, 680, 130, v.get('texto', ''),
               fundo=AMARELO, tam=76, giro=-.03)
        if t > .6:
            _balao(ctx, 690, 1520, 'Bora fazer a conta de novo?',
                   t - .6, tam=50)
    else:
        _piscina_obliqua(ctx, t)
        if v.get('valor'):
            _placa(ctx, CX, 460, 760, 130, v['valor'], tam=72)

    _placa_legenda(ctx)
    _assinatura(ctx, t, expressao)
