"""EI-005 — fresta da ponte (junta de dilatação), direção prova-rigor.

Objeto central pela geometria real: tabuleiro de ponte rodoviária em
elevação/corte — asfalto com faixa tracejada, defensa metálica ondulada
sobre postes, laje e longarinas de concreto com fiadas/grão, junta
transversal aberta entre dois trechos, pilares com aparelho de apoio de
neoprene fretado (camadas borracha/aço), rio embaixo. Junta de dentes
de aço vista de cima (dois pentes encaixados) e ponte integral com
estacas flexíveis. Reconhecível sem etiqueta: carro cruzando o rasgo
transversal do asfalto com tum-tum. Assinatura completa via rigor.py.
"""
import math
import random

import cairocffi as cairo

from . import H, W
from . import legenda as legenda_mod
from . import rigor
from .desenho import (clamp, cor, ease_in_out, ease_out_cubic, largura_texto,
                      pop, preencher, ret_arredondado, seta, set_cor, texto)

TINTA = '#171233'; PAPEL = '#FFF6E9'
ASFALTO = '#33333F'; ASFALTO_C = '#4A4A58'
CONC = ('#D9D2C2', '#CFC6B2', '#C2B79E'); CONC_E = '#8A7F68'
ACO = '#7E8CA3'; ACO_E = '#4A5468'; ACO_C = '#B9C4D6'
BARRO = '#C1502E'; AZUL = '#2456C8'; VERM = '#B3371F'
AMARELO = '#FFB703'; VERDE = '#1E8A4C'; AGUA = '#2FA8E0'; AGUA_C = '#7FD4FF'
REGUA, CLARA = '#3E5C76', '#A9C6DE'
CX = 540

# rótulo, palavra gigante, cor, expressão do Capitão (21 cenas do roteiro)
CENAS = [
    ('a pergunta', 'DEFEITO?', BARRO, 'espanto'),
    ('o spoiler', 'PROJETADO', AZUL, 'veredito'),
    ('o tum-tum', 'TUM-TUM', BARRO, 'neutro'),
    ('os trechos', 'DOIS PEDAÇOS', AZUL, 'neutro'),
    ('o motivo', 'CALOR', '#D97A06', 'espanto'),
    ('a conta', '3 CENTÍMETROS', AZUL, 'aposta'),
    ('a escala', 'QUASE NADA', BARRO, 'ironia'),
    ('o desafio', 'SEGURA AÍ', VERM, 'susto'),
    ('raio-x', 'EMPURRA', AZUL, 'veredito'),
    ('a força', '+70 kgf/cm²', VERM, 'espanto'),
    ('a comparação', 'NA UNHA', BARRO, 'espanto'),
    ('o que cede', 'CEDEU', VERM, 'susto'),
    ('a noite', 'FRIO', AZUL, 'neutro'),
    ('o ciclo', 'ESTICA · ENCOLHE', AZUL, 'neutro'),
    ('ponte grande', 'DENTES DE AÇO', ACO_E, 'espanto'),
    ('o deslize', 'DESLIZA', VERDE, 'neutro'),
    ('embaixo', 'BORRACHA', BARRO, 'neutro'),
    ('sem junta', 'SEM JUNTA', VERDE, 'veredito'),
    ('o veredito', 'VEREDITO', VERDE, 'veredito'),
    ('o alerta', 'INSPEÇÃO', VERM, 'susto'),
    ('o fecho', 'É A FOLGA', AZUL, 'veredito'),
]


def placa(ctx, x, y, txt, fundo='branco', cor_txt=TINTA, tam=58, nota=None):
    return rigor.placa(ctx, x, y, txt, cor_fundo=fundo, cor_texto=cor_txt,
                       tam=tam, nota=nota)


