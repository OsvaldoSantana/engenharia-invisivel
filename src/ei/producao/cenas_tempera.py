"""Como fazem o vidro temperado do box (EI-047, F5 montagem passo a passo).

Compõe componentes.py; desenho bespoke só da chapa de vidro e do forno
(objetos centrais). Processo industrial, desenho esquemático.
Números na tela vêm do visual do roteiro (conferidos por fatos).
"""
import math
import random

from . import componentes as C
from .desenho import clamp, ease_out_cubic, preencher, ret_arredondado, seta, texto

CX = 540


def _chapa(ctx, t, x=300, y=470, w=480, h=560, calor=0.0, furo=False, corte=False):
    """Chapa de vidro em pé; calor 0..1 avermelha; furo e linha de corte opcionais."""
    k = ease_out_cubic(clamp(t / .7))
    hh = h * k
    cor_chapa = '#9FD8F2' if calor < .35 else ('#FFB35C' if calor < .75 else '#FF7A3B')
    ret_arredondado(ctx, x, y + h - hh, w, hh, 26)
    preencher(ctx, cor_chapa, lw=11)
    ctx.move_to(x + w * .22, y + h - hh + 30)          # brilho diagonal
    ctx.line_to(x + w * .52, y + h - 30)
    preencher(ctx, None, lw=20, stroke=(1, 1, 1, .45))
    if furo:
        for fx, fy in ((x + 70, y + 90), (x + w - 70, y + 90)):
            ctx.arc(fx, fy, 30 + 3 * math.sin(t * 6), 0, 2 * math.pi)
            preencher(ctx, '#1B1340', lw=8)
    if corte:
        ctx.save(); ctx.set_dash([26, 20], (t * 90) % 46)
        ctx.move_to(x - 30, y + h * .55); ctx.line_to(x + w + 30, y + h * .55)
        preencher(ctx, None, lw=10, stroke='vermelho'); ctx.restore()
        seta(ctx, x + w + 90, y + h * .55 - 90, x + w + 34, y + h * .55 - 12, 'vermelho', lw=13)


def _forno(ctx, t, x=180, y=520, w=720, h=560):
    ret_arredondado(ctx, x, y, w, h, 40); preencher(ctx, '#5A3A2E', lw=12)
    ret_arredondado(ctx, x + 60, y + 70, w - 120, h - 170, 30)
    preencher(ctx, '#FF8C42', lw=9)
    for i in range(5):                                  # chamas esquemáticas
        fx = x + 130 + i * (w - 260) / 4
        alt = 90 + 34 * math.sin(t * 9 + i * 1.7)
        ctx.move_to(fx - 34, y + h - 110)
        ctx.curve_to(fx - 30, y + h - 110 - alt * .6, fx + 6, y + h - 110 - alt, fx, y + h - 110 - alt - 46)
        ctx.curve_to(fx + 26, y + h - 110 - alt * .7, fx + 34, y + h - 110 - alt * .4, fx + 34, y + h - 110)
        ctx.close_path(); preencher(ctx, 'amarelo', lw=6)
    texto(ctx, 'FORNO', CX, y + 46, 58, 'branco', contorno=12)


def _fragmentos(ctx, t, cx=CX, cy=760, n=42, pontudos=False):
    rnd = random.Random(11)
    k = ease_out_cubic(clamp(t / 1.0))
    for i in range(n):
        ang, dist = rnd.uniform(0, 2 * math.pi), rnd.uniform(60, 380) * k
        x, y = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist * .72 + 130 * k * k
        s = rnd.uniform(22, 52)
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang + t * .8)
        if pontudos:                                    # caco comprido e afiado
            ctx.move_to(-s, 0); ctx.line_to(s * 1.7, s * .22); ctx.line_to(-s * .4, s * .5)
        else:                                           # pedacinho arredondado
            ctx.arc(0, 0, s * .62, 0, 2 * math.pi)
        ctx.close_path(); preencher(ctx, '#9FD8F2', lw=6); ctx.restore()


