"""Capa-cartaz padrão do canal (regra de 30/12/2026).

Padrão aprovado pelo Osvaldo (docs/PADRAO_PESQ36_37.md): cartaz
1080×1920 com Capitão Prancheta Viva grande, objeto desenhado pela
geometria real dele (direção de arte com rigor,
docs/DIRECAO_ARTE_RIGOR.md), placa de no máximo 4 palavras, selo de
série quando aplicável, fundo claro quente e assinatura de marca
(faixa tinta com grade de projeto, nome do canal, @ e carimbo).

É ato de POSTAGEM, como serie.py: gerar capa não toca no roteiro,
não entra no hash de estoque (estoque.FORA) e não refaz vídeo. Por
isso as capas do lote 5 (EI-051–057) saem daqui sem editar roteiro
nenhum — placa e conta padrão são só leitura do que o roteiro já
declara/diz, e podem ser trocadas por parâmetro.

Uso:
    PYTHONPATH=src python -m ei.producao.capa_cartaz \\
        ei-051-panela-de-pressao --saida /pasta/das/capas
    ... --placa "POR QUE APITA?" --serie "Isso aguenta? #02"

Objeto sem desenho cadastrado reprova (não vira retângulo com
etiqueta): cadastre o desenho em OBJETOS ou via registrar_objeto()
antes de gerar a capa de um tema novo.
"""
import argparse
import json
import math
import re
from pathlib import Path

import cairocffi as cairo

from . import mascote
from .desenho import CONTORNO, cor, preencher, ret_arredondado, set_cor, texto

RAIZ = Path(__file__).resolve().parents[3]
LARGURA, ALTURA = 1080, 1920
MAX_PALAVRAS_PLACA = 4
PAPEL = '#FFF6E0'        # fundo claro quente (papel do Capitão)
TINTA = '#141433'        # faixa tinta da assinatura
VERMELHO = '#C0392B'
AZUL_CONTA = '#1D4ED8'

# Placa/conta padrão do lote 5: leitura do roteiro (tela da cena 0 e
# conta da descrição), não texto novo inventado na capa. Parâmetro
# explícito sempre vence o padrão.
PADRAO = {
    'ei-051-panela-de-pressao': ('POR QUE APITA?', '80 kPa'),
    'ei-052-ponte-rio-niteroi': ('A PONTE CRESCE?', '3,19 m'),
    'ei-053-itaipu-vertedouro': ('QUANTAS PISCINAS?', '25 piscinas/s'),
    'ei-054-cadeira-plastica': ('ISSO AGUENTA?', '154 kg'),
    'ei-055-escada-rolante': ('O DEGRAU SOME?', '0,5 m/s'),
    'ei-056-peso-dos-brasileiros': ('QUANTO PESAM JUNTOS?',
                                    '15 milhões de t'),
    'ei-057-gelo-boia': ('GELO BOIA, PEDRA AFUNDA?', '92% submerso'),
    'ei-029-chuveiro-pouca-agua': ('MENOS ÁGUA, MAIS QUENTE?', '+26 °C'),
    'ei-011-torneira-pingando': ('QUANTA ÁGUA?', '21,6 L/dia'),
}


def validar_placa(placa):
    palavras = [p for p in re.split(r'\s+', str(placa).strip()) if p]
    if not palavras or len(palavras) > MAX_PALAVRAS_PLACA:
        raise ValueError(
            f'placa {placa!r} tem {len(palavras)} palavras: '
            f'capa-cartaz aceita 1–{MAX_PALAVRAS_PLACA} '
            '(cartaz se lê de longe, não é título)')
    return ' '.join(palavras)


def _linha(ctx, pts, lw, c=CONTORNO):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    preencher(ctx, None, lw=lw, stroke=c if isinstance(c, tuple)
              else cor(c))


def _conta_no_objeto(ctx, x, y, conta):
    """A conta escrita no objeto (objeto-documento): placa tinta
    colada no desenho, legível em miniatura."""
    if not conta:
        return
    w = max(230, 40 * len(conta))
    ret_arredondado(ctx, x - w / 2, y - 52, w, 104, 26)
    preencher(ctx, TINTA, lw=8)
    texto(ctx, conta, x, y, 58, c='#FFD23F', contorno=0,
          largura_max=w - 44)


