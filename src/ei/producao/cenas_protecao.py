"""Rede de proteção de janela: isso aguenta? (EI-046, F2).

Compõe componentes.py; desenho bespoke só da janela com rede e do
guarda-corpo (objetos centrais). Tom de segurança: nenhum teste em casa.
Números na tela vêm do visual do roteiro (conferidos por fatos).
"""
import math

from . import componentes as C
from .desenho import clamp, ease_out_cubic, preencher, ret_arredondado, seta, texto

CX = 540


def _janela(ctx, t, x=240, y=400, w=600, h=640, flecha=0.0, ganchos=False):
    """Janela com rede de malha; flecha = barriga da rede empurrada."""
    k = ease_out_cubic(clamp(t / .7))
    ret_arredondado(ctx, x - 34, y - 34, w + 68, h + 68, 30)
    preencher(ctx, '#7A5A44', lw=10)
    ctx.rectangle(x, y, w, h); preencher(ctx, '#9FD8F2', lw=8)
    ctx.move_to(x + w / 2, y); ctx.line_to(x + w / 2, y + h)
    preencher(ctx, None, lw=12, stroke='#7A5A44')
    empurra = flecha * (0.75 + .25 * math.sin(t * 3.2)) * k
    for i in range(9):                         # fios verticais da malha
        fx = x + w * i / 8
        ctx.new_path()
        for j in range(13):
            fy = y + h * j / 12
            desvio = empurra * math.sin(math.pi * i / 8) * math.sin(math.pi * j / 12)
            ctx.move_to(fx + desvio, fy) if j == 0 else ctx.line_to(fx + desvio, fy)
        preencher(ctx, None, lw=6, stroke='branco')
    for j in range(11):                        # fios horizontais
        fy = y + h * j / 10
        ctx.new_path()
        for i in range(13):
            fx = x + w * i / 12
            desvio = empurra * math.sin(math.pi * i / 12) * math.sin(math.pi * j / 10)
            ctx.move_to(fx + desvio, fy) if i == 0 else ctx.line_to(fx + desvio, fy)
        preencher(ctx, None, lw=6, stroke='branco')
    if ganchos:                                # pontos de fixação na borda
        for i in range(5):
            for gx, gy in ((x - 34, y + h * i / 4), (x + w + 34, y + h * i / 4)):
                ctx.arc(gx, gy, 20 + 4 * math.sin(t * 7 + i), 0, 2 * math.pi)
                preencher(ctx, 'vermelho', lw=7)


def _guarda(ctx, t, x=170, y=560, w=740, h=520):
    """Guarda-corpo esquemático com setas de empurrão no topo."""
    k = ease_out_cubic(clamp(t / .7))
    for i in range(7):
        gx = x + w * i / 6
        ctx.rectangle(gx - 14, y, 28, h * k); preencher(ctx, 'cinza', lw=7)
    ret_arredondado(ctx, x - 40, y - 46, w + 80, 52, 24)
    preencher(ctx, '#8A5A3B', lw=9)
    ctx.rectangle(x - 60, y + h, w + 120, 34); preencher(ctx, '#4A3560', lw=8)
    for i in range(3):
        seta(ctx, x + 90 + i * 260, y - 150, x + 90 + i * 260, y - 62, 'laranja', lw=15)


def protecao(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    C.cenario(ctx, t, 'raiox' if m in ('raiox', 'conta', 'comparador', 'guarda_conta') else 'normal',
              chao=1180 if m not in ('conta', 'comparador', 'guarda_conta', 'barra') else None)
    if m == 'gancho':
        _janela(ctx, t, flecha=46)
        C.personagem(ctx, 905, 1180, 330, t, expressao='surpreso', vira=-1)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('NO MEIO', 'ciano'), ('NOS GANCHOS', 'rosa')],
                        pergunta='ONDE A FORÇA CONCENTRA?', pausa=False)
        _janela(ctx, t, x=340, y=820, w=400, h=320, flecha=30)
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('NO MEIO', 'ciano'), ('NOS GANCHOS', 'rosa')], y=560)
        _janela(ctx, t, x=370, y=920, w=340, h=240)
    elif m == 'crianca':
        _janela(ctx, t, x=170, flecha=54)
        C.personagem(ctx, 910, 1180, 300, t, expressao='feliz', vira=-1)
        seta(ctx, 880, 760, 800, 720, 'laranja', lw=15)
    elif m == 'raiox':
        _janela(ctx, t, flecha=70, ganchos=True)
        for i in range(3):
            seta(ctx, CX, 720, 270, 470 + i * 250, 'amarelo', lw=11)
            seta(ctx, CX, 720, 810, 470 + i * 250, 'amarelo', lw=11)
    elif m == 'ganchos':
        _janela(ctx, t, flecha=40, ganchos=True)
        C.cartao(ctx, CX, 1140, 760, 150, 'A BORDA RECEBE A FORÇA', 'amarelo', tam=60, t=t)
    elif m == 'comparador':
        valores = v.get('valores', ['500', '320'])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'REDE NOVA', 'valor': 500, 'texto': valores[0], 'cor': 'verde'},
            {'rotulo': 'ENVELHECIDA', 'valor': 320, 'texto': valores[1], 'cor': 'laranja'}],
            nota='tração por malha, em newtons')
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'verde'), (v['valores'][1], 'ciano')],
                        operador='÷', resultado=v.get('resultado', ''), y=600,
                        nota='ensaio de laboratório, rede nova e bem instalada')
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=320, maximo=500, marca=500,
                      marca_rotulo='REDE NOVA', rotulo=v.get('valor', ''),
                      titulo='TRAÇÃO POR MALHA NO ENSAIO', y=460, cor_barra='laranja')
        _janela(ctx, t, x=370, y=920, w=340, h=240, flecha=36)
    elif m == 'impacto':
        _janela(ctx, t, flecha=88, ganchos=True)
        C.cartao(ctx, CX, 430, 620, 170, v.get('valor', '') + ' J', 'ciano', tam=84, t=t)
    elif m == 'guarda':
        _guarda(ctx, t)
        C.personagem(ctx, 905, 1180, 320, t, expressao='feliz', vira=-1)
    elif m == 'guarda_conta':
        valores = v.get('valores', ['41', '69'])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'PRIVATIVO', 'valor': 41, 'texto': valores[0], 'cor': 'ciano'},
            {'rotulo': 'SEGURANÇA', 'valor': 69, 'texto': valores[1], 'cor': 'verde'}],
            nota='guarda-corpo · kgf por metro no topo')
    elif m == 'veredito':
        _janela(ctx, t, flecha=30, ganchos=True)
        C.veredito(ctx, t, v.get('texto', 'PROTEÇÃO'), y=640)
    elif m == 'ressalva':
        _janela(ctx, t, flecha=0, ganchos=True)
        C.cartao(ctx, CX, 540, 860, 170, v.get('texto', 'NÃO É BRINQUEDO'), 'vermelho', tam=72, t=t)
        C.personagem(ctx, 905, 1180, 330, t, expressao='surpreso', vira=-1, epi=True)
    C.tela(ctx, v, t, y=290)
