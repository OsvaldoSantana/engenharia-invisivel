"""O prédio de 20 andares (mini-série EI-058–061) — direção prova-rigor.

Mesmo objeto nas quatro partes, desenhado pela geometria dele:
fachada com grade de janelas e varandas, platibanda, caixa-d'água
cilíndrica no topo, térreo com portaria e pilotis; no corte, lajes
empilhadas, pilares alinhados, coluna de água e estacas na fundação.
Reconhecível em ~1 s sem etiqueta: é um prédio residencial brasileiro
de concreto, não um retângulo com nome.

Assinatura de marca em toda cena (docs/DIRECAO_ARTE_RIGOR.md): faixa
tinta com grade de projeto, régua na cor da conta, Capitão Prancheta
Viva vazando da faixa, carimbo "a conta aparece", fundo claro quente,
placas, palavra gigante, cena numerada — e o selo PARTE n/4 da
mini-série carimbado no canto, em toda cena.

Diálogo visual: Capitão (esquerda) × Seu Achismo (direita, o cético
de cetico.py). Quem fala ganha balão/placa com o nome; a expressão de
cada um vem do visual do roteiro (``mascote``/``cetico``).

Números na tela vêm do visual do roteiro (palavra/valor/nota,
conferidos por fatos.conferir); constante aqui é só proporção de
desenho. ``_parte`` e ``_n`` são chaves de desenho (selo e número da
cena), fora da conferência de números pelo prefixo ``_``.
"""
import math
import random

from .cetico import cetico
from .desenho import (clamp, cor, ease_out_back, ease_out_cubic,
                      largura_texto, pop, preencher, ret_arredondado,
                      set_cor, texto)
from .mascote import mascote

W, H, CX = 1080, 1920, 540
PAPEL = '#FFF6E9'
TINTA = '#171233'
TIJOLO = '#C1502E'
TIJOLO_C = '#E88A5F'
AZUL = '#2456C8'
AGUA = '#2FA8E0'
AGUA_E = '#14719E'
VIDRO = '#9ADCF5'
VIDRO_E = '#5FA8C9'
CONCRETO = '#E8E0D2'
CONCRETO_E = '#B9AE9C'
CONCRETO_D = '#8A7F6E'
VERDE = '#0E7A5F'
VERMELHO = '#B3371F'
AMARELO = '#FFD23F'
MARROM_TXT = '#5A4A3A'
CINZA_CARRO = '#31555E'


# ---------------------------------------------------------------- moldura
def _fundo(ctx):
    set_cor(ctx, PAPEL)
    ctx.paint()
    for gx in range(54, W, 108):
        set_cor(ctx, (0.55, .65, .95, .10))
        ctx.set_line_width(2)
        ctx.move_to(gx, 0)
        ctx.line_to(gx, 1612)
        ctx.stroke()


def _cabecalho(ctx, num, rotulo, palavra, cor_palavra, parte):
    texto(ctx, f'// {num} — {rotulo}', 64, 92, 42, '#8A6A4F',
          ancora='esquerda', contorno=0)
    tam = 118
    larg = largura_texto(ctx, palavra, tam)
    if larg > 650:      # selo PARTE ocupa o canto direito
        tam = tam * 650 / larg
    texto(ctx, palavra, 60, 232, tam, cor_palavra, ancora='esquerda',
          contorno=0)
    ctx.save()
    ctx.translate(66, 298)
    ctx.rotate(-.012)
    ret_arredondado(ctx, 0, 0, min(430, larg * tam / 118), 16, 8)
    preencher(ctx, TIJOLO, lw=0)
    ctx.restore()
    if parte:           # selo da mini-série, carimbado em toda cena
        ctx.save()
        ctx.translate(892, 150)
        ctx.rotate(.07)
        ret_arredondado(ctx, -150, -62, 300, 124, 18)
        set_cor(ctx, (*cor(VERMELHO), .10))
        ctx.fill_preserve()
        set_cor(ctx, VERMELHO)
        ctx.set_line_width(7)
        ctx.stroke()
        texto(ctx, f'PARTE {parte}/4', 0, 4, 62, VERMELHO, contorno=0)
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
    preencher(ctx, TIJOLO, lw=0)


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
    ctx.rectangle(0, y0, W, 12)
    preencher(ctx, TIJOLO, lw=0)
    for gx in range(27, W, 54):
        ctx.rectangle(gx, y0, 4, 22)
        preencher(ctx, TIJOLO_C, lw=0)
    mascote(ctx, 178, 1912, 348, t, expressao=expressao, falando=True,
            olhar=(.55, -.5))
    texto(ctx, 'ENGENHARIA', 672, 1726, 82, 'branco', contorno=0)
    texto(ctx, 'INVISÍVEL', 672, 1814, 82, TIJOLO_C, contorno=0)
    ctx.save()
    ctx.translate(856, 1888)
    ctx.rotate(-.055)
    ret_arredondado(ctx, -196, -40, 392, 80, 14)
    set_cor(ctx, (*cor(TIJOLO), .16))
    ctx.fill_preserve()
    set_cor(ctx, TIJOLO_C)
    ctx.set_line_width(5)
    ctx.stroke()
    texto(ctx, 'a conta aparece', 0, 2, 44, '#FFD9C4', contorno=0)
    ctx.restore()
    texto(ctx, '@engenhariainvisivelraiox', 452, 1888, 26, '#9FB4E8',
          contorno=0)


