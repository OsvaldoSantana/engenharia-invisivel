"""Peso dos brasileiros (EI-056) — direção prova-rigor.

Objeto pela geometria real: balança de plataforma industrial (plataforma
de aço xadrez, coluna e mostrador analógico com agulha), multidão de
pessoas de alturas e roupas variadas sobre ela, e a barragem de Itaipu
com contrafortes e vertedouro como régua de comparação. Número na tela
vem do visual do roteiro; 70 kg é hipótese declarada, nunca média.
"""
import math
import random

import cairocffi as cairo

from . import rigor as R, rigor_abertura as A, rigor_livre as L
from .desenho import cor, preencher, ret_arredondado, set_cor, seta, texto
from .humor import desenhar_reacao

CX = 540
CHAO = 1240
REGUA, CLARA = '#1E8A4C', '#8FE0B0'
VERMELHO, AZUL, VERDE = '#B3371F', '#2456C8', '#0E7A5F'
ROUPAS = ['#E63946', '#2456C8', '#FFD23F', '#1E8A4C', '#FF8C42',
          '#7B4DFF', '#2FA8E0', '#FF5D8F', '#F4F1E8', '#3155A4']
PELES = ['#F2C49B', '#C98A5E', '#8A5A3B', '#FFD9B3', '#6E4530']

SEQ = {
    'abertura': (1, 'a pergunta', 'TODOS JUNTOS?', VERMELHO, 'aposta'),
    'aposta': (3, 'a aposta', 'MAIS OU MENOS?', AZUL, 'aposta'),
    'pausa': (4, 'pausa e comenta', 'SEU CHUTE?', AZUL, 'aposta'),
    'populacao': (5, 'a estimativa', '214,2 MILHÕES', AZUL, 'neutro'),
    'exemplo': (6, 'a hipótese', '70 KG DE EXEMPLO', AZUL, 'neutro'),
    'conta': (8, 'a conta', 'MULTIPLICA!', AZUL, 'neutro'),
    'payoff': (9, 'o total', '15 MILHÕES DE t!', VERMELHO, 'susto'),
    'itaipu': (10, 'a régua', 'CONCRETO DE ITAIPU', AZUL, 'neutro'),
    'densidade': (11, 'a conversão', '2.400 KG POR M³', AZUL, 'neutro'),
    'comparador': (12, 'comparando', 'GENTE × CONCRETO', AZUL, 'espanto'),
    'barra': (14, 'a razão', '49% DISSO', VERMELHO, 'espanto'),
    'callback': (15, 'de novo?!', 'CONCRETO É RÉGUA', AZUL, 'ironia'),
    'opiniao': (17, 'eu acho', 'PAÍS NUMA CONTA', VERDE, 'ironia'),
    'veredito': (18, 'veredito', 'QUASE METADE', VERDE, 'veredito'),
    'fechamento': (19, 'veredito', 'QUASE METADE', VERDE, 'veredito'),
}


def _seq(v):
    m = v.get('modo', 'multidao')
    if m == 'multidao':
        return ((13, 'segue aí', 'PRÓXIMO RAIO-X', AZUL, 'veredito')
                if v.get('tela') else
                (2, 'o spoiler', 'PERTO DA METADE', AZUL, 'espanto'))
    if m == 'ressalva':
        return ((7, 'ressalva honesta', 'NÃO É MÉDIA', VERMELHO, 'ironia')
                if 'HIPÓTESE' in (v.get('texto') or '') else
                (16, 'ressalva honesta', 'MUDA JUNTO', VERMELHO, 'neutro'))
    return SEQ.get(m, SEQ['abertura'])


