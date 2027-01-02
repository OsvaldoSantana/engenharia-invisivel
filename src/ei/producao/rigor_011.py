"""EI-011 — torneira pingando, direção prova-rigor (30/dez/2026).

Objeto central pela geometria real: torneira de pia cromada — base
com flange e porca, corpo vertical, bica em arco (pescoço de ganso)
com arejador rosqueado na ponta, volante de cruzeta com tampinha,
pia com cuba e ralo, parede de azulejos atrás. A gota se forma na
boca do arejador, engorda pendurada, cai e espirra na cuba, a 1/s.
Raio-x mostra a vedação (disco de borracha gasto, sede, vão por onde
a água acha caminho). Conta: 0,25 mL (USGS) × 1/s = 21,6 L/dia
(≈2 baldes de 10 L) e 7.884 L/ano (quase 8 caixas de 1.000 L).
Assinatura via rigor.py. Desenho esquemático, sem escala.
"""
import math
import random

import cairocffi as cairo

from . import H, W
from . import legenda as legenda_mod
from . import rigor
from .desenho import (boneco, clamp, cor, ease_in_out, ease_out_cubic,
                      largura_texto, pop, preencher, ret_arredondado,
                      seta, set_cor, texto)

TINTA = '#171233'; PAPEL = '#FFF6E9'
AZUL = '#2456C8'; CIANO = '#1E7FB8'; VERM = '#B3371F'; BARRO = '#C1502E'
LARANJA = '#D97A06'; AMARELO = '#FFB703'; VERDE = '#1E8A4C'
AZULEJO = '#CDEBF5'; AZULEJO_E = '#8FC6DE'; BRANCO = '#FFFFFF'
CROMO = '#C9D4E4'; CROMO_E = '#7E8CA3'; CINZA = '#9AA7BC'
CINZA_E = '#4A5468'; AGUA = '#2E9BE6'; AGUA_C = '#9FD8F2'
REGUA, CLARA = '#1E7FB8', '#9FD8F2'
CX = 540

# rótulo, palavra gigante, cor, expressão do Capitão (20 cenas)
CENAS = [
    ('a pergunta', 'QUANTA ÁGUA?', BARRO, 'espanto'),
    ('o spoiler', "CAIXA-D'ÁGUA", AZUL, 'veredito'),
    ('parece nada', 'PARECE NADA', CIANO, 'ironia'),
    ('a gota', '0,25 ML', CIANO, 'aposta'),
    ('raio-x', 'A PELE', CIANO, 'neutro'),
    ('engordando', 'ENGORDANDO', LARANJA, 'espanto'),
    ('caiu', 'CAIU. OUTRA.', VERM, 'espanto'),
    ('o ritmo', '86.400 GOTAS', AZUL, 'aposta'),
    ('por dia', '21,6 L/DIA', CIANO, 'espanto'),
    ('os baldes', '2 BALDES', VERM, 'espanto'),
    ('o ano', '7.884 L', AZUL, 'susto'),
    ('as caixas', 'QUASE 8 CAIXAS', VERM, 'susto'),
    ('pro ralo', 'PRO RALO', CINZA_E, 'ironia'),
    ('o truque', 'NÃO PARA', AMARELO, 'veredito'),
    ('metade', '≈ 4.000 L', CIANO, 'neutro'),
    ('a causa', 'PEÇA GASTA', BARRO, 'duvida'),
    ('a pecinha', 'A PECINHA', LARANJA, 'aposta'),
    ('o caminho', 'A ÁGUA ACHA', CIANO, 'espanto'),
    ('o veredito', 'VEREDITO', VERDE, 'veredito'),
    ('o fecho', 'TEM UMA AÍ?', BARRO, 'aposta'),
]


def placa(ctx, x, y, txt, fundo='branco', cor_txt=TINTA, tam=54, nota=None):
    return rigor.placa(ctx, x, y, txt, cor_fundo=fundo, cor_texto=cor_txt,
                       tam=tam, nota=nota)


