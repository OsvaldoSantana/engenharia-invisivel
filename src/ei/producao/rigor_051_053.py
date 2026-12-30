"""Direção prova-rigor (aprovada 30/dez/2026) aplicada a EI-051/052/053.

Objeto pela geometria real, reconhecível em 1 s sem etiqueta; fundo
claro quente pautado; palavra gigante; cena numerada; placas de dados;
legenda karaokê em placa; assinatura faixa tinta + grade de projeto +
Capitão Prancheta Viva + carimbo "a conta aparece".

Re-render reaproveitando áudio e timing dos pacotes já sincronizados
(linha do tempo e palavras do relatorio.json de cada episódio).
Nada aqui publica nem mexe na fila.
"""
import math
import random

import cairocffi as cairo

from .desenho import clamp, cor, preencher, ret_arredondado, set_cor, texto
from .legenda import blocos
from .mascote import mascote

W, H = 1080, 1920
PAPEL = '#FFF6E9'; TINTA = '#171233'; BARRO = '#C1502E'; BARRO_E = '#8F3418'
BARRO_C = '#F2A878'; AZUL = '#2456C8'; AGUA = '#2FA8E0'; AGUA_C = '#7FD4FF'
VERDE = '#0E7A5F'; ROXO = '#7B4DFF'; VERM = '#B3371F'; AMARELO = '#FFB703'
CREME = '#F3E3C2'; CINZA_T = '#5A4A3A'


# ---------------------------------------------------------------- base
def fundo(ctx):
    set_cor(ctx, PAPEL); ctx.paint()
    for gx in range(54, W, 108):
        set_cor(ctx, (0.55, .65, .95, .10)); ctx.set_line_width(2)
        ctx.move_to(gx, 0); ctx.line_to(gx, 1612); ctx.stroke()
    for gy in range(54, 1612, 108):
        set_cor(ctx, (0.85, .62, .40, .07))
        ctx.move_to(0, gy); ctx.line_to(W, gy); ctx.stroke()


def cabecalho(ctx, num, rot, palavra, cor_pal):
    texto(ctx, f'// {num:02d} — {rot}', 64, 92, 42, '#8A6A4F',
          ancora='esquerda', contorno=0)
    texto(ctx, palavra, 60, 232, 116, cor_pal, ancora='esquerda',
          contorno=0, largura_max=975)
    ctx.save(); ctx.translate(66, 300); ctx.rotate(-.012)
    ret_arredondado(ctx, 0, 0, 430, 16, 8); preencher(ctx, BARRO, lw=0)
    ctx.restore()


def assinatura(ctx, t, expr):
    y0 = 1612
    ctx.rectangle(0, y0, W, H - y0); preencher(ctx, TINTA, lw=0)
    set_cor(ctx, (0.45, .62, 1, .13)); ctx.set_line_width(2)
    for gx in range(0, W + 1, 54):
        ctx.move_to(gx, y0); ctx.line_to(gx, H); ctx.stroke()
    for gy in range(y0, H + 1, 54):
        ctx.move_to(0, gy); ctx.line_to(W, gy); ctx.stroke()
    ctx.rectangle(0, y0, W, 12); preencher(ctx, BARRO, lw=0)
    for gx in range(27, W, 54):
        ctx.rectangle(gx, y0, 4, 22); preencher(ctx, BARRO_C, lw=0)
    mascote(ctx, 178, 1912, 348, t, expressao=expr, falando=True,
            olhar=(.55, -.5))
    texto(ctx, 'ENGENHARIA', 672, 1726, 82, 'branco', contorno=0)
    texto(ctx, 'INVISÍVEL', 672, 1814, 82, BARRO_C, contorno=0)
    ctx.save(); ctx.translate(856, 1888); ctx.rotate(-.055)
    ret_arredondado(ctx, -196, -40, 392, 80, 14)
    set_cor(ctx, (*cor(BARRO), .16)); ctx.fill_preserve()
    set_cor(ctx, BARRO_C); ctx.set_line_width(5); ctx.stroke()
    texto(ctx, 'a conta aparece', 0, 2, 44, '#FFD9C4', contorno=0)
    ctx.restore()
    texto(ctx, '@engenhariainvisivelraiox', 452, 1888, 26, '#9FB4E8',
          contorno=0)


def legenda_placa(ctx, palavras_cena, t_rel):
    """Karaokê em placa branca sobre o papel (acima da assinatura)."""
    if not palavras_cena:
        return
    grupos = blocos(palavras_cena)
    ativo = None
    for g in grupos:
        if g[0][1] - .05 <= t_rel < g[-1][2] + .05:
            ativo = g
    if ativo is None:
        passados = [g for g in grupos if g[0][1] <= t_rel]
        if not passados:
            return
        ativo = passados[-1]
    ret_arredondado(ctx, 90, 1372, 900, 168, 30)
    preencher(ctx, 'branco', lw=7)
    ctx.save(); ctx.translate(90, 1372); ctx.rotate(-.01)
    ret_arredondado(ctx, 26, -12, 150, 24, 8); preencher(ctx, AMARELO, lw=5)
    ctx.restore()
    pals = [w[0].upper() for w in ativo]
    from .desenho import largura_texto
    tam = 74
    larg = [largura_texto(ctx, p, tam) for p in pals]
    esp = 34
    total = sum(larg) + esp * (len(pals) - 1)
    esc = min(1.0, 820 / total) if total else 1
    x = W / 2 - total * esc / 2
    for p, w, (_, t0, t1) in zip(pals, larg, ativo):
        falando = t0 <= t_rel < t1 + .04
        if falando:
            ret_arredondado(ctx, x - 12, 1412, w * esc + 24, 88, 20)
            preencher(ctx, BARRO, lw=0)
        texto(ctx, p, x + w * esc / 2, 1456, tam * esc,
              'branco' if falando else TINTA, contorno=0)
        x += (w + esp) * esc


def placa(ctx, x, y, w, linhas, tam=52, cor_t=TINTA, fundo_c='branco'):
    """Placa de dados: (texto, tamanho, cor) por linha."""
    h = 44 + sum(l[1] * 1.18 for l in linhas)
    ctx.save(); ctx.translate(10, 14)
    ret_arredondado(ctx, x - w / 2, y - h / 2, w, h, 26)
    set_cor(ctx, (0.09, .07, .2, .20)); ctx.fill(); ctx.restore()
    ret_arredondado(ctx, x - w / 2, y - h / 2, w, h, 26)
    preencher(ctx, fundo_c, lw=8)
    yy = y - h / 2 + 24
    for txt, t_, c_ in linhas:
        yy += t_ * .59
        texto(ctx, txt, x, yy, t_, c_, contorno=0, largura_max=w - 48)
        yy += t_ * .59
    return h


def etiqueta(ctx, lx, ly, alvo_x, alvo_y, linhas, tam=38):
    ctx.move_to(alvo_x, alvo_y); ctx.line_to(lx, ly + 34)
    set_cor(ctx, TINTA); ctx.set_line_width(5); ctx.stroke()
    ctx.arc(alvo_x, alvo_y, 9, 0, 2 * math.pi); set_cor(ctx, TINTA); ctx.fill()
    from .desenho import largura_texto
    lw_ = max(largura_texto(ctx, l, tam if j == 0 else tam - 6)
              for j, l in enumerate(linhas)) + 44
    ret_arredondado(ctx, lx - lw_ / 2, ly - tam * .78, lw_,
                    len(linhas) * (tam + 8) + 18, 18)
    preencher(ctx, (1, 1, 1, .92), lw=5)
    for j, linha in enumerate(linhas):
        texto(ctx, linha, lx, ly + j * (tam + 8), tam if j == 0 else tam - 6,
              TINTA if j == 0 else CINZA_T, contorno=0)


def seta(ctx, x1, y1, x2, y2, c=BARRO, lw=16):
    ang = math.atan2(y2 - y1, x2 - x1)
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    set_cor(ctx, c); ctx.set_line_width(lw)
    ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
    for da in (2.65, -2.65):
        ctx.move_to(x2, y2)
        ctx.line_to(x2 + 44 * math.cos(ang + da), y2 + 44 * math.sin(ang + da))
        ctx.stroke()
    ctx.restore()


def cota(ctx, x1, x2, y, rotulo, c=AZUL, tam=44):
    ctx.save(); set_cor(ctx, c); ctx.set_line_width(6)
    ctx.move_to(x1, y); ctx.line_to(x2, y); ctx.stroke()
    for x, s in ((x1, 1), (x2, -1)):
        ctx.move_to(x, y - 26); ctx.line_to(x, y + 26); ctx.stroke()
        ctx.move_to(x, y); ctx.line_to(x + s * 34, y - 13)
        ctx.line_to(x + s * 34, y + 13); ctx.close_path(); ctx.fill()
    ctx.restore()
    if rotulo:
        texto(ctx, rotulo, (x1 + x2) / 2, y - 52, tam, c, contorno=0)