# --- objetos pela geometria real (caixa x, y, w, h) ------------------

def _panela(ctx, x, y, w, h):
    cx = x + w / 2
    # vapor do apito
    for dx in (-90, 90):
        _linha(ctx, [(cx + dx, y + 96), (cx + dx - 30, y + 44),
                     (cx + dx + 16, y - 6), (cx + dx - 18, y - 52)],
               16, '#7FB3D5')
    # cabo longo + alça
    ret_arredondado(ctx, x + w * .72, y + h * .30, w * .34, 44, 22)
    preencher(ctx, '#2B2B3A', lw=9)
    ctx.arc(x + w * .06, y + h * .42, 52, math.pi * .5, math.pi * 1.5)
    preencher(ctx, None, lw=26, stroke=cor('#2B2B3A'))
    # corpo cilíndrico de alumínio com faixa de pressão
    ret_arredondado(ctx, x + w * .10, y + h * .34, w * .66, h * .58, 60)
    preencher(ctx, '#C7CEDA', lw=11)
    ctx.rectangle(x + w * .10, y + h * .62, w * .66, h * .10)
    preencher(ctx, '#E63946', lw=0)
    # tampa abaulada + válvula de trabalho (o peso que apita)
    ctx.move_to(x + w * .08, y + h * .36)
    ctx.curve_to(x + w * .22, y + h * .16, x + w * .64, y + h * .16,
                 x + w * .78, y + h * .36)
    ctx.close_path()
    preencher(ctx, '#9AA7BC', lw=11)
    ret_arredondado(ctx, cx - 26, y + h * .10, 52, h * .12, 14)
    preencher(ctx, '#2B2B3A', lw=8)
    ret_arredondado(ctx, cx - 58, y + h * .045, 116, 52, 24)
    preencher(ctx, '#FFD23F', lw=8)


def _ponte_rio(ctx, x, y, w, h):
    # sol + baía
    ctx.arc(x + w * .86, y + h * .10, 62, 0, 2 * math.pi)
    preencher(ctx, '#FFB511', lw=9)
    ctx.rectangle(x - 20, y + h * .70, w + 40, h * .30)
    preencher(ctx, '#2F80ED', lw=0)
    for i in range(6):
        yy = y + h * (.72 + .045 * i)
        _linha(ctx, [(x + 30 + 60 * (i % 2), yy),
                     (x + w * .42, yy)], 9, '#BFE3FF')
        _linha(ctx, [(x + w * .58, yy), (x + w - 40, yy)], 9, '#BFE3FF')
    # pilares na água
    for px in (.18, .46, .74):
        ctx.rectangle(x + w * px, y + h * .44, 54, h * .40)
        preencher(ctx, '#8A93A6', lw=9)
    # tabuleiro longo com junta de dilatação aberta no meio
    ctx.rectangle(x - 10, y + h * .36, w * .50, 64)
    preencher(ctx, '#5B6478', lw=10)
    ctx.rectangle(x + w * .545, y + h * .36, w * .47, 64)
    preencher(ctx, '#5B6478', lw=10)
    _linha(ctx, [(x + w * .50, y + h * .40), (x + w * .50, y + h * .26)],
           12, VERMELHO)
    _linha(ctx, [(x + w * .545, y + h * .40),
                 (x + w * .545, y + h * .26)], 12, VERMELHO)
    # carros = escala do tabuleiro
    for px, c in ((.12, '#E63946'), (.30, '#FFD23F'), (.68, '#3EC6FF'),
                  (.86, '#7BE35A')):
        ret_arredondado(ctx, x + w * px, y + h * .36 - 54, 104, 54, 16)
        preencher(ctx, c, lw=8)


def _itaipu(ctx, x, y, w, h):
    # barragem de blocos + vertedouro com calhas
    for i in range(5):
        bx = x + i * w / 5
        ctx.rectangle(bx, y + h * .16, w / 5 - 8, h * .42)
        preencher(ctx, '#AEB8C8' if i % 2 else '#97A3B8', lw=9)
    ctx.rectangle(x - 10, y + h * .10, w + 20, 44)
    preencher(ctx, '#5B6478', lw=9)
    # água caindo pelas calhas + espuma
    for i in range(5):
        bx = x + i * w / 5 + 14
        ctx.rectangle(bx, y + h * .58, w / 5 - 36, h * .30)
        preencher(ctx, '#3EC6FF', lw=0)
    for i in range(14):
        ctx.arc(x + 40 + i * (w - 80) / 13, y + h * .90 + (i % 3) * 22,
                44, 0, 2 * math.pi)
        preencher(ctx, '#EAF7FF', lw=7)
    ctx.rectangle(x - 20, y + h * .94, w + 40, h * .06)
    preencher(ctx, '#2F80ED', lw=0)


