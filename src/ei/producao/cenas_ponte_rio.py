"""Ponte Rio–Niterói que cresce no calor (EI-052, F4 história).

Compõe componentes.py, mascote.py (Capitão Prancheta) e ritual.py
(abertura com bordão na cena 0, fechamento com veredito e loop na
última). Desenho bespoke só da ponte; números na tela vêm do visual
do roteiro (conferidos por fatos).
"""
import math

from . import componentes as C
from . import ritual
from .desenho import clamp, ease_out_cubic, preencher, ret_arredondado, seta, texto
from .mascote import mascote

CX = 540


def _sol(ctx, t, x=890, y=400):
    r = 72 + 8 * math.sin(t * 4)
    for i in range(8):
        a = i * math.pi / 4 + t * .25
        seta(ctx, x + math.cos(a) * (r + 52), y + math.sin(a) * (r + 52),
             x + math.cos(a) * (r + 12), y + math.sin(a) * (r + 12), 'amarelo', lw=11)
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=9)


def _agua(ctx, t, y=1010):
    ctx.rectangle(0, y, 1080, 1180 - y); preencher(ctx, 'oceano', lw=0)
    for i in range(6):
        yy = y + 34 + i * 26
        ctx.new_path()
        for j in range(25):
            x = j * 45
            wy = yy + 7 * math.sin(t * 3 + j * .8 + i)
            ctx.move_to(x, wy) if j == 0 else ctx.line_to(x, wy)
        preencher(ctx, None, lw=5, stroke=(1, 1, 1, .45))


def _ponte(ctx, t, y=880, segmentos=1, respira=0.0, destaque=None):
    """Tabuleiro esquemático sobre pilares; segmentos respiram nas juntas."""
    _agua(ctx, t, y + 130)
    k = ease_out_cubic(clamp(t / .8))
    larg = 980 * k
    x0 = CX - larg / 2
    folga = respira * (10 + 8 * math.sin(t * 2.4))
    seg = (larg - folga * (segmentos - 1)) / segmentos
    for i in range(segmentos):
        x = x0 + i * (seg + folga)
        cor_seg = 'laranja' if destaque == i else 'cinza'
        ret_arredondado(ctx, x, y, seg, 46, 14); preencher(ctx, cor_seg, lw=9)
        ctx.move_to(x + 14, y + 23); ctx.line_to(x + seg - 14, y + 23)
        preencher(ctx, None, lw=6, stroke=(1, 1, 1, .8))
        if i < segmentos - 1 and folga > 2:      # junta aberta entre trechos
            texto(ctx, 'JUNTA', x + seg + folga / 2, y - 44, 40, 'amarelo', contorno=10)
    for i in range(5):                            # pilares na água
        x = x0 + larg * (i + .5) / 5
        ctx.rectangle(x - 26, y + 46, 52, 130); preencher(ctx, '#8A93B8', lw=8)
    for i in range(4):                            # carrinhos andando
        x = ((t * 130 + i * 270) % 1120) - 20
        ret_arredondado(ctx, x - 44, y - 40, 88, 40, 16)
        preencher(ctx, ('vermelho', 'ciano', 'verde', 'amarelo')[i], lw=7)