def grad_x(ctx, x0, x1, stops):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for p, c in stops:
        g.add_color_stop_rgb(p, *cor(c))
    ctx.set_source(g)


def grad_y(ctx, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for p, c in stops:
        g.add_color_stop_rgb(p, *cor(c))
    ctx.set_source(g)


def vapor(ctx, x, y, t, forca=1.0, seed=1):
    """Jato de vapor do pino: nuvenzinhas subindo e abrindo."""
    rnd = random.Random(seed)
    for i in range(9):
        p = (t * .9 + i / 9) % 1
        yy = y - p * 300 * forca
        xx = x + math.sin(p * 7 + seed) * 34 * p + rnd.uniform(-6, 6)
        r = (16 + p * 62) * (0.6 + .4 * forca)
        ctx.arc(xx, yy, r, 0, 2 * math.pi)
        set_cor(ctx, (1, 1, 1, .55 * (1 - p) + .12)); ctx.fill()
        ctx.arc(xx, yy, r, 0, 2 * math.pi)
        set_cor(ctx, (0.55, .65, .8, .35 * (1 - p))); ctx.set_line_width(4)
        ctx.stroke()


def ondas_som(ctx, x, y, t, n=3, c=BARRO):
    for i in range(n):
        p = (t * 1.4 + i / n) % 1
        ctx.arc(x, y, 40 + p * 130, -2.5, -0.65)
        set_cor(ctx, (*cor(c), .8 * (1 - p))); ctx.set_line_width(9)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def chama(ctx, cx, y, w, t):
    for i in range(9):
        x = cx - w / 2 + w * i / 8
        alt = 46 + 22 * math.sin(t * 11 + i * 1.7)
        ctx.move_to(x - 17, y)
        ctx.curve_to(x - 15, y - alt * .6, x, y - alt, x, y - alt - 16)
        ctx.curve_to(x, y - alt, x + 15, y - alt * .6, x + 17, y)
        ctx.close_path()
        grad_y(ctx, y - alt - 16, y, [(0, AGUA_C), (.6, '#2470E0'),
                                      (1, '#123E9E')])
        ctx.fill()


def termometro(ctx, x, y, frac, rotulo, c=VERM, h=300):
    ret_arredondado(ctx, x - 26, y - h, 52, h, 26); preencher(ctx, 'branco', lw=7)
    fh = clamp(frac) * (h - 40)
    ret_arredondado(ctx, x - 13, y - 20 - fh, 26, fh + 20, 13)
    preencher(ctx, c, lw=0)
    ctx.arc(x, y + 34, 52, 0, 2 * math.pi); preencher(ctx, c, lw=7)
    for i in range(5):
        yy = y - 20 - i * (h - 60) / 4
        ctx.move_to(x + 30, yy); ctx.line_to(x + 52, yy)
        set_cor(ctx, TINTA); ctx.set_line_width(5); ctx.stroke()
    texto(ctx, rotulo, x, y + 140, 52, c, contorno=0)


def manometro(ctx, x, y, frac, rotulo, r=150):
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'branco', lw=9)
    for i in range(11):
        a = math.radians(135 + i * 27)
        ctx.move_to(x + (r - 34) * math.cos(a), y + (r - 34) * math.sin(a))
        ctx.line_to(x + (r - 14) * math.cos(a), y + (r - 14) * math.sin(a))
        set_cor(ctx, TINTA); ctx.set_line_width(6); ctx.stroke()
    a = math.radians(135 + clamp(frac) * 270)
    seta(ctx, x, y, x + (r - 48) * math.cos(a), y + (r - 48) * math.sin(a),
         c=VERM, lw=13)
    ctx.arc(x, y, 20, 0, 2 * math.pi); preencher(ctx, TINTA, lw=0)
    texto(ctx, rotulo, x, y + r + 58, 48, TINTA, contorno=0)


