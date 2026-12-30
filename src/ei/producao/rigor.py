"""Direção de arte prova-rigor (aprovada pelo Osvaldo em 30/12/2026).

Referência: ~/workspace/engenharia-invisivel-post/prova-rigor/ (abertura
EI-049 refeita). Regras que esta base impõe a quem a usa:

- objeto desenhado pela geometria real, reconhecível em 1 s sem etiqueta
  (etiqueta didática só complementa, nunca substitui a forma);
- fundo claro quente (papel pautado), palavra gigante no topo com
  sublinhado de tinta, cena numerada (``// NN — rótulo``);
- placas brancas de contorno tinta para valores/conta/opções;
- assinatura no rodapé: faixa tinta com grade de projeto, régua na cor
  da conta, Capitão Prancheta Viva vazando da faixa, nome em duas
  linhas, carimbo inclinado "a conta aparece" e o @ do perfil.

Zonas verticais (1080×1920): cabeçalho 40–330, objeto 350–1270,
legenda palavra-a-palavra ~1300–1420 (desenhada pela montagem),
assinatura 1520–1920. Nada do objeto invade a legenda nem a faixa.
"""
import math

import cairocffi as cairo

from . import H, W
from .desenho import cor, preencher, ret_arredondado, set_cor, texto
from .mascote import mascote

PAPEL = '#FFF6E9'
TINTA = '#171233'
MARROM = '#8A6A4F'
TEXTO_SUAVE = '#5A4A3A'
FAIXA_Y = 1520          # topo da faixa-assinatura
OBJ_TOPO, OBJ_BASE = 350, 1270


def fundo(ctx):
    """Papel claro quente pautado, até a faixa-assinatura."""
    set_cor(ctx, PAPEL)
    ctx.paint()
    for gx in range(54, W, 108):
        set_cor(ctx, (0.55, .65, .95, .10))
        ctx.set_line_width(2)
        ctx.move_to(gx, 0)
        ctx.line_to(gx, FAIXA_Y)
        ctx.stroke()
    for gy in range(108, FAIXA_Y, 108):
        set_cor(ctx, (0.55, .65, .95, .06))
        ctx.move_to(0, gy)
        ctx.line_to(W, gy)
        ctx.stroke()


def cabecalho(ctx, num, rotulo, palavra, cor_palavra):
    """Cena numerada + palavra gigante + sublinhado de prancheta."""
    texto(ctx, f'// {num:02d} — {rotulo}', 64, 92, 42, MARROM,
          ancora='esquerda', contorno=0)
    # teto de 880 (mesmo do EI-050, 598a112): com o zoom de câmera da
    # montagem, palavra mais larga sai da margem de 5% do QA de texto
    texto(ctx, palavra, 60, 232, 116, cor_palavra, ancora='esquerda',
          contorno=0, largura_max=880)
    ctx.save()
    ctx.translate(66, 298)
    ctx.rotate(-.012)
    ret_arredondado(ctx, 0, 0, 430, 16, 8)
    preencher(ctx, cor_palavra, lw=0)
    ctx.restore()


def assinatura(ctx, t, expr='neutro', cor_regua='#C1502E',
               cor_clara='#F2A878'):
    """Faixa tinta com grade, régua da conta, Capitão vazando, carimbo."""
    y0 = FAIXA_Y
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
    preencher(ctx, cor_regua, lw=0)
    for gx in range(27, W, 54):
        ctx.rectangle(gx, y0, 4, 22)
        preencher(ctx, cor_clara, lw=0)
    mascote(ctx, 182, 1914, 372, t, expressao=expr, falando=True,
            olhar=(.55, -.5))
    texto(ctx, 'ENGENHARIA', 686, 1648, 80, 'branco', contorno=0)
    texto(ctx, 'INVISÍVEL', 686, 1734, 80, cor_clara, contorno=0)
    ctx.save()
    ctx.translate(862, 1846)
    ctx.rotate(-.055)
    ret_arredondado(ctx, -196, -40, 392, 80, 14)
    set_cor(ctx, (*cor(cor_regua), .16))
    ctx.fill_preserve()
    set_cor(ctx, cor_clara)
    ctx.set_line_width(5)
    ctx.stroke()
    texto(ctx, 'a conta aparece', 0, 2, 44, '#FFD9C4', contorno=0)
    ctx.restore()
    texto(ctx, '@engenhariainvisivelraiox', 478, 1846, 26, '#9FB4E8',
          contorno=0)


