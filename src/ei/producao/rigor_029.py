"""EI-029 — chuveiro com pouca água, direção prova-rigor (30/dez/2026).

Objeto central pela geometria real: chuveiro elétrico brasileiro de
parede — cano que sai da parede de azulejos, corpo em sino com chave
seletora lateral, espalhador com furos, registro de cruzeta com
canopla. Raio-x mostra câmara, resistência helicoidal, diafragma e
contatos. Água azul = fria, laranja = morna, vermelha = quente;
termômetro com faixa de conforto 36–39 °C. Assinatura via rigor.py.
Desenho esquemático, sem escala (declarado nas placas da conta).
"""
import math
import random

import cairocffi as cairo

from . import H, W
from . import legenda as legenda_mod
from . import rigor
from .desenho import (boneco, chama, clamp, cor, ease_in_out,
                      ease_out_cubic, largura_texto, pop, preencher,
                      ret_arredondado, seta, set_cor, texto)

TINTA = '#171233'; PAPEL = '#FFF6E9'
AZUL = '#2456C8'; CIANO = '#1E7FB8'; VERM = '#B3371F'; BARRO = '#C1502E'
LARANJA = '#D97A06'; AMARELO = '#FFB703'; VERDE = '#1E8A4C'
AZULEJO = '#BFE3F2'; AZULEJO_E = '#7FB8D4'; BRANCO = '#FFFFFF'
CINZA = '#9AA7BC'; CINZA_E = '#4A5468'
REGUA, CLARA = '#1E7FB8', '#9FD8F2'
CX = 540
FRIA, MORNA, QUENTE = (.16, .55, 1), (1, .62, .18), (.95, .22, .16)

# rótulo, palavra gigante, cor, expressão do Capitão (19 cenas)
CENAS = [
    ('a pergunta', 'MENOS ÁGUA?', BARRO, 'espanto'),
    ('o spoiler', 'ELE NÃO MUDA', AZUL, 'veredito'),
    ('raio-x', 'POR DENTRO', CIANO, 'neutro'),
    ('o ritmo', 'CALOR IGUAL', LARANJA, 'aposta'),
    ('muita água', 'POUCO PRA CADA', CIANO, 'neutro'),
    ('pouca água', 'MUITO PRA CADA', VERM, 'espanto'),
    ('a analogia', 'A MESMA PIZZA', BARRO, 'ironia'),
    ('a conta', '5.500 W', LARANJA, 'aposta'),
    ('seis litros', '+13 °C', CIANO, 'neutro'),
    ('três litros', '+26 °C', VERM, 'espanto'),
    ('o inverno', 'INVERNO', AZUL, 'susto'),
    ('seis litros', '31 °C', CIANO, 'ironia'),
    ('quatro litros', '38 °C', VERDE, 'vitoria'),
    ('três litros', '44 °C', VERM, 'susto'),
    ('fechou demais', 'DESLIGOU', VERM, 'susto'),
    ('a luz', 'GASTO IGUAL', LARANJA, 'neutro'),
    ('economia', 'ECONOMIA', VERDE, 'veredito'),
    ('o veredito', 'VEREDITO', VERDE, 'veredito'),
    ('o fecho', 'MESMO CALOR', AZUL, 'veredito'),
]


def placa(ctx, x, y, txt, fundo='branco', cor_txt=TINTA, tam=54, nota=None):
    return rigor.placa(ctx, x, y, txt, cor_fundo=fundo, cor_texto=cor_txt,
                       tam=tam, nota=nota)