def _pessoa(ctx, x, y, s, roupa, pele, t, fase=0.0, braco=False,
            rosto=False):
    """Pessoa em pé: cabeça, tronco, pernas; pulinho dessincronizado."""
    bob = abs(math.sin(t * 3.4 + fase)) * .05 * s
    y -= bob
    for dx in (-.11, .11):                     # pernas
        ctx.move_to(x + dx * s, y - .42 * s)
        ctx.line_to(x + dx * s * 1.15, y)
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(.15 * s)
        ctx.stroke()
        ctx.move_to(x + dx * s, y - .42 * s)
        ctx.line_to(x + dx * s * 1.15, y)
        set_cor(ctx, '#3155A4')
        ctx.set_line_width(.105 * s)
        ctx.stroke()
    ret_arredondado(ctx, x - .21 * s, y - .86 * s, .42 * s, .48 * s,
                    .14 * s)                   # tronco
    preencher(ctx, roupa, lw=max(4, .028 * s))
    for lado in (-1, 1):                       # braços
        ctx.move_to(x + lado * .19 * s, y - .78 * s)
        if braco:
            ctx.line_to(x + lado * .34 * s, y - 1.02 * s)
        else:
            ctx.line_to(x + lado * .3 * s, y - .48 * s)
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(.13 * s)
        ctx.stroke()
        ctx.move_to(x + lado * .19 * s, y - .78 * s)
        if braco:
            ctx.line_to(x + lado * .34 * s, y - 1.02 * s)
        else:
            ctx.line_to(x + lado * .3 * s, y - .48 * s)
        set_cor(ctx, roupa)
        ctx.set_line_width(.09 * s)
        ctx.stroke()
    ctx.arc(x, y - 1.02 * s, .17 * s, 0, 2 * math.pi)   # cabeça
    preencher(ctx, pele, lw=max(4, .028 * s))
    ctx.save()
    ctx.arc(x, y - 1.02 * s, .17 * s, math.pi * 1.05, math.pi * 1.95)
    ctx.line_to(x, y - 1.02 * s)
    ctx.close_path()
    preencher(ctx, '#3A2A1E', lw=0)
    ctx.restore()
    if rosto:                                  # pessoa grande tem cara
        for dx in (-.06, .06):
            ctx.arc(x + dx * s, y - 1.005 * s, .016 * s, 0, 2 * math.pi)
            set_cor(ctx, R.TINTA)
            ctx.fill()
        ctx.arc(x, y - .95 * s, .05 * s, math.pi * .15, math.pi * .85)
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(.016 * s)
        ctx.stroke()


def _multidao(ctx, t, y_base=1130, linhas=4, x0=120, x1=960, s0=210):
    """Multidão em fileiras com perspectiva: trás menor e mais alto."""
    rnd = random.Random(56)
    for lin in range(linhas):
        frac = lin / max(1, linhas - 1)
        s = s0 * (.52 + .55 * frac)
        y = y_base - (linhas - 1 - lin) * 118
        n = 7 + lin * 2
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5 + (lin % 2) * .3) / n
            x += rnd.uniform(-14, 14)
            _pessoa(ctx, x, y, s * rnd.uniform(.9, 1.08),
                    ROUPAS[rnd.randrange(len(ROUPAS))],
                    PELES[rnd.randrange(len(PELES))], t,
                    fase=rnd.uniform(0, 6.28), braco=(i % 4 == 0))


def _balanca(ctx, t, valor=None, agulha=0.75):
    """Balança de plataforma: aço xadrez, coluna e mostrador analógico."""
    # plataforma em perspectiva
    ctx.move_to(120, 1160)
    ctx.line_to(830, 1160)
    ctx.line_to(900, 1240)
    ctx.line_to(60, 1240)
    ctx.close_path()
    g = cairo.LinearGradient(0, 1160, 0, 1240)
    g.add_color_stop_rgb(0, *cor('#B9C9DA'))
    g.add_color_stop_rgb(1, *cor('#7E93AD'))
    ctx.set_source(g)
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(8)
    ctx.stroke()
    for i in range(9):                         # chapa xadrez
        x = 150 + i * 84
        ctx.move_to(x, 1164)
        ctx.line_to(x - 26, 1236)
        set_cor(ctx, (0.3, .4, .55, .5))
        ctx.set_line_width(5)
        ctx.stroke()
    ctx.rectangle(60, 1240, 840, 34)           # base da plataforma
    preencher(ctx, '#5B7189', lw=7)
    # coluna + mostrador
    ret_arredondado(ctx, 884, 640, 56, 560, 16)
    preencher(ctx, '#7E93AD', lw=7)
    ctx.arc(912, 560, 118, 0, 2 * math.pi)
    preencher(ctx, '#F4F1E8', lw=10)
    for i in range(11):                        # marcas do mostrador
        a = math.pi * .75 + i * math.pi * 1.5 / 10
        ctx.move_to(912 + 88 * math.cos(a), 560 + 88 * math.sin(a))
        ctx.line_to(912 + 104 * math.cos(a), 560 + 104 * math.sin(a))
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(6 if i % 5 == 0 else 3)
        ctx.stroke()
    a = math.pi * .75 + agulha * math.pi * 1.5 \
        + .02 * math.sin(t * 7)                # agulha tremendo no peso
    ctx.move_to(912, 560)
    ctx.line_to(912 + 92 * math.cos(a), 560 + 92 * math.sin(a))
    set_cor(ctx, VERMELHO)
    ctx.set_line_width(10)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    ctx.arc(912, 560, 16, 0, 2 * math.pi)
    preencher(ctx, R.TINTA, lw=0)
    texto(ctx, 't', 912, 646, 44, R.TEXTO_SUAVE, contorno=0)
    if valor:
        R.placa(ctx, 912, 760, valor, tam=46, cor_fundo='#23202E',
                cor_texto='#7BE35A')