def _etiqueta(ctx, x, y, rotulo, alvo_x, alvo_y, tam=38):
    ctx.move_to(alvo_x, alvo_y)
    ctx.line_to(x, y + 26)
    set_cor(ctx, TINTA)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.arc(alvo_x, alvo_y, 8, 0, 2 * math.pi)
    set_cor(ctx, TINTA)
    ctx.fill()
    texto(ctx, rotulo, x, y, tam, TINTA, contorno=0)


def _cota_v(ctx, x, y1, y2, rotulo, cor_cota=AZUL, tam=58):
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
        _placa(ctx, x, (y1 + y2) / 2, 270, 96, rotulo, tam=tam)


def _cota_h(ctx, x1, x2, y, rotulo, cor_cota=AZUL, tam=58):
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


def _balao(ctx, x, y, rotulo, t, tam=52, nome=None):
    k = ease_out_back(clamp(t / .35))
    if k <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    larg = max(300, largura_texto(ctx, rotulo, tam) + 90)
    ret_arredondado(ctx, -larg / 2, -58, larg, 116, 30)
    preencher(ctx, 'branco', lw=7)
    ctx.move_to(-30, 52)
    ctx.line_to(-70, 120)
    ctx.line_to(24, 52)
    ctx.close_path()
    preencher(ctx, 'branco', lw=7)
    if nome:
        texto(ctx, nome, 0, -86, 36, VERMELHO, contorno=0)
    texto(ctx, rotulo, 0, 2, tam, TINTA, contorno=0, largura_max=larg - 50)
    ctx.restore()


# ------------------------------------------------------------------ prédio
def _caixa_dagua(ctx, cx, y_topo, w, h, nivel=1.0):
    """Caixa cilíndrica no topo: corpo, tampa cônica baixa, anéis."""
    ctx.rectangle(cx - w / 2, y_topo, w, h)
    preencher(ctx, '#DCEBF2', lw=7)
    ctx.save()
    ctx.rectangle(cx - w / 2, y_topo, w, h)
    ctx.clip()
    ctx.rectangle(cx - w / 2, y_topo + h * (1 - nivel), w, h * nivel)
    preencher(ctx, AGUA, lw=0)
    for i in range(1, 4):
        ctx.move_to(cx - w / 2, y_topo + h * i / 4)
        ctx.line_to(cx + w / 2, y_topo + h * i / 4)
        set_cor(ctx, (0.09, .07, .2, .25))
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()
    ctx.move_to(cx - w / 2 - 14, y_topo)
    ctx.line_to(cx, y_topo - h * .34)
    ctx.line_to(cx + w / 2 + 14, y_topo)
    ctx.close_path()
    preencher(ctx, TIJOLO, lw=7)