def tempera(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    C.cenario(ctx, t, 'raiox' if m in ('corte', 'conta', 'comparador') else 'normal',
              chao=1180 if m not in ('corte', 'conta', 'comparador', 'barra') else None)
    if m == 'gancho':
        _chapa(ctx, t, x=250, furo=True)
        C.personagem(ctx, 905, 1180, 330, t, expressao='surpreso', vira=-1)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('ANTES', 'ciano'), ('DEPOIS', 'rosa')],
                        pergunta='O FURO VEM...?', pausa=False)
        _chapa(ctx, t, x=390, y=860, w=300, h=300, furo=True)
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('ANTES', 'ciano'), ('DEPOIS', 'rosa')], y=560)
        _chapa(ctx, t, x=410, y=920, w=260, h=240)
    elif m == 'passo_corte':
        _chapa(ctx, t, corte=True)
        C.cartao(ctx, CX, 430, 700, 160, 'CORTA NA MEDIDA', 'ciano', tam=66, t=t)
    elif m == 'passo_furo':
        _chapa(ctx, t, furo=True)
        C.cartao(ctx, CX, 430, 760, 160, 'FURA E LAPIDA', 'ciano', tam=72, t=t)
    elif m == 'passo_forno':
        _forno(ctx, t)
        _chapa(ctx, t, x=400, y=600, w=280, h=380, calor=.85)
        C.cartao(ctx, CX, 430, 560, 160, v.get('valor', ''), 'laranja', tam=88, t=t)
    elif m == 'passo_choque':
        _chapa(ctx, t, calor=.45, furo=True)
        for i in range(4):                              # jatos de ar dos dois lados
            y = 560 + i * 140
            seta(ctx, 150, y, 285, y, 'ciano', lw=15)
            seta(ctx, 930, y, 795, y, 'ciano', lw=15)
        C.cartao(ctx, CX, 430, 820, 160, 'AR DE REPENTE', 'ciano', tam=64, t=t)
    elif m == 'corte':
        C.corte_transversal(ctx, t, [
            {'rotulo': 'casca apertada', 'fracao': .22, 'cor': 'azul', 'hachura': True},
            {'rotulo': 'miolo puxando', 'fracao': .56, 'cor': 'laranja'},
            {'rotulo': 'casca apertada', 'fracao': .22, 'cor': 'azul', 'hachura': True}],
            titulo='TENSÃO PRESA NO VIDRO')
        if v.get('valor'):
            C.cartao(ctx, CX, 1120, 520, 150, v['valor'] + ' MPa', 'azul', tam=84, t=t)
    elif m == 'comparador':
        valores = v.get('valores', ['45', '120'])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'COMUM', 'valor': 45, 'texto': valores[0], 'cor': 'cinza'},
            {'rotulo': 'TEMPERADO', 'valor': 120, 'texto': valores[1], 'cor': 'verde'}],
            nota='flexão característica · megapascal')
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'verde'), (v['valores'][1], 'cinza')],
                        operador='÷', resultado=v.get('resultado', ''), y=600,
                        nota='flexão característica: temperado sobre comum')
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=5, maximo=5, marca=1, marca_rotulo='VIDRO COMUM',
                      rotulo=v.get('valor', ''), titulo='RESISTÊNCIA A IMPACTO (FABRICANTE)',
                      y=460)
        _chapa(ctx, t, x=410, y=910, w=260, h=250, furo=True)
    elif m == 'quebra_comum':
        _fragmentos(ctx, t, pontudos=True)
        C.cartao(ctx, CX, 430, 760, 160, 'CACO COM PONTA', 'vermelho', tam=70, t=t)
    elif m == 'quebra_temperado':
        _fragmentos(ctx, t, pontudos=False)
        C.cartao(ctx, CX, 430, 820, 160, 'PEDACINHO MENOS CORTANTE', 'verde', tam=62, t=t)
    elif m == 'veredito':
        _chapa(ctx, t, x=300, furo=True)
        C.veredito(ctx, t, v.get('texto', 'TÊMPERA'), y=640)
    elif m == 'ressalva':
        _forno(ctx, t, y=600, h=480)
        C.cartao(ctx, CX, 430, 860, 170, 'PROCESSO INDUSTRIAL', 'amarelo', tam=64, t=t)
        C.personagem(ctx, 905, 1180, 320, t, expressao='feliz', vira=-1, epi=True)
    C.tela(ctx, v, t, y=290)