def _itaipu(ctx, t, s=1.0, cx=CX, base=1240):
    """Barragem de Itaipu: crista, contrafortes e vertedouro com água."""
    ctx.save()
    ctx.translate(cx, base)
    ctx.scale(s, s)
    # lago atrás da crista
    ctx.rectangle(-470, -560, 940, 70)
    preencher(ctx, '#2FA8E0', lw=7)
    for i in range(6):
        x = -420 + i * 150 + 30 * math.sin(t * 2 + i)
        ctx.arc(x, -528, 26, math.pi, 0)
        set_cor(ctx, (1, 1, 1, .75))
        ctx.set_line_width(6)
        ctx.stroke()
    # corpo da barragem (face de jusante inclinada)
    ctx.move_to(-470, -490)
    ctx.line_to(470, -490)
    ctx.line_to(400, 0)
    ctx.line_to(-400, 0)
    ctx.close_path()
    g = cairo.LinearGradient(-470, 0, 470, 0)
    g.add_color_stop_rgb(0, *cor('#9AA3B8'))
    g.add_color_stop_rgb(.5, *cor('#C9CFDD'))
    g.add_color_stop_rgb(1, *cor('#7E93AD'))
    ctx.set_source(g)
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(8)
    ctx.stroke()
    # contrafortes triangulares
    for i in range(7):
        x = -390 + i * 130
        ctx.move_to(x, -486)
        ctx.line_to(x + 44, 0)
        ctx.line_to(x - 44, 0)
        ctx.close_path()
        preencher(ctx, '#8A94AC', lw=6)
    # crista com postes
    ret_arredondado(ctx, -486, -540, 972, 52, 14)
    preencher(ctx, '#E4E9F2', lw=7)
    for i in range(8):
        x = -420 + i * 120
        ctx.move_to(x, -540)
        ctx.line_to(x, -596)
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(7)
        ctx.stroke()
        ctx.arc(x, -604, 11, 0, 2 * math.pi)
        preencher(ctx, '#FFD23F', lw=5)
    # vertedouro: lâmina de água descendo no centro
    ctx.move_to(-120, -490)
    ctx.curve_to(-96, -320, -80, -140, -70, 0)
    ctx.line_to(70, 0)
    ctx.curve_to(80, -140, 96, -320, 120, -490)
    ctx.close_path()
    set_cor(ctx, (0.18, .66, .88, .88))
    ctx.fill()
    for i in range(5):
        x = -72 + i * 36
        for j in range(3):
            y = -460 + ((t * 420 + j * 170 + i * 47) % 440)
            ctx.save()
            ctx.translate(x + (y + 460) * .04, y)
            ctx.scale(1, 2.4)
            ctx.arc(0, 0, 9, 0, 2 * math.pi)
            set_cor(ctx, (1, 1, 1, .85))
            ctx.fill()
            ctx.restore()
    # espuma na base
    for i in range(7):
        ctx.arc(-120 + i * 40, -16 - 8 * abs(math.sin(t * 5 + i)),
                30, 0, 2 * math.pi)
        set_cor(ctx, (1, 1, 1, .9))
        ctx.fill()
    ctx.restore()