def _predio(ctx, t, cx=CX, y_base=1240, w=470, h=760, andares=20,
            destaque=None, balanco=0.0, janelas_acesas=0.0):
    """Fachada frontal do prédio da série. (cx, y_base) = base;
    w/h = corpo. ``destaque``: 'caixa' | 'terreo' | 'topo' acende a
    parte da conta. ``balanco`` inclina no vento (rad, pequeno)."""
    ctx.save()
    ctx.translate(cx, y_base)
    ctx.rotate(balanco)
    ctx.translate(-cx, -y_base)
    x0, y0 = cx - w / 2, y_base - h
    # sombra no chão
    ctx.save(); ctx.translate(cx, y_base + 8); ctx.scale(1, .10)
    ctx.arc(0, 0, w * .62, 0, 2 * math.pi); ctx.restore()
    set_cor(ctx, (0.09, .07, .2, .18)); ctx.fill()
    # corpo
    ctx.rectangle(x0, y0, w, h)
    preencher(ctx, CONCRETO, lw=8)
    # lateral em sombra (volume sem perspectiva falsa)
    ctx.rectangle(x0 + w * .86, y0, w * .14, h)
    preencher(ctx, CONCRETO_E, lw=0)
    ctx.move_to(x0 + w * .86, y0); ctx.line_to(x0 + w * .86, y_base)
    set_cor(ctx, TINTA); ctx.set_line_width(5); ctx.stroke()
    # platibanda + caixa-d'água
    ctx.rectangle(x0 - 12, y0 - 26, w + 24, 30)
    preencher(ctx, TIJOLO, lw=7)
    _caixa_dagua(ctx, cx + w * .18, y0 - 26 - 118, w * .44, 118,
                 nivel=.92)
    if destaque == 'caixa':
        ctx.save()
        ctx.set_dash([18, 12], -t * 90)
        ret_arredondado(ctx, cx + w * .18 - w * .30, y0 - 196, w * .60, 186, 24)
        preencher(ctx, None, lw=8, stroke=cor(VERMELHO))
        ctx.restore()
    # grade de janelas + varandas
    rnd = random.Random(20)
    cols = 5
    alt_andar = (h - 92) / andares
    for a in range(andares):
        ya = y0 + 14 + a * alt_andar
        # faixa da laje
        ctx.move_to(x0, ya + alt_andar - 3)
        ctx.line_to(x0 + w, ya + alt_andar - 3)
        set_cor(ctx, (0.09, .07, .2, .16)); ctx.set_line_width(3); ctx.stroke()
        for c in range(cols):
            jx = x0 + 26 + c * (w - 52) / (cols - 1) - 30
            acesa = rnd.random() < janelas_acesas
            ctx.rectangle(jx, ya + 4, 60, alt_andar - 12)
            preencher(ctx, AMARELO if acesa else VIDRO, lw=4)
            ctx.move_to(jx + 30, ya + 4); ctx.line_to(jx + 30, ya + alt_andar - 8)
            set_cor(ctx, TINTA); ctx.set_line_width(3); ctx.stroke()
            if c in (1, 3):     # varanda com guarda-corpo
                ctx.rectangle(jx - 8, ya + alt_andar - 14, 76, 8)
                preencher(ctx, CONCRETO_D, lw=3)
                for gx in range(5):
                    ctx.move_to(jx - 4 + gx * 18, ya + alt_andar - 14)
                    ctx.line_to(jx - 4 + gx * 18, ya + alt_andar - 30)
                    set_cor(ctx, TINTA); ctx.set_line_width(3); ctx.stroke()
    # térreo: pilotis, portaria envidraçada, marquise
    yt = y_base - 92
    ctx.rectangle(x0, yt, w, 92)
    preencher(ctx, '#CBBFA8', lw=7)
    for i in range(4):
        px = x0 + 34 + i * (w - 68) / 3
        ctx.rectangle(px - 15, yt, 30, 92)
        preencher(ctx, CONCRETO_E, lw=5)
    ctx.rectangle(cx - 86, yt + 16, 172, 76)
    preencher(ctx, VIDRO_E, lw=6)
    ctx.move_to(cx, yt + 16); ctx.line_to(cx, yt + 92)
    set_cor(ctx, TINTA); ctx.set_line_width(5); ctx.stroke()
    ctx.rectangle(cx - 130, yt - 4, 260, 16)
    preencher(ctx, TIJOLO, lw=5)
    if destaque == 'terreo':
        ctx.save()
        ctx.set_dash([18, 12], -t * 90)
        ret_arredondado(ctx, x0 - 16, yt - 22, w + 32, 126, 24)
        preencher(ctx, None, lw=8, stroke=cor(VERMELHO))
        ctx.restore()
    ctx.restore()