def peso_kg(ctx, x, y, s, rotulo):
    """Peso de academia/ferro fundido com alça."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.arc(0, -58, 34, math.pi, 0); set_cor(ctx, TINTA)
    ctx.set_line_width(20); ctx.stroke()
    ctx.move_to(-78, 62); ctx.curve_to(-84, -10, -48, -52, 0, -52)
    ctx.curve_to(48, -52, 84, -10, 78, 62); ctx.close_path()
    grad_x(ctx, -84, 84, [(0, '#2B2B3D'), (.4, '#55556E'), (1, '#1C1C2A')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(7); ctx.stroke()
    texto(ctx, rotulo, 0, 18, 40, 'branco', contorno=0)
    ctx.restore()


def check(ctx, x, y, s=1.0, c=VERDE):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.arc(0, 0, 56, 0, 2 * math.pi); preencher(ctx, c, lw=7)
    ctx.move_to(-28, 2); ctx.line_to(-8, 24); ctx.line_to(32, -26)
    set_cor(ctx, 'branco'); ctx.set_line_width(15)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke(); ctx.restore()


def xis(ctx, x, y, s=1.0, c=VERM):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.arc(0, 0, 56, 0, 2 * math.pi); preencher(ctx, c, lw=7)
    for a, b in ((-24, -24), (24, -24)):
        ctx.move_to(a, b); ctx.line_to(-a, -b)
    set_cor(ctx, 'branco'); ctx.set_line_width(15)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke(); ctx.restore()


# ------------------------------------------------------- EI-051 panela
ALU = [(0, '#6E7B8C'), (.18, '#AEB9C6'), (.38, '#EDF2F7'), (.55, '#C3CEDA'),
       (.78, '#8B98A9'), (1, '#5C6878')]


def fogao(ctx, cx, y, w, t, aceso=True):
    ret_arredondado(ctx, cx - w / 2, y, w, 54, 16)
    preencher(ctx, '#2B2B3D', lw=7)
    for i in range(5):
        x = cx - w / 2 + 40 + i * (w - 80) / 4
        ctx.rectangle(x - 14, y - 16, 28, 20); preencher(ctx, '#17172A', lw=5)
    if aceso:
        chama(ctx, cx, y - 8, w * .62, t)


def panela(ctx, cx, base, w, t, vapor_forca=1.0, corte=False,
           tampa_aberta=0.0, etiquetas=False, fogao_on=True):
    """Panela de pressão pela geometria real: corpo cilíndrico de
    alumínio, fundo reforçado, tampa com aba de trava dentada sobre a
    boca, borracha, pino da válvula no centro, válvula de segurança,
    cabo longo e alça curta."""
    h = w * .78
    topo = base - h
    x0, x1 = cx - w / 2, cx + w / 2
    if fogao_on:
        fogao(ctx, cx, base + 26, w * 1.18, t)
    # cabo longo (direita, na altura da tampa) + alça curta (esquerda)
    ctx.save()
    ctx.translate(x1 - 6, topo + 66); ctx.rotate(-.10)
    ret_arredondado(ctx, 0, -26, w * .40, 52, 26)
    grad_y(ctx, -26, 26, [(0, '#4A4A5E'), (1, '#17172A')]); ctx.fill_preserve()
    set_cor(ctx, TINTA); ctx.set_line_width(7); ctx.stroke()
    ctx.arc(w * .40 - 44, 0, 15, 0, 2 * math.pi)
    set_cor(ctx, PAPEL); ctx.fill_preserve(); set_cor(ctx, TINTA)
    ctx.set_line_width(6); ctx.stroke()
    ctx.restore()
    ctx.arc(x0 - w * .075, topo + 96, w * .085, math.pi * .45, math.pi * 1.55)
    set_cor(ctx, '#2B2B3D'); ctx.set_line_width(w * .045)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # corpo
    def corpo_path():
        ctx.move_to(x0 + 8, topo + 40)
        ctx.line_to(x1 - 8, topo + 40)
        ctx.line_to(x1 - w * .035, base - 46)
        ctx.curve_to(x1 - w * .04, base, x0 + w * .04, base, x0 + w * .035,
                     base - 46)
        ctx.close_path()
    ctx.save(); corpo_path(); ctx.clip()
    grad_x(ctx, x0, x1, ALU); ctx.rectangle(x0, topo, w, h + 60); ctx.fill()
    if corte:
        # interior: água fervendo embaixo, vapor preso em cima
        ctx.rectangle(x0, base - h * .42, w, h * .42)
        grad_y(ctx, base - h * .42, base, [(0, AGUA_C), (1, '#1B6FB8')])
        ctx.fill()
        rnd = random.Random(4)
        for i in range(26):
            bx = x0 + 40 + rnd.uniform(0, w - 80)
            p = (t * .8 + rnd.uniform(0, 1)) % 1
            by = base - 30 - p * h * .36
            ctx.arc(bx, by, 7 + 13 * p, 0, 2 * math.pi)
            set_cor(ctx, (1, 1, 1, .75)); ctx.fill()
        for i in range(7):  # setas de pressão empurrando a tampa
            sx = x0 + w * (.14 + .12 * i)
            seta(ctx, sx, topo + h * .34, sx, topo + 92, c=VERM, lw=11)
    # brilho vertical + riscos de uso
    set_cor(ctx, (1, 1, 1, .35))
    ret_arredondado(ctx, cx - w * .20, topo + 90, w * .075, h - 190, 30)
    ctx.fill()
    ctx.restore()
    corpo_path(); preencher(ctx, None, lw=9)
    # fundo reforçado
    ctx.save(); ctx.translate(cx, base - 6); ctx.scale(1, .16)
    ctx.arc(0, 0, w * .465, 0, 2 * math.pi); ctx.restore()
    ret_arredondado(ctx, x0 + w * .045, base - 40, w * .91, 34, 16)
    grad_y(ctx, base - 40, base - 6, [(0, '#98A6B8'), (1, '#525E6E')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(7); ctx.stroke()
    # boca + borracha (anel preto) visível sob a aba
    ctx.save(); ctx.translate(cx, topo + 44); ctx.scale(1, .17)
    ctx.arc(0, 0, w * .5, 0, 2 * math.pi); ctx.restore()
    ret_arredondado(ctx, x0 - 4, topo + 30, w + 8, 30, 14)
    preencher(ctx, '#22222F', lw=6)
    # tampa: domo baixo + aba de trava dentada que gira e fecha
    dy = -tampa_aberta * 150
    ctx.save()
    if tampa_aberta:
        ctx.translate(cx - w * .45, topo - 40); ctx.rotate(-.42)
        ctx.translate(-cx, -topo + 40)
    ctx.translate(0, dy)
    ctx.move_to(x0 - w * .035, topo + 34)
    ctx.curve_to(x0 + w * .06, topo - h * .20, x1 - w * .06, topo - h * .20,
                 x1 + w * .035, topo + 34)
    ctx.close_path()
    grad_x(ctx, x0, x1, [(0, '#7C8A9C'), (.3, '#E8EEF4'), (.55, '#C9D4E0'),
                          (1, '#66738A')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(9); ctx.stroke()
    # aba de trava: faixa com dentes/garras ao redor da boca
    ret_arredondado(ctx, x0 - w * .045, topo + 8, w * 1.09, 44, 18)
    grad_y(ctx, topo + 8, topo + 52, [(0, '#B9C6D4'), (1, '#76849A')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()
    for i in range(9):  # dentes da trava
        dx = x0 + w * (.04 + .115 * i)
        ctx.rectangle(dx, topo + 44, w * .055, 26)
        preencher(ctx, '#5C6878', lw=5)
    # válvula de segurança (lateral, pequena)
    vx = cx + w * .30
    ctx.rectangle(vx - 13, topo - h * .155, 26, 40)
    preencher(ctx, '#8B98A9', lw=6)
    ctx.arc(vx, topo - h * .165, 21, 0, 2 * math.pi)
    preencher(ctx, VERM, lw=6)
    # pino da válvula de trabalho no centro: base, pino que sobe, peso
    sobe = (6 + 7 * abs(math.sin(t * 9))) * min(1.0, vapor_forca)
    ctx.rectangle(cx - 34, topo - h * .205, 68, 34)
    preencher(ctx, '#5C6878', lw=7)
    ctx.rectangle(cx - 11, topo - h * .205 - 52 - sobe, 22, 56)
    preencher(ctx, '#39424F', lw=6)
    ret_arredondado(ctx, cx - 42, topo - h * .205 - 108 - sobe, 84, 62, 22)
    grad_x(ctx, cx - 42, cx + 42, [(0, '#8F1F10'), (.45, '#E04A2E'),
                                    (1, '#7E1A0C')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()
    ctx.restore()
    if vapor_forca > 0 and not tampa_aberta:
        vapor(ctx, cx, topo - h * .205 - 118, t, vapor_forca, seed=7)
        ondas_som(ctx, cx, topo - h * .205 - 90, t)
    if etiquetas:
        etiqueta(ctx, 190, topo - 150, cx - 20, topo - h * .205 - 70,
                 ['PINO', 'sobe com o vapor'])
        etiqueta(ctx, 880, topo - 60, x1 + 10, topo + 30,
                 ['ABA DE TRAVA', 'gira e fecha'])
        etiqueta(ctx, 884, base - 190, x1 - 30, base - 240,
                 ['CORPO', 'alumínio'])
    return topo


def tampa_topo(ctx, cx, cy, w, t, grade=False):
    """Tampa vista de cima (elipse): pino no centro, aba ao redor."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(1, .62)
    ctx.arc(0, 0, w / 2, 0, 2 * math.pi)
    grad_x(ctx, -w / 2, w / 2, [(0, '#7C8A9C'), (.35, '#EDF2F7'),
                                 (.6, '#C9D4E0'), (1, '#66738A')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(12); ctx.stroke()
    ctx.arc(0, 0, w * .44, 0, 2 * math.pi)
    set_cor(ctx, (0.1, .1, .2, .45)); ctx.set_line_width(7); ctx.stroke()
    if grade:
        ctx.save(); ctx.arc(0, 0, w * .44, 0, 2 * math.pi); ctx.clip()
        set_cor(ctx, (*cor(AZUL), .55)); ctx.set_line_width(4)
        for d in range(-int(w / 2), int(w / 2) + 1, 56):
            ctx.move_to(d, -w / 2); ctx.line_to(d, w / 2); ctx.stroke()
            ctx.move_to(-w / 2, d); ctx.line_to(w / 2, d); ctx.stroke()
        ctx.restore()
    for i in range(12):  # dentes da trava ao redor
        a = i * math.pi / 6
        ctx.save(); ctx.rotate(a)
        ctx.rectangle(w * .455, -26, 44, 52); preencher(ctx, '#5C6878', lw=6)
        ctx.restore()
    ctx.restore()
    ctx.rectangle(cx - 36, cy - 96, 72, 44); preencher(ctx, '#5C6878', lw=7)
    ret_arredondado(ctx, cx - 46, cy - 168, 92, 78, 24)
    grad_x(ctx, cx - 46, cx + 46, [(0, '#8F1F10'), (.45, '#E04A2E'),
                                    (1, '#7E1A0C')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()
    vapor(ctx, cx, cy - 180, t, .8, seed=11)


CENAS_051 = [  # modo, rotulo, palavra gigante, cor, expressao
    ('abertura', 'a pergunta', 'APITA SEM PARAR?', VERM, 'aposta'),
    ('confissao', 'a confissão', 'NÃO É DEFEITO', AZUL, 'ironia'),
    ('aposta', 'a aposta', 'DEFEITO OU VÁLVULA?', ROXO, 'aposta'),
    ('pausa', 'seu chute', 'PAUSA E COMENTA', VERDE, 'aposta'),
    ('vapor', 'o corte', 'VAPOR PRESO', VERM, 'espanto'),
    ('valvula', 'a válvula', 'SOLTA O EXCESSO', AZUL, 'neutro'),
    ('faixa', 'a faixa', '70 A 90 kPa', ROXO, 'duvida'),
    ('valvula', 'o exemplo', '80 kPa', VERM, 'veredito'),
    ('fervura', 'a fervura', '100° × 117°', VERM, 'espanto'),
    ('diametro', 'a tampa', '22 cm', AZUL, 'neutro'),
    ('area', 'a área', '380 cm²', ROXO, 'duvida'),
    ('conta', 'a conta', 'F = P × A', AZUL, 'veredito'),
    ('payoff', 'o payoff', '3.000 N NA TAMPA', VERM, 'susto'),
    ('cta', 'o próximo raio-x', 'SEGUE A CONTA', VERDE, 'vitoria'),
    ('forca_kgf', 'em quilos de força', '310 kgf', VERM, 'susto'),
    ('sensibilidade', 'e se subir?', '390 kgf', ROXO, 'espanto'),
    ('ressalva', 'a ressalva', 'MANUTENÇÃO!', VERM, 'veredito'),
    ('callback', 'o callback', 'ÁGUA QUIETINHA', AZUL, 'ironia'),
    ('correcao', 'a correção', 'CHIADO RITMADO', VERDE, 'veredito'),
    ('opiniao', 'minha opinião', 'APITO EXPLICADO', VERDE, 'vitoria'),
    ('fechamento', 'de novo', 'BORA DE NOVO?', VERM, 'aposta'),
]


def plano_051(ctx, i, t, lt, dur):
    modo = CENAS_051[i][0]
    p = clamp(lt / max(dur, .1))
    if i == 0 or i == 20:
        panela(ctx, 470, 1180, 660, t, 1.15, etiquetas=(i == 0))
        placa(ctx, 760, 1252, 470, [('panela de pressão', 42, CINZA_T)])
    elif i == 1:
        panela(ctx, 500, 1170, 620, t, 1.0)
        placa(ctx, 740, 560, 520, [('“achei defeito”', 54, TINTA),
                                   ('história inventada', 40, CINZA_T)])
        seta(ctx, 700, 650, 540, 760, c=BARRO)
        xis(ctx, 930, 470, .9)
    elif i == 2:
        panela(ctx, 540, 1160, 560, t, 1.0)
        placa(ctx, 262, 520, 430, [('DEFEITO?', 58, VERM)])
        placa(ctx, 818, 520, 430, [('VÁLVULA?', 58, VERDE)])
    elif i == 3:
        panela(ctx, 470, 1150, 580, t, .7)
        ctx.arc(830, 640, 120, 0, 2 * math.pi); preencher(ctx, 'branco', lw=9)
        for k in range(12):
            a = k * math.pi / 6
            ctx.move_to(830 + 92 * math.cos(a), 640 + 92 * math.sin(a))
            ctx.line_to(830 + 106 * math.cos(a), 640 + 106 * math.sin(a))
            set_cor(ctx, TINTA); ctx.set_line_width(6); ctx.stroke()
        a = -math.pi / 2 + (t % 4) / 4 * 2 * math.pi
        seta(ctx, 830, 640, 830 + 78 * math.cos(a), 640 + 78 * math.sin(a),
             c=VERM, lw=11)
        placa(ctx, 790, 920, 500, [('comenta seu chute', 48, TINTA),
                                   ('antes da conta', 42, CINZA_T)])
    elif i == 4:
        panela(ctx, 540, 1180, 680, t, .35, corte=True)
        etiqueta(ctx, 190, 520, 330, 700, ['VAPOR', 'preso'])
        etiqueta(ctx, 840, 1010, 760, 1030, ['ÁGUA', 'fervendo'])
    elif i == 5 or i == 7 or i == 18:
        # zoom na tampa: panela grande cortada pelo enquadramento
        panela(ctx, 540, 1520, 980, t, 1.25)
        if i == 5:
            etiqueta(ctx, 210, 470, 520, 640, ['PINO', 'solta o excesso'])
        elif i == 7:
            placa(ctx, 790, 560, 470, [('exemplo da conta', 42, CINZA_T),
                                       ('80 kPa', 84, VERM),
                                       ('acima do ar', 42, CINZA_T)])
        else:
            for k in range(5):
                x = 250 + k * 150
                alt = 60 + 50 * abs(math.sin(t * 6 + k))
                ret_arredondado(ctx, x, 560 - alt, 54, alt, 16)
                preencher(ctx, VERDE, lw=6)
            placa(ctx, 540, 700, 640, [('chiado ritmado = pressão segurada',
                                        44, TINTA)])
    elif i == 6:
        panela(ctx, 420, 1170, 560, t, 1.0)
        manometro(ctx, 800, 700, .45 + .1 * math.sin(t * 2), '70–90 kPa')
        placa(ctx, 790, 1090, 480, [('faixa dos modelos citados', 42, TINTA)])
    elif i == 8:
        panela(ctx, 300, 1120, 430, t, 0, tampa_aberta=1)
        panela(ctx, 780, 1120, 430, t, 1.1)
        termometro(ctx, 300, 590, .55, '100°', c=AZUL, h=215)
        termometro(ctx, 925, 590, .88, '117°', c=VERM, h=215)
        placa(ctx, 300, 1260, 400, [('aberta', 46, AZUL)])
        placa(ctx, 780, 1260, 400, [('fechada', 46, VERM)])
    elif i == 9:
        tampa_topo(ctx, 540, 860, 820, t)
        cota(ctx, 130, 950, 1210, 'diâmetro da tampa: 22 cm')
    elif i == 10:
        tampa_topo(ctx, 540, 840, 820, t, grade=True)
        placa(ctx, 540, 1220, 720, [('área ≈ 380 cm²', 72, ROXO),
                                    ('π × (11 cm)²', 48, CINZA_T)])
    elif i == 11:
        panela(ctx, 420, 1170, 560, t, .9, corte=True)
        placa(ctx, 800, 640, 500, [('força =', 50, CINZA_T),
                                   ('pressão × área', 62, AZUL)])
        seta(ctx, 760, 760, 560, 820, c=AZUL)
    elif i == 12:
        panela(ctx, 500, 1180, 660, t, 1.3, corte=True)
        placa(ctx, 770, 540, 520, [('empurrão na tampa', 44, CINZA_T),
                                   ('> 3.000 N', 88, VERM)])
    elif i == 13:
        panela(ctx, 470, 1170, 600, t, 1.0)
        placa(ctx, 770, 640, 520, [('segue o', 48, CINZA_T),
                                   ('Engenharia Invisível', 54, VERDE),
                                   ('próximo raio-x', 44, TINTA)])
        check(ctx, 920, 920, 1.0)
    elif i == 14 or i == 15:
        panela(ctx, 440, 1180, 600, t, 1.1, corte=True)
        n = 3 if i == 14 else 4
        for k in range(n):
            peso_kg(ctx, 830, 1120 - k * 168, 1.05,
                    '100' if k < 3 else '90')
        placa(ctx, 820, 500, 480,
              [('≈ 310 kgf' if i == 14 else 'a 100 kPa: ≈ 390 kgf',
                58 if i == 14 else 50, VERM),
               ('na tampa fechada', 42, CINZA_T)])
    elif i == 16:
        panela(ctx, 540, 1500, 960, t, .25)
        # borracha destacada + chave
        ctx.save(); ctx.translate(300, 560); ctx.rotate(-.5)
        ret_arredondado(ctx, -170, -34, 340, 68, 34)
        preencher(ctx, '#22222F', lw=8)
        texto(ctx, 'borracha', 0, 4, 42, 'branco', contorno=0)
        ctx.restore()
        placa(ctx, 740, 560, 560, [('válvula entupida', 54, VERM),
                                   ('manutenção, não improviso', 46, TINTA)])
        xis(ctx, 150, 760, .9)
    elif i == 17:
        panela(ctx, 720, 1150, 520, t, .9)
        # baldes + piscina do episódio anterior (callback visual)
        for k in range(3):
            bx = 190 + k * 130
            ctx.move_to(bx - 52, 900); ctx.line_to(bx + 52, 900)
            ctx.line_to(bx + 40, 1030); ctx.line_to(bx - 40, 1030)
            ctx.close_path(); preencher(ctx, AZUL, lw=7)
            ctx.rectangle(bx - 52, 900, 104, 26); preencher(ctx, AGUA_C, lw=6)
        ret_arredondado(ctx, 120, 1080, 430, 130, 20)
        preencher(ctx, AGUA, lw=8)
        for k in range(4):
            ctx.move_to(150 + k * 100, 1080); ctx.line_to(150 + k * 100, 1210)
            set_cor(ctx, 'branco'); ctx.set_line_width(6); ctx.stroke()
        placa(ctx, 340, 700, 500, [('baldes da piscina', 48, AZUL)])
    elif i == 19:
        panela(ctx, 500, 1170, 640, t, 1.0, etiquetas=True)
        check(ctx, 150, 520, 1.1)
        placa(ctx, 760, 1240, 520, [('válvula conferida', 50, VERDE)])


# -------------------------------------------------- EI-052 Ponte Rio–Niterói
def sol(ctx, x, y, r, t):
    for k in range(12):
        a = k * math.pi / 6 + t * .15
        ctx.move_to(x + (r + 16) * math.cos(a), y + (r + 16) * math.sin(a))
        ctx.line_to(x + (r + 52) * math.cos(a), y + (r + 52) * math.sin(a))
        set_cor(ctx, AMARELO); ctx.set_line_width(13)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, '#FFD23F', lw=8)


def ondas_calor(ctx, x0, x1, y, t, n=6):
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1)
        ctx.move_to(x, y)
        for s in range(21):
            ctx.line_to(x + 16 * math.sin(s / 20 * 4 * math.pi + t * 5 + i),
                        y - s * 7)
        set_cor(ctx, (*cor(VERM), .55)); ctx.set_line_width(8)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def agua_baia(ctx, y, t, h=300):
    grad_y(ctx, y, y + h, [(0, '#3FA9D9'), (1, '#1668A8')])
    ctx.rectangle(0, y, W, h); ctx.fill()
    for i in range(26):
        rnd = random.Random(i * 3 + 1)
        bx = rnd.uniform(0, W); by = y + 26 + rnd.uniform(0, h - 60)
        ctx.arc(bx + 14 * math.sin(t * 1.6 + i), by, rnd.uniform(22, 54),
                math.pi * 1.08, math.pi * 1.92)
        set_cor(ctx, (1, 1, 1, .5)); ctx.set_line_width(6); ctx.stroke()


def carro(ctx, x, y, c, s=1.0, vira=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(vira * s, s)
    ret_arredondado(ctx, -62, -34, 124, 40, 16); preencher(ctx, c, lw=6)
    ctx.move_to(-38, -34); ctx.line_to(-20, -62); ctx.line_to(30, -62)
    ctx.line_to(48, -34); ctx.close_path(); preencher(ctx, c, lw=6)
    ret_arredondado(ctx, -16, -58, 40, 22, 6); preencher(ctx, '#BFE3F5', lw=5)
    for wx in (-38, 38):
        ctx.arc(wx, 8, 17, 0, 2 * math.pi); preencher(ctx, '#22222F', lw=5)
        ctx.arc(wx, 8, 7, 0, 2 * math.pi); preencher(ctx, '#C9D4E0', lw=0)
    ctx.restore()


def ponte(ctx, t, calor=0.0, destaque_central=False, etiquetas=False,
          y_tab=850):
    """Ponte Rio–Niterói pela geometria real: tabuleiro longo sobre
    pilares pares na baía, vão central metálico mais alto (caixão),
    margens com morros dos dois lados."""
    sol(ctx, 955, 445, 66, t)
    # morros das margens (Rio à esquerda, Niterói à direita)
    for pts, c in [([(-20, 1150), (60, 880), (170, 760), (300, 1150)], '#3E7D5B'),
                   ([(790, 1150), (920, 820), (1010, 900), (1100, 1150)],
                    '#2F6B4C')]:
        ctx.move_to(*pts[0])
        for p_ in pts[1:]:
            ctx.line_to(*p_)
        ctx.close_path(); preencher(ctx, c, lw=7)
    agua_baia(ctx, 1150, t, 200)
    # pilares pares com travessa, fundação na água
    for px in (210, 430, 650, 870):
        for dx in (-34, 34):
            ctx.rectangle(px + dx - 17, y_tab + 46, 34, 310)
            grad_x(ctx, px + dx - 17, px + dx + 17,
                   [(0, '#8B98A9'), (.45, '#D7DEE8'), (1, '#76849A')])
            ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(6)
            ctx.stroke()
        ctx.rectangle(px - 62, y_tab + 190, 124, 34)
        preencher(ctx, '#A9B6C6', lw=6)
        ctx.save(); ctx.translate(px, 1200); ctx.scale(1, .22)
        ctx.arc(0, 0, 92, 0, 2 * math.pi); ctx.restore()
        ret_arredondado(ctx, px - 92, 1182, 184, 36, 16)
        preencher(ctx, '#76849A', lw=6)
    # tabuleiro: viga de concreto protendido + vão central metálico
    ctx.rectangle(-10, y_tab, 1090, 52)
    grad_y(ctx, y_tab, y_tab + 52, [(0, '#D7DEE8'), (1, '#8B98A9')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()
    # vão central (caixão metálico, mais fundo)
    ctx.rectangle(430, y_tab + 52, 220, 66)
    grad_y(ctx, y_tab + 52, y_tab + 118, [(0, '#E08A4C'), (1, '#A85A28')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()
    for i in range(6):
        x = 452 + i * 38
        ctx.move_to(x, y_tab + 58); ctx.line_to(x + 30, y_tab + 112)
        set_cor(ctx, (0.35, .18, .05, .7)); ctx.set_line_width(6); ctx.stroke()
    if destaque_central:
        ret_arredondado(ctx, 416, y_tab - 26, 248, 168, 22)
        set_cor(ctx, (*cor(VERM), .9)); ctx.set_line_width(9)
        ctx.set_dash([22, 16]); ctx.stroke(); ctx.set_dash([])
    # pista + defensas + faixas
    ctx.rectangle(-10, y_tab - 26, 1090, 26); preencher(ctx, '#33334A', lw=6)
    for i in range(9):
        x = ((i * 150 - t * 0) % 1170) - 40
        ctx.rectangle(x, y_tab - 16, 74, 9); preencher(ctx, '#FFD23F', lw=0)
    for i in range(15):
        x = 20 + i * 74
        ctx.rectangle(x, y_tab - 58, 10, 34); preencher(ctx, '#C9D4E0', lw=4)
    ctx.rectangle(-10, y_tab - 64, 1090, 12); preencher(ctx, '#E8EEF4', lw=5)
    # carros nos dois sentidos
    cores = ['#E04A2E', '#2456C8', '#FFD23F', '#0E7A5F', '#F2F2F2']
    for i in range(4):
        x = ((t * 230 + i * 330) % 1320) - 140
        carro(ctx, x, y_tab - 34, cores[i % 5], .92, 1)
    if calor:
        ondas_calor(ctx, 150, 930, y_tab - 120, t)
    if etiquetas:
        etiqueta(ctx, 240, 610, 250, y_tab - 30, ['TABULEIRO', 'pista'])
        etiqueta(ctx, 540, 1060, 540, y_tab + 110, ['VÃO CENTRAL', 'aço'])
        etiqueta(ctx, 855, 610, 870, y_tab + 200, ['PILARES', 'na baía'])


def junta_zoom(ctx, t, abertura):
    """Zoom da junta de dilatação: dentes metálicos (pente) dos dois
    tabuleiros, folga que abre e fecha com a temperatura."""
    y = 800
    gap = 60 + abertura * 150
    for lado in (-1, 1):
        x_face = 540 + lado * gap / 2
        x_fora = 540 + lado * 620
        # tabuleiro em corte
        ctx.rectangle(min(x_face, x_fora), y - 120, abs(x_fora - x_face), 240)
        grad_y(ctx, y - 120, y + 120, [(0, '#D7DEE8'), (1, '#8B98A9')])
        ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(8)
        ctx.stroke()
        ctx.rectangle(min(x_face, x_fora), y - 152, abs(x_fora - x_face), 32)
        preencher(ctx, '#33334A', lw=6)
        # vergalhões no corte
        for ry in (-70, 0, 70):
            ctx.move_to(x_face, y + ry); ctx.line_to(x_fora, y + ry)
            set_cor(ctx, (0.2, .2, .3, .55)); ctx.set_line_width(7); ctx.stroke()
        # dentes do pente
        for k in range(4):
            dy = -96 + k * 64
            ctx.rectangle(x_face if lado < 0 else x_face - 96, y + dy - 20,
                          96, 40)
            grad_y(ctx, y + dy - 20, y + dy + 20,
                   [(0, '#E8EEF4'), (1, '#76849A')])
            ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(6)
            ctx.stroke()
        # apoio (neoprene) sob o tabuleiro
        ctx.rectangle(x_face + lado * 130 - 60, y + 120, 120, 44)
        preencher(ctx, '#22222F', lw=6)
        ctx.rectangle(x_face + lado * 130 - 90, y + 164, 180, 120)
        preencher(ctx, '#A9B6C6', lw=7)
    carro(ctx, 300 + 26 * math.sin(t * 1.2), y - 188, '#E04A2E', 1.05, 1)
    cota(ctx, 540 - gap / 2, 540 + gap / 2, y + 330, 'folga da junta')


CENAS_052 = [
    ('abertura', 'a pergunta', 'CRESCE NO CALOR?', VERM, 'aposta'),
    ('ponte', 'o spoiler', 'CRESCE METROS', AZUL, 'ironia'),
    ('aposta', 'a aposta', 'CRESCE OU ENCOLHE?', ROXO, 'aposta'),
    ('pausa', 'seu chute', 'PAUSA E COMENTA', VERDE, 'aposta'),
    ('historia', 'a história', '1974', AZUL, 'neutro'),
    ('extensao', 'a extensão', '13,29 km', ROXO, 'espanto'),
    ('mista', 'a estrutura', 'CONCRETO + AÇO', VERM, 'neutro'),
    ('corte', 'o raio-x', 'ESTICA UM POUCO', AZUL, 'duvida'),
    ('alfa', 'o coeficiente', 'α = 12×10⁻⁶/°C', ROXO, 'duvida'),
    ('termometro', 'o exemplo', 'ΔT = 20 °C', VERM, 'neutro'),
    ('conta', 'a conta', '3,19 m', VERM, 'susto'),
    ('cta', 'o próximo raio-x', 'SEGUE A CONTA', VERDE, 'vitoria'),
    ('juntas', 'as juntas', 'TRECHOS QUE RESPIRAM', VERDE, 'veredito'),
    ('trecho', 'o trecho', '125 m', AZUL, 'neutro'),
    ('junta_zoom', 'o zoom da junta', '3 cm', VERDE, 'veredito'),
    ('callback', 'o callback', 'CALOR DE NOVO', VERM, 'ironia'),
    ('ressalva', 'a ressalva', 'NÃO É MEDIÇÃO', ROXO, 'veredito'),
    ('opiniao', 'minha opinião', 'JUNTA BEM CUIDADA', VERDE, 'vitoria'),
    ('veredito', 'o veredito', 'ELA CRESCE!', VERM, 'veredito'),
    ('fechamento', 'de novo', 'BORA DE NOVO?', VERM, 'aposta'),
]


def plano_052(ctx, i, t, lt, dur):
    p = clamp(lt / max(dur, .1))
    if i in (0, 19):
        ponte(ctx, t, calor=1, etiquetas=(i == 0))
        placa(ctx, 540, 1252, 760, [('Ponte Rio–Niterói · desenho sem escala',
                                     42, CINZA_T)])
    elif i == 1:
        ponte(ctx, t, calor=1)
        placa(ctx, 540, 500, 720, [('cresce metros no calor', 58, VERM),
                                   ('e as juntas absorvem', 48, VERDE)])
    elif i == 2:
        ponte(ctx, t, calor=1)
        placa(ctx, 262, 500, 430, [('CRESCE?', 58, VERM)])
        placa(ctx, 818, 500, 430, [('ENCOLHE?', 58, AZUL)])
    elif i == 3:
        ponte(ctx, t, calor=.6)
        placa(ctx, 540, 500, 700, [('comenta seu chute', 56, TINTA),
                                   ('antes da conta', 46, CINZA_T)])
    elif i == 4:
        ponte(ctx, t)
        placa(ctx, 540, 500, 760, [('Ponte Presidente Costa e Silva', 50, TINTA),
                                   ('inaugurada em 1974', 54, AZUL),
                                   ('Rio ↔ Niterói', 48, CINZA_T)])
    elif i == 5:
        ponte(ctx, t)
        cota(ctx, 70, 1010, 640, '13,29 km de extensão total')
        placa(ctx, 540, 1252, 760, [('8,83 km sobre a água', 56, AZUL)])
    elif i == 6:
        ponte(ctx, t, destaque_central=True)
        etiqueta(ctx, 250, 600, 250, 860, ['CONCRETO', 'protendido'])
        etiqueta(ctx, 830, 600, 560, 920, ['TRECHO CENTRAL', 'aço'])
    elif i == 7:
        # raio-x: barra aço/concreto esticando
        sol(ctx, 900, 500, 70, t)
        ondas_calor(ctx, 180, 820, 760, t)
        estica = 1 + .10 * (0.5 + 0.5 * math.sin(t * 1.6))
        ctx.save(); ctx.translate(540, 900); ctx.scale(estica, 1)
        ret_arredondado(ctx, -420, -80, 840, 160, 26)
        grad_y(ctx, -80, 80, [(0, '#D7DEE8'), (1, '#8B98A9')])
        ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(9)
        ctx.stroke()
        for k in range(9):
            x = -380 + k * 95
            ctx.move_to(x, -80); ctx.line_to(x, 80)
            set_cor(ctx, (0.2, .2, .3, .4)); ctx.set_line_width(6); ctx.stroke()
        ctx.restore()
        seta(ctx, 120, 900, 60, 900, c=VERM)
        seta(ctx, 960, 900, 1020, 900, c=VERM)
        placa(ctx, 540, 1170, 760, [('calor faz aço e concreto', 52, TINTA),
                                    ('esticarem um pouquinho', 52, VERM)])
    elif i == 8:
        ponte(ctx, t, calor=.7)
        placa(ctx, 540, 520, 820, [('coeficiente de dilatação', 46, CINZA_T),
                                   ('α = 12 milionésimos/°C', 62, ROXO),
                                   ('pros dois materiais', 46, TINTA)])
    elif i == 9:
        ponte(ctx, t, calor=1)
        termometro(ctx, 175, 640, .82, '+20 °C', c=VERM, h=250)
        placa(ctx, 700, 520, 600, [('exemplo declarado', 52, TINTA),
                                   ('não é medição', 48, CINZA_T)])
    elif i == 10:
        ponte(ctx, t, calor=1)
        placa(ctx, 540, 520, 860, [('se fosse uma peça só:', 48, CINZA_T),
                                   ('ΔL = 13.290 × 12×10⁻⁶ × 20', 54, TINTA),
                                   ('= 3,19 m', 84, VERM)])
        cota(ctx, 150, 930, 720, '3,19 m no exemplo')
    elif i == 11:
        ponte(ctx, t)
        placa(ctx, 540, 520, 720, [('segue o Engenharia Invisível', 54, VERDE),
                                   ('próximo raio-x', 48, TINTA)])
        check(ctx, 920, 700, 1.0)
    elif i == 12:
        ponte(ctx, t, calor=.8)
        for x in (320, 540, 760):
            ctx.rectangle(x - 9, 786, 18, 130); preencher(ctx, VERM, lw=5)
            seta(ctx, x - 70, 730, x - 16, 730, c=VERDE, lw=12)
            seta(ctx, x + 70, 730, x + 16, 730, c=VERDE, lw=12)
        placa(ctx, 540, 520, 780, [('juntas cortam a ponte', 56, VERDE),
                                   ('em trechos que respiram', 50, TINTA)])
    elif i == 13:
        ponte(ctx, t)
        cota(ctx, 320, 760, 680, 'trecho de exemplo: 125 m')
        for x in (320, 760):
            ctx.rectangle(x - 9, 786, 18, 130); preencher(ctx, VERM, lw=5)
    elif i == 14:
        junta_zoom(ctx, t, .5 + .5 * math.sin(t * 1.5))
        placa(ctx, 540, 520, 800, [('125 m × 12×10⁻⁶ × 20 °C = 3 cm', 52, TINTA),
                                   ('a junta absorve', 54, VERDE)])
    elif i == 15:
        ponte(ctx, t, calor=.8)
        panela(ctx, 235, 1170, 300, t, .9, fogao_on=True)
        placa(ctx, 700, 520, 620, [('igual à panela no fogão:', 50, TINTA),
                                   ('o calor esticou tudo', 54, VERM)])
    elif i == 16:
        ponte(ctx, t, destaque_central=True)
        placa(ctx, 540, 520, 840, [('estrutura mista esquenta desigual', 52, TINTA),
                                   ('exemplo ≠ medição da ponte', 56, ROXO)])
        xis(ctx, 150, 700, .9)
    elif i == 17:
        junta_zoom(ctx, t, .5 + .5 * math.sin(t * 1.5))
        check(ctx, 910, 560, 1.05)
        placa(ctx, 470, 520, 700, [('junta bem cuidada', 58, VERDE)])
    elif i == 18:
        ponte(ctx, t, calor=1)
        placa(ctx, 540, 520, 800, [('o veredito: ela cresce', 62, VERM),
                                   ('e a junta paga o pato', 54, TINTA)])


# -------------------------------------------------- EI-053 Itaipu
def itaipu(ctx, t, vazao=1.0, etiquetas=False, comportas=.8):
    """Itaipu pela geometria real: barragem de blocos/contrafortes,
    crista com pórticos, vertedouro de calhas com comportas radiais,
    lâmina branca descendo e espuma no rio abaixo."""
    # reservatório (atrás, alto)
    grad_y(ctx, 430, 620, [(0, '#7FD4FF'), (1, '#2FA8E0')])
    ctx.rectangle(0, 430, W, 190); ctx.fill()
    for i in range(14):
        rnd = random.Random(i + 2)
        bx = rnd.uniform(0, W)
        ctx.arc(bx + 12 * math.sin(t * 1.4 + i), 470 + rnd.uniform(0, 110),
                rnd.uniform(26, 60), math.pi * 1.08, math.pi * 1.92)
        set_cor(ctx, (1, 1, 1, .55)); ctx.set_line_width(6); ctx.stroke()
    # corpo da barragem: blocos com contrafortes (triângulos)
    y_crista, y_base = 600, 1180
    ctx.rectangle(0, y_crista, W, y_base - y_crista)
    grad_y(ctx, y_crista, y_base, [(0, '#C9D4E0'), (1, '#76849A')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()
    for i in range(7):  # contrafortes
        x = 30 + i * 155
        ctx.move_to(x - 14, y_base); ctx.line_to(x + 18, y_crista + 90)
        ctx.line_to(x + 86, y_crista + 90); ctx.line_to(x + 118, y_base)
        ctx.close_path()
        grad_x(ctx, x, x + 104, [(0, '#8B98A9'), (.5, '#D7DEE8'), (1, '#66738A')])
        ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(6)
        ctx.stroke()
    # vertedouro: 3 calhas centrais com água descendo
    for c in range(3):
        x0 = 330 + c * 150
        # comporta radial (segmento curvo) no topo da calha
        ctx.save(); ctx.translate(x0 + 65, y_crista + 30)
        ctx.arc(0, 0, 74, math.pi * .95, math.pi * 1.85)
        set_cor(ctx, '#A85A28'); ctx.set_line_width(30); ctx.stroke()
        ctx.arc(0, 0, 74, math.pi * .95, math.pi * 1.85)
        set_cor(ctx, TINTA); ctx.set_line_width(5); ctx.stroke()
        ctx.restore()
        # calha inclinada
        ctx.move_to(x0, y_crista + 60); ctx.line_to(x0 + 130, y_crista + 60)
        ctx.line_to(x0 + 168, y_base); ctx.line_to(x0 - 38, y_base)
        ctx.close_path()
        grad_y(ctx, y_crista, y_base, [(0, '#BFE9FF'), (.5, '#5FC2F2'),
                                       (1, '#1B7FC4')])
        ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(7)
        ctx.stroke()
        if vazao > 0:
            # lâmina branca + fios descendo
            for k in range(5):
                fx = x0 + 14 + k * 27
                for j in range(4):
                    p = (t * 1.5 + j / 4 + k * .13) % 1
                    yy = y_crista + 80 + p * (y_base - y_crista - 110)
                    xx = fx + (p * 30 - 15)
                    ctx.save(); ctx.translate(xx, yy); ctx.scale(1, 2.8)
                    ctx.arc(0, 0, 11, 0, 2 * math.pi)
                    set_cor(ctx, (1, 1, 1, .9 * vazao)); ctx.fill()
                    ctx.restore()
    # crista + pórticos
    ctx.rectangle(-6, y_crista - 34, W + 12, 36)
    preencher(ctx, '#E8EEF4', lw=7)
    for i in range(6):
        x = 90 + i * 180
        ctx.rectangle(x - 8, y_crista - 128, 16, 96)
        preencher(ctx, '#A85A28', lw=5)
        ctx.rectangle(x - 46, y_crista - 142, 92, 20)
        preencher(ctx, '#C97436', lw=5)
    # rio abaixo com espuma
    grad_y(ctx, y_base, 1340, [(0, '#DFF4FF'), (1, '#3FA9D9')])
    ctx.rectangle(0, y_base, W, 160); ctx.fill()
    rnd = random.Random(9)
    for i in range(34):
        bx = rnd.uniform(0, W)
        by = y_base + 16 + rnd.uniform(0, 120)
        r = rnd.uniform(14, 42) * (0.7 + .5 * vazao)
        ctx.arc(bx + 20 * math.sin(t * 2 + i * 1.3), by, r, 0, 2 * math.pi)
        set_cor(ctx, (1, 1, 1, .75)); ctx.fill()
    if etiquetas:
        etiqueta(ctx, 200, 505, 200, y_crista + 130, ['BARRAGEM', 'blocos'])
        etiqueta(ctx, 880, 505, 700, y_crista + 180,
                 ['VERTEDOURO', 'calhas'])
        etiqueta(ctx, 540, 1286, 540, y_base + 40, ['rio abaixo', 'espuma'])


def piscina(ctx, cx, cy, w, t, rotulo=True):
    """Piscina olímpica vista de cima, levemente oblíqua: 8 raias,
    blocos de partida, bandeirolas."""
    h = w * .52
    ctx.save(); ctx.translate(14, 18)
    ret_arredondado(ctx, cx - w / 2, cy - h / 2, w, h, 26)
    set_cor(ctx, (0.09, .07, .2, .2)); ctx.fill(); ctx.restore()
    ret_arredondado(ctx, cx - w / 2 - 26, cy - h / 2 - 26, w + 52, h + 52, 34)
    preencher(ctx, CREME, lw=8)
    ret_arredondado(ctx, cx - w / 2, cy - h / 2, w, h, 22)
    grad_y(ctx, cy - h / 2, cy + h / 2, [(0, '#5FC2F2'), (1, '#1668A8')])
    ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(8); ctx.stroke()
    for i in range(9):  # raias
        y = cy - h / 2 + h * i / 8
        ctx.move_to(cx - w / 2 + 16, y); ctx.line_to(cx + w / 2 - 16, y)
        set_cor(ctx, (1, 1, 1, .8)); ctx.set_line_width(5); ctx.stroke()
        for k in range(12):
            x = cx - w / 2 + 40 + k * (w - 80) / 11
            ctx.arc(x, y, 8, 0, 2 * math.pi)
            set_cor(ctx, VERM if k % 2 else AMARELO); ctx.fill()
    for i in range(8):  # blocos de partida
        y = cy - h / 2 + h * (i + .5) / 8
        ret_arredondado(ctx, cx - w / 2 - 58, y - 20, 44, 40, 8)
        preencher(ctx, '#E8EEF4', lw=6)
    # brilho da água
    for i in range(10):
        rnd = random.Random(i + 30)
        bx = cx + rnd.uniform(-w / 2 + 50, w / 2 - 50)
        by = cy + rnd.uniform(-h / 2 + 30, h / 2 - 30)
        ctx.arc(bx + 10 * math.sin(t * 2 + i), by, rnd.uniform(18, 40),
                math.pi * 1.1, math.pi * 1.9)
        set_cor(ctx, (1, 1, 1, .6)); ctx.set_line_width(5); ctx.stroke()
    if rotulo:
        texto(ctx, 'piscina olímpica', cx, cy + h / 2 + 78, 46, CINZA_T,
              contorno=0)


def mini_piscinas(ctx, t, n=25, x0=150, y0=620, cols=5):
    for i in range(n):
        cx = x0 + (i % cols) * 195
        cy = y0 + (i // cols) * 138
        entra = clamp((t * 2.2 - i * .09))
        if entra <= 0:
            continue
        ctx.save(); ctx.translate(cx, cy); ctx.scale(entra, entra)
        ret_arredondado(ctx, -82, -46, 164, 92, 16)
        grad_y(ctx, -46, 46, [(0, '#5FC2F2'), (1, '#1668A8')])
        ctx.fill_preserve(); set_cor(ctx, TINTA); ctx.set_line_width(6)
        ctx.stroke()
        for k in range(3):
            ctx.move_to(-66, -22 + k * 22); ctx.line_to(66, -22 + k * 22)
            set_cor(ctx, (1, 1, 1, .85)); ctx.set_line_width(4); ctx.stroke()
        ctx.restore()


CENAS_053 = [
    ('abertura', 'a pergunta', 'QUANTAS PISCINAS?', AZUL, 'aposta'),
    ('barragem', 'o spoiler', 'DEZENAS POR SEGUNDO', VERM, 'ironia'),
    ('aposta', 'a aposta', 'PISCINA OU FIOZINHO?', ROXO, 'aposta'),
    ('pausa', 'seu chute', 'PAUSA E COMENTA', VERDE, 'aposta'),
    ('vertedouro', 'o vertedouro', 'ÁGUA QUE SOBRA', AZUL, 'neutro'),
    ('vazao', 'a vazão máxima', '62.200 m³/s', VERM, 'susto'),
    ('cataratas', 'a comparação', '40× AS CATARATAS', AZUL, 'espanto'),
    ('piscina', 'a régua', '50 m × 25 m', ROXO, 'neutro'),
    ('piscina_volume', 'o volume', '2.500 m³', ROXO, 'duvida'),
    ('conta', 'a conta', '62.200 ÷ 2.500', AZUL, 'veredito'),
    ('payoff', 'o payoff', '≈25 POR SEGUNDO', VERM, 'susto'),
    ('cta', 'o próximo raio-x', 'SEGUE A CONTA', VERDE, 'vitoria'),
    ('calma', 'calma', 'NÃO É TODO DIA', VERDE, 'ironia'),
    ('comportas', 'as comportas', 'ABRE CONFORME O RIO', AZUL, 'neutro'),
    ('piscina_funda', 'a ressalva', 'MAIS FUNDA, MENOS', ROXO, 'duvida'),
    ('callback', 'o callback', 'ÁGUA VENCEU NA SOMA', AZUL, 'ironia'),
    ('ressalva', 'a ressalva', 'MÁXIMO × MÍNIMO', ROXO, 'veredito'),
    ('opiniao', 'minha opinião', 'RÉGUA HONESTA', VERDE, 'vitoria'),
    ('veredito', 'o veredito', 'PISCINA ATRÁS DE PISCINA', VERM, 'veredito'),
    ('fechamento', 'de novo', 'BORA DE NOVO?', AZUL, 'aposta'),
]


def plano_053(ctx, i, t, lt, dur):
    if i in (0, 19):
        itaipu(ctx, t, 1.0, etiquetas=(i == 0))
        placa(ctx, 540, 386, 780, [('Itaipu · desenho sem escala', 42, CINZA_T)])
    elif i == 1:
        itaipu(ctx, t, 1.0)
        placa(ctx, 540, 400, 820, [('dezenas de piscinas por segundo', 56, VERM)])
    elif i == 2:
        itaipu(ctx, t, .9)
        placa(ctx, 270, 400, 460, [('PISCINAS?', 56, AZUL)])
        placa(ctx, 810, 400, 460, [('FIOZINHO?', 56, ROXO)])
    elif i == 3:
        itaipu(ctx, t, .8)
        placa(ctx, 540, 400, 700, [('comenta seu chute', 56, TINTA),
                                   ('antes da conta', 46, CINZA_T)])
    elif i == 4:
        itaipu(ctx, t, .9, etiquetas=True)
        placa(ctx, 540, 386, 840, [('escoa a água que não vira energia', 50, AZUL)])
    elif i == 5:
        itaipu(ctx, t, 1.15)
        placa(ctx, 540, 400, 860, [('capacidade máxima do vertedouro', 46, CINZA_T),
                                   ('62.200 m³/s', 88, VERM)])
    elif i == 6:
        itaipu(ctx, t, 1.0)
        # cataratas mini à esquerda para comparar
        ctx.save(); ctx.translate(190, 980)
        ctx.rectangle(-110, -160, 220, 60); preencher(ctx, '#3E7D5B', lw=7)
        for k in range(6):
            x = -84 + k * 34
            ctx.rectangle(x, -100, 22, 240); preencher(ctx, '#BFE9FF', lw=4)
        ctx.arc(0, 170, 120, 0, math.pi); set_cor(ctx, (1, 1, 1, .85)); ctx.fill()
        ctx.restore()
        placa(ctx, 620, 400, 760, [('40× a vazão média', 64, AZUL),
                                   ('das Cataratas do Iguaçu', 52, TINTA)])
        etiqueta(ctx, 190, 760, 190, 860, ['CATARATAS', 'média'])
    elif i == 7:
        piscina(ctx, 560, 820, 800, t)
        cota(ctx, 160, 960, 560, '50 m')
        ctx.save(); ctx.translate(1010, 820); ctx.rotate(math.pi / 2)
        cota(ctx, -208, 208, 0, '')
        ctx.restore()
        texto(ctx, '25 m', 1010, 820, 48, AZUL, contorno=0)
    elif i == 8:
        piscina(ctx, 560, 740, 780, t, rotulo=False)
        # corte lateral: profundidade mínima
        ctx.rectangle(220, 1120, 640, 130); preencher(ctx, '#5FC2F2', lw=8)
        ctx.rectangle(220, 1250, 640, 26); preencher(ctx, CREME, lw=6)
        cota(ctx, 220, 860, 1330, '')
        texto(ctx, 'fundura mínima: 2 m → 2.500 m³', 540, 1052, 52, ROXO,
              contorno=0)
    elif i == 9:
        itaipu(ctx, t, 1.0)
        placa(ctx, 540, 400, 880, [('62.200 m³/s ÷ 2.500 m³', 66, AZUL),
                                   ('vazão ÷ volume da piscina-régua', 46, CINZA_T)])
    elif i == 10:
        mini_piscinas(ctx, lt)
        placa(ctx, 540, 470, 860, [('≈ 25 piscinas olímpicas', 72, VERM),
                                   ('despejadas por segundo', 54, TINTA)])
        placa(ctx, 540, 1290, 700, [('na capacidade máxima', 48, CINZA_T)])
    elif i == 11:
        itaipu(ctx, t, .9)
        placa(ctx, 540, 400, 780, [('segue o Engenharia Invisível', 54, VERDE),
                                   ('próximo raio-x', 48, TINTA)])
        check(ctx, 920, 560, 1.0)
    elif i == 12:
        itaipu(ctx, t, .22)
        placa(ctx, 540, 400, 840, [('capacidade máxima', 60, VERDE),
                                   ('não é despejo de todo dia', 52, TINTA)])
    elif i == 13:
        itaipu(ctx, t, .65, etiquetas=True)
        placa(ctx, 540, 386, 820, [('a comporta abre conforme o rio', 54, AZUL)])
    elif i == 14:
        piscina(ctx, 560, 700, 740, t, rotulo=False)
        ctx.rectangle(240, 1040, 600, 210); preencher(ctx, '#1668A8', lw=8)
        ctx.rectangle(240, 1040, 600, 70); preencher(ctx, '#5FC2F2', lw=6)
        texto(ctx, 'mais funda = mais água', 540, 985, 52, ROXO, contorno=0)
        placa(ctx, 540, 1310, 760, [('e essa conta diminui', 52, TINTA)])
    elif i == 15:
        itaipu(ctx, t, .95)
        for k in range(3):
            bx = 170 + k * 120
            ctx.move_to(bx - 48, 1080); ctx.line_to(bx + 48, 1080)
            ctx.line_to(bx + 37, 1200); ctx.line_to(bx - 37, 1200)
            ctx.close_path(); preencher(ctx, AZUL, lw=7)
            ctx.rectangle(bx - 48, 1080, 96, 24); preencher(ctx, AGUA_C, lw=6)
        placa(ctx, 660, 400, 700, [('igual aos baldes de antes', 52, TINTA),
                                   ('a água venceu na soma', 56, AZUL)])
    elif i == 16:
        itaipu(ctx, t, 1.0)
        placa(ctx, 540, 400, 880, [('capacidade MÁXIMA do vertedouro', 52, VERM),
                                   ('÷ piscina de volume MÍNIMO', 52, ROXO)])
    elif i == 17:
        piscina(ctx, 560, 800, 800, t)
        check(ctx, 920, 520, 1.05)
        placa(ctx, 500, 1240, 780, [('piscina olímpica: régua honesta', 54, VERDE)])
    elif i == 18:
        itaipu(ctx, t, 1.15)
        placa(ctx, 540, 400, 880, [('piscina atrás de piscina, sem dó', 58, VERM)])


EPISODIOS = {
    'ei-051': (CENAS_051, plano_051),
    'ei-052': (CENAS_052, plano_052),
    'ei-053': (CENAS_053, plano_053),
}


def quadro(ctx, ep, cenas_tl, palavras, t_global):
    """Um quadro completo: fundo, cabeçalho, plano, legenda, assinatura.
    cenas_tl: linha_do_tempo do relatório; palavras: palavras_no_tempo."""
    tabela, plano = EPISODIOS[ep]
    i = 0
    for k, c in enumerate(cenas_tl):
        if t_global >= c['inicio']:
            i = k
    c = cenas_tl[i]
    lt = t_global - c['inicio']
    modo, rot, palavra, cor_pal, expr = tabela[i]
    assert modo == c['modo'], (ep, i, modo, c['modo'])
    fundo(ctx)
    cabecalho(ctx, i + 1, rot, palavra, cor_pal)
    # soco de zoom de entrada + aproximação lenta (como a montagem)
    z = 1 + .05 * max(0, 1 - lt / .16) + .03 * min(1, lt / max(c['dur'], .1))
    ctx.save()
    ctx.translate(W / 2, 860); ctx.scale(z, z); ctx.translate(-W / 2, -860)
    plano(ctx, i, t_global, lt, c['dur'])
    ctx.restore()
    palavras_cena = [(p['palavra'], p['inicio'] - c['inicio'],
                      p['fim'] - c['inicio'])
                     for p in palavras if p['cena'] == i]
    legenda_placa(ctx, palavras_cena, lt)
    assinatura(ctx, t_global, expr)