def _cubo_concreto(ctx, cx, base, lado=330):
    """Cubo de 1 m³ de concreto com textura e cota."""
    dx, dy = lado * .42, lado * .24
    topo = base - lado - dy
    faces = [([(cx - lado / 2, topo + dy), (cx, topo + 2 * dy),
               (cx, base), (cx - lado / 2, base - dy)], '#9AA3B8'),
             ([(cx, topo + 2 * dy), (cx + lado / 2, topo + dy),
               (cx + lado / 2, base - dy), (cx, base)], '#7E93AD'),
             ([(cx - lado / 2, topo + dy), (cx, topo),
               (cx + lado / 2, topo + dy), (cx, topo + 2 * dy)], '#C9CFDD')]
    for pts, c in faces:
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        preencher(ctx, c, lw=8)
    rnd = random.Random(7)
    for _ in range(90):                        # agregado do concreto
        x = rnd.uniform(cx - lado / 2 + 16, cx + lado / 2 - 16)
        y = rnd.uniform(topo + dy + 20, base - 20)
        ctx.arc(x, y, rnd.uniform(2, 6), 0, 2 * math.pi)
        set_cor(ctx, (0.3, .36, .48, rnd.uniform(.2, .5)))
        ctx.fill()
    # cota de 1 m
    ctx.move_to(cx - lado / 2 - 44, topo + dy)
    ctx.line_to(cx - lado / 2 - 44, base)
    set_cor(ctx, VERMELHO)
    ctx.set_line_width(7)
    ctx.stroke()
    for y in (topo + dy, base):
        ctx.move_to(cx - lado / 2 - 70, y)
        ctx.line_to(cx - lado / 2 - 18, y)
        ctx.stroke()
    texto(ctx, '1 m', cx - lado / 2 - 96, (topo + dy + base) / 2, 52,
          VERMELHO, contorno=0)


# Contorno simplificado do Brasil (moldura do total, declarado no
# roteiro): norte amazônico, bojo do Nordeste, sul afunilando.
BRASIL = [(.08, .30), (.16, .18), (.30, .10), (.44, .06), (.56, .10),
          (.66, .16), (.78, .20), (.88, .28), (.94, .38), (.90, .46),
          (.84, .52), (.80, .62), (.72, .72), (.64, .84), (.56, .96),
          (.48, .92), (.44, .80), (.38, .68), (.28, .60), (.18, .52),
          (.10, .42)]


def _mapa_brasil(ctx, cx=500, cy=790, w=900, h=840):
    ctx.move_to(cx + (BRASIL[0][0] - .5) * w, cy + (BRASIL[0][1] - .5) * h)
    for fx, fy in BRASIL[1:]:
        ctx.line_to(cx + (fx - .5) * w, cy + (fy - .5) * h)
    ctx.close_path()
    set_cor(ctx, (0.12, .54, .30, .22))
    ctx.fill_preserve()
    set_cor(ctx, (0.08, .45, .25, .9))
    ctx.set_line_width(13)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    # faixa amarela do losango, discreta
    ctx.save()
    ctx.translate(cx + 60, cy - 30)
    ctx.rotate(-.32)
    ret_arredondado(ctx, -210, -26, 420, 52, 26)
    set_cor(ctx, (1, .82, .25, .35))
    ctx.fill()
    ctx.restore()


def _balanca_prato(ctx, t):
    """Balança de prato: pessoa num prato, pesos de 70 kg no outro."""
    cx, topo = 540, 690
    ctx.move_to(cx, topo)
    ctx.line_to(cx, 1160)
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(26)
    ctx.stroke()
    ctx.move_to(cx, topo)
    ctx.line_to(cx, 1160)
    set_cor(ctx, '#7E93AD')
    ctx.set_line_width(16)
    ctx.stroke()
    ret_arredondado(ctx, cx - 130, 1150, 260, 44, 16)
    preencher(ctx, '#5B7189', lw=7)
    bal = .045 * math.sin(t * 2.6)
    for lado, rot in ((-1, 'pessoa'), (1, 'pesos')):
        px = cx + lado * 330
        py = topo + lado * 330 * math.sin(bal) + 190
        ctx.move_to(cx, topo)
        ctx.line_to(px, topo + lado * 330 * math.sin(bal))
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(18)
        ctx.stroke()
        for dx in (-110, 110):                 # cordas do prato
            ctx.move_to(px, py - 190)
            ctx.line_to(px + dx, py)
            set_cor(ctx, R.TEXTO_SUAVE)
            ctx.set_line_width(6)
            ctx.stroke()
        ctx.move_to(px - 150, py)
        ctx.curve_to(px - 90, py + 64, px + 90, py + 64, px + 150, py)
        ctx.close_path()
        preencher(ctx, '#FFD23F', lw=8)
        if lado < 0:
            _pessoa(ctx, px, py + 6, 300, '#2456C8', '#C98A5E', t,
                    braco=True, rosto=True)
        else:
            for i, (dx, dy, rotulo) in enumerate(
                    ((-70, 0, '50'), (66, 0, '20'), (0, -86, ''))):
                ret_arredondado(ctx, px + dx - 62, py - 78 + dy, 124, 78, 14)
                preencher(ctx, '#4A4E63', lw=7)
                if rotulo:
                    texto(ctx, rotulo, px + dx, py - 38 + dy, 46, 'branco',
                          contorno=0)
    ctx.arc(cx, topo, 30, 0, 2 * math.pi)
    preencher(ctx, '#FFD23F', lw=8)


