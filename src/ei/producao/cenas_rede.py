"""Rede de dormir e o puxão nos ganchos (Isso aguenta? #01).

Modos: gancho, aposta, pausa, dois, inclinada, raiox, sobe, parede, angulo,
metade_cima, conta, barra, esticada, dobro, tranco, parede2.
Desenho esquemático: a barriga da rede e os ângulos são exagerados para
leitura; número na tela só vem do roteiro (valores/valor/rotulo).
"""
import math

from . import H, W
from .desenho import (boneco, clamp, cor, ease_in_out, ease_out_back, ease_out_cubic, fundo, pop,
                      preencher, raiox_fundo, ret_arredondado, set_cor, seta, texto)

CX = W / 2
GANCHO_Y = 560
PAREDE_X = (120, W - 120)


def _paredes(ctx, rachada=False):
    for x in PAREDE_X:
        ctx.rectangle(x - 55, 380, 110, 760)
        preencher(ctx, '#5A6078', lw=9)
        for y in range(470, 1140, 120):      # fiadas do bloco
            ctx.move_to(x - 55, y); ctx.line_to(x + 55, y)
            preencher(ctx, None, lw=5, stroke=cor('cinza', .55))
    if rachada:
        ctx.move_to(PAREDE_X[0] + 20, GANCHO_Y - 30)
        for dx, dy in ((46, 60), (-18, 70), (52, 66), (-24, 84)):
            ctx.rel_line_to(dx, dy)
        preencher(ctx, None, lw=8, stroke=cor('vermelho'))


def _rede(ctx, t, barriga=250, cor_pano='laranja', tremor=0.0):
    """Rede entre os ganchos: cordas inclinadas + pano em curva + pessoa."""
    balanco = 14 * math.sin(t * 2.1) + tremor * math.sin(t * 31)
    fundo_y = GANCHO_Y + barriga + balanco
    pontas = [(PAREDE_X[0] + 70, GANCHO_Y), (PAREDE_X[1] - 70, GANCHO_Y)]
    # cordas (leque de punhos)
    for (gx, gy), px in zip(pontas, (CX - 300, CX + 300)):
        for i in range(-2, 3):
            ctx.move_to(gx, gy)
            ctx.line_to(px, fundo_y - 90 + i * 16)
            preencher(ctx, None, lw=6, stroke=cor('branco'))
        ctx.arc(gx, gy, 26, 0, 2 * math.pi)
        preencher(ctx, 'amarelo', lw=8)
    # pano
    ctx.move_to(CX - 320, fundo_y - 110)
    ctx.curve_to(CX - 160, fundo_y + 90, CX + 160, fundo_y + 90, CX + 320, fundo_y - 110)
    ctx.curve_to(CX + 160, fundo_y + 10, CX - 160, fundo_y + 10, CX - 320, fundo_y - 110)
    ctx.close_path(); preencher(ctx, cor_pano, lw=9)
    for i in range(-3, 4):      # listras do pano
        x = CX + i * 82
        ctx.move_to(x, fundo_y - 58 + abs(i) * 10)
        ctx.curve_to(x - 12, fundo_y + 28, x + 12, fundo_y + 28, x, fundo_y + 52 - abs(i) * 8)
        preencher(ctx, None, lw=7, stroke=cor('amarelo', .8))
    # pessoa deitada: cabeça + corpo acompanhando a curva
    ctx.arc(CX - 215, fundo_y - 88, 52, 0, 2 * math.pi)
    preencher(ctx, 'pele', lw=8)
    ctx.move_to(CX - 170, fundo_y - 62)
    ctx.curve_to(CX - 40, fundo_y + 6, CX + 120, fundo_y - 6, CX + 255, fundo_y - 78)
    preencher(ctx, None, lw=46, stroke=cor('ciano'))
    return fundo_y


def _cartao(ctx, x, y, w, h, rotulo, c, tam=76):
    ret_arredondado(ctx, x - w / 2, y - h / 2, w, h, 36)
    preencher(ctx, c, lw=10)
    texto(ctx, rotulo, x, y, tam, '#14102A', contorno=0, largura_max=w - 40)