def _cadeira(ctx, x, y, w, h):
    cx = x + w / 2
    # encosto monobloco com ripas verticais
    ret_arredondado(ctx, cx - w * .30, y, w * .60, h * .46, 70)
    preencher(ctx, '#DCE6F2', lw=12)
    for i in range(5):
        rx = cx - w * .22 + i * w * .11
        _linha(ctx, [(rx, y + 44), (rx, y + h * .42)], 15, '#8FA3BC')
    # assento + pernas abertas (a geometria que flexiona)
    ctx.move_to(cx - w * .36, y + h * .50)
    ctx.line_to(cx + w * .36, y + h * .50)
    ctx.line_to(cx + w * .30, y + h * .60)
    ctx.line_to(cx - w * .30, y + h * .60)
    ctx.close_path()
    preencher(ctx, '#CBD8EA', lw=12)
    for lado in (-1, 1):
        for dx0, dx1, lw, c in ((.26, .36, 52, '#DCE6F2'),
                                (.13, .17, 44, '#B9C9DE')):
            _linha(ctx, [(cx + lado * w * dx0, y + h * .60),
                         (cx + lado * w * dx1, y + h * .96)], lw + 16)
            _linha(ctx, [(cx + lado * w * dx0, y + h * .60),
                         (cx + lado * w * dx1, y + h * .96)], lw, c)
    # setas de carga nas pernas de trás
    for lado in (-1, 1):
        ax = cx + lado * w * .40
        _linha(ctx, [(ax, y + h * .66), (ax, y + h * .86)], 15,
               VERMELHO)
        _linha(ctx, [(ax - 26, y + h * .80), (ax, y + h * .88),
                     (ax + 26, y + h * .80)], 15, VERMELHO)


def _escada_rolante(ctx, x, y, w, h):
    # estrutura diagonal + corrimão
    _linha(ctx, [(x, y + h * .94), (x + w * .80, y + h * .16)], 150,
           '#8A93A6')
    _linha(ctx, [(x - 10, y + h * .74), (x + w * .72, y + h * .02)], 34,
           '#2B2B3A')
    # degraus: sobem, achatam no patamar e voltam por baixo
    for i in range(7):
        t = i / 6
        sx = x + 30 + t * w * .62
        sy = y + h * .86 - t * h * .58
        ret_arredondado(ctx, sx, sy, 150, 46, 10)
        preencher(ctx, '#FFD23F' if i == 6 else '#C7CEDA', lw=8)
    for i in range(3):  # retorno escondido, de cabeça pra baixo
        sx = x + w * (.18 + .18 * i)
        sy = y + h * .97
        ret_arredondado(ctx, sx, sy, 110, 30, 9)
        preencher(ctx, '#97A3B8', lw=7)
    # pente do patamar
    for i in range(6):
        _linha(ctx, [(x + w * .80 + i * 26, y + h * .20),
                     (x + w * .80 + i * 26, y + h * .27)], 11,
               '#2B2B3A')


def _peso_brasil(ctx, x, y, w, h):
    # multidão em fileiras (cabeça + ombro), comparador ao fundo
    cores = ('#2E9E5B', '#FFD23F', '#3A6BFF', '#F4F6FA')
    for fila in range(5):
        yy = y + h * (.16 + .17 * fila)
        n = 6 + fila
        for i in range(n):
            cx = x + w * (i + .5) / n + (30 if fila % 2 else -10)
            ctx.arc(cx, yy, 34 + fila * 4, 0, 2 * math.pi)
            preencher(ctx, '#FFC59E', lw=7)
            ctx.arc(cx, yy + 74 + fila * 6, 52 + fila * 6,
                    math.pi, 2 * math.pi)
            preencher(ctx, cores[(i + fila) % len(cores)], lw=7)