def _gente_e_barragem(ctx, t):
    """Lado a lado, abaixo da faixa de texto: a multidão e Itaipu."""
    _multidao(ctx, t, y_base=1220, linhas=4, x0=70, x1=500, s0=200)
    _itaipu(ctx, t, s=.5, cx=770, base=1236)


def peso_brasil(ctx, t, dur, v):
    m = v.get('modo', 'multidao')
    if A.limpa(v):
        A.palco(ctx, v)
        _multidao(ctx, t, y_base=1160)
        _balanca(ctx, t, agulha=max(0.0, min(1.0, .62 - .62 * 2.718 ** (-2.4 * t) + A.tranco(t, .3, .12))))
        A.titulo(ctx, v, t)
        return
    seq = _seq(v)
    R.cena_base(ctx, t, seq, REGUA, CLARA)
    R.chao(ctx, CHAO)
    if m == 'abertura':
        _mapa_brasil(ctx)
        _multidao(ctx, t, y_base=1160)
        _balanca(ctx, t, agulha=.55)
        R.etiqueta(ctx, 912, 560, 700, 440, ['balança', 'de plataforma'])
    elif m == 'multidao':
        with L.encaixe(ctx, 490 if v.get('tela') else 400, 400, 1274):
            _mapa_brasil(ctx)
            _multidao(ctx, t, y_base=1160, linhas=5, s0=230)
            _balanca(ctx, t, agulha=.72)
        if v.get('tela'):
            R.placa(ctx, CX, 404, 'SEGUE AÍ →', tam=64, cor_fundo=AZUL,
                    cor_texto='branco')
    elif m in ('aposta', 'pausa'):
        L.opcoes(ctx, [('MAIS QUE METADE', 'verde'),
                       ('MENOS QUE METADE', 'vermelho')], pausa=m == 'pausa')
        _gente_e_barragem(ctx, t)
    elif m == 'populacao':
        _mapa_brasil(ctx, cy=870, h=720)
        _multidao(ctx, t, y_base=1190, linhas=5, s0=230)
        if v.get('valor'):
            L.placa(ctx, CX, 428, v['valor'], tam=80, cor_fundo=VERDE,
                    cor_texto='branco', nota=v.get('nota', ''))
    elif m == 'exemplo':
        _balanca_prato(ctx, t)
        if v.get('valor'):
            L.placa(ctx, CX, 428, v['valor'], tam=80, cor_fundo='#FFD23F',
                    nota=v.get('nota', ''))
    elif m == 'ressalva':
        L.placa(ctx, CX, 408, v.get('texto', ''), tam=62,
                cor_fundo='#FFD23F', giro=-.015)
        texto(ctx, 'hipótese declarada da conta', CX, 516, 46,
              R.TEXTO_SUAVE, contorno=0)
        _pessoa(ctx, CX, 1210, 510, '#E63946', '#8A5A3B', t, rosto=True)
    elif m == 'conta':
        L.conta(ctx, v.get('valores', ['', '']), '×', v.get('resultado', ''),
                nota=v.get('nota', ''), cor_resultado=VERDE, t=t)
        _multidao(ctx, t, y_base=1230, linhas=4, s0=190)
    elif m == 'payoff':
        if v.get('valor'):
            L.placa(ctx, CX, 412, v['valor'], tam=80, cor_fundo=VERMELHO,
                    cor_texto='branco', giro=-.02)
        with L.encaixe(ctx, 520, 400, 1274, cx=590):
            _mapa_brasil(ctx)
            _multidao(ctx, t, y_base=1160, linhas=5, s0=240)
            _balanca(ctx, t, agulha=.96)
        desenhar_reacao(ctx, t, v.get('reacao', 'capacete_cai'),
                        x=180, y=CHAO - 6, s=250)
    elif m == 'itaipu':
        _itaipu(ctx, t, s=1.0)
        if v.get('valor'):
            L.placa(ctx, CX, 440, v['valor'], tam=72, cor_fundo=AZUL,
                    cor_texto='branco', nota=v.get('nota', ''))
    elif m == 'densidade':
        if v.get('valor'):
            L.placa(ctx, CX, 428, v['valor'], tam=72, cor_fundo='#FFD23F',
                    nota=v.get('nota', ''))
        texto(ctx, 'cada metro cúbico de concreto', CX, 570, 48,
              R.TEXTO_SUAVE, contorno=0)
        _cubo_concreto(ctx, 580, 1210, lado=430)
    elif m == 'comparador':
        valores = v.get('valores', ['', ''])
        texto(ctx, v.get('nota', ''), CX, 376, 42, R.TEXTO_SUAVE,
              contorno=0)
        L.placa(ctx, 290, 500, valores[0], tam=42, cor_fundo=VERDE,
                cor_texto='branco', nota='gente de exemplo', pad_x=24)
        if len(valores) > 1:
            L.placa(ctx, 790, 500, valores[1], tam=42, cor_fundo=AZUL,
                    cor_texto='branco', nota='concreto convertido', pad_x=24)
        _gente_e_barragem(ctx, t)
    elif m == 'barra':
        texto(ctx, v.get('titulo', ''), CX, 384, 46, R.TEXTO_SUAVE,
              contorno=0)
        _itaipu(ctx, t, s=.84, base=980)
        amp = v.get('amp', .492)
        x0, x1, y = 120, 960, 1140
        ret_arredondado(ctx, x0, y, x1 - x0, 74, 30)
        preencher(ctx, '#D8CFBB', lw=8)
        k = min(1.0, .2 + t * .8)
        ret_arredondado(ctx, x0, y, (x1 - x0) * amp * k, 74, 30)
        preencher(ctx, VERDE, lw=0)
        xm = x0 + (x1 - x0) * v.get('_marca_amp', .5)
        ctx.move_to(xm, y - 34)
        ctx.line_to(xm, y + 96)
        set_cor(ctx, VERMELHO)
        ctx.set_line_width(8)
        ctx.stroke()
        texto(ctx, v.get('marca_rotulo', 'METADE'), xm, y - 70, 50,
              VERMELHO, contorno=0)
        L.placa(ctx, x0 + (x1 - x0) * amp / 2, y + 37, v.get('valor', ''),
                tam=54, pad_y=18)
    elif m == 'callback':
        _itaipu(ctx, t, s=.96)
        R.placa(ctx, 720, 430, 'DE NOVO?!', tam=72, cor_fundo='#FFD23F',
                giro=.03)
    elif m == 'opiniao':
        L.placa(ctx, CX, 420, 'OPINIÃO DO CAPITÃO', tam=60,
                cor_fundo='#FFD23F')
        _multidao(ctx, t, y_base=1200, linhas=5, s0=230)
    elif m in ('veredito', 'fechamento'):
        L.placa(ctx, CX, 416, v.get('texto', 'QUASE METADE'),
                tam=76 if len(v.get('texto', '')) <= 14 else 58,
                cor_fundo=VERDE, cor_texto='branco', giro=-.015)
        if v.get('cta'):
            texto(ctx, 'manda a conta absurda aí', CX, 540, 50,
                  R.TEXTO_SUAVE, contorno=0)
        _gente_e_barragem(ctx, t)
    # no payoff quem pula é o Capitão da cena; o da faixa já começa pousado,
    # senão o salto dele encosta na legenda falada
    R.fechar(ctx, t + (.55 if m == 'payoff' else 0), seq, REGUA, CLARA)
