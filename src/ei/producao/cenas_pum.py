"""Pum mundial (variante do EI-001, experimento E9) — direção rigor.

Mesma direção aprovada em 30/12/2026 (docs/DIRECAO_ARTE_RIGOR.md,
prova do EI-049/EI-050): objeto pela geometria real, fundo claro
quente de papel pautado, cena numerada com palavra gigante, placas
de projeto, assinatura em faixa tinta com grade, Capitão Prancheta
Viva vazando da faixa e carimbo. Objetos centrais: o copinho de café
(tronco de cone com borda e nível), o cubo isométrico com cota ao
lado do prédio de andares contáveis e a vaca (corpo manchado,
focinho rosa, chifres, pernas) — reconhecíveis sem etiqueta. A conta
entra como objeto-documento: recibo/placar de papel com as linhas da
multiplicação e carimbo, não cartão solto.

Números desenhados aqui são os do roteiro (conferidos por
fatos.conferir a partir de calculos/afirmacoes); constante de desenho
é só proporção. Placa tinta da legenda em y≈1262–1452 e faixa de
assinatura em y=1612, como na prova-rigor.
"""
import math
import random

from .desenho import (boneco, chama, clamp, copo, cor, cubo_iso,
                      ease_out_back, ease_out_cubic, largura_texto, nuvem,
                      pop, predio, preencher, ret_arredondado, set_cor,
                      seta, terra, texto, vaca)
from .mascote import mascote

W, H, CX = 1080, 1920, 540
PAPEL = '#FFF6E9'
TINTA = '#171233'
VERDE = '#1E8A3C'
VERDE_E = '#14632A'
VERDE_C = '#7ED491'
AZUL = '#2456C8'
VERMELHO = '#B3371F'
AMARELO = '#FFD23F'
CREME = '#F3E3C2'
MARROM_TXT = '#5A4A3A'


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
    if larg > 880:  # margem do QA de texto com o zoom da montagem
        tam = tam * 880 / larg
    texto(ctx, palavra, 60, 232, tam, cor_palavra, ancora='esquerda',
          contorno=0)
    ctx.save()
    ctx.translate(66, 298)
    ctx.rotate(-.012)
    ret_arredondado(ctx, 0, 0, min(430, larg * tam / 118), 16, 8)
    preencher(ctx, VERDE, lw=0)
    ctx.restore()


def _placa(ctx, x, y, w, h, rotulo, fundo='branco', cor_txt=TINTA,
           tam=52, giro=0.0, sub=None):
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
    preencher(ctx, VERDE, lw=0)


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
    ctx.rectangle(0, y0, W, 12)  # régua na cor da conta
    preencher(ctx, VERDE, lw=0)
    for gx in range(27, W, 54):
        ctx.rectangle(gx, y0, 4, 22)
        preencher(ctx, VERDE_C, lw=0)
    mascote(ctx, 178, 1912, 348, t, expressao=expressao, falando=True,
            olhar=(.55, -.5))
    texto(ctx, 'ENGENHARIA', 672, 1726, 82, 'branco', contorno=0)
    texto(ctx, 'INVISÍVEL', 672, 1814, 82, VERDE_C, contorno=0)
    ctx.save()
    ctx.translate(856, 1888)
    ctx.rotate(-.055)
    ret_arredondado(ctx, -196, -40, 392, 80, 14)
    set_cor(ctx, (*cor(VERDE), .16))
    ctx.fill_preserve()
    set_cor(ctx, VERDE_C)
    ctx.set_line_width(5)
    ctx.stroke()
    texto(ctx, 'a conta aparece', 0, 2, 44, '#D8F5DE', contorno=0)
    ctx.restore()
    texto(ctx, '@engenhariainvisivelraiox', 452, 1888, 26, '#9FB4E8',
          contorno=0)


def _chao(ctx, y=1180):
    ctx.rectangle(0, y, W, 1262 - y)
    preencher(ctx, '#BFE3C8', lw=0)
    ctx.move_to(0, y)
    ctx.line_to(W, y)
    preencher(ctx, None, lw=8)