def grao(ctx, x0, y0, x1, y1, n, seed, alfa=.12):
    rnd = random.Random(seed)
    for _ in range(n):
        ctx.arc(rnd.uniform(x0, x1), rnd.uniform(y0, y1),
                rnd.uniform(1.5, 4), 0, 2 * math.pi)
        set_cor(ctx, (0.35, 0.30, 0.20, alfa * rnd.uniform(.4, 1)))
        ctx.fill()


def concreto(ctx, x0, y0, x1, y1, seed=5):
    """Bloco de concreto: tom em fiadas, juntas desencontradas, grão."""
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    preencher(ctx, CONC[1], lw=8)
    ctx.save(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    fh, y, k = 44, y0, 0
    while y < y1:
        set_cor(ctx, (*cor(CONC[k % 3]), .55))
        ctx.rectangle(x0, y, x1 - x0, fh); ctx.fill()
        y += fh; k += 1
    set_cor(ctx, (0.42, 0.36, 0.24, .35)); ctx.set_line_width(3)
    y, k = y0, 0
    while y < y1:
        ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
        x = x0 + (70 if k % 2 else 0)
        while x < x1:
            ctx.move_to(x, y); ctx.line_to(x, min(y + fh, y1)); ctx.stroke()
            x += 140
        y += fh; k += 1
    grao(ctx, x0, y0, x1, y1, int((x1 - x0) * (y1 - y0) / 900), seed)
    ctx.restore()
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()


def defensa(ctx, x0, x1, y):
    """Defensa metálica: lâmina ondulada (perfil W) sobre postes."""
    for x in range(int(x0) + 30, int(x1) - 10, 150):
        ctx.rectangle(x - 9, y - 6, 18, 96)
        preencher(ctx, ACO_E, lw=5)
    ctx.save()
    ctx.rectangle(x0, y - 58, x1 - x0, 62); ctx.clip()
    ctx.rectangle(x0, y - 58, x1 - x0, 62); preencher(ctx, ACO_C, lw=0)
    for dy, c in ((-46, ACO), (-30, '#D7E0EE'), (-14, ACO)):
        ctx.rectangle(x0, y + dy, x1 - x0, 13)
        set_cor(ctx, c); ctx.fill()
    ctx.restore()
    ctx.rectangle(x0, y - 58, x1 - x0, 62)
    set_cor(ctx, TINTA); ctx.set_line_width(6); ctx.stroke()


def carro(ctx, x, y, s=330, cor_carro='#D93A2B', giro=0.0):
    """Carro de passeio em perfil: carroceria, vidros, rodas com calota.

    ``y`` = linha do asfalto sob as rodas; ``s`` = comprimento.
    """
    ctx.save(); ctx.translate(x, y); ctx.rotate(giro)
    r = s * .105                       # raio da roda
    # carroceria: capô baixo, teto curvo, porta-malas
    ctx.new_path()
    ctx.move_to(-s * .50, -r * 1.15)
    ctx.curve_to(-s * .52, -r * 2.0, -s * .44, -r * 2.25, -s * .34, -r * 2.35)
    ctx.curve_to(-s * .26, -r * 3.35, -s * .10, -r * 3.65, s * .06, -r * 3.62)
    ctx.curve_to(s * .24, -r * 3.58, s * .34, -r * 2.9, s * .40, -r * 2.45)
    ctx.curve_to(s * .50, -r * 2.3, s * .52, -r * 1.9, s * .50, -r * 1.15)
    ctx.line_to(s * .40, -r * 1.05)
    ctx.arc_negative(s * .29, -r * 1.05, r * 1.18, 0, math.pi)
    ctx.line_to(-s * .18, -r * 1.05)
    ctx.arc_negative(-s * .29, -r * 1.05, r * 1.18, 0, math.pi)
    ctx.close_path()
    preencher(ctx, cor_carro, lw=8)
    # vidros com coluna central
    for (gx0, gx1) in ((-s * .30, -s * .03), (s * .015, s * .30)):
        ctx.new_path()
        ctx.move_to(gx0, -r * 2.42)
        ctx.curve_to(gx0 + s * .04, -r * 3.30, gx1 - s * .05, -r * 3.38,
                     gx1, -r * 2.42)
        ctx.close_path()
        preencher(ctx, '#BFE9FF', lw=6)
    # maçaneta, farol, lanterna, para-choque
    ctx.rectangle(-s * .16, -r * 2.18, s * .09, 9)
    set_cor(ctx, TINTA); ctx.fill()
    ctx.arc(s * .465, -r * 1.95, r * .30, 0, 2 * math.pi)
    preencher(ctx, '#FFE9A8', lw=5)
    ctx.rectangle(-s * .505, -r * 2.05, s * .035, r * .42)
    preencher(ctx, '#7A1408', lw=4)
    for dx in (-s * .29, s * .29):
        ctx.arc(dx, -r, r, 0, 2 * math.pi); preencher(ctx, '#22222E', lw=6)
        ctx.arc(dx, -r, r * .52, 0, 2 * math.pi); preencher(ctx, ACO_C, lw=5)
        for a in range(5):
            ang = a * 2 * math.pi / 5
            ctx.arc(dx + math.cos(ang) * r * .30, -r + math.sin(ang) * r * .30,
                    r * .10, 0, 2 * math.pi)
            set_cor(ctx, ACO_E); ctx.fill()
    ctx.restore()


def rio(ctx, t, y=1180):
    ctx.rectangle(0, y, W, 1270 - y); set_cor(ctx, AGUA); ctx.fill()
    ctx.save(); ctx.rectangle(0, y, W, 1270 - y); ctx.clip()
    set_cor(ctx, (1, 1, 1, .65)); ctx.set_line_width(5)
    for i in range(16):
        wx = (i * 83 + t * 90) % (W + 90) - 45
        wy = y + 22 + (i % 3) * 24
        ctx.move_to(wx, wy)
        ctx.curve_to(wx + 16, wy - 9, wx + 32, wy + 9, wx + 48, wy)
        ctx.stroke()
    ctx.restore()
    ctx.move_to(0, y); ctx.line_to(W, y)
    set_cor(ctx, TINTA); ctx.set_line_width(6); ctx.stroke()


def apoio(ctx, x, y, larg=150, alt=54, desloc=0.0):
    """Aparelho de apoio de neoprene fretado: camadas borracha/aço."""
    ctx.rectangle(x - larg / 2 - 14, y - 16, larg + 28, 16)
    preencher(ctx, CONC[2], lw=5)                      # berço de concreto
    n = 4
    for i in range(n):
        yy = y + i * (alt / n)
        dx = desloc * (1 - i / n)
        ctx.rectangle(x - larg / 2 + dx, yy, larg, alt / n - 5)
        preencher(ctx, '#2B2B38', lw=4)                # borracha
        ctx.rectangle(x - larg / 2 + dx, yy + alt / n - 5, larg, 5)
        set_cor(ctx, ACO_C); ctx.fill()                # chapa de aço
    ctx.rectangle(x - larg / 2, y + alt, larg, 14)
    preencher(ctx, ACO_E, lw=5)


def tabuleiro(ctx, folga, t, y=760, dentes=False, gasta=False,
              setas=None, raiox=False):
    """Dois trechos de ponte separados pela junta, em elevação.

    y = superfície do asfalto. Devolve (x_esq, x_dir) das bordas da junta.
    """
    xe, xd = CX - folga / 2, CX + folga / 2
    rio(ctx, t)
    for (x0, x1, px) in ((-40, xe, 215), (xd, W + 40, 865)):
        # pilar + travessa
        concreto(ctx, px - 62, 1010, px + 62, 1210, seed=px)
        concreto(ctx, px - 150, 962, px + 150, 1010, seed=px + 1)
        apoio(ctx, px, 908)
        # longarina (viga) sob a laje, com mísula junto ao pilar
        ctx.new_path()
        ctx.move_to(x0, y + 78); ctx.line_to(x1, y + 78)
        ctx.line_to(x1, y + 148)
        ctx.line_to(px + 190, y + 148); ctx.line_to(px + 120, y + 196)
        ctx.line_to(px - 120, y + 196); ctx.line_to(px - 190, y + 148)
        ctx.line_to(x0, y + 148); ctx.close_path()
        preencher(ctx, CONC[0] if not raiox else '#BFE3F5', lw=8)
        ctx.save(); ctx.clip(); grao(ctx, x0, y + 78, x1, y + 196, 260, px)
        ctx.restore()
        # laje de concreto
        concreto(ctx, x0, y + 34, x1, y + 78, seed=px + 2)
        # asfalto com faixa tracejada e bordo
        ctx.rectangle(x0, y, x1 - x0, 34); preencher(ctx, ASFALTO, lw=7)
        ctx.save(); ctx.rectangle(x0, y, x1 - x0, 34); ctx.clip()
        grao(ctx, x0, y, x1, y + 34, 200, px + 3, alfa=.25)
        set_cor(ctx, '#FFD94D')
        xx = x0 + 26
        while xx < x1 - 60:
            ctx.rectangle(xx, y + 13, 62, 9); ctx.fill()
            xx += 118
        ctx.restore()
        defensa(ctx, max(x0, -10), min(x1, W + 10), y - 92)
    if dentes:
        dentes_aco(ctx, xe, xd, y)
    if gasta:                       # bordas esmagadas/lascadas da junta
        for lado, bx in ((-1, xe), (1, xd)):
            for i in range(4):
                ctx.new_path()
                ctx.move_to(bx, y + 4 + i * 20)
                ctx.line_to(bx + lado * (30 - i * 5), y + 12 + i * 20)
                ctx.line_to(bx + lado * 6, y + 24 + i * 20)
                ctx.close_path(); preencher(ctx, '#17171F', lw=4)
    if setas == 'fecha':
        seta(ctx, 250, y + 118, 420, y + 118, VERM, lw=22)
        seta(ctx, 830, y + 118, 660, y + 118, VERM, lw=22)
    if setas == 'abre':
        seta(ctx, 420, y + 118, 250, y + 118, AZUL, lw=22)
        seta(ctx, 660, y + 118, 830, y + 118, AZUL, lw=22)
    return xe, xd


def dentes_aco(ctx, xe, xd, y):
    """Dentes de aço da junta em elevação (placas dentadas ancoradas)."""
    for lado, bx in ((-1, xe), (1, xd)):
        ctx.rectangle(bx - (86 if lado < 0 else 0), y - 4, 86, 16)
        preencher(ctx, ACO_E, lw=5)
        for i in range(3):
            dx = bx + lado * (10 + i * 26)
            ctx.rectangle(dx - 8, y - 4, 16, 30)
            preencher(ctx, ACO, lw=4)


def sol(ctx, x, y, r, t):
    for i in range(12):
        a = i * math.pi / 6 + t * .35
        ctx.move_to(x + math.cos(a) * r * 1.28, y + math.sin(a) * r * 1.28)
        ctx.line_to(x + math.cos(a) * r * 1.62, y + math.sin(a) * r * 1.62)
    set_cor(ctx, '#F59E0B'); ctx.set_line_width(15)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, '#FFC93C', lw=8)
    ctx.arc(x - r * .3, y - r * .1, r * .10, 0, 2 * math.pi)
    ctx.arc(x + r * .3, y - r * .1, r * .10, 0, 2 * math.pi)
    set_cor(ctx, TINTA); ctx.fill()
    ctx.arc(x, y + r * .12, r * .42, .25 * math.pi, .75 * math.pi)
    set_cor(ctx, TINTA); ctx.set_line_width(7); ctx.stroke()