def _corte(ctx, t, cx=CX, y_base=1240, w=560, h=820, andares=10,
           destaque=None, nivel_caixa=.92, setas_carga=0.0):
    """Corte esquemático (objeto-documento): lajes, pilares alinhados,
    caixa no topo, coluna de água, fundação com estacas. Andares do
    desenho são amostra do empilhamento, não contagem da conta."""
    x0, y0 = cx - w / 2, y_base - h
    # solo + estacas
    ctx.rectangle(60, y_base, W - 120, 14)
    preencher(ctx, CONCRETO_D, lw=0)
    for i in range(4):
        ex = x0 + 60 + i * (w - 120) / 3
        ctx.rectangle(ex - 17, y_base + 14, 34, 96)
        preencher(ctx, CONCRETO_E, lw=5)
        ctx.move_to(ex - 17, y_base + 110); ctx.line_to(ex, y_base + 142)
        ctx.line_to(ex + 17, y_base + 110); ctx.close_path()
        preencher(ctx, CONCRETO_E, lw=5)
    ctx.rectangle(x0 - 16, y_base - 30, w + 32, 32)   # bloco de fundação
    preencher(ctx, CONCRETO_D, lw=6)
    # caixa + barrilete
    _caixa_dagua(ctx, cx, y0 - 128, w * .52, 128, nivel=nivel_caixa)
    # corpo do corte
    ctx.rectangle(x0, y0, w, h - 30)
    preencher(ctx, '#FBF3E2', lw=8)
    alt = (h - 30) / andares
    pilares_x = [x0 + 60 + i * (w - 120) / 3 for i in range(4)]
    for a in range(andares):
        ya = y0 + a * alt
        ctx.rectangle(x0, ya + alt - 12, w, 12)       # laje
        preencher(ctx, CONCRETO_E, lw=4)
        for px in pilares_x:                          # pilar do andar
            ctx.rectangle(px - 16, ya, 32, alt - 12)
            preencher(ctx, TIJOLO_C if destaque == 'pilar' else CONCRETO_D,
                      lw=4)
        # morador-escala num andar sim outro não
        if a % 3 == 1:
            mx = x0 + w * .68
            ctx.arc(mx, ya + alt - 44, 13, 0, 2 * math.pi)
            preencher(ctx, '#F2C49B', lw=4)
            ctx.move_to(mx, ya + alt - 31); ctx.line_to(mx, ya + alt - 12)
            set_cor(ctx, TINTA); ctx.set_line_width(7); ctx.stroke()
    if destaque == 'coluna':
        # coluna de água da caixa ao térreo, com chuveiros nas pontas
        ctx.rectangle(cx - 15, y0 - 10, 30, h - 40)
        preencher(ctx, AGUA, lw=5)
        for yy, rot in ((y0 + 60, 'último andar'), (y_base - 110, 'térreo')):
            ctx.move_to(cx + 15, yy); ctx.line_to(cx + 120, yy)
            ctx.line_to(cx + 120, yy + 34)
            preencher(ctx, None, lw=10, stroke=cor(AGUA_E))
            ctx.move_to(cx + 92, yy + 34); ctx.line_to(cx + 148, yy + 34)
            ctx.line_to(cx + 132, yy + 62); ctx.line_to(cx + 108, yy + 62)
            ctx.close_path(); preencher(ctx, CONCRETO_D, lw=5)
            for g in range(5):
                k = (t * 1.6 + g / 5) % 1
                ctx.arc(cx + 100 + g * 11, yy + 72 + k * 56, 6, 0, 2 * math.pi)
                set_cor(ctx, (*cor(AGUA), .9 - k * .6)); ctx.fill()
            _etiqueta(ctx, cx + 238, yy + 20, rot, cx + 130, yy + 40)
    if setas_carga > 0:
        # setas de carga descendo pelos pilares, crescendo p/ o térreo
        for px in pilares_x:
            for a in range(andares):
                ya = y0 + a * alt + alt / 2
                comp = (14 + 46 * (a + 1) / andares) * setas_carga
                ctx.move_to(px, ya - comp / 2); ctx.line_to(px, ya + comp / 2)
                set_cor(ctx, VERMELHO); ctx.set_line_width(8); ctx.stroke()
                ctx.move_to(px - 13, ya + comp / 2 - 16)
                ctx.line_to(px + 13, ya + comp / 2 - 16)
                ctx.line_to(px, ya + comp / 2 + 6)
                ctx.close_path(); preencher(ctx, VERMELHO, lw=0)