def _gelo_boia(ctx, x, y, w, h):
    # água + cubo 92% submerso + pedra afundando
    ctx.rectangle(x - 20, y + h * .34, w + 40, h * .62)
    preencher(ctx, '#7FD4F7', lw=0)
    _linha(ctx, [(x - 20, y + h * .34), (x + w + 20, y + h * .34)], 12,
           AZUL_CONTA)
    lado = w * .44
    gx, gy = x + w * .16, y + h * .34 - lado * .08  # 92% submerso
    ret_arredondado(ctx, gx, gy, lado, lado, 34)
    preencher(ctx, '#EAF7FF', lw=11)
    ctx.rectangle(gx, y + h * .34, lado, gy + lado - y - h * .34)
    preencher(ctx, '#BFE9FB', lw=0)
    _linha(ctx, [(gx + 30, gy + 60), (gx + lado * .5, gy + 30),
                 (gx + lado - 40, gy + 90)], 10, '#FFFFFF')
    # pedra irregular no fundo
    px, py = x + w * .72, y + h * .78
    ctx.move_to(px - 110, py + 60)
    for dx, dy in ((-70, -50), (10, -90), (90, -40), (110, 60)):
        ctx.line_to(px + dx, py + dy)
    ctx.close_path()
    preencher(ctx, '#6B7280', lw=10)
    for dx in (-40, 30):  # bolhas subindo da pedra
        ctx.arc(px + dx, py - 150, 20, 0, 2 * math.pi)
        preencher(ctx, '#FFFFFF', lw=6)


def _piscina(ctx, x, y, w, h):
    ctx.move_to(x + w * .14, y)
    ctx.line_to(x + w * .86, y)
    ctx.line_to(x + w, y + h)
    ctx.line_to(x, y + h)
    ctx.close_path()
    preencher(ctx, '#2F9BE8', lw=11)
    for i in range(1, 10):
        t = i / 10
        _linha(ctx, [(x + w * (.14 + .72 * t), y + 16),
                     (x + w * t, y + h - 16)], 10, '#BFE3FF')


def _chuveiro(ctx, x, y, w, h):
    # parede de azulejos + cano + corpo em sino com chave seletora +
    # espalhador com furos + jato fino vermelho (pouca água, quente)
    # + registro de cruzeta quase fechado
    ctx.rectangle(x, y, w, h * .78)
    preencher(ctx, '#BFE3F2', lw=10)
    for gx in range(int(x) + 128, int(x + w), 128):
        _linha(ctx, [(gx, y), (gx, y + h * .78)], 5, '#7FB8D4')
    for gy in range(int(y) + 110, int(y + h * .78), 110):
        _linha(ctx, [(x, gy), (x + w, gy)], 5, '#7FB8D4')
    cx, ey, s = x + w * .56, y + h * .52, w * .64
    ret_arredondado(ctx, x + w * .04, ey - 1.02 * s, .92 * s, .17 * s,
                    .08 * s)
    preencher(ctx, '#9AA7BC', lw=9)
    ctx.move_to(cx - .20 * s, ey - .94 * s)
    ctx.line_to(cx + .20 * s, ey - .94 * s)
    ctx.curve_to(cx + .24 * s, ey - .72 * s, cx + .44 * s, ey - .58 * s,
                 cx + .50 * s, ey - .30 * s)
    ctx.line_to(cx + .50 * s, ey - .18 * s)
    ctx.line_to(cx - .50 * s, ey - .18 * s)
    ctx.line_to(cx - .50 * s, ey - .30 * s)
    ctx.curve_to(cx - .44 * s, ey - .58 * s, cx - .24 * s, ey - .72 * s,
                 cx - .20 * s, ey - .94 * s)
    ctx.close_path()
    preencher(ctx, '#FFFFFF', lw=11)
    ctx.save()
    ctx.rectangle(cx - .50 * s, ey - .40 * s, s, .13 * s); ctx.clip()
    ctx.rectangle(cx - .50 * s, ey - .40 * s, s, .13 * s)
    set_cor(ctx, '#1E7FB8'); ctx.fill()
    ctx.restore()
    ctx.arc(cx + .52 * s, ey - .55 * s, .075 * s, 0, 2 * math.pi)
    preencher(ctx, '#4A5468', lw=7)
    ctx.save(); ctx.translate(cx + .52 * s, ey - .55 * s); ctx.rotate(-.7)
    ret_arredondado(ctx, 0, -.045 * s, .30 * s, .09 * s, .045 * s)
    preencher(ctx, '#B3371F', lw=8)
    ctx.restore()
    ret_arredondado(ctx, cx - .54 * s, ey - .18 * s, 1.08 * s, .18 * s,
                    .07 * s)
    preencher(ctx, '#9AA7BC', lw=10)
    for i in range(9):
        ctx.arc(cx + (i - 4) * .115 * s, ey - .09 * s, .026 * s,
                0, 2 * math.pi)
        set_cor(ctx, '#4A5468'); ctx.fill()
    # jato fino e vermelho + vapor
    for i in range(5):
        xx = cx + (i - 2) * .16 * s
        for j in range(4):
            yy = ey + 26 + j * h * .085
            _linha(ctx, [(xx, yy), (xx + (i - 2) * 7, yy + h * .055)],
                   13, '#E63946')
    for dx in (-120, 0, 120):
        ctx.arc(cx + dx, y + h * .86, 42, 0, 2 * math.pi)
        set_cor(ctx, (1, 1, 1, .45)); ctx.fill()
    # registro de cruzeta quase fechado, à esquerda
    rx, ry, r = x + w * .90, y + h * .70, 62
    ctx.arc(rx, ry, r * .66, 0, 2 * math.pi)
    preencher(ctx, '#9AA7BC', lw=9)
    ctx.save(); ctx.translate(rx, ry); ctx.rotate(-.45)
    for i in range(4):
        ctx.save(); ctx.rotate(i * math.pi / 2)
        ret_arredondado(ctx, -r * .17, -r, r * .34, r * .92, r * .16)
        preencher(ctx, '#1E8A4C' if i == 0 else '#8D93A8', lw=8)
        ctx.restore()
    ctx.arc(0, 0, r * .30, 0, 2 * math.pi)
    preencher(ctx, '#FFFFFF', lw=8)
    ctx.restore()