def _documento(ctx, t, linhas, carimbo_txt, y=430, h=560):
    """Objeto-documento: recibo de papel pautado com a conta em linhas."""
    k = pop(t, .45)
    ctx.save()
    ctx.translate(CX, y + h / 2)
    ctx.scale(k, k)
    ctx.rotate(-.015)
    ret_arredondado(ctx, -400 + 14, -h / 2 + 16, 800, h, 18)
    preencher(ctx, (0.09, .07, .2, .20), lw=0)
    ret_arredondado(ctx, -400, -h / 2, 800, h, 18)
    preencher(ctx, 'branco', lw=8)
    for i, (esq, dir_, cor_linha) in enumerate(linhas):
        yy = -h / 2 + 105 + i * 118
        if i:
            set_cor(ctx, (0.55, .65, .95, .35))
            ctx.set_line_width(3)
            ctx.move_to(-360, yy - 58)
            ctx.line_to(360, yy - 58)
            ctx.stroke()
        texto(ctx, esq, -360, yy, 56, MARROM_TXT, ancora='esquerda',
              contorno=0, largura_max=430)
        texto(ctx, dir_, 360, yy, 62, cor_linha, ancora='direita',
              contorno=0, largura_max=430)
    # carimbo inclinado do veredito sobre o documento
    kk = ease_out_back(clamp((t - .55) / .4))
    if kk > 0:
        ctx.save()
        ctx.translate(210, h / 2 - 105)
        ctx.rotate(-.14)
        ctx.scale(kk, kk)
        ret_arredondado(ctx, -215, -52, 430, 104, 16)
        set_cor(ctx, (*cor(VERMELHO), .12))
        ctx.fill_preserve()
        set_cor(ctx, VERMELHO)
        ctx.set_line_width(7)
        ctx.stroke()
        texto(ctx, carimbo_txt, 0, 2, 54, VERMELHO, contorno=0,
              largura_max=400)
        ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- modos