def _carro(ctx, x, y_base, s, t=0.0, c=CINZA_CARRO, fase=0.0):
    """Carro hatch reconhecível: carroceria, cabine envidraçada, rodas.
    (x, y_base) = centro da base; s = comprimento."""
    bob = 3 * math.sin(t * 4 + fase)
    ctx.save(); ctx.translate(x, y_base + bob)
    ctx.save(); ctx.translate(0, 4); ctx.scale(1, .14)
    ctx.arc(0, 0, s * .48, 0, 2 * math.pi); ctx.restore()
    set_cor(ctx, (0.09, .07, .2, .20)); ctx.fill()
    # cabine
    ctx.move_to(-s * .30, -s * .30)
    ctx.curve_to(-s * .26, -s * .46, -s * .10, -s * .50, s * .04, -s * .50)
    ctx.curve_to(s * .20, -s * .50, s * .30, -s * .42, s * .36, -s * .30)
    ctx.close_path(); preencher(ctx, c, lw=6)
    ctx.move_to(-s * .24, -s * .315)
    ctx.curve_to(-s * .20, -s * .435, -s * .08, -s * .465, s * .02, -s * .465)
    ctx.curve_to(s * .16, -s * .465, s * .24, -s * .41, s * .29, -s * .315)
    ctx.close_path(); preencher(ctx, VIDRO, lw=4)
    ctx.move_to(s * .02, -s * .465); ctx.line_to(s * .02, -s * .315)
    set_cor(ctx, TINTA); ctx.set_line_width(4); ctx.stroke()
    # carroceria
    ctx.move_to(-s * .50, -s * .10)
    ctx.curve_to(-s * .52, -s * .26, -s * .44, -s * .31, -s * .30, -s * .315)
    ctx.line_to(s * .38, -s * .315)
    ctx.curve_to(s * .50, -s * .30, s * .53, -s * .20, s * .50, -s * .10)
    ctx.line_to(s * .42, -s * .085)
    ctx.arc_negative(s * .30, -s * .085, s * .115, 0, math.pi)
    ctx.line_to(-s * .19, -s * .085)
    ctx.arc_negative(-s * .30, -s * .085, s * .115, 0, math.pi)
    ctx.close_path(); preencher(ctx, c, lw=6)
    # farol, maçaneta, rodas
    ctx.arc(s * .465, -s * .20, s * .035, 0, 2 * math.pi)
    preencher(ctx, AMARELO, lw=3)
    ctx.rectangle(-s * .02, -s * .27, s * .09, s * .025)
    preencher(ctx, TINTA, lw=0)
    for wx in (-s * .30, s * .30):
        ctx.arc(wx, -s * .085, s * .095, 0, 2 * math.pi)
        preencher(ctx, TINTA, lw=5)
        ctx.arc(wx, -s * .085, s * .042, 0, 2 * math.pi)
        preencher(ctx, '#D8D2C4', lw=3)
    ctx.restore()


def _dupla(ctx, t, expr_cap='neutro', expr_ach='duvida', s=560,
           y=1248, fala=None):
    mascote(ctx, 215, y, s, t, expressao=expr_cap, falando=fala == 'capitao',
            olhar=(.7, -.25))
    cetico(ctx, 872, y, s * 1.06, t, expressao=expr_ach, vira=-1)


def _seta_grande(ctx, x1, y1, x2, y2, c=VERMELHO, lw=16):
    ctx.move_to(x1, y1); ctx.line_to(x2, y2)
    set_cor(ctx, c); ctx.set_line_width(lw); ctx.stroke()
    ang = math.atan2(y2 - y1, x2 - x1)
    for da in (2.65, -2.65):
        ctx.move_to(x2, y2)
        ctx.line_to(x2 + 52 * math.cos(ang + da), y2 + 52 * math.sin(ang + da))
        set_cor(ctx, c); ctx.set_line_width(lw); ctx.stroke()