def lua(ctx, x, y, r, t):
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, '#F4F1D0', lw=7)
    ctx.arc(x + r * .38, y - r * .22, r * .82, 0, 2 * math.pi)
    set_cor(ctx, PAPEL); ctx.fill()
    rnd = random.Random(9)
    for _ in range(14):
        sx, sy = rnd.uniform(60, 1020), rnd.uniform(360, 620)
        if abs(sx - x) < 150 and abs(sy - y) < 150:
            continue
        ctx.arc(sx, sy, 5 + 3 * math.sin(t * 3 + sx), 0, 2 * math.pi)
        set_cor(ctx, (0.85, 0.65, 0.10, .8)); ctx.fill()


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


def plano(ctx, i, tg, lt, dur):
    p = clamp(lt / max(dur, .1))
    k = ease_in_out(clamp(lt / max(.9, dur * .72)))

    if i in (0, 2, 20):                     # carro cruzando o rasgo
        xe, xd = tabuleiro(ctx, 74, tg)
        # carro em loop cruzando a junta, com solavanco nas rodas
        span = W + 560
        x = -280 + (tg * 430) % span
        bump = 15 * math.exp(-(((x - 96) - CX) / 46) ** 2) \
            + 15 * math.exp(-(((x + 96) - CX) / 46) ** 2)
        carro(ctx, x, 760 - bump, giro=-.02 * bump / 15)
        if abs(x - CX) < 230:
            placa(ctx, CX, 448, 'TUM-TUM', fundo=BARRO, cor_txt='branco',
                  tam=66)
        seta(ctx, CX, 560, CX, 736, AMARELO, lw=20)
        if i == 0:
            placa(ctx, CX, 1160, 'esse rasgo no asfalto', tam=50)
        if i == 20:
            placa(ctx, CX, 1160, 'é a folga da ponte', fundo=VERDE,
                  cor_txt='branco', tam=54)
        return

    if i == 1:                              # spoiler: zoom na junta
        xe, xd = tabuleiro(ctx, 92, tg, dentes=True)
        placa(ctx, CX, 452, 'foi projetado pra estar aí', fundo=AZUL,
              cor_txt='branco', tam=54)
        placa(ctx, 300, 1120, 'junta de dilatação', tam=46,
              nota='vão projetado, não trinca')
        return

    if i == 3:                              # dois pedaços que não se encostam
        xe, xd = tabuleiro(ctx, 120, tg)
        placa(ctx, 262, 470, 'TRECHO A', tam=56)
        placa(ctx, 818, 470, 'TRECHO B', tam=56)
        placa(ctx, CX, 1152, 'não se encostam', fundo=BARRO,
              cor_txt='branco', tam=54)
        return

    if i == 4:                              # calor: concreto estica, folga fecha
        sol(ctx, 888, 500, 92, tg)
        folga = 120 - 74 * k
        tabuleiro(ctx, folga, tg, setas='fecha')
        placa(ctx, 330, 470, 'o concreto estica', tam=52)
        return

    if i == 5:                              # a conta em placas
        rigor.conta(ctx, ['100 m × 30 °C', 'α = 1×10⁻⁵/°C'], '×',
                    '= 3 cm', nota='ΔL = α · L · ΔT (trecho de exemplo)',
                    y=440, t=lt)
        placa(ctx, CX, 1120, 'trinta graus a mais no trecho', tam=50)
        return

    if i == 6:                              # 3 cm em 100 m: escala
        placa(ctx, CX, 520, '3 cm', fundo=BARRO, cor_txt='branco', tam=120)
        # barra de 100 m com o pedacinho de 3 cm ampliado em lupa
        ctx.rectangle(110, 760, 860, 54); preencher(ctx, CONC[1], lw=8)
        ctx.rectangle(110, 760, 860, 20); set_cor(ctx, ASFALTO); ctx.fill()
        for m in range(0, 101, 10):
            x = 110 + 860 * m / 100
            ctx.move_to(x, 814); ctx.line_to(x, 842)
            set_cor(ctx, TINTA); ctx.set_line_width(4); ctx.stroke()
            if m % 50 == 0:
                texto(ctx, f'{m} m', x, 884, 40, TINTA, contorno=0)
        ctx.arc(930, 690, 96, 0, 2 * math.pi)
        set_cor(ctx, (0.75, 0.90, 1.0, .35)); ctx.fill()
        ctx.arc(930, 690, 96, 0, 2 * math.pi)
        set_cor(ctx, TINTA); ctx.set_line_width(9); ctx.stroke()
        ctx.move_to(995, 762); ctx.line_to(1040, 840)
        set_cor(ctx, TINTA); ctx.set_line_width(20)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        texto(ctx, '3 cm', 930, 692, 62, VERM, contorno=0)
        placa(ctx, CX, 1030, 'em 100 metros de ponte', tam=54,
              nota='parece quase nada — desenho sem escala')
        return

    if i == 7:                              # tenta segurar: corrente na junta
        tabuleiro(ctx, 26, tg)
        for cy in (712, 848):
            for j in range(13):
                xx = 330 + j * 35
                ctx.save(); ctx.translate(xx, cy + 10 * math.sin(j * .9))
                ctx.rotate(.6 if j % 2 else -.6)
                ret_arredondado(ctx, -26, -13, 52, 26, 13)
                set_cor(ctx, ACO_E); ctx.set_line_width(10); ctx.stroke()
                ctx.restore()
        # cadeado no meio
        ctx.arc(CX, 764, 34, math.pi, 0)
        set_cor(ctx, ACO_E); ctx.set_line_width(13); ctx.stroke()
        ret_arredondado(ctx, CX - 48, 764, 96, 84, 16)
        preencher(ctx, AMARELO, lw=7)
        ctx.arc(CX, 800, 13, 0, 2 * math.pi); set_cor(ctx, TINTA); ctx.fill()
        placa(ctx, CX, 470, 'tenta segurar essa ponte', fundo=VERM,
              cor_txt='branco', tam=54)
        return

    if i in (8, 9):                         # raio-x: sem espaço, empurra
        tabuleiro(ctx, 8, tg, raiox=True)
        seta(ctx, 230, 838, 468, 838, VERM, lw=30)
        seta(ctx, 850, 838, 612, 838, VERM, lw=30)
        # faíscas no contato
        for a in range(8):
            ang = a * math.pi / 4 + tg * 2
            ctx.move_to(CX + math.cos(ang) * 30, 800 + math.sin(ang) * 30)
            ctx.line_to(CX + math.cos(ang) * 66, 800 + math.sin(ang) * 66)
            set_cor(ctx, '#F59E0B'); ctx.set_line_width(9)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        if i == 8:
            placa(ctx, CX, 470, 'sem espaço pra esticar', fundo=AZUL,
                  cor_txt='branco', tam=54, nota='raio-x: um empurra o outro')
        else:
            placa(ctx, CX, 478, '+70 kgf em cada cm²', fundo=VERM,
                  cor_txt='branco', tam=62,
                  nota='modelo ideal: se nada pudesse ceder')
        return

    if i == 10:                             # adulto em pé na unha
        # unha gigante em vista de cima com dedo, adulto em pé sobre ela
        ctx.save(); ctx.translate(CX, 900); ctx.scale(1, .82)
        ctx.arc(0, 0, 300, 0, 2 * math.pi); preencher(ctx, '#F2C9A4', lw=9)
        ctx.arc(0, -30, 238, 0, 2 * math.pi); preencher(ctx, '#F7DCC4', lw=7)
        ctx.arc(0, 150, 120, 0, math.pi); preencher(ctx, '#FFF3E2', lw=6)
        ctx.restore()
        # adulto simplificado em pé (silhueta tinta) sobre a unha
        bx, by = CX, 852
        ctx.arc(bx, by - 300, 46, 0, 2 * math.pi); preencher(ctx, TINTA, lw=0)
        ctx.move_to(bx, by - 252); ctx.line_to(bx, by - 120)
        ctx.move_to(bx, by - 225); ctx.line_to(bx - 92, by - 150)
        ctx.move_to(bx, by - 225); ctx.line_to(bx + 92, by - 150)
        ctx.move_to(bx, by - 120); ctx.line_to(bx - 56, by)
        ctx.move_to(bx, by - 120); ctx.line_to(bx + 56, by)
        set_cor(ctx, TINTA); ctx.set_line_width(30)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        placa(ctx, CX, 430, 'um adulto inteiro', tam=56,
              nota='em pé em cima da sua unha (≈1 cm²)')
        placa(ctx, CX, 1170, 'segue o Engenharia Invisível', fundo=AZUL,
              cor_txt='branco', tam=48, nota='pra ver o próximo raio-x')
        return

    if i == 11:                             # alguma coisa cede antes
        tabuleiro(ctx, 10, tg, gasta=True)
        # trinca na laje
        ctx.new_path(); ctx.move_to(430, 800)
        for dx, dy in ((26, 40), (-14, 44), (30, 42), (-10, 40)):
            ctx.rel_line_to(dx, dy)
        set_cor(ctx, VERM); ctx.set_line_width(9); ctx.stroke()
        placa(ctx, 220, 428, 'trinca', tam=44)
        placa(ctx, 680, 428, 'esmaga a borda', fundo=VERM,
              cor_txt='branco', tam=44)
        placa(ctx, CX, 542, 'empurra o apoio', tam=44)
        placa(ctx, CX, 1152, 'na ponte real, algo cede antes', tam=50)
        return

    if i == 12:                             # noite fria: encolhe, fresta abre
        lua(ctx, 888, 500, 78, tg)
        tabuleiro(ctx, 40 + 88 * k, tg, setas='abre')
        placa(ctx, 330, 470, 'a ponte encolhe', tam=52)
        return

    if i == 13:                             # ciclo todo dia
        ciclo = .5 + .5 * math.sin(tg * 2.2)
        if ciclo > .5:
            sol(ctx, 888, 500, 84, tg)
        else:
            lua(ctx, 888, 500, 72, tg)
        tabuleiro(ctx, 128 - 84 * ciclo, tg)
        placa(ctx, CX, 1152, 'estica · encolhe · todo dia', fundo=AZUL,
              cor_txt='branco', tam=52)
        return

    if i in (14, 15):                       # dentes de aço, vista de cima
        placa(ctx, CX, 424, 'visto de cima', tam=48)
        ab = 90 + 70 * math.sin(tg * 1.7)   # abertura oscilando
        y0, h, prof = 520, 84, 210
        for lado, c in ((-1, ACO_C), (1, ACO)):
            raiz = CX + lado * (ab / 2 + prof / 2)
            ponta = raiz - lado * prof
            fora = CX + lado * 560
            ctx.new_path()
            ctx.move_to(fora, y0); ctx.line_to(raiz, y0)
            for j in range(7):
                yy0, yy1 = y0 + j * h + 8, y0 + (j + 1) * h - 8
                if (j % 2 == 0) == (lado < 0):
                    ctx.line_to(raiz, yy0); ctx.line_to(ponta, yy0)
                    ctx.line_to(ponta, yy1); ctx.line_to(raiz, yy1)
            ctx.line_to(raiz, y0 + 7 * h); ctx.line_to(fora, y0 + 7 * h)
            ctx.close_path(); preencher(ctx, c, lw=8)
            # ancoragem: parafusos na placa
            for j in range(4):
                ctx.arc(CX + lado * 430, y0 + 70 + j * 150, 17, 0, 2 * math.pi)
                preencher(ctx, ACO_E, lw=5)
        if i == 15:
            # roda passando por cima dos dentes sem afundar
            x = 140 + (tg * 380) % 800
            ctx.arc(x, 560, 92, 0, 2 * math.pi); preencher(ctx, '#22222E', lw=8)
            ctx.arc(x, 560, 48, 0, 2 * math.pi); preencher(ctx, ACO_C, lw=6)
            placa(ctx, CX, 1216, 'a roda passa sem afundar', fundo=VERDE,
                  cor_txt='branco', tam=52)
        else:
            placa(ctx, CX, 1216, 'dois pentes encaixados', tam=54)
        return

    if i == 16:                             # apoio de borracha (zoom)
        # zoom: longarina sobre apoio de neoprene fretado sobre pilar
        concreto(ctx, 240, 430, 840, 560, seed=16)
        texto(ctx, 'longarina', CX, 500, 52, TINTA, contorno=0)
        apoio(ctx, CX, 576, larg=430, alt=190,
              desloc=44 * math.sin(tg * 1.8))
        concreto(ctx, 180, 792, 900, 900, seed=17)
        texto(ctx, 'pilar', CX, 850, 52, TINTA, contorno=0)
        seta(ctx, 300, 985, 470, 985, AZUL, lw=20)
        seta(ctx, 780, 985, 610, 985, AZUL, lw=20)
        placa(ctx, CX, 1090, 'neoprene fretado: borracha + aço', tam=46,
              nota='a borracha deforma e acompanha o movimento')
        return

    if i == 17:                             # ponte integral, sem junta
        rio(ctx, tg)
        # tabuleiro contínuo (sem rasgo) sobre estacas flexíveis inclinadas
        incl = 46 * math.sin(tg * 1.4)
        for px in (250, 830):
            ctx.save(); ctx.translate(px, 1180); ctx.rotate(incl / 900)
            concreto(ctx, -34, -300, 34, 60, seed=px)
            ctx.restore()
        concreto(ctx, -40, 794, W + 40, 880, seed=18)
        ctx.rectangle(-40, 760, W + 80, 34); preencher(ctx, ASFALTO, lw=7)
        ctx.save(); ctx.rectangle(-40, 760, W + 80, 34); ctx.clip()
        set_cor(ctx, '#FFD94D')
        for xx in range(30, W, 118):
            ctx.rectangle(xx, 773, 62, 9); ctx.fill()
        ctx.restore()
        defensa(ctx, -10, W + 10, 668)
        carro(ctx, 300 + 60 * math.sin(tg * .9), 760, s=300)
        placa(ctx, CX, 470, 'asfalto contínuo, sem rasgo', fundo=VERDE,
              cor_txt='branco', tam=52,
              nota='pontas e estacas acompanham o movimento')
        return

    if i == 18:                             # veredito
        tabuleiro(ctx, 92, tg, dentes=True)
        placa(ctx, CX, 478, 'JUNTA PROJETADA ≠ TRINCA', fundo=AMARELO,
              tam=62)
        placa(ctx, CX, 1152, 'é a folga que deixa a ponte respirar',
              fundo=VERDE, cor_txt='branco', tam=50)
        return

    if i == 19:                             # abriu demais: inspeção
        tabuleiro(ctx, 196, tg, gasta=True)
        # entulho/entupimento na junta larga
        rnd = random.Random(19)
        for _ in range(16):
            ctx.arc(CX + rnd.uniform(-80, 80), 806 + rnd.uniform(-16, 40),
                    rnd.uniform(9, 22), 0, 2 * math.pi)
            preencher(ctx, '#6E5A3E', lw=4)
        placa(ctx, CX, 462, 'abriu demais? gastou? entupiu?',
              fundo=VERM, cor_txt='branco', tam=52,
              nota='barulho novo também: caso de inspeção')
        return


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