def _abertura(ctx, t, dur, v):
    _chao(ctx)
    k = pop(t, .4)
    copo(ctx, 360, 860, 620 * k, nivel=.95 * ease_out_cubic(t / .8))
    for i in range(3):
        tt = (t * .7 + i / 3) % 1
        nuvem(ctx, 360 + (i - 1) * 110, 520 - tt * 190, 42 + 26 * tt,
              'verde', t, seed=i + 9, alfa=1 - tt)
    # multidão esperando a multiplicação, à direita do copinho
    for i in range(6):
        x = 660 + (i % 3) * 150
        y = 900 + (i // 3) * 250
        boneco(ctx, x, y, 230, 'surpreso' if t > .5 else 'feliz', None,
               t + i, cor_corpo=['ciano', 'rosa', 'laranja'][i % 3])
    _placa(ctx, 360, 1160, 430, 105, 'um copinho de café', tam=50,
           giro=-.02)


def _spoiler(ctx, t, dur, v):
    _chao(ctx)
    vaca(ctx, 400, 1180, 680, t, boca_aberta=True)
    k = ease_out_back(clamp((t - .25) / .5))
    if k > 0:
        nuvem(ctx, 845, 520, 155 * k, 'verde', t, seed=31)
        texto(ctx, 'BURP!', 845, 520, 84 * k, VERMELHO, contorno=14 * k)
    _placa(ctx, 300, 1150, 460, 105, 'spoiler da conta', tam=52, giro=.02)


def _conta(ctx, t, dur, v):
    _documento(ctx, t, [
        ('um pum', '50 mL', AZUL),
        ('humanidade', '× 8 bilhões', AZUL),
        ('total', '400 milhões L', VERDE_E),
    ], 'CONFERIDO')
    _placa(ctx, CX, 1130, 640, 105, 'a conta no recibo', tam=52)


def _cubo(ctx, t, dur, v, com_predio=False):
    _chao(ctx)
    chao = 1180
    px_m = (300 if com_predio else 400) / 74
    k = ease_out_back(t / .7)
    ev = 74 * px_m * k
    largura = ev / .58
    xc = CX - (170 if com_predio else 30)
    cubo_iso(ctx, xc, chao, largura, 'verde')
    if k > .9:
        xm = max(80, xc - largura * .5 - 55)
        y0 = chao - .29 * largura
        y1 = y0 - ev
        seta(ctx, xm, y0, xm, y1, VERMELHO, lw=10)
        seta(ctx, xm, y1, xm, y0, VERMELHO, lw=10)
        _placa(ctx, xm + 95, y1 - 78, 240, 100, '74 m', tam=64,
               cor_txt=VERMELHO)
    if com_predio:
        kk = ease_out_back(clamp((t - .2) / .6))
        h_pred = 20 * 3.0 * px_m * kk
        predio(ctx, CX + 310, chao, 225, h_pred, 20)
        if kk > .9:
            _placa(ctx, CX + 320, chao - h_pred - 72, 330, 100,
                   '20 andares', tam=54)
        _placa(ctx, 330, 1130, 560, 105, 'segue a próxima conta',
               fundo=VERDE, cor_txt='branco', tam=50, giro=-.02)


def _ressalva(ctx, t, dur, v):
    _chao(ctx)
    k = pop(t, .4)
    copo(ctx, 330, 880, 520 * k, nivel=.95)
    copo(ctx, 750, 880, 640 * k, nivel=.95)
    _placa(ctx, 330, 1150, 380, 110, '50 mL', sub='na conta', tam=62,
           cor_txt=AZUL)
    _placa(ctx, 750, 1150, 380, 110, '90 mL', sub='medido', tam=62,
           cor_txt=VERMELHO)


def _vaca_conta(ctx, t, dur, v):
    _chao(ctx)
    vaca(ctx, 400, 1180, 640, t, boca_aberta=True)
    for i in range(4):
        tt = (t * .55 + i / 4) % 1
        nuvem(ctx, 800 + 40 * tt, 820 - 330 * tt, 40 + 60 * tt, 'verde',
              t, seed=i + 20, alfa=1 - tt)
    _placa(ctx, CX, 430, 860, 150, '300 milhões m³/dia',
           sub='só o metano do gado', tam=76, cor_txt=VERDE_E)


def _payoff(ctx, t, dur, v):
    # grade de cubinhos: 1 da humanidade contra 750 do gado
    _placa(ctx, 240, 430, 400, 130, 'HUMANOS', sub='todo o gás', tam=56,
           cor_txt=AZUL)
    cubo_iso(ctx, 240, 700, 130 * pop(t, .4), 'verde')
    texto(ctx, '1×', 240, 790, 84, VERDE_E, contorno=0)
    _placa(ctx, 740, 430, 520, 130, 'BOIS E VACAS',
           sub='só o metano, por dia', tam=56, cor_txt=VERMELHO)
    n, cols, tam = 750, 25, 17
    mostrar = int(n * ease_out_cubic(t / max(.8, dur * .75)))
    for i in range(mostrar):
        r, c = divmod(i, cols)
        x = 505 + c * tam + (r % 2) * 4
        y = 545 + r * tam
        ctx.rectangle(x, y, tam - 4, tam - 4)
        set_cor(ctx, cor('verde', .95))
        ctx.fill()
    texto(ctx, f'{mostrar}×', 740, 1130, 120, VERMELHO, contorno=0)
    # Capitão grande reagindo ao payoff (reação declarada no roteiro)
    mascote(ctx, 215, 1245, 470, t, expressao='susto', olhar=(.7, -.4))


def _arroto(ctx, t, dur, v):
    _chao(ctx)
    vaca(ctx, 400, 1180, 660, t, boca_aberta=True)
    k = ease_out_back(clamp((t - .3) / .5))
    if k > 0:
        nuvem(ctx, 845, 560, 170 * k, 'verde', t, seed=31)
        texto(ctx, 'BURP!', 845, 560, 88 * k, VERMELHO, contorno=14 * k)
        seta(ctx, 700, 700, 820, 640, VERMELHO, lw=12)
    _placa(ctx, 320, 1140, 520, 105, 'sai pela frente', tam=54, giro=.02)


def _raiox(ctx, t, dur, v):
    boneco(ctx, CX, 1200, 780, 'surpreso', None, t, cor_corpo='#0B4F6C')
    by = 1200 - .44 * 780
    g_r = 165 + 10 * math.sin(t * 6)
    ctx.arc(CX, by, g_r, 0, 2 * math.pi)
    preencher(ctx, (*cor(AZUL), .14), lw=8, stroke=cor(AZUL))
    gases = v.get('gases', ['H₂', 'CO₂', 'N₂', 'CH₄'])
    cores = [AZUL, VERMELHO, MARROM_TXT, VERDE_E]
    pos = [(255, 560), (825, 600), (275, 1010), (805, 1050)]
    passo = max(.4, dur * .8 / max(1, len(gases)))
    for i, g in enumerate(gases):
        ti = t - i * passo
        if ti < 0:
            continue
        k = ease_out_back(ti / .45)
        x, y = pos[i % 4]
        y += math.sin(t * 2 + i) * 16
        ctx.arc(x, y, 140 * k, 0, 2 * math.pi)
        preencher(ctx, 'branco', lw=8, stroke=cor(cores[i % 4]))
        texto(ctx, g, x, y, 84 * k, cores[i % 4], contorno=0)


def _chama(ctx, t, dur, v):
    nuvem(ctx, 370, 760, 200, 'verde', t, seed=3)
    k = ease_out_back(clamp((t - .4) / .5))
    if k > 0:
        chama(ctx, 740, 1020, 560 * k, t)
    _placa(ctx, CX, 1140, 700, 105, 'só na mistura certa', tam=54,
           giro=-.02)


def _some(ctx, t, dur, v):
    terra(ctx, CX, 800, 350, rot=t * .2)
    px, py = CX + 120, 700
    ctx.arc(px, py, 4, 0, 2 * math.pi)
    set_cor(ctx, VERDE)
    ctx.fill()
    a = t * 2.2
    lx, ly = CX + math.cos(a) * 160, 760 + math.sin(a) * 120
    ctx.arc(lx, ly, 110, 0, 2 * math.pi)
    preencher(ctx, (1, 1, 1, .18), lw=14)
    ctx.move_to(lx + 78, ly + 78)
    ctx.line_to(lx + 170, ly + 170)
    preencher(ctx, None, lw=34)
    ctx.move_to(lx + 78, ly + 78)
    ctx.line_to(lx + 170, ly + 170)
    preencher(ctx, None, lw=18, stroke=cor(VERMELHO))
    _placa(ctx, CX, 1150, 640, 105, 'o do vizinho, você sente', tam=50)


def _placar(ctx, t, dur, v):
    _documento(ctx, t, [
        ('humanidade', '0', AZUL),
        ('vacas', '1', VERMELHO),
        ('veredito', 'perdeu feio', VERDE_E),
    ], 'DERROTA', y=430, h=560)
    mascote(ctx, 215, 1245, 460, t, expressao='veredito', olhar=(.6, -.5))
    vaca(ctx, 820, 1245, 380, t)


def _fechamento(ctx, t, dur, v):
    terra(ctx, CX, 820, 300 * (0.6 + 0.4 * ease_out_back(t / .6)),
          rot=t * .25)
    for i in range(6):
        a = t * .9 + i * math.pi / 3
        vaca(ctx, CX + math.cos(a) * 385, 820 + math.sin(a) * 385 + 40,
             115, t + i)
    _placa(ctx, CX, 1160, 700, 105, 'elas já soltaram outro pedaço',
           tam=50)


_MODOS = {
    'abertura': _abertura, 'spoiler': _spoiler, 'conta': _conta,
    'cubo': lambda c, t, d, v: _cubo(c, t, d, v),
    'predio': lambda c, t, d, v: _cubo(c, t, d, v, com_predio=True),
    'ressalva': _ressalva, 'vaca': _vaca_conta, 'payoff': _payoff,
    'arroto': _arroto, 'raiox': _raiox, 'chama': _chama, 'some': _some,
    'placar': _placar, 'fechamento': _fechamento,
}

_CORES_PALAVRA = {'abertura': VERMELHO, 'spoiler': VERMELHO,
                  'payoff': VERMELHO, 'placar': VERMELHO}


def pum(ctx, t, dur, v):
    """Cena da variante do EI-001: v traz modo/palavra/rotulo/mascote/_n."""
    modo = v.get('modo', 'abertura')
    _fundo(ctx)
    _cabecalho(ctx, v.get('_n', '--'), v.get('rotulo', modo),
               v.get('palavra', ''), _CORES_PALAVRA.get(modo, AZUL))
    _MODOS[modo](ctx, t, dur, v)
    _placa_legenda(ctx)
    _assinatura(ctx, t, v.get('mascote', 'neutro'))


def capa_pum(ctx, t=1.2):
    """Capa-cartaz: Capitão grande + vaca/cubo (geometria real) + placa
    de até 4 palavras. Arquivo separado da postagem, sem legenda."""
    _fundo(ctx)
    _placa(ctx, CX, 300, 900, 230, 'PERDE PRA VACA', fundo=VERMELHO,
           cor_txt='branco', tam=118, giro=-.02)
    _chao(ctx, y=1450)
    cubo_iso(ctx, 855, 1450, 320, 'verde')
    vaca(ctx, 715, 1450, 470, t, boca_aberta=True)
    nuvem(ctx, 905, 800, 115, 'verde', t, seed=31)
    texto(ctx, 'BURP!', 905, 800, 64, VERMELHO, contorno=12)
    mascote(ctx, 315, 1480, 780, t, expressao='susto', olhar=(.7, -.3))
    _assinatura(ctx, t, 'susto')