# ------------------------------------------------------------------- cena
def predio(ctx, t, dur, v):
    m = v.get('modo', 'abertura')
    palavra = v.get('palavra') or v.get('tela') or v.get('valor') or ''
    cor_palavra = {'vermelho': VERMELHO, 'azul': AZUL, 'verde': VERDE,
                   'tijolo': TIJOLO}.get(v.get('_cor'), VERMELHO)
    _fundo(ctx)
    _cabecalho(ctx, v.get('_n', '--'), v.get('rotulo', m), palavra,
               cor_palavra, v.get('_parte'))
    expr_cap = v.get('mascote', 'neutro')
    expr_ach = v.get('cetico', 'duvida')

    if m == 'abertura':
        _predio(ctx, t, cx=CX, y_base=1180, w=430, h=700)
        _dupla(ctx, t, expr_cap, expr_ach, s=500, y=1252, fala='capitao')
        if t > .4:
            _balao(ctx, 330, 420, v.get('tela', 'Bora fazer a conta!'),
                   t - .4, tam=46)
    elif m == 'spoiler':
        _predio(ctx, t, cx=430, y_base=1220, w=520, h=820,
                destaque=v.get('_destaque'))
        cetico(ctx, 880, 1248, 590, t, expressao=expr_ach, vira=-1)
        _placa(ctx, 800, 520, 480, 170, v.get('valor', ''), fundo=AMARELO,
               tam=64, giro=-.03, sub=v.get('nota'))
    elif m == 'aposta':
        _predio(ctx, t, cx=300, y_base=1220, w=360, h=640)
        cetico(ctx, 760, 1252, 700, t, expressao='aposta', vira=-1)
        _placa(ctx, 740, 430, 560, 160, v.get('valor', ''), fundo='#F6D9C8',
               tam=62, giro=.03, sub='o chute do Seu Achismo')
    elif m == 'pergunta':
        _predio(ctx, t, cx=CX, y_base=1010, w=400, h=600)
        opcoes = v.get('opcoes') or [['MAIS', 'vermelho'], ['MENOS', 'azul']]
        cores = {'vermelho': '#E63946', 'azul': AGUA_E, 'verde': VERDE}
        for i, (rot, c) in enumerate(opcoes[:2]):
            _placa(ctx, 290 + i * 500, 1140, 420, 150, rot,
                   fundo=cores.get(c, AZUL), cor_txt='branco', tam=72,
                   giro=-.03 if i == 0 else .03)
        ctx.arc(CX, 1140, 66 + 6 * math.sin(t * 6), 0, 2 * math.pi)
        preencher(ctx, AMARELO, lw=8)
        texto(ctx, 'OU', CX, 1140, 58, TINTA, contorno=0)
    elif m == 'medida':
        _predio(ctx, t, cx=470, y_base=1220, w=500, h=800,
                destaque=v.get('_destaque'))
        if v.get('_eixo') == 'largura':
            _cota_h(ctx, 220, 720, 1150, v.get('valor', ''))
        else:
            _cota_v(ctx, 815, 420, 1220, v.get('valor', ''))
        if v.get('nota'):
            _placa(ctx, 800, 470, 470, 120, v['nota'], tam=50, giro=-.02)
    elif m == 'planta':
        # planta do pavimento: retângulo, grade de pilares, núcleo
        x0, y0, w, h = 170, 480, 740, 520
        ctx.rectangle(x0, y0, w, h)
        preencher(ctx, '#FBF3E2', lw=9)
        for i in range(5):
            for j in range(4):
                px = x0 + 70 + i * (w - 140) / 4
                py = y0 + 60 + j * (h - 120) / 3
                ctx.rectangle(px - 24, py - 24, 48, 48)
                preencher(ctx, TIJOLO, lw=5)
        ctx.rectangle(CX - 110, y0 + h / 2 - 80, 220, 160)
        preencher(ctx, CONCRETO_E, lw=6)
        texto(ctx, 'elevador', CX, y0 + h / 2, 42, TINTA, contorno=0)
        _cota_h(ctx, x0, x0 + w, y0 + h + 90, v.get('valor', ''))
        if v.get('nota'):
            _placa(ctx, CX, 420, 760, 110, v['nota'], tam=52, giro=-.02)
    elif m == 'conta':
        _corte(ctx, t, cx=400, y_base=1210, w=480, h=720,
               destaque=v.get('_destaque'))
        valores = v.get('valores') or []
        y = 500
        for i, val in enumerate(valores):
            _placa(ctx, 810, y + i * 170, 430, 130, val, tam=60,
                   giro=-.02 if i % 2 == 0 else .02)
            if i < len(valores) - 1:
                texto(ctx, v.get('_operador', '×'), 810, y + i * 170 + 85,
                      64, TINTA, contorno=0)
        if v.get('resultado'):
            _placa(ctx, 810, y + len(valores) * 170, 470, 150,
                   v['resultado'], fundo=AMARELO, tam=64, giro=-.03)
    elif m == 'corte':
        _corte(ctx, t, destaque=v.get('_destaque'),
               setas_carga=ease_out_cubic(clamp(t / .8))
               if v.get('_destaque') == 'pilar' else 0.0)
        if v.get('valor'):
            _placa(ctx, CX, 430, 780, 130, v['valor'], fundo=AMARELO,
                   tam=64, giro=-.02, sub=v.get('nota'))
    elif m == 'comparacao':
        _predio(ctx, t, cx=300, y_base=1220, w=380, h=720)
        n = int(v.get('_carros', 6))
        for i in range(n):
            col, lin = i % 3, i // 3
            k = ease_out_back(clamp((t - i * .12) / .4))
            if k > 0:
                _carro(ctx, 600 + col * 185, 760 + lin * 210, 175 * k, t,
                       c=[CINZA_CARRO, '#E63946', AZUL, VERDE][i % 4],
                       fase=i)
        _placa(ctx, 780, 470, 520, 150, v.get('valor', ''), fundo=AMARELO,
               tam=62, giro=-.03, sub=v.get('nota'))
    elif m == 'payoff':
        _predio(ctx, t, cx=CX, y_base=1150, w=460, h=740,
                destaque=v.get('_destaque'), janelas_acesas=.35)
        k = ease_out_back(clamp(t / .45))
        ctx.save(); ctx.translate(CX, 500); ctx.rotate(-.04); ctx.scale(k, k)
        ret_arredondado(ctx, -480, -105, 960, 210, 30)
        set_cor(ctx, (1, .97, .92, .90)); ctx.fill_preserve()
        set_cor(ctx, VERMELHO); ctx.set_line_width(16); ctx.stroke()
        texto(ctx, v.get('valor', ''), 0, 0, 104, VERMELHO, contorno=0,
              largura_max=900)
        ctx.restore()
        _dupla(ctx, t, 'espanto', 'espanto', s=470, y=1252)
    elif m == 'trava':
        _predio(ctx, t, cx=330, y_base=1220, w=400, h=680)
        cetico(ctx, 790, 1252, 720, t, expressao='trava', vira=-1)
        mascote(ctx, 495, 1252, 430, t, expressao=expr_cap, falando=True,
                olhar=(.8, -.3))
        _balao(ctx, 790, 400, v.get('tela', 'Peraí. Prova.'), t, tam=56,
               nome='SEU ACHISMO')
    elif m == 'vento':
        rajada = .5 + .5 * math.sin(t * 2.1)
        _predio(ctx, t, cx=640, y_base=1220, w=500, h=820,
                balanco=-.006 * rajada)
        for i in range(5):      # setas de vento empurrando a fachada
            yy = 520 + i * 150
            comp = 150 + 130 * rajada * (1 - i * .1)
            _seta_grande(ctx, 90, yy, 90 + comp, yy, c=AZUL, lw=15)
        for i in range(6):      # folhas voando
            k = (t * .45 + i / 6) % 1
            ctx.save()
            ctx.translate(80 + k * 760, 460 + i * 120 + 40 * math.sin(t * 5 + i))
            ctx.rotate(t * 6 + i)
            ctx.scale(1, .45)
            ctx.arc(0, 0, 22, 0, 2 * math.pi)
            ctx.restore()
            preencher(ctx, VERDE, lw=4)
        if v.get('valor'):
            _placa(ctx, 330, 430, 520, 140, v['valor'], fundo=AMARELO,
                   tam=60, giro=-.03, sub=v.get('nota'))
    elif m == 'pressao':
        _corte(ctx, t, cx=430, y_base=1220, w=520, h=800,
               destaque='coluna')
        _placa(ctx, 830, 560, 440, 170, v.get('valor', ''), fundo=AMARELO,
               tam=60, giro=-.03, sub=v.get('nota'))
        cetico(ctx, 860, 1252, 540, t, expressao=expr_ach, vira=-1)
    elif m == 'pilar_zoom':
        # zoom no pilar do térreo: seção, carros empilhados, seta de carga
        ctx.rectangle(430, 430, 220, 790)
        preencher(ctx, CONCRETO, lw=9)
        for yy in range(500, 1180, 110):
            ctx.move_to(430, yy); ctx.line_to(650, yy)
            set_cor(ctx, (0.09, .07, .2, .18)); ctx.set_line_width(4)
            ctx.stroke()
        for i in range(4):      # barras da armadura no corte
            bx = 478 + (i % 2) * 124
            by = 500 + (i // 2) * 620
            ctx.arc(bx, by, 17, 0, 2 * math.pi)
            preencher(ctx, CONCRETO_D, lw=5)
        _seta_grande(ctx, 540, 400, 540, 560, c=VERMELHO, lw=22)
        for i in range(3):
            _carro(ctx, 215, 640 + i * 240, 300, t, fase=i,
                   c=[CINZA_CARRO, '#E63946', AZUL][i])
        _placa(ctx, 845, 620, 430, 200, v.get('valor', ''), fundo=AMARELO,
               tam=58, giro=-.03, sub=v.get('nota'))
        cetico(ctx, 860, 1252, 500, t, expressao=expr_ach, vira=-1)
    elif m == 'ressalva':
        _predio(ctx, t, cx=420, y_base=1220, w=500, h=800,
                destaque=v.get('_destaque'))
        _placa(ctx, 800, 560, 500, 220, v.get('valor', ''), tam=56,
               giro=-.02, sub=v.get('nota'))
        mascote(ctx, 830, 1252, 500, t, expressao=expr_cap, falando=True,
                olhar=(-.6, -.3))
    elif m == 'veredito':
        _predio(ctx, t, cx=CX, y_base=1180, w=470, h=760,
                destaque=v.get('_destaque'))
        k = ease_out_back(clamp(t / .4))
        ctx.save(); ctx.translate(CX, 620); ctx.rotate(-.09); ctx.scale(k, k)
        ret_arredondado(ctx, -470, -140, 940, 280, 34)
        set_cor(ctx, (1, .97, .92, .90)); ctx.fill_preserve()
        set_cor(ctx, VERMELHO); ctx.set_line_width(22); ctx.stroke()
        texto(ctx, v.get('texto', ''), 0, 0, 108, VERMELHO, contorno=0,
              largura_max=880)
        ctx.restore()
        _dupla(ctx, t, 'veredito', expr_ach, s=470, y=1252)
    elif m == 'cliffhanger':
        _predio(ctx, t, cx=430, y_base=1220, w=520, h=820,
                destaque=v.get('_destaque'), janelas_acesas=.5)
        cetico(ctx, 880, 1252, 620, t, expressao='duvida', vira=-1)
        _placa(ctx, 790, 470, 520, 180, v.get('valor', ''), fundo=TINTA,
               cor_txt=AMARELO, tam=58, giro=.03, sub=v.get('nota'))
        if t > .5:
            _balao(ctx, 655, 790, v.get('tela', 'E aí?'), t - .5, tam=50,
                   nome='SEU ACHISMO')
    elif m == 'opiniao':
        _predio(ctx, t, cx=CX, y_base=1080, w=420, h=640)
        _dupla(ctx, t, 'ironia', expr_ach, s=520, y=1252, fala='capitao')
        _placa(ctx, CX, 430, 520, 120, v.get('tela', 'EU ACHO:'), tam=64,
               giro=-.03)
    elif m == 'fechamento':
        _predio(ctx, t, cx=CX, y_base=1120, w=440, h=700,
                janelas_acesas=.4)
        _dupla(ctx, t, 'vitoria', 'convertido', s=500, y=1252,
               fala='capitao')
        _placa(ctx, CX, 440, 760, 140, v.get('texto', ''), fundo=AMARELO,
               tam=66, giro=-.03)
    else:
        _predio(ctx, t, cx=CX, y_base=1200, w=470, h=780,
                destaque=v.get('_destaque'))
        if v.get('valor'):
            _placa(ctx, CX, 450, 780, 140, v['valor'], fundo=AMARELO,
                   tam=66, giro=-.02, sub=v.get('nota'))

    _placa_legenda(ctx)
    _assinatura(ctx, t, expr_cap if expr_cap in
                ('neutro', 'espanto', 'ironia', 'veredito', 'aposta',
                 'susto', 'vitoria', 'duvida') else 'neutro')