def rede(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'gancho')
    k = ease_out_cubic(clamp(t / .8))
    if m in ('raiox', 'sobe', 'metade_cima', 'conta'):
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    if m == 'barra':
        amp = float(v.get('amp', 1.0))          # carga em múltiplos do peso (só desenho)
        _paredes(ctx)
        _rede(ctx, t, barriga=250 if amp <= 1.05 else 130, tremor=10 if amp > 1.05 else 0)
        texto(ctx, 'FORÇA EM CADA GANCHO', CX, 255, 58, 'branco', contorno=12, largura_max=W - 160)
        x0, x1, y = 150, W - 150, 345
        ret_arredondado(ctx, x0, y, x1 - x0, 120, 36); preencher(ctx, '#2A2450', lw=10, stroke=cor('branco'))
        largura = (x1 - x0 - 24) * clamp(amp * ease_out_cubic(clamp(t / 1.1)) / 2)
        if largura > 8:
            ret_arredondado(ctx, x0 + 12, y + 12, largura, 96, 28)
            preencher(ctx, 'verde' if amp <= 1.05 else 'vermelho', lw=0)
        xm = x0 + 12 + (x1 - x0 - 24) / 2       # marca de um peso inteiro
        ctx.move_to(xm, y - 34); ctx.line_to(xm, y + 154)
        preencher(ctx, None, lw=9, stroke=cor('amarelo'))
        texto(ctx, 'PESO DA PESSOA', xm, y + 205, 48, 'amarelo', contorno=12)
        if t > .55:
            texto(ctx, v.get('rotulo', ''), CX, 1135, 84 * pop(t - .55, .35), 'amarelo', contorno=18,
                  largura_max=W - 140)
        return
    if m == 'aposta':
        _paredes(ctx); _rede(ctx, t)
        for x, valor, c in ((CX - 275, v['valores'][0], 'ciano'), (CX + 275, v['valores'][1], 'rosa')):
            q = pop(t - .15, .4)
            ctx.save(); ctx.translate(x, 420); ctx.scale(q, q); ctx.translate(-x, -420)
            _cartao(ctx, x, 420, 400, 190, valor, c, tam=92)
            ctx.restore()
        texto(ctx, 'OU', CX, 420, 84, 'amarelo', contorno=16)
        return
    if m == 'pausa':
        _paredes(ctx); _rede(ctx, t, barriga=250)
        for dx in (-70, 70):      # símbolo de pausa
            ret_arredondado(ctx, CX + dx - 42, 330, 84, 240, 26)
            preencher(ctx, 'amarelo', lw=10)
        _tela(ctx, v, t, y=1080, tam=88)
        return
    if m == 'conta':
        _paredes(ctx); _rede(ctx, t)
        _cartao(ctx, CX - 260, 400, 420, 180, v['valores'][0], 'ciano', tam=88)
        texto(ctx, 'SÓ METADE SOBE', CX, 1100, 64, 'branco', contorno=12)
        seta(ctx, CX - 30, 400, CX + 55, 400, 'amarelo', lw=18)
        q = pop(t - .5, .4)
        ctx.save(); ctx.translate(CX + 290, 400); ctx.scale(q, q); ctx.translate(-(CX + 290), -400)
        _cartao(ctx, CX + 290, 400, 420, 180, v['valores'][1], 'amarelo', tam=88)
        ctx.restore()
        return
    # modos com a rede em cena
    barriga = {'esticada': 105, 'dobro': 105, 'tranco': 150}.get(m, 250)
    _paredes(ctx, rachada=m in ('parede', 'parede2', 'tranco'))
    fundo_y = _rede(ctx, t, barriga=barriga, tremor=16 if m == 'tranco' else 0)
    if m == 'dois':
        for x in PAREDE_X:
            q = 1 + .12 * math.sin(t * 6)
            ctx.arc(x + (70 if x < CX else -70), GANCHO_Y, 58 * q, 0, 2 * math.pi)
            preencher(ctx, None, lw=10, stroke=cor('amarelo'))
    elif m == 'inclinada':
        seta(ctx, CX - 300, fundo_y - 90, PAREDE_X[0] + 95, GANCHO_Y - 6, 'vermelho', lw=20)
        seta(ctx, CX + 300, fundo_y - 90, PAREDE_X[1] - 95, GANCHO_Y - 6, 'vermelho', lw=20)
    elif m in ('raiox', 'sobe', 'metade_cima'):
        for x, s_ in ((PAREDE_X[0] + 70, 1), (PAREDE_X[1] - 70, -1)):
            seta(ctx, x, GANCHO_Y + 150, x, GANCHO_Y - 40, 'verde', lw=22)          # componente que sobe
            if m == 'raiox':
                seta(ctx, x, GANCHO_Y, x - s_ * 190, GANCHO_Y, 'vermelho', lw=18)   # puxão pra parede
        if m == 'metade_cima':
            _cartao(ctx, CX, 400, 520, 170, 'SOBE: METADE', 'verde', tam=72)
    elif m == 'parede':
        for x, s_ in ((PAREDE_X[0] + 70, 1), (PAREDE_X[1] - 70, -1)):
            seta(ctx, x + s_ * 210, GANCHO_Y, x + s_ * 24, GANCHO_Y, 'vermelho', lw=24)
        if t > .5:
            texto(ctx, v.get('valor', ''), CX, 400, 110 * pop(t - .5, .35), 'vermelho', contorno=18)
    elif m in ('angulo', 'esticada'):
        gx, gy = PAREDE_X[0] + 70, GANCHO_Y
        ctx.move_to(gx, gy); ctx.line_to(gx + 330, gy)
        ctx.set_dash([18, 14]); preencher(ctx, None, lw=7, stroke=cor('branco')); ctx.set_dash([])
        ctx.arc(gx, gy, 210, 0, math.radians(30 if m == 'angulo' else 15))
        preencher(ctx, None, lw=9, stroke=cor('amarelo'))
        texto(ctx, v.get('valor', ''), gx + 345, gy + 165, 96, 'amarelo', contorno=16)
    elif m == 'dobro':
        boneco(ctx, CX, 1180, 330, 'surpreso', 'aponta', t)
    if v.get('rodape'):
        texto(ctx, v['rodape'], CX, 1198, 44, 'branco', contorno=10)
    _tela(ctx, v, t, y=300, tam=96)