def _tom(q):
    q = clamp(q)
    a, b, u = ((FRIA, MORNA, clamp((q - .15) / .35)) if q < .5
               else (MORNA, QUENTE, q * 2 - 1))
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def parede(ctx, x0=70, y0=380, x1=1010, y1=1260):
    """Parede de azulejos do box: fiadas desencontradas, rejunte."""
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    preencher(ctx, AZULEJO, lw=8)
    ctx.save(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    fh, fw, y, k = 110, 188, y0, 0
    while y < y1:
        set_cor(ctx, AZULEJO_E); ctx.set_line_width(5)
        ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
        x = x0 - (fw // 2 if k % 2 else 0)
        while x < x1:
            ctx.move_to(x, y); ctx.line_to(x, y + fh); ctx.stroke()
            x += fw
        # brilho diagonal de azulejo esmaltado
        set_cor(ctx, (1, 1, 1, .16))
        ctx.move_to(x0 + (k * 173) % 700, y + fh)
        ctx.line_to(x0 + (k * 173) % 700 + 130, y)
        ctx.line_to(x0 + (k * 173) % 700 + 230, y)
        ctx.line_to(x0 + (k * 173) % 700 + 100, y + fh)
        ctx.close_path(); ctx.fill()
        y += fh; k += 1
    ctx.restore()
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()
    # piso do box com ralo
    ctx.rectangle(x0, y1 - 46, x1 - x0, 46)
    preencher(ctx, '#8FC6DE', lw=6)
    ctx.arc(CX + 260, y1 - 23, 30, 0, 2 * math.pi)
    preencher(ctx, CINZA, lw=6)
    for a in range(6):
        ang = a * math.pi / 3
        ctx.arc(CX + 260 + 16 * math.cos(ang), y1 - 23 + 16 * math.sin(ang),
                5, 0, 2 * math.pi)
        set_cor(ctx, CINZA_E); ctx.fill()


def agua(ctx, x, y0, y1, larg, abre, q, t, furos=9):
    """Fios saindo dos furos do espalhador; abre = vazão relativa."""
    n = max(1, round(furos * abre))
    c = _tom(q)
    for i in range(n):
        xx = x + (i - (n - 1) / 2) * (larg / max(n, 1)) if n > 1 else x
        esp = (i - (n - 1) / 2) * 46 / max(n, 1)
        g = 7 + 9 * abre
        for j in range(5):
            f = (t * 2.1 + j / 5 + (i * .37) % 1) % 1
            f2 = min(1, f + .14)
            for lw, cc in ((g + 9, None), (g, c)):
                ctx.move_to(xx + esp * f, y0 + (y1 - y0) * f)
                ctx.line_to(xx + esp * f2, y0 + (y1 - y0) * f2)
                preencher(ctx, None, lw=lw, stroke=cc or (0.08, .07, .16))


def vapor(ctx, x, y, t, n=4, escala=1.0):
    for i in range(n):
        f = (t * .55 + i / n) % 1
        xx = x + (i - (n - 1) / 2) * 90 * escala + 26 * math.sin(t * 2 + i * 2)
        yy = y - 190 * f * escala
        r = (26 + 44 * f) * escala
        set_cor(ctx, (1, 1, 1, .55 * (1 - f)))
        ctx.arc(xx, yy, r, 0, 2 * math.pi); ctx.fill()
        ctx.arc(xx + r * .7, yy + r * .3, r * .7, 0, 2 * math.pi); ctx.fill()


def chuveiro(ctx, x, y, s=430, vidro=False, acesa=True, t=0.0):
    """Chuveiro elétrico de parede. (x,y)=centro do espalhador, s=largura.

    Cano entra pela esquerda (parede), corpo em sino, chave seletora
    lateral, espalhador com furos. vidro=True: câmara translúcida com
    resistência helicoidal e diafragma visíveis (raio-x).
    """
    a = .30 if vidro else 1
    # cano da parede + curva + rosca
    ret_arredondado(ctx, x - 1.55 * s, y - 1.02 * s, 1.30 * s, .17 * s,
                    .08 * s)
    preencher(ctx, cor(CINZA, a) if vidro else CINZA, lw=8)
    ctx.arc(x - .28 * s, y - .935 * s, .085 * s, 0, 2 * math.pi)
    preencher(ctx, cor(CINZA_E, a) if vidro else CINZA_E, lw=6)
    # corpo em sino (perfil real: pescoço estreito, bojo, boca larga)
    ctx.new_path()
    ctx.move_to(x - .20 * s, y - .94 * s)
    ctx.line_to(x + .20 * s, y - .94 * s)
    ctx.curve_to(x + .24 * s, y - .72 * s, x + .44 * s, y - .58 * s,
                 x + .50 * s, y - .30 * s)
    ctx.line_to(x + .50 * s, y - .18 * s)
    ctx.line_to(x - .50 * s, y - .18 * s)
    ctx.line_to(x - .50 * s, y - .30 * s)
    ctx.curve_to(x - .44 * s, y - .58 * s, x - .24 * s, y - .72 * s,
                 x - .20 * s, y - .94 * s)
    ctx.close_path()
    preencher(ctx, cor(BRANCO, a) if vidro else BRANCO, lw=10)
    if vidro:
        mola(ctx, x, y - .52 * s, .62 * s, t, acesa=acesa)
        # diafragma + contatos no pescoço
        ctx.arc(x, y - .84 * s, .13 * s, 0, math.pi)
        preencher(ctx, cor('#FFD23F', .9), lw=6)
        ctx.rectangle(x - .035 * s, y - .97 * s, .07 * s, .10 * s)
        preencher(ctx, CINZA_E, lw=5)
    else:
        # faixa colorida do corpo + brilho
        ctx.save()
        ctx.rectangle(x - .50 * s, y - .40 * s, s, .13 * s); ctx.clip()
        ctx.rectangle(x - .50 * s, y - .40 * s, s, .13 * s)
        set_cor(ctx, CIANO); ctx.fill()
        ctx.restore()
        ctx.move_to(x - .34 * s, y - .86 * s)
        ctx.curve_to(x - .40 * s, y - .62 * s, x - .42 * s, y - .44 * s,
                     x - .43 * s, y - .30 * s)
        set_cor(ctx, (1, 1, 1, .85)); ctx.set_line_width(.05 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # chave seletora lateral (alavanca + pontos de posição)
    ctx.arc(x + .52 * s, y - .55 * s, .075 * s, 0, 2 * math.pi)
    preencher(ctx, CINZA_E, lw=6)
    ctx.save(); ctx.translate(x + .52 * s, y - .55 * s); ctx.rotate(-.7)
    ret_arredondado(ctx, 0, -.045 * s, .30 * s, .09 * s, .045 * s)
    preencher(ctx, VERM if acesa else CINZA, lw=7)
    ctx.restore()
    for k in range(3):
        ang = -.9 + k * .45
        ctx.arc(x + .52 * s + .17 * s * math.cos(ang),
                y - .55 * s + .17 * s * math.sin(ang), .022 * s,
                0, 2 * math.pi)
        set_cor(ctx, TINTA); ctx.fill()
    # espalhador: disco com furos
    ret_arredondado(ctx, x - .54 * s, y - .18 * s, 1.08 * s, .18 * s,
                    .07 * s)
    preencher(ctx, cor(CINZA, a) if vidro else CINZA, lw=9)
    for i in range(9):
        fx = x + (i - 4) * .115 * s
        ctx.arc(fx, y - .09 * s, .026 * s, 0, 2 * math.pi)
        set_cor(ctx, CINZA_E); ctx.fill()
    return y


def mola(ctx, x, y, larg, t, acesa=True):
    """Resistência helicoidal acesa (laranja pulsante) ou apagada."""
    c = (1, .48 + .16 * math.sin(t * 7), .10) if acesa else cor('#7C829A')
    if acesa:
        for i in range(5):
            f = (t * .9 + i * .23) % 1
            set_cor(ctx, (1, .6, .15, .45 * (1 - f)))
            ctx.arc(x + (i - 2) * larg / 5, y, 30 + 42 * f, 0, 2 * math.pi)
            ctx.fill()
    for esp, cc in ((24, (0.08, .07, .16)), (14, c)):
        ctx.new_path(); ctx.move_to(x - larg / 2, y)
        for i in range(1, 91):
            ctx.line_to(x - larg / 2 + larg * i / 90,
                        y + 40 * math.sin(i / 90 * math.pi * 12))
        preencher(ctx, None, lw=esp, stroke=cc)


def registro(ctx, x, y, r, abre):
    """Registro de cruzeta na parede: canopla + volante que gira."""
    ctx.arc(x, y, r * .66, 0, 2 * math.pi)
    preencher(ctx, CINZA, lw=8)
    ctx.arc(x, y, r * .50, 0, 2 * math.pi)
    preencher(ctx, '#D7DEE8', lw=5)
    ctx.save(); ctx.translate(x, y); ctx.rotate(-abre * math.pi * 1.2)
    for i in range(4):
        ctx.save(); ctx.rotate(i * math.pi / 2)
        ret_arredondado(ctx, -r * .17, -r, r * .34, r * .92, r * .16)
        preencher(ctx, VERDE if i == 0 else '#8D93A8', lw=7)
        ctx.restore()
    ctx.arc(0, 0, r * .30, 0, 2 * math.pi)
    preencher(ctx, BRANCO, lw=7)
    ctx.arc(0, 0, r * .12, 0, 2 * math.pi)
    set_cor(ctx, CIANO); ctx.fill()
    ctx.restore()


def gota(ctx, x, y, r, c, lw=7):
    ctx.move_to(x, y - r * 1.9)
    ctx.curve_to(x + r * .3, y - r, x + r, y - r * .5, x + r, y)
    ctx.arc(x, y, r, 0, math.pi)
    ctx.curve_to(x - r, y - r * .5, x - r * .3, y - r, x, y - r * 1.9)
    ctx.close_path(); preencher(ctx, c, lw=lw)


def termometro(ctx, x, y0, y1, temp, t=0.0, rotulos=True):
    """Termômetro 10–50 °C com faixa de conforto 36–39 °C."""
    def T(c):
        return y1 - 26 - (y1 - y0 - 52) * (c - 10) / 40
    # faixa de conforto atrás do tubo
    ret_arredondado(ctx, x - 78, T(39), 156, T(36) - T(39), 14)
    preencher(ctx, cor(VERDE, .45), lw=6)
    if rotulos:
        texto(ctx, 'BANHO BOM', x + 238, (T(39) + T(36)) / 2, 42, VERDE,
              contorno=0)
        texto(ctx, '36–39 °C', x + 238, (T(39) + T(36)) / 2 + 52, 38,
              '#5A4A3A', contorno=0)
    ret_arredondado(ctx, x - 46, y0, 92, y1 - y0, 46)
    preencher(ctx, BRANCO, lw=10)
    q = clamp((temp - 18) / 26)
    h = y1 - T(temp)
    ctx.save()
    ret_arredondado(ctx, x - 46, y0, 92, y1 - y0, 46); ctx.clip()
    ctx.rectangle(x - 19, T(temp), 38, h)
    set_cor(ctx, _tom(.08 + q * .9)); ctx.fill()
    ctx.restore()
    for c in (10, 20, 30, 40, 50):
        ctx.move_to(x + 46, T(c)); ctx.line_to(x + 76, T(c))
        set_cor(ctx, TINTA); ctx.set_line_width(5); ctx.stroke()
        if rotulos:
            texto(ctx, str(c), x - 92, T(c), 38, TINTA, contorno=0)
    ctx.arc(x, y1 + 24, 72, 0, 2 * math.pi)
    preencher(ctx, _tom(.08 + q * .9), lw=10)
    seta(ctx, x + 150, T(temp), x + 60, T(temp),
         '#%02X%02X%02X' % tuple(round(255 * v)
                                 for v in _tom(.08 + q * .9)), lw=18)
    return T


def pizza(ctx, x, y, r, n, solta):
    for i in range(n):
        a0 = 2 * math.pi * i / n - math.pi / 2
        a1 = 2 * math.pi * (i + 1) / n - math.pi / 2
        am = (a0 + a1) / 2
        ctx.save()
        ctx.translate(x + solta * math.cos(am), y + solta * math.sin(am))
        ctx.move_to(0, 0); ctx.arc(0, 0, r, a0, a1); ctx.close_path()
        preencher(ctx, '#D98B3A', lw=8)
        ctx.move_to(0, 0); ctx.arc(0, 0, r * .84, a0 + .03, a1 - .03)
        ctx.close_path(); preencher(ctx, '#FFC93C', lw=0)
        ctx.arc(r * .55 * math.cos(am), r * .55 * math.sin(am), r * .12,
                0, 2 * math.pi)
        preencher(ctx, '#D93A2B', lw=5)
        ctx.restore()


def medidor(ctx, x, y, t, rotulo):
    """Medidor de energia: caixa, visor com dígitos rodando, kWh."""
    ret_arredondado(ctx, x - 175, y - 120, 350, 240, 34)
    preencher(ctx, '#DDE3F2', lw=10)
    texto(ctx, 'MEDIDOR', x, y - 78, 44, LARANJA, contorno=0)
    ret_arredondado(ctx, x - 145, y - 42, 290, 104, 18)
    preencher(ctx, '#20304A', lw=8)
    for j in range(3):
        ctx.rectangle(x - 128 + j * 52, y - 30, 46, 80)
        preencher(ctx, BRANCO, lw=5)
        ctx.save(); ctx.rectangle(x - 126 + j * 52, y - 28, 42, 76)
        ctx.clip()
        g = t * 1.6 / 10 ** (2 - j) + (0, 4, 2)[j]
        f = clamp((g % 1 - .6) / .4) if j == 2 else 0
        texto(ctx, str(int(g) % 10), x - 105 + j * 52, y + 12 - 76 * f,
              56, '#20304A', contorno=0)
        texto(ctx, str((int(g) + 1) % 10), x - 105 + j * 52,
              y + 88 - 76 * f, 56, '#20304A', contorno=0)
        ctx.restore()
    texto(ctx, 'kWh', x + 92, y + 12, 50, AMARELO, contorno=0)
    placa(ctx, x, y + 185, rotulo, tam=44)


def banho(ctx, tg, lt, dur, final=False):
    """Plano do banho: registro fecha, jato afina e avermelha."""
    parede(ctx)
    g = (.5 - .5 * math.cos(tg * 1.7)) if final else \
        ease_in_out(clamp((lt - .25) / max(dur * .62, .1)))
    abre, q = 1 - .62 * g, .45 + .52 * g
    agua(ctx, 600, 742, 1130, 380, abre, q, tg)
    chuveiro(ctx, 600, 742, 430, t=tg)
    if q > .75:
        vapor(ctx, 600, 1080, tg, n=4)
    boneco(ctx, 600, 1214, 320, 'surpreso' if g < .5 else 'feliz',
           None, tg, cor_corpo='rosa')
    registro(ctx, 215, 900, 105, abre)
    placa(ctx, 215, 1062, 'registro', tam=42)
    placa(ctx, 600, 446, 'fecha o registro…' if g < .55
          else '…e a água esquenta!', fundo=BARRO if g < .55 else VERM,
          cor_txt='branco', tam=50)
    # mini termômetro à direita subindo com o fechamento
    termometro(ctx, 925, 560, 980, 31 + 13 * g, tg, rotulos=False)


def plano(ctx, i, tg, lt, dur):
    k = ease_in_out(clamp(lt / max(.9, dur * .72)))

    if i == 0:
        banho(ctx, tg, lt, dur)
        return
    if i == 18:
        banho(ctx, tg, lt, dur, final=True)
        placa(ctx, CX, 1196, 'mesmo calor, menos água', fundo=VERDE,
              cor_txt='branco', tam=50)
        return

    if i == 1:  # spoiler: mesmo corpo, vazão alterna
        parede(ctx)
        fase = (tg % 3.2) < 1.6
        abre, q = (1, .45) if fase else (.38, .97)
        agua(ctx, 600, 742, 1140, 380, abre, q, tg)
        chuveiro(ctx, 600, 742, 430, t=tg)
        placa(ctx, CX, 446, 'o chuveiro é o mesmo', fundo=AZUL,
              cor_txt='branco', tam=54)
        placa(ctx, 268, 1040, 'MUITA ÁGUA' if fase else 'POUCA ÁGUA',
              fundo=CIANO if fase else VERM, cor_txt='branco', tam=48)
        placa(ctx, 800, 1040, 'morna' if fase else 'quente!', tam=52)
        return

    if i == 2:  # raio-x por dentro
        parede(ctx)
        # água fria entrando pelo cano, quente saindo
        for j in range(4):
            f = (tg * 1.2 + j / 4) % 1
            gota(ctx, 150 + 300 * f, 486, 20, FRIA, 5)
        agua(ctx, CX, 1006, 1210, 500, .75, .82, tg)
        chuveiro(ctx, CX, 1006, 560, vidro=True, t=tg)
        rigor.etiqueta(ctx, CX, 1006 - .52 * 560, 250, 560,
                       ['resistência', 'aquece a água'])
        rigor.etiqueta(ctx, CX + 60, 1006 - .84 * 560, 845, 520,
                       ['diafragma', 'pressão liga'])
        placa(ctx, 250, 1170, 'entra fria', fundo=CIANO, cor_txt='branco',
              tam=46)
        placa(ctx, 830, 1170, 'sai quente', fundo=VERM, cor_txt='branco',
              tam=46)
        return

    if i == 3:  # mesmo calor por segundo, dois jatos
        for x, abre, q, rot in ((285, 1, .45, 'MUITA ÁGUA'),
                                (795, .38, .97, 'POUCA ÁGUA')):
            mola(ctx, x, 520, 320, tg)
            ret_arredondado(ctx, x - 215, 600, 430, 190, 36)
            preencher(ctx, cor(LARANJA, .16), lw=8, stroke=cor(LARANJA))
            for j in range(4):
                z = pop(lt - .15 - j * .22, .25) if lt > .15 + j * .22 else 0
                if z:
                    chama(ctx, x + (j - 1.5) * 100, 742, 140 * z, tg + j)
            agua(ctx, x, 850, 1060, 330, abre, q, tg)
            placa(ctx, x, 1150, rot, fundo=CIANO if abre == 1 else VERM,
                  cor_txt='branco', tam=46)
        texto(ctx, '=', CX, 695, 130, VERDE, contorno=0)
        placa(ctx, CX, 430, 'mesmo calor por segundo', fundo=LARANJA,
              cor_txt='branco', tam=50, nota='sem mexer na chave')
        return

    if i in (4, 5):  # reparte: 8 porções de calor
        n = 8 if i == 4 else 4
        por = 8 // n
        mola(ctx, CX, 500, 540, tg)
        placa(ctx, CX, 402, 'o mesmo calor', fundo=LARANJA,
              cor_txt='branco', tam=50)
        col = 4 if n == 8 else 2
        for j in range(n):
            lin, c = divmod(j, col)
            x = CX + (c - (col - 1) / 2) * (228 if n == 8 else 400)
            y = 800 + lin * 300
            qq = clamp((lt - .3 - j * .05) / .5)
            r = 72 if n == 8 else 92
            gota(ctx, x, y, r + 3 * math.sin(tg * 4 + j),
                 _tom((.45 if n == 8 else .97) * qq), 9)
            for m in range(por):
                f = ease_out_cubic(qq)
                xx = x + (m - (por - 1) / 2) * 68
                chama(ctx, xx, 590 + (y - 30 - 590) * f, 62, tg + j + m)
        placa(ctx, CX, 1210, '8 gotas: pouco pra cada' if n == 8
              else '4 gotas: muito pra cada!',
              fundo=CIANO if n == 8 else VERM, cor_txt='branco', tam=50,
              nota='desenho esquemático das porções')
        return

    if i == 6:  # pizza
        for x, n, rot, fatia in ((285, 8, 'MUITA GENTE', 'fatia pequena'),
                                 (795, 4, 'POUCA GENTE', 'fatia grande')):
            z = pop(lt - (0 if n == 8 else .25), .35) \
                if lt > (0 if n == 8 else .25) else .01
            pizza(ctx, x, 720, 205 * z, n,
                  18 * ease_in_out(clamp((lt - .5) / .5)))
            placa(ctx, x, 1030, rot, tam=46)
            placa(ctx, x, 1145, fatia, fundo=CIANO if n == 8 else VERDE,
                  cor_txt='branco', tam=46)
        placa(ctx, CX, 430, 'a mesma pizza', fundo=BARRO, cor_txt='branco',
              tam=54)
        return

    if i == 7:  # potência do exemplo
        parede(ctx)
        agua(ctx, 600, 900, 1200, 380, .7, .6, tg)
        chuveiro(ctx, 600, 900, 470, t=tg)
        z = pop(lt, .4)
        ctx.save(); ctx.translate(CX, 480); ctx.scale(z, z)
        ctx.translate(-CX, -480)
        placa(ctx, CX, 480, '5.500 W', fundo=LARANJA, cor_txt='branco',
              tam=110, nota='chuveiro de exemplo')
        ctx.restore()
        placa(ctx, 268, 1120, 'a conta', tam=48,
              nota='potência ÷ vazão')
        return

    if i in (8, 9):  # jato com vazão e ΔT
        parede(ctx)
        abre, q, val, rot = ((1, .45, '6 L/min', '+13 °C') if i == 8
                             else (.5, .97, '3 L/min', '+26 °C'))
        agua(ctx, 360, 820, 1180, 400, abre, q, tg)
        chuveiro(ctx, 360, 820, 440, t=tg)
        if i == 9:
            vapor(ctx, 360, 1120, tg, n=3)
        registro(ctx, 800, 540, 100, abre)
        placa(ctx, 800, 760, val, fundo=CIANO, cor_txt='branco', tam=72)
        if lt > dur * .32:
            z = pop(lt - dur * .32, .35)
            ctx.save(); ctx.translate(800, 960); ctx.scale(z, z)
            ctx.translate(-800, -960)
            placa(ctx, 800, 960, rot, fundo=VERM if i == 9 else LARANJA,
                  cor_txt='branco', tam=88, nota='de aquecimento')
            ctx.restore()
        placa(ctx, CX, 1216, 'metade da água, dobro do aquecimento'
              if i == 9 else 'muita água pra esquentar',
              tam=46, nota='conta sem perdas — ressalva na legenda')
        if i == 9 and lt > dur * .55:
            placa(ctx, CX, 430, 'segue o Engenharia Invisível',
                  fundo=AZUL, cor_txt='branco', tam=46,
                  nota='pra ver o próximo raio-x')
        return

    if i == 10:  # inverno: água chega a 18 °C
        # tubulação fria atravessando, vento e flocos
        ctx.rectangle(-20, 600, W + 40, 140)
        preencher(ctx, CINZA, lw=10)
        ctx.rectangle(-20, 632, W + 40, 76)
        preencher(ctx, FRIA, lw=6)
        for j in range(5):
            f = (tg * .45 + j / 5) % 1
            seta(ctx, -120 + 1200 * f, 670, -10 + 1200 * f, 670,
                  'branco', lw=14)
        rnd = random.Random(10)
        for j in range(26):
            x = (rnd.uniform(0, W) + tg * 60) % W
            y = 380 + (rnd.uniform(0, 420) + tg * 90) % 420
            set_cor(ctx, (0.55, .75, .95, .8)); ctx.set_line_width(5)
            for a in range(3):
                ang = a * math.pi / 3
                ctx.move_to(x - 13 * math.cos(ang), y - 13 * math.sin(ang))
                ctx.line_to(x + 13 * math.cos(ang), y + 13 * math.sin(ang))
                ctx.stroke()
        bx = 300 + 7 * math.sin(tg * 40)
        boneco(ctx, bx, 1214, 400, 'triste', None, tg, cor_corpo='azul')
        # cachecol vermelho
        yc = 1214 - 292
        ret_arredondado(ctx, bx - 92, yc - 24, 184, 56, 28)
        preencher(ctx, '#D93A2B', lw=8)
        ctx.new_path()
        ctx.move_to(bx + 40, yc + 20)
        ctx.curve_to(bx + 140, yc + 16 * math.sin(tg * 9),
                     bx + 170, yc + 80, bx + 235, yc + 40)
        ctx.line_to(bx + 235, yc + 96)
        ctx.curve_to(bx + 150, yc + 130, bx + 90, yc + 70, bx + 40, yc + 74)
        ctx.close_path(); preencher(ctx, '#D93A2B', lw=8)
        z = pop(lt - .2, .35) if lt > .2 else .01
        ctx.save(); ctx.translate(790, 950); ctx.scale(z, z)
        ctx.translate(-790, -950)
        placa(ctx, 790, 950, '18 °C', fundo=CIANO, cor_txt='branco',
              tam=104, nota='água que chega (exemplo)')
        ctx.restore()
        return

    if i in (11, 12, 13):  # escala de saída
        temp, vazao, cara, rot = {
            11: (31, '6 L/min', 'triste', 'morno, de dar raiva'),
            12: (38, '4 L/min', 'feliz', 'banho bom!'),
            13: (44, '3 L/min', 'surpreso', 'quente demais: testa antes!'),
        }[i]
        at = 18 + (temp - 18) * ease_out_cubic(clamp((lt - .35) / .9))
        termometro(ctx, 320, 470, 1080, at, tg)
        z = pop(lt - .2, .35) if lt > .2 else .01
        ctx.save(); ctx.translate(800, 560); ctx.scale(z, z)
        ctx.translate(-800, -560)
        placa(ctx, 800, 560, f'{temp} °C',
              fundo=CIANO if i == 11 else VERDE if i == 12 else VERM,
              cor_txt='branco', tam=96, nota=f'sai a {temp} °C')
        ctx.restore()
        placa(ctx, 800, 730, vazao, tam=60)
        boneco(ctx, 800, 1214, 330, cara,
               'comemora' if i == 12 else None, tg, cor_corpo='rosa')
        if i == 13:
            vapor(ctx, 800, 1000, tg, n=3)
        placa(ctx, CX, 1216, rot, fundo=VERM if i == 13 else 'branco',
              cor_txt='branco' if i == 13 else TINTA, tam=48,
              nota='18 °C + aquecimento, sem perdas')
        return

    if i == 14:  # fechou demais: diafragma solta, desliga
        parede(ctx)
        g = ease_in_out(clamp((lt - .1) / max(dur * .55, .1)))
        if g < .8:
            agua(ctx, 620, 860, 1140, 380, .4 * (1 - g), .85, tg)
        else:
            f = (tg * 1.1) % 1
            gota(ctx, 620, 900 + 200 * f * f, 26, FRIA)
        chuveiro(ctx, 620, 860, 470, vidro=True, acesa=g < .8, t=tg)
        registro(ctx, 215, 620, 105, .4 * (1 - g))
        placa(ctx, 215, 790, 'fechou demais', tam=44)
        placa(ctx, CX, 446, 'sem pressão, sem contato' if g >= .8
              else 'a pressão vai caindo…',
              fundo=VERM if g >= .8 else BARRO, cor_txt='branco', tam=50,
              nota='o diafragma solta e desliga' if g >= .8 else None)
        if g >= .8:
            placa(ctx, 800, 1120, 'resistência apagada', tam=46)
        return

    if i == 15:  # conta de luz por minuto: igual
        for x, abre, q, rot in ((285, 1, .45, 'ABERTO'),
                                (795, .38, .97, 'QUASE FECHADO')):
            agua(ctx, x, 690, 830, 230, abre, q, tg, furos=7)
            chuveiro(ctx, x, 690, 240, t=tg)
            medidor(ctx, x, 1010, tg, rot)
        texto(ctx, '=', CX, 1010, 130, VERDE, contorno=0)
        placa(ctx, CX, 430, 'por minuto de banho: igual', fundo=LARANJA,
              cor_txt='branco', tam=50, nota='mesma potência, mesmo tempo')
        return

    if i == 16:  # economia: tempo corta luz, registro corta água
        for j, (y, c, a, b) in enumerate((
                (600, AMARELO, 'BANHO MAIS CURTO', 'gasta menos luz'),
                (970, CIANO, 'FECHAR UM POUCO', 'gasta menos água'))):
            if lt < j * dur * .42:
                continue
            z = pop(lt - j * dur * .42, .35)
            ctx.save(); ctx.translate(CX, y); ctx.scale(z, z)
            ctx.translate(-CX, -y)
            ret_arredondado(ctx, CX - 460, y - 150, 920, 300, 44)
            preencher(ctx, '#2A1E5C', lw=10, stroke=cor(c))
            if j == 0:
                ctx.arc(CX - 330, y, 92, 0, 2 * math.pi)
                preencher(ctx, BRANCO, lw=10)
                ctx.move_to(CX - 330, y)
                ctx.line_to(CX - 330 + 64 * math.sin(tg * 2),
                            y - 64 * math.cos(tg * 2))
                preencher(ctx, None, lw=12)
                ctx.move_to(CX - 330, y); ctx.line_to(CX - 288, y)
                preencher(ctx, None, lw=12)
            else:
                registro(ctx, CX - 330, y, 96, .5 + .4 * math.sin(tg * 2))
            texto(ctx, a, CX + 105, y - 50, 60, 'branco', contorno=0,
                  largura_max=640)
            texto(ctx, b, CX + 105, y + 52, 64, c, contorno=0,
                  largura_max=640)
            ctx.restore()
        return

    if i == 17:  # veredito
        parede(ctx)
        agua(ctx, 600, 742, 1140, 380, .38, .97, tg)
        chuveiro(ctx, 600, 742, 430, t=tg)
        vapor(ctx, 600, 1080, tg, n=4)
        boneco(ctx, 600, 1214, 320, 'feliz', 'comemora', tg,
               cor_corpo='rosa')
        z = pop(lt, .4)
        ctx.save(); ctx.translate(CX, 446); ctx.scale(z, z)
        ctx.translate(-CX, -446)
        placa(ctx, CX, 446, 'MENOS ÁGUA, MAIS QUENTE', fundo=VERDE,
              cor_txt='branco', tam=58, nota='mesmo calor, menos água')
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