def placa(ctx, x, y, texto_placa, cor_fundo='branco', cor_texto=TINTA,
          tam=64, pad_x=44, pad_y=26, giro=0.0, nota=None):
    """Placa branca de contorno tinta (valor, opção, veredito)."""
    from .desenho import largura_texto
    w = largura_texto(ctx, texto_placa, tam) + 2 * pad_x
    h = tam + 2 * pad_y + (44 if nota else 0)
    ctx.save()
    ctx.translate(x, y)
    if giro:
        ctx.rotate(giro)
    ctx.save()
    ctx.translate(10, 14)
    ret_arredondado(ctx, -w / 2, -h / 2, w, h, 26)
    set_cor(ctx, (0.09, .07, .2, .18))
    ctx.fill()
    ctx.restore()
    ret_arredondado(ctx, -w / 2, -h / 2, w, h, 26)
    preencher(ctx, cor_fundo, lw=8)
    texto(ctx, texto_placa, 0, -22 if nota else 0, tam, cor_texto,
          contorno=0, largura_max=w - 40)
    if nota:
        texto(ctx, nota, 0, tam / 2 + 16, 36, TEXTO_SUAVE, contorno=0,
              largura_max=w - 40)
    ctx.restore()
    return w, h


def conta(ctx, valores, operador, resultado, nota='', y=560,
          cor_resultado='#B3371F', t=0.0):
    """Conta em placas: A op B = resultado (resultado pousa com pop)."""
    from .desenho import pop
    tam = 66 if max(len(valores[0]), len(valores[1])) <= 8 else 52
    placa(ctx, 290, y, valores[0], tam=tam)
    texto(ctx, operador, 540, y, 84, TINTA, contorno=0)
    placa(ctx, 790, y, valores[1], tam=tam)
    texto(ctx, '=', 540, y + 168, 84, TINTA, contorno=0)
    k = pop(max(0.0, t - .35), .4)
    ctx.save()
    ctx.translate(540, y + 330)
    ctx.scale(k, k)
    ctx.translate(-540, -(y + 330))
    placa(ctx, 540, y + 330, resultado, cor_fundo=cor_resultado,
          cor_texto='branco', tam=84)
    ctx.restore()
    if nota:
        placa(ctx, 540, y + 452, nota, tam=38, cor_texto=TEXTO_SUAVE,
              pad_x=34, pad_y=16)


def opcoes(ctx, pares, y=700, tam=62):
    """Aposta binária em duas placas empilhadas, cores do roteiro."""
    cores = {'vermelho': '#D93A2B', 'ciano': '#1E7FB8', 'verde': '#1E8A4C',
             'amarelo': '#D9A400', 'rosa': '#D94F7A'}
    for i, (rot, c) in enumerate(pares[:2]):
        placa(ctx, 540, y + i * 210, rot,
              cor_fundo=cores.get(c, '#2456C8'), cor_texto='branco',
              tam=tam, giro=-.015 if i == 0 else .015)


def etiqueta(ctx, alvo_x, alvo_y, rot_x, rot_y, linhas, cor_linha=TINTA):
    """Etiqueta didática: ponto no objeto, fio e rótulo (complemento)."""
    ctx.move_to(alvo_x, alvo_y)
    ctx.line_to(rot_x, rot_y + 30)
    set_cor(ctx, cor_linha)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.arc(alvo_x, alvo_y, 10, 0, 2 * math.pi)
    set_cor(ctx, cor_linha)
    ctx.fill()
    for j, linha in enumerate(linhas):
        texto(ctx, linha, rot_x, rot_y + j * 46, 42 if j == 0 else 36,
              TINTA if j == 0 else TEXTO_SUAVE, contorno=0)


def sombra_chao(ctx, x, y, rx, ry=30, alfa=.18):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, ry / rx)
    ctx.arc(0, 0, rx, 0, 2 * math.pi)
    set_cor(ctx, (0.09, .07, .2, alfa))
    ctx.fill()
    ctx.restore()


def chao(ctx, y=1240, cor_linha='#D8C4A3'):
    """Linha de chão do palco (antes da legenda)."""
    ctx.rectangle(0, y, W, FAIXA_Y - y)
    preencher(ctx, '#F7E8CC', lw=0)
    ctx.move_to(0, y)
    ctx.line_to(W, y)
    set_cor(ctx, cor_linha)
    ctx.set_line_width(6)
    ctx.stroke()


def cena_base(ctx, t, seq, cor_regua, cor_clara):
    """fundo + cabeçalho + assinatura; devolve a expressão do Capitão.

    ``seq`` = (num, rotulo, palavra, cor_palavra, expressao).
    """
    num, rotulo, palavra, cor_palavra, expr = seq
    fundo(ctx)
    cabecalho(ctx, num, rotulo, palavra, cor_palavra)
    return expr


def fechar(ctx, t, seq, cor_regua, cor_clara):
    assinatura(ctx, t, expr=seq[4], cor_regua=cor_regua,
               cor_clara=cor_clara)