def ponte_rio(ctx, t, dur, v):
    m = v.get('modo', 'ponte')
    raiox = m in ('corte', 'conta', 'alfa')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal',
              chao=None if raiox else 1180)
    if m == 'abertura':
        _sol(ctx, t, 905, 760)
        _ponte(ctx, t, y=960)
        ritual.abertura(ctx, t, titulo=v.get('tela', ''), fundo_cena=False)
        return
    if m == 'fechamento':
        _ponte(ctx, t, y=930)
        ritual.fechamento(ctx, t, v.get('texto', 'cresce, com junta'),
                          fundo_cena=False)
        return
    if m == 'ponte':
        _sol(ctx, t)
        _ponte(ctx, t, segmentos=4, respira=1.0)
        mascote(ctx, 215, 1180, 400, t, expressao='aposta')
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('CRESCE', 'ciano'), ('ENCOLHE', 'rosa')],
                        pergunta='NO CALOR, ELA...?', pausa=False)
        _ponte(ctx, t, y=1030)
        mascote(ctx, 905, 1180, 320, t, expressao='aposta', vira=-1)
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('CRESCE', 'ciano'), ('ENCOLHE', 'rosa')], y=600)
        _ponte(ctx, t, y=1040)
    elif m == 'historia':
        _ponte(ctx, t, y=900)
        mascote(ctx, 215, 1180, 430, t, expressao='neutro')
        C.cartao(ctx, 790, 560, 430, 170, 'RIO ⇄ NITERÓI', 'ciano', tam=64, t=t)
    elif m == 'extensao':
        _sol(ctx, t, 150, 420)
        _ponte(ctx, t, y=900)
        C.cota(ctx, 90, 990, 800, rotulo='', tam=60)
        mascote(ctx, 905, 1180, 330, t, expressao='espanto', vira=-1)
    elif m == 'mista':
        _ponte(ctx, t, y=920, segmentos=3, respira=.6, destaque=1)
        C.cartao(ctx, 300, 560, 420, 170, 'CONCRETO', 'cinza', tam=72, t=t)
        C.cartao(ctx, 790, 560, 340, 170, 'AÇO', 'laranja', tam=84, t=t, atraso=.2)
        mascote(ctx, 215, 1180, 380, t, expressao='neutro')
    elif m == 'corte':
        C.corte_transversal(ctx, t, [
            {'rotulo': 'sol esquenta', 'fracao': .3, 'cor': 'laranja'},
            {'rotulo': 'aço e concreto', 'fracao': .4, 'cor': 'cinza', 'hachura': True},
            {'rotulo': 'junta absorve', 'fracao': .3, 'cor': 'amarelo'}],
            titulo='O CALOR ESTICA A PONTE')
        seta(ctx, 300, 1080, 170, 1080, 'verde', lw=15)
        seta(ctx, 430, 1080, 560, 1080, 'verde', lw=15)
    elif m == 'alfa':
        valores = v.get('valores', ['12', '12'])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'AÇO', 'valor': 12, 'texto': valores[0], 'cor': 'ciano'},
            {'rotulo': 'CONCRETO', 'valor': 12, 'texto': valores[1], 'cor': 'laranja'}],
            nota='dilatação · milionésimos por grau · fonte: tabela')
    elif m == 'termometro':
        _sol(ctx, t, 860, 430)
        _ponte(ctx, t, y=930, segmentos=4, respira=1.0)
        ret_arredondado(ctx, 196, 430, 76, 430, 38); preencher(ctx, 'branco', lw=10)
        nivel = .35 + .45 * ease_out_cubic(clamp(t / 1.2))
        ret_arredondado(ctx, 214, 860 - 400 * nivel, 40, 400 * nivel, 20)
        preencher(ctx, 'vermelho', lw=0)
        ctx.arc(234, 900, 72, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=10)
        mascote(ctx, 905, 1180, 330, t, expressao='neutro', vira=-1)
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'ciano'), (v['valores'][1], 'laranja')],
                        operador='×', resultado=v.get('resultado', ''), y=540,
                        nota=v.get('nota', ''))
        mascote(ctx, 925, 1180, 300, t, expressao='espanto', vira=-1)
    elif m == 'cta':
        _sol(ctx, t)
        _ponte(ctx, t, y=930)
        mascote(ctx, 215, 1180, 430, t, expressao='veredito')
    elif m == 'juntas':
        _ponte(ctx, t, y=820, segmentos=4, respira=1.6)
        mascote(ctx, 215, 1180, 400, t, expressao='neutro')
        texto(ctx, 'CADA TRECHO RESPIRA', CX, 560, 64, 'branco', contorno=14)
    elif m == 'trecho':
        _ponte(ctx, t, y=880, segmentos=4, respira=1.0, destaque=1)
        mascote(ctx, 905, 1180, 330, t, expressao='aposta', vira=-1)
    elif m == 'junta_zoom':
        abre = 46 + 30 * math.sin(t * 2.2)
        for x, larg in ((90, 400), (590 + abre, 400 - abre)):
            ret_arredondado(ctx, x, 700, larg, 120, 22); preencher(ctx, 'cinza', lw=11)
            ctx.move_to(x + 20, 760); ctx.line_to(x + larg - 20, 760)
            preencher(ctx, None, lw=8, stroke=(1, 1, 1, .85))
        seta(ctx, 470, 620, 330, 620, 'verde', lw=15)
        seta(ctx, 640 + abre, 620, 790 + abre, 620, 'verde', lw=15)
        C.cota(ctx, 490, 590 + abre, 920, rotulo=v.get('valor', ''), tam=76)
        texto(ctx, 'A JUNTA ABSORVE', CX, 480, 68, 'branco', contorno=14)
        mascote(ctx, 215, 1180, 380, t, expressao='espanto')
    elif m == 'callback':
        _ponte(ctx, t, y=1000)
        C.panela(ctx, 700, 600, 430, t, rotulo='PANELA')
        mascote(ctx, 215, 1180, 430, t, expressao='ironia')
    elif m == 'ressalva':
        _ponte(ctx, t, y=920, segmentos=4, respira=.8)
        C.cartao(ctx, CX, 520, 820, 180, 'CONTA DE EXEMPLO', 'amarelo', tam=72, t=t)
        mascote(ctx, 215, 1180, 380, t, expressao='neutro')
    elif m == 'opiniao':
        _ponte(ctx, t, y=960)
        mascote(ctx, 270, 1180, 500, t, expressao='ironia')
        C.cartao(ctx, 720, 620, 560, 200, 'JUNTA BEM CUIDADA', 'verde', tam=64, t=t)
    elif m == 'veredito':
        _sol(ctx, t)
        _ponte(ctx, t, y=960, segmentos=4, respira=1.0)
        C.veredito(ctx, t, v.get('texto', 'CRESCE, COM JUNTA'), y=600)
        mascote(ctx, 215, 1180, 400, t, expressao='veredito')
    C.tela(ctx, v, t, y=300)