def _torneira(ctx, x, y, w, h):
    # parede de azulejos + torneira de pia cromada: corpo, bica em
    # arco, arejador, volante de cruzeta, gota caindo na cuba com ralo
    ctx.rectangle(x, y, w, h * .80)
    preencher(ctx, '#CDEBF5', lw=10)
    for gx in range(int(x) + 128, int(x + w), 128):
        _linha(ctx, [(gx, y), (gx, y + h * .80)], 5, '#8FC6DE')
    for gy in range(int(y) + 110, int(y + h * .80), 110):
        _linha(ctx, [(x, gy), (x + w, gy)], 5, '#8FC6DE')
    bx, base, s = x + w * .40, y + h * .80, h * .78
    boca_x, boca_y = bx + .52 * s, base - .52 * s
    topo = base - .78 * s
    for lw, c in ((.175 * s, cor(TINTA)), (.135 * s, cor('#C9D4E4'))):
        ctx.new_path()
        ctx.move_to(bx, base - .34 * s)
        ctx.line_to(bx, topo + .16 * s)
        ctx.curve_to(bx, topo, bx + .20 * s, topo, bx + .34 * s,
                     topo + .04 * s)
        ctx.curve_to(bx + .48 * s, topo + .08 * s, boca_x,
                     boca_y - .22 * s, boca_x, boca_y - .10 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        preencher(ctx, None, lw=lw, stroke=c)
    ret_arredondado(ctx, bx - .085 * s, base - .40 * s, .17 * s,
                    .40 * s, .05 * s)
    preencher(ctx, '#C9D4E4', lw=9)
    ret_arredondado(ctx, bx - .16 * s, base - .045 * s, .32 * s,
                    .05 * s, .02 * s)
    preencher(ctx, '#7E8CA3', lw=8)
    ret_arredondado(ctx, boca_x - .075 * s, boca_y - .13 * s, .15 * s,
                    .14 * s, .03 * s)
    preencher(ctx, '#7E8CA3', lw=9)
    # volante de cruzeta à esquerda do corpo
    vx, vy, r = bx - .36 * s, base - .28 * s, .165 * s
    ret_arredondado(ctx, bx - .30 * s, base - .335 * s, .24 * s,
                    .11 * s, .05 * s)
    preencher(ctx, '#C9D4E4', lw=8)
    ctx.save(); ctx.translate(vx, vy)
    for i in range(4):
        ctx.save(); ctx.rotate(i * math.pi / 2)
        ret_arredondado(ctx, -r * .20, -r, r * .40, r * .95, r * .19)
        preencher(ctx, '#C9D4E4', lw=8)
        ctx.restore()
    ctx.arc(0, 0, r * .34, 0, 2 * math.pi)
    preencher(ctx, '#FFFFFF', lw=8)
    ctx.arc(0, 0, r * .17, 0, 2 * math.pi)
    preencher(ctx, '#1E7FB8', lw=6)
    ctx.restore()
    # bancada + cuba + ralo + gota gigante caindo
    ctx.rectangle(x, base, w, 30)
    preencher(ctx, '#E8E2D4', lw=9)
    ctx.new_path()
    ctx.move_to(x + w * .16, base + 30); ctx.line_to(x + w * .96, base + 30)
    ctx.line_to(x + w * .86, base + h * .17)
    ctx.line_to(x + w * .26, base + h * .17)
    ctx.close_path(); preencher(ctx, '#D7DEE8', lw=9)
    gx_, gy_ = boca_x, boca_y + .24 * s
    ctx.move_to(gx_, gy_ - 86)
    ctx.curve_to(gx_ + 16, gy_ - 44, gx_ + 46, gy_ - 20, gx_ + 46, gy_)
    ctx.arc(gx_, gy_, 46, 0, math.pi)
    ctx.curve_to(gx_ - 46, gy_ - 20, gx_ - 16, gy_ - 44, gx_, gy_ - 86)
    ctx.close_path(); preencher(ctx, '#2E9BE6', lw=9)
    ctx.save(); ctx.translate(boca_x, base + h * .13); ctx.scale(1, .3)
    ctx.arc(0, 0, 66, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, None, lw=8, stroke=cor('#1E7FB8'))


OBJETOS = {
    'panela': _panela, 'ponte_rio': _ponte_rio, 'itaipu': _itaipu,
    'cadeira': _cadeira, 'escada_rolante': _escada_rolante,
    'peso_brasil': _peso_brasil, 'gelo_boia': _gelo_boia,
    'piscina': _piscina, 'chuveiro': _chuveiro, 'torneira': _torneira,
}


def registrar_objeto(tipo, desenho):
    """Cadastra o desenho (ctx, x, y, w, h) de um objeto novo para a
    capa-cartaz reusar em mini-série/variante do mesmo tema."""
    OBJETOS[tipo] = desenho


def _placa_padrao(roteiro):
    if roteiro['id'] in PADRAO:
        return PADRAO[roteiro['id']][0]
    tela = str((roteiro['cenas'][0].get('visual') or {})
               .get('tela') or '').strip()
    if tela and len(tela.split()) <= MAX_PALAVRAS_PLACA:
        return tela
    titulo = re.sub(r'[^\w\sÀ-ÿ?]', '', roteiro.get('titulo', ''))
    return ' '.join(titulo.split()[:MAX_PALAVRAS_PLACA]).upper()


def _serie_de(roteiro, serie):
    if serie:
        return str(serie)
    s = roteiro.get('serie')
    if isinstance(s, dict):
        nome, numero = s.get('nome'), s.get('numero')
        return f'{nome} #{numero:02d}' if numero else nome
    return s


def gerar_capa(roteiro, destino, placa=None, serie=None, conta=None,
               expressao='espanto'):
    """Gera a capa-cartaz PNG 1080×1920 do roteiro em ``destino``.

    ``placa`` (≤4 palavras), ``serie`` (selo, quando aplicável) e
    ``conta`` (escrita no objeto) têm padrão de leitura do roteiro;
    parâmetro explícito vence. Devolve o Path gerado."""
    placa = validar_placa(placa or _placa_padrao(roteiro))
    if conta is None:
        conta = PADRAO.get(roteiro['id'], (None, None))[1]
    selo = _serie_de(roteiro, serie)
    tipo = (roteiro['cenas'][0].get('visual') or {}).get('tipo')
    if tipo not in OBJETOS:
        raise ValueError(
            f"{roteiro['id']}: objeto {tipo!r} sem desenho de "
            f'capa-cartaz (cadastrados: {sorted(OBJETOS)}); desenhe '
            'pela geometria real e registre com registrar_objeto() '
            '— capa não é retângulo com etiqueta')

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, LARGURA, ALTURA)
    ctx = cairo.Context(surf)
    # fundo claro quente com grade de projeto leve
    set_cor(ctx, PAPEL)
    ctx.paint()
    for gx in range(0, LARGURA, 90):
        _linha(ctx, [(gx, 0), (gx, ALTURA)], 2, '#F0DFC0')
    for gy in range(0, ALTURA, 90):
        _linha(ctx, [(0, gy), (LARGURA, gy)], 2, '#F0DFC0')

    # placa-cartaz (≤4 palavras, duas linhas no máximo)
    palavras = placa.split()
    linhas = [placa] if len(palavras) <= 2 else \
        [' '.join(palavras[:2]), ' '.join(palavras[2:])]
    ret_arredondado(ctx, 56, 64, LARGURA - 112, 104 + 118 * len(linhas),
                    36)
    preencher(ctx, VERMELHO, lw=10)
    for i, linha in enumerate(linhas):
        texto(ctx, linha, LARGURA / 2, 150 + 118 * i, 104,
              c='#FFFFFF', contorno=0, largura_max=LARGURA - 190)

    # selo de série, quando aplicável
    if selo:
        ctx.save()
        ctx.translate(LARGURA - 300, 430 + 60 * len(linhas))
        ctx.rotate(-.06)
        ret_arredondado(ctx, -270, -54, 540, 108, 54)
        preencher(ctx, '#FFD23F', lw=9)
        texto(ctx, selo.upper(), 0, 0, 52, c=TINTA, contorno=0,
              largura_max=480)
        ctx.restore()

    # objeto pela geometria real, grande, à direita do Capitão
    oy = 440 + 60 * len(linhas)
    OBJETOS[tipo](ctx, 370, oy, 640, 720)
    _conta_no_objeto(ctx, 700, oy + 800, conta)

    # Capitão Prancheta Viva grande, vazando para a faixa
    mascote.mascote(ctx, 290, 1655, 650, 1.2, expressao=expressao,
                    entrada=False, olhar=(1, -0.4))

    # assinatura de marca: faixa tinta com grade, nome, @, carimbo
    ctx.rectangle(0, 1640, LARGURA, ALTURA - 1640)
    preencher(ctx, TINTA, lw=0)
    for gx in range(0, LARGURA, 60):
        _linha(ctx, [(gx, 1640), (gx, ALTURA)], 2, '#2A2A55')
    for gy in range(1640, ALTURA, 60):
        _linha(ctx, [(0, gy), (LARGURA, gy)], 2, '#2A2A55')
    _linha(ctx, [(0, 1640), (LARGURA, 1640)], 10, '#FF8C42')
    texto(ctx, 'ENGENHARIA', 700, 1745, 88, c='#FFFFFF', contorno=0)
    texto(ctx, 'INVISÍVEL', 700, 1845, 88, c='#FF8C42', contorno=0)
    texto(ctx, '@engenhariainvisivelraiox', 700, 1902, 40,
          c='#B9BED1', contorno=0)
    ctx.save()
    ctx.translate(865, 1582)
    ctx.rotate(-.14)
    ret_arredondado(ctx, -190, -46, 380, 92, 16)
    preencher(ctx, None, lw=7, stroke=cor('#FF8C42'))
    texto(ctx, 'A CONTA APARECE', 0, 0, 44, c='#FF8C42', contorno=0)
    ctx.restore()

    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(destino))
    return destino


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('ids', nargs='+', help='ids de roteiros em roteiros/')
    p.add_argument('--saida', required=True, help='pasta das capas PNG')
    p.add_argument('--placa', default=None)
    p.add_argument('--serie', default=None)
    p.add_argument('--conta', default=None)
    a = p.parse_args(argv)
    for id_ in a.ids:
        roteiro = json.loads((RAIZ / 'roteiros' / f'{id_}.json')
                             .read_text(encoding='utf-8'))
        destino = gerar_capa(roteiro, Path(a.saida) / f'{id_}.png',
                             placa=a.placa, serie=a.serie,
                             conta=a.conta)
        print(destino)


if __name__ == '__main__':
    main()