def parede(ctx, x0=70, y0=380, x1=1010, y1=1150):
    """Parede de azulejos da cozinha/banheiro: fiadas, rejunte, brilho."""
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    preencher(ctx, AZULEJO, lw=8)
    ctx.save(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    fh, fw, y, k = 128, 235, y0, 0
    while y < y1:
        set_cor(ctx, AZULEJO_E); ctx.set_line_width(5)
        ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
        x = x0 - (fw // 2 if k % 2 else 0)
        while x < x1:
            ctx.move_to(x, y); ctx.line_to(x, y + fh); ctx.stroke()
            x += fw
        set_cor(ctx, (1, 1, 1, .18))
        bx = x0 + (k * 211) % 640
        ctx.move_to(bx, y + fh); ctx.line_to(bx + 120, y)
        ctx.line_to(bx + 220, y); ctx.line_to(bx + 100, y + fh)
        ctx.close_path(); ctx.fill()
        y += fh; k += 1
    ctx.restore()
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()


def gota_forma(ctx, x, y, r, c=AGUA, lw=6, alonga=1.0):
    """Gota pendente: ponta em cima, bojo embaixo. (x,y)=centro do bojo."""
    ctx.new_path()
    ctx.move_to(x, y - r * 1.9 * alonga)
    ctx.curve_to(x + r * .32, y - r * alonga, x + r, y - r * .45,
                 x + r, y)
    ctx.arc(x, y, r, 0, math.pi)
    ctx.curve_to(x - r, y - r * .45, x - r * .32, y - r * alonga,
                 x, y - r * 1.9 * alonga)
    ctx.close_path(); preencher(ctx, c, lw=lw)
    ctx.arc(x - r * .38, y - r * .25, r * .22, 0, 2 * math.pi)
    set_cor(ctx, (1, 1, 1, .75)); ctx.fill()


def volante(ctx, x, y, r, giro=0.0):
    """Volante de cruzeta: 4 braços com pontas, tampinha azul no centro."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(giro)
    for i in range(4):
        ctx.save(); ctx.rotate(i * math.pi / 2)
        ret_arredondado(ctx, -r * .20, -r, r * .40, r * .95, r * .19)
        preencher(ctx, CROMO, lw=7)
        ctx.arc(0, -r * .88, r * .21, 0, 2 * math.pi)
        preencher(ctx, CROMO_E, lw=6)
        ctx.restore()
    ctx.arc(0, 0, r * .34, 0, 2 * math.pi)
    preencher(ctx, BRANCO, lw=7)
    ctx.arc(0, 0, r * .17, 0, 2 * math.pi)
    preencher(ctx, CIANO, lw=5)
    ctx.restore()


def torneira(ctx, bx, base_y, s=620, tg=0.0, pinga=True, ritmo=1.0,
             boca_extra=0):
    """Torneira de pia cromada. (bx, base_y)=base do corpo na bancada,
    s=altura aprox. Bica em arco p/ a direita, arejador na ponta,
    volante de cruzeta à esquerda do corpo. Devolve (boca_x, boca_y)
    da ponta do arejador, de onde a gota cai."""
    u = s / 620.0
    topo = base_y - .78 * s          # topo do arco da bica
    boca_x = bx + .52 * s
    boca_y = base_y - .52 * s        # boca do arejador
    # bica em arco: tubo grosso com contorno, depois cromo, depois brilho
    for lw, c in ((.175 * s, cor(TINTA)), (.135 * s, cor(CROMO))):
        ctx.new_path()
        ctx.move_to(bx, base_y - .34 * s)
        ctx.line_to(bx, topo + .16 * s)
        ctx.curve_to(bx, topo, bx + .20 * s, topo, bx + .34 * s,
                     topo + .04 * s)
        ctx.curve_to(bx + .48 * s, topo + .08 * s, boca_x,
                     boca_y - .22 * s, boca_x, boca_y - .10 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        preencher(ctx, None, lw=lw, stroke=c)
    ctx.new_path()
    ctx.move_to(bx - .035 * s, base_y - .36 * s)
    ctx.line_to(bx - .035 * s, topo + .15 * s)
    ctx.curve_to(bx - .035 * s, topo + .02 * s, bx + .18 * s,
                 topo + .015 * s, bx + .32 * s, topo + .055 * s)
    preencher(ctx, None, lw=.032 * s, stroke=(1, 1, 1, .9))
    # corpo vertical + porca sextavada + flange da base
    ret_arredondado(ctx, bx - .085 * s, base_y - .40 * s, .17 * s,
                    .40 * s, .05 * s)
    preencher(ctx, CROMO, lw=8)
    ctx.rectangle(bx - .085 * s, base_y - .40 * s, .05 * s, .40 * s)
    set_cor(ctx, (1, 1, 1, .65)); ctx.fill()
    ctx.new_path()                   # porca (hexágono achatado)
    for i in range(6):
        ang = math.pi / 6 + i * math.pi / 3
        px = bx + .125 * s * math.cos(ang)
        py = base_y - .085 * s + .055 * s * math.sin(ang)
        ctx.move_to(px, py) if i == 0 else ctx.line_to(px, py)
    ctx.close_path(); preencher(ctx, CROMO_E, lw=7)
    ret_arredondado(ctx, bx - .16 * s, base_y - .045 * s, .32 * s,
                    .05 * s, .02 * s)
    preencher(ctx, CROMO_E, lw=7)
    # castelo lateral + volante de cruzeta
    ret_arredondado(ctx, bx - .30 * s, base_y - .335 * s, .24 * s,
                    .11 * s, .05 * s)
    preencher(ctx, CROMO, lw=7)
    volante(ctx, bx - .36 * s, base_y - .28 * s, .165 * s,
            giro=.12 * math.sin(tg * .8))
    # arejador rosqueado na ponta da bica
    ret_arredondado(ctx, boca_x - .075 * s, boca_y - .13 * s, .15 * s,
                    .14 * s, .03 * s)
    preencher(ctx, CROMO_E, lw=8)
    for i in range(3):
        yy = boca_y - .105 * s + i * .04 * s
        ctx.move_to(boca_x - .075 * s, yy); ctx.line_to(boca_x + .075 * s, yy)
        set_cor(ctx, TINTA); ctx.set_line_width(4 * u + 2); ctx.stroke()
    ctx.save(); ctx.translate(boca_x, boca_y + .012 * s)
    ctx.scale(1, .32); ctx.arc(0, 0, .062 * s, 0, 2 * math.pi)
    ctx.restore(); preencher(ctx, CINZA_E, lw=5)
    if pinga:
        pingar(ctx, boca_x, boca_y + .03 * s, base_y + boca_extra,
               tg, ritmo, u)
    return boca_x, boca_y


def pingar(ctx, x, boca_y, chao_y, tg, ritmo=1.0, u=1.0):
    """Ciclo de 1 gota: forma na boca, engorda, estica, cai, espirra."""
    f = (tg * ritmo) % 1.0
    r_max = 30 * u
    if f < .58:                      # formando/engordando pendurada
        g = ease_out_cubic(f / .58)
        r = 7 * u + (r_max - 7 * u) * g
        gota_forma(ctx, x, boca_y + r * 1.55, r, lw=6)
    elif f < .72:                    # pescoço estica antes de soltar
        g = (f - .58) / .14
        r = r_max * (1 - .18 * g)
        gota_forma(ctx, x, boca_y + r * 1.55 + 26 * u * g, r, lw=6,
                   alonga=1 + .9 * g)
        ctx.move_to(x - 8 * u, boca_y)
        ctx.line_to(x - 5 * u, boca_y + 30 * u * g)
        ctx.line_to(x + 5 * u, boca_y + 30 * u * g)
        ctx.line_to(x + 8 * u, boca_y)
        ctx.close_path(); preencher(ctx, AGUA, lw=4)
    elif f < .92:                    # queda acelerada
        g = (f - .72) / .20
        y = boca_y + 40 * u + (chao_y - boca_y - 70 * u) * g * g
        gota_forma(ctx, x, y, r_max * .92, lw=6, alonga=1.25)
    else:                            # espirro: anéis + gotinhas
        g = (f - .92) / .08
        for i in range(3):
            rr = (18 + 46 * g + i * 26) * u
            ctx.save(); ctx.translate(x, chao_y - 6 * u)
            ctx.scale(1, .30); ctx.arc(0, 0, rr, 0, 2 * math.pi)
            ctx.restore()
            preencher(ctx, None, lw=6, stroke=cor(AGUA))
        for i, dx in enumerate((-52, -26, 26, 52)):
            yy = chao_y - (34 * math.sin(g * math.pi) + i % 2 * 14) * u
            gota_forma(ctx, x + dx * u * (0.6 + g), yy, 9 * u, lw=4)


def pia(ctx, y=1150, ralo_x=700):
    """Bancada + cuba + ralo sob a bica."""
    ctx.rectangle(70, y, 940, 34)
    preencher(ctx, '#E8E2D4', lw=8)
    ctx.new_path()
    ctx.move_to(210, y + 34); ctx.line_to(870, y + 34)
    ctx.line_to(790, y + 118); ctx.line_to(290, y + 118)
    ctx.close_path(); preencher(ctx, '#D7DEE8', lw=8)
    ctx.save(); ctx.translate(ralo_x, y + 92); ctx.scale(1, .34)
    ctx.arc(0, 0, 52, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, CINZA, lw=7)
    for a in range(6):
        ang = a * math.pi / 3
        ctx.arc(ralo_x + 28 * math.cos(ang), y + 92 + 10 * math.sin(ang),
                6, 0, 2 * math.pi)
        set_cor(ctx, CINZA_E); ctx.fill()
    # lâmina d'água na cuba
    ctx.save(); ctx.translate(540, y + 78); ctx.scale(1, .16)
    ctx.arc(0, 0, 300, 0, 2 * math.pi); ctx.restore()
    set_cor(ctx, (0.18, .61, .90, .30)); ctx.fill()


def balde(ctx, x, y_base, s=340, nivel=.8, rotulo=None):
    """Balde de 10 L: trapézio, aro, alça, nível d'água, marcações."""
    w_top, w_bot, h = s, s * .76, s * .92
    # alça
    ctx.arc(x, y_base - h, w_top * .52, math.pi * 1.08, math.pi * 1.92)
    preencher(ctx, None, lw=13, stroke=cor(CINZA_E))
    ctx.new_path()
    ctx.move_to(x - w_top / 2, y_base - h); ctx.line_to(x + w_top / 2, y_base - h)
    ctx.line_to(x + w_bot / 2, y_base); ctx.line_to(x - w_bot / 2, y_base)
    ctx.close_path(); preencher(ctx, '#F2A03D', lw=9)
    if nivel > 0:
        yn = y_base - h * nivel
        wn = w_bot + (w_top - w_bot) * nivel
        ctx.save()
        ctx.new_path()
        ctx.move_to(x - w_top / 2, y_base - h)
        ctx.line_to(x + w_top / 2, y_base - h)
        ctx.line_to(x + w_bot / 2, y_base); ctx.line_to(x - w_bot / 2, y_base)
        ctx.close_path(); ctx.clip()
        ctx.rectangle(x - wn / 2, yn, wn, y_base - yn)
        set_cor(ctx, (0.18, .61, .90, .85)); ctx.fill()
        ctx.restore()
    ctx.save(); ctx.translate(x, y_base - h); ctx.scale(1, .16)
    ctx.arc(0, 0, w_top / 2, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, '#FFC46B', lw=8)
    for i in range(1, 4):            # marcações de litro
        yy = y_base - h * i / 4
        ww = (w_bot + (w_top - w_bot) * i / 4) / 2
        ctx.move_to(x + ww - 44, yy); ctx.line_to(x + ww - 10, yy)
        set_cor(ctx, TINTA); ctx.set_line_width(5); ctx.stroke()
    if rotulo:
        placa(ctx, x, y_base - h * .42, rotulo, tam=46)


def caixa_dagua(ctx, x, y_base, s=360, nivel=.9, rotulo=None):
    """Caixa-d'água cilíndrica azul: tampa, nervuras, nível interno."""
    w, h = s, s * .86
    ctx.new_path()                   # tampa levemente cônica
    ctx.move_to(x - w * .54, y_base - h)
    ctx.line_to(x - w * .40, y_base - h - s * .13)
    ctx.line_to(x + w * .40, y_base - h - s * .13)
    ctx.line_to(x + w * .54, y_base - h)
    ctx.close_path(); preencher(ctx, '#1D4ED8', lw=8)
    ret_arredondado(ctx, x - w / 2, y_base - h, w, h, 26)
    preencher(ctx, '#2E7BD6', lw=9)
    if nivel > 0:
        ctx.save()
        ret_arredondado(ctx, x - w / 2, y_base - h, w, h, 26); ctx.clip()
        ctx.rectangle(x - w / 2, y_base - h * nivel, w, h * nivel)
        set_cor(ctx, (0.10, .38, .85, .55)); ctx.fill()
        ctx.rectangle(x - w / 2, y_base - h * nivel, w, 10)
        set_cor(ctx, AGUA_C); ctx.fill()
        ctx.restore()
    for i in range(1, 4):            # nervuras do tanque
        yy = y_base - h + h * i / 4
        ctx.move_to(x - w / 2 + 6, yy); ctx.line_to(x + w / 2 - 6, yy)
        set_cor(ctx, (0.05, .25, .60, .65)); ctx.set_line_width(7)
        ctx.stroke()
    ctx.rectangle(x - w / 2 + 26, y_base - h + 18, 34, h - 36)
    set_cor(ctx, (1, 1, 1, .35)); ctx.fill()
    if rotulo:
        placa(ctx, x, y_base - h * .46, rotulo, tam=44)


def relogio(ctx, x, y, r, tg, voltas=1.0):
    ctx.arc(x, y, r, 0, 2 * math.pi)
    preencher(ctx, BRANCO, lw=10)
    for i in range(12):
        ang = i * math.pi / 6
        ctx.move_to(x + r * .82 * math.cos(ang), y + r * .82 * math.sin(ang))
        ctx.line_to(x + r * .94 * math.cos(ang), y + r * .94 * math.sin(ang))
        set_cor(ctx, TINTA); ctx.set_line_width(6); ctx.stroke()
    for comp, vel, lw, c in ((.62, voltas * .5, 13, TINTA),
                             (.84, voltas * 6, 9, VERM)):
        ang = tg * vel * 2 * math.pi - math.pi / 2
        ctx.move_to(x, y)
        ctx.line_to(x + r * comp * math.cos(ang),
                    y + r * comp * math.sin(ang))
        preencher(ctx, None, lw=lw, stroke=cor(c))
    ctx.arc(x, y, 14, 0, 2 * math.pi)
    preencher(ctx, TINTA, lw=4)


def cenario_pia(ctx, tg, ritmo=1.0, placa_txt=None, placa_cor=BARRO,
                nota=None):
    parede(ctx)
    pia(ctx, 1150, ralo_x=692)
    torneira(ctx, 380, 1150, 620, tg=tg, ritmo=ritmo, boca_extra=-8)
    if placa_txt:
        placa(ctx, CX, 446, placa_txt, fundo=placa_cor, cor_txt='branco',
              tam=54, nota=nota)


def plano(ctx, i, tg, lt, dur):
    k = ease_in_out(clamp(lt / max(.9, dur * .72)))

    if i == 0:  # hero: torneira pingando na pia, dor/número na placa
        cenario_pia(ctx, tg, placa_txt='1 gota por segundo',
                    nota='parece nada, né?')
        return
    if i == 19:  # fecho: mesma pia, pergunta binária
        cenario_pia(ctx, tg, placa_txt='tem alguma pingando aí?',
                    placa_cor=VERM)
        placa(ctx, 300, 1246, 'PINGANDO', fundo=VERM, cor_txt='branco',
              tam=44)
        placa(ctx, 780, 1246, 'TUDO SECO', fundo=VERDE, cor_txt='branco',
              tam=44)
        return

    if i == 1:  # spoiler: gota enche caixa-d'água
        parede(ctx, y1=1150)
        caixa_dagua(ctx, 640, 1230, 520, nivel=.25 + .7 * k,
                    rotulo='1.000 L')
        torneira(ctx, 330, 760, 430, tg=tg, boca_extra=430)
        placa(ctx, CX, 446, "dá pra encher caixa-d'água", fundo=AZUL,
              cor_txt='branco', tam=52, nota='com pingo, sem abrir')
        return

    if i == 2:  # gota pequena, desdém
        parede(ctx)
        pia(ctx, 1150, ralo_x=692)
        torneira(ctx, 380, 1150, 620, tg=tg, pinga=False)
        f = (tg % 1)
        gota_forma(ctx, 692, 836 + 6 * math.sin(tg * 6), 17, lw=5)
        boneco(ctx, 205, 1240, 330, 'desdem', None, tg, cor_corpo='ciano')
        placa(ctx, 700, 500, 'tão pequena…', tam=54,
              nota='que a gente nem liga')
        return

    if i == 3:  # 0,25 mL, fonte USGS
        parede(ctx)
        pia(ctx, 1150, ralo_x=692)
        torneira(ctx, 380, 1150, 620, tg=tg)
        z = pop(lt - .2, .35) if lt > .2 else .01
        ctx.save(); ctx.translate(760, 560); ctx.scale(z, z)
        ctx.translate(-760, -560)
        placa(ctx, 760, 560, '0,25 mL', fundo=CIANO, cor_txt='branco',
              tam=92, nota='estimativa do USGS p/ gota de torneira')
        ctx.restore()
        rigor.etiqueta(ctx, 692, 860, 300, 560, ['uma gota'])
        return

    if i in (4, 5, 6):  # macro da bica: pele, engorda, cai
        # zoom no arejador: tubo gigante descendo do topo
        ret_arredondado(ctx, CX - 150, 330, 300, 300, 40)
        preencher(ctx, CROMO, lw=10)
        ctx.rectangle(CX - 150, 330, 80, 300)
        set_cor(ctx, (1, 1, 1, .65)); ctx.fill()
        ret_arredondado(ctx, CX - 185, 600, 370, 130, 34)
        preencher(ctx, CROMO_E, lw=10)
        for j in range(3):
            yy = 632 + j * 36
            ctx.move_to(CX - 185, yy); ctx.line_to(CX + 185, yy)
            set_cor(ctx, TINTA); ctx.set_line_width(6); ctx.stroke()
        ctx.save(); ctx.translate(CX, 738); ctx.scale(1, .30)
        ctx.arc(0, 0, 150, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, CINZA_E, lw=7)
        if i == 4:   # pele pendurada na borda
            g = .95 + .15 * math.sin(tg * 3)
            ctx.new_path()
            ctx.move_to(CX - 130, 740)
            ctx.curve_to(CX - 130, 740 + 150 * g, CX + 130,
                         740 + 150 * g, CX + 130, 740)
            ctx.close_path(); preencher(ctx, AGUA, lw=8)
            seta(ctx, CX - 300, 880, CX - 150, 790, VERDE, lw=16)
            seta(ctx, CX + 300, 880, CX + 150, 790, VERDE, lw=16)
            placa(ctx, CX, 1080, 'a pele segura na borda', fundo=VERDE,
                  cor_txt='branco', tam=52,
                  nota='tensão superficial (raio-x esquemático)')
        elif i == 5:  # engordando
            g = (tg * .55) % 1
            r = 60 + 95 * ease_out_cubic(g)
            gota_forma(ctx, CX, 740 + r * 1.35, r, lw=9,
                       alonga=1 + .35 * g)
            seta(ctx, CX + 330, 820, CX + 330, 820 + 90 + 130 * g,
                 VERM, lw=20)
            placa(ctx, CX + 330, 760, 'peso', tam=48)
            placa(ctx, 300, 1080, 'engordando…', fundo=LARANJA,
                  cor_txt='branco', tam=56)
        else:         # cai e já começa outra
            f = (tg * .8) % 1
            if f < .45:
                g = f / .45
                gota_forma(ctx, CX, 900 + 300 * g * g, 130, lw=9,
                           alonga=1.3)
                gota_forma(ctx, CX, 800, 34 + 40 * g, lw=7)
            else:
                g = (f - .45) / .55
                for j in range(3):
                    ctx.save(); ctx.translate(CX, 1210); ctx.scale(1, .3)
                    ctx.arc(0, 0, 60 + 90 * g + j * 55, 0, 2 * math.pi)
                    ctx.restore()
                    preencher(ctx, None, lw=8, stroke=cor(AGUA))
                gota_forma(ctx, CX, 800 + 30 * g, 74 + 50 * g, lw=8)
            placa(ctx, CX, 446, 'o peso ganha, ela cai', fundo=VERM,
                  cor_txt='branco', tam=54, nota='e já começa outra')
        return

    if i == 7:  # contador do dia
        relogio(ctx, 300, 640, 185, tg, voltas=1.0)
        placa(ctx, 300, 910, 'um dia', tam=50)
        rnd = random.Random(11)
        n = int(70 * clamp(lt / max(dur * .8, .1)))
        for j in range(n):
            x = 580 + (j % 7) * 62 + rnd.uniform(-8, 8)
            y = 470 + (j // 7) * 66
            gota_forma(ctx, x, y, 20, lw=5)
        z = pop(lt - dur * .45, .35) if lt > dur * .45 else .01
        ctx.save(); ctx.translate(CX, 1150); ctx.scale(z, z)
        ctx.translate(-CX, -1150)
        placa(ctx, CX, 1150, '86.400 gotas', fundo=AZUL, cor_txt='branco',
              tam=84, nota='1 por segundo × 86.400 segundos do dia')
        ctx.restore()
        placa(ctx, CX, 430, 'mais de oitenta mil', tam=52)
        return

    if i == 8:  # 21,6 L por dia enchendo balde
        parede(ctx, y1=1150)
        balde(ctx, 620, 1240, 430, nivel=.15 + .8 * k, rotulo='10 L')
        torneira(ctx, 340, 800, 460, tg=tg, boca_extra=400)
        z = pop(lt - dur * .4, .35) if lt > dur * .4 else .01
        ctx.save(); ctx.translate(330, 1080); ctx.scale(z, z)
        ctx.translate(-330, -1080)
        placa(ctx, 330, 1080, '21,6 L', fundo=CIANO, cor_txt='branco',
              tam=88, nota='por dia (quase 22 L)')
        ctx.restore()
        return

    if i == 9:  # dois baldes e sobra
        for x, niv in ((300, 1.0), (780, 1.0)):
            z = pop(lt - (0 if x == 300 else .3), .35) \
                if lt > (0 if x == 300 else .3) else .01
            ctx.save(); ctx.translate(x, 1240); ctx.scale(z, z)
            ctx.translate(-x, -1240)
            balde(ctx, x, 1240, 400, nivel=niv, rotulo='10 L')
            ctx.restore()
        if lt > dur * .5:
            placa(ctx, CX, 500, 'e ainda sobra 1,6 L', fundo=VERM,
                  cor_txt='branco', tam=56,
                  nota='2 baldes de 10 L, todo dia, no ralo')
        else:
            placa(ctx, CX, 500, 'mais que dois baldes', tam=56)
        return

    if i == 10:  # ano todo: calendário + caixa enchendo
        meses = ['JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO',
                 'SET', 'OUT', 'NOV', 'DEZ']
        m = min(11, int(12 * clamp(lt / max(dur * .85, .1))))
        ret_arredondado(ctx, 120, 510, 360, 430, 30)
        preencher(ctx, BRANCO, lw=10)
        ctx.rectangle(120, 510, 360, 110)
        preencher(ctx, VERM, lw=8)
        texto(ctx, meses[m], 300, 568, 76, 'branco', contorno=0)
        for lin in range(4):
            for col in range(7):
                ctx.arc(168 + col * 44, 690 + lin * 58, 13, 0,
                        2 * math.pi)
                set_cor(ctx, AGUA if (lin * 7 + col) <
                        28 * clamp(lt / max(dur * .85, .1)) else CINZA)
                ctx.fill()
        caixa_dagua(ctx, 760, 1230, 430, nivel=.1 + .85 * k,
                    rotulo='1.000 L')
        placa(ctx, CX, 430, 'pingando o ano todo…', fundo=AZUL,
              cor_txt='branco', tam=54)
        if lt > dur * .55:
            placa(ctx, 300, 1080, '7.884 L', fundo=VERM, cor_txt='branco',
                  tam=80, nota='em 365 dias')
        return

    if i in (11, 14):  # grade de caixas: quase 8 / metade ~4
        total = 8 if i == 11 else 4
        cheias = 7 if i == 11 else 3
        for j in range(total):
            col, lin = j % 4, j // 4
            x = 190 + col * 235
            yb = 820 + lin * 400 if total == 8 else 1080
            z = pop(lt - j * .14, .3) if lt > j * .14 else .01
            ctx.save(); ctx.translate(x, yb); ctx.scale(z, z)
            ctx.translate(-x, -yb)
            caixa_dagua(ctx, x, yb, 205,
                        nivel=1.0 if j < cheias else .88)
            ctx.restore()
        placa(ctx, CX, 430,
              'quase 8 caixas de 1.000 L' if i == 11
              else 'na metade do ritmo: ≈ 4 mil L',
              fundo=VERM if i == 11 else CIANO, cor_txt='branco', tam=54,
              nota='por uma torneira só' if i == 11
              else '3.942 L por ano, ainda assim')
        if i == 14:
            relogio(ctx, 300, 680, 130, tg, voltas=.5)
            gota_forma(ctx, 640, 660 + 14 * math.sin(tg * 3), 44, lw=8)
            placa(ctx, 760, 800, '1 gota a cada 2 s', tam=50)
            placa(ctx, CX, 1210, 'meio pingo, metade da água', tam=50)
        return

    if i == 12:  # some pelo ralo
        parede(ctx)
        pia(ctx, 1150, ralo_x=692)
        torneira(ctx, 380, 1150, 620, tg=tg)
        # redemoinho no ralo
        for j in range(3):
            ctx.save(); ctx.translate(692, 1242); ctx.scale(1, .34)
            ctx.arc(0, 0, 34 + j * 30, tg * 3 + j, tg * 3 + j + 4.2)
            ctx.restore()
            preencher(ctx, None, lw=8, stroke=cor(CIANO))
        boneco(ctx, 205, 1240, 330, 'desdem', None, tg, cor_corpo='ciano')
        placa(ctx, 700, 500, 'vai direto pro ralo', tam=54,
              nota='e some — por isso ninguém liga')
        return

    if i == 13:  # veredito parcial: ela não para
        parede(ctx)
        pia(ctx, 1150, ralo_x=692)
        torneira(ctx, 380, 1150, 620, tg=tg)
        relogio(ctx, 215, 560, 120, tg, voltas=2.0)
        z = pop(lt, .4)
        ctx.save(); ctx.translate(700, 470); ctx.scale(z, z)
        ctx.translate(-700, -470)
        placa(ctx, 700, 470, 'ELA NÃO PARA', fundo=AMARELO, tam=64,
              nota='o truque não é o tamanho da gota')
        ctx.restore()
        return

    if i in (15, 17):  # raio-x do corpo: vedação gasta / vazamento
        # corte longitudinal: parede do corpo, castelo, haste, sede
        x0, x1, y0, y1 = 330, 750, 510, 1180
        ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
        preencher(ctx, cor(CROMO, .35), lw=10)
        # entrada de água embaixo, saída p/ bica à direita em cima
        ctx.rectangle(x0 + 130, y1 - 190, 160, 190)
        preencher(ctx, AGUA, lw=8)
        ctx.rectangle(x1 - 60, y0 + 90, 190, 120)
        preencher(ctx, CROMO, lw=8)
        # castelo roscado + haste
        ret_arredondado(ctx, CX - 120, y0 + 30, 240, 150, 24)
        preencher(ctx, CROMO_E, lw=8)
        for j in range(4):
            yy = y0 + 58 + j * 34
            ctx.move_to(CX - 120, yy); ctx.line_to(CX + 120, yy)
            set_cor(ctx, TINTA); ctx.set_line_width(5); ctx.stroke()
        ctx.rectangle(CX - 34, y0 + 180, 68, 330)
        preencher(ctx, CINZA, lw=7)
        volante(ctx, CX, y0 - 40, 105, giro=.1 * math.sin(tg))
        # sede (anel) e vedante de borracha gasto, com vão
        ctx.rectangle(x0 + 70, y1 - 250, 280, 60)
        preencher(ctx, CINZA_E, lw=8)
        gasto = i == 15
        ctx.new_path()
        ctx.move_to(CX - 105, y1 - 250)
        ctx.line_to(CX + 105, y1 - 250)
        ctx.line_to(CX + 105, y1 - 318)
        if gasto:  # borda comida/gasta de um lado
            ctx.line_to(CX + 30, y1 - 300); ctx.line_to(CX - 20, y1 - 322)
            ctx.line_to(CX - 70, y1 - 302)
        ctx.line_to(CX - 105, y1 - 318)
        ctx.close_path(); preencher(ctx, '#2B2B3A', lw=8)
        if i == 15:
            rigor.etiqueta(ctx, CX + 60, y1 - 300, 860, 640,
                           ['vedação gasta'])
            placa(ctx, CX, 1230, 'muitas vezes é a vedação', fundo=BARRO,
                  cor_txt='branco', tam=52,
                  nota='causa comum, não a única')
        else:
            # fio de água achando o vão e saindo p/ a bica
            for j in range(5):
                f = (tg * 1.4 + j / 5) % 1
                xx = CX + 60 + 190 * f
                yy = y1 - 300 - 480 * f * f + 60 * math.sin(f * 9)
                gota_forma(ctx, xx, yy, 20, lw=5)
            seta(ctx, CX + 90, y1 - 330, CX + 210, y1 - 470, CIANO, lw=16)
            placa(ctx, CX, 1230, 'sobra um caminho, a água acha',
                  fundo=CIANO, cor_txt='branco', tam=52)
        return

    if i == 16:  # a pecinha em zoom
        # vedante grande: disco de borracha com parafuso, sede embaixo
        ctx.save(); ctx.translate(CX, 700); ctx.scale(1, .42)
        ctx.arc(0, 0, 300, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, '#2B2B3A', lw=10)
        ctx.save(); ctx.translate(CX, 672); ctx.scale(1, .42)
        ctx.arc(0, 0, 300, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, '#45455C', lw=8)
        ctx.arc(CX, 668, 62, 0, 2 * math.pi)
        preencher(ctx, CROMO, lw=8)
        ctx.move_to(CX - 44, 668); ctx.line_to(CX + 44, 668)
        set_cor(ctx, TINTA); ctx.set_line_width(12); ctx.stroke()
        # sede: anel metálico sob o disco, passagem fechada
        ctx.save(); ctx.translate(CX, 900); ctx.scale(1, .30)
        ctx.arc(0, 0, 330, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, CROMO_E, lw=9)
        ctx.save(); ctx.translate(CX, 900); ctx.scale(1, .30)
        ctx.arc(0, 0, 190, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, AGUA, lw=7)
        seta(ctx, CX - 380, 980, CX - 380, 830, VERM, lw=18)
        placa(ctx, CX - 380, 1050, 'água', tam=46)
        placa(ctx, CX - 70, 1180, 'fecha a passagem da água', fundo=LARANJA,
              cor_txt='branco', tam=54,
              nota='pecinha de borracha ou cerâmica')
        boneco(ctx, 915, 1240, 270, 'feliz', 'aponta', tg,
               cor_corpo='ciano')
        return

    if i == 18:  # veredito: caixa-d'água indo pro ralo
        caixa_dagua(ctx, 310, 980, 430, nivel=1 - .75 * k,
                    rotulo='1.000 L')
        # jato da caixa p/ a pia/ralo
        for j in range(6):
            f = (tg * 1.3 + j / 6) % 1
            xx = 560 + 260 * f
            yy = 840 + 300 * f * f
            gota_forma(ctx, xx, yy, 24, lw=5)
        pia(ctx, 1150, ralo_x=820)
        z = pop(lt, .4)
        ctx.save(); ctx.translate(CX, 470); ctx.scale(z, z)
        ctx.translate(-CX, -470)
        placa(ctx, CX, 470, "caixa-d'água indo pro ralo", fundo=VERDE,
              cor_txt='branco', tam=56,
              nota='não é só um barulhinho chato')
        ctx.restore()
        return


def legenda_placa(ctx, palavras_cena, t_rel):
    if not palavras_cena:
        return
    grupos = legenda_mod.blocos(palavras_cena)
    ativo = None
    for g in grupos:
        if g[0][1] - .05 <= t_rel < g[-1][2] + .05:
            ativo = g
    if ativo is None:
        passados = [g for g in grupos if g[0][1] <= t_rel]
        if not passados:
            return
        ativo = passados[-1]
    ret_arredondado(ctx, 90, 1318, 900, 168, 30)
    preencher(ctx, TINTA, lw=0)
    pals = [w[0].upper() for w in ativo]
    tam = 76
    larg = [largura_texto(ctx, p, tam) for p in pals]
    esp = 36
    total = sum(larg) + esp * (len(pals) - 1)
    esc = min(1.0, 820 / total) if total else 1
    x = W / 2 - total * esc / 2
    for p, w, (_, t0, t1) in zip(pals, larg, ativo):
        falando = t0 <= t_rel < t1 + .04
        texto(ctx, p, x + w * esc / 2, 1402, tam * esc,
              AMARELO if falando else 'branco', contorno=0)
        x += (w + esp) * esc


def quadro(ctx, cenas, tg):
    i = 0
    for k_, c in enumerate(cenas):
        if tg >= c['inicio']:
            i = k_
    c = cenas[i]
    lt = tg - c['inicio']
    rot, palavra, cor_pal, expr = CENAS[i]
    rigor.fundo(ctx)
    rigor.cabecalho(ctx, i + 1, rot, palavra, cor_pal)
    z = 1 + .05 * max(0, 1 - lt / .16) + .03 * min(1, lt / max(c['dur'], .1))
    ctx.save()
    ctx.translate(W / 2, 860); ctx.scale(z, z); ctx.translate(-W / 2, -860)
    plano(ctx, i, tg, lt, c['dur'])
    ctx.restore()
    legenda_placa(ctx, c['palavras'], lt)
    rigor.assinatura(ctx, tg, expr=expr, cor_regua=REGUA, cor_clara=CLARA)
