"""Cadeira plástica de festa (EI-054) — direção prova-rigor.

Objeto pela geometria real: cadeira monobloco de polipropileno vista de
frente — encosto curvo com ripas vazadas (o fundo aparece pelos vãos),
assento trapezoidal com furos de drenagem, quatro pernas abertas
(empilhável) e travessas laterais. Vista lateral só onde a física pede:
inclinar pra trás e flexão da perna. Número na tela vem do visual do
roteiro; constante aqui é só proporção de desenho.
"""
import math
import random

import cairocffi as cairo

from . import rigor as R, rigor_abertura as A
from .desenho import cor, preencher, ret_arredondado, set_cor, seta, texto
from .humor import desenhar_reacao

CX = 540
CHAO = 1240
REGUA, CLARA = '#1E7FB8', '#8FD0F2'
VERMELHO, AZUL, VERDE = '#B3371F', '#2456C8', '#0E7A5F'
PLASTICO, PLASTICO_E, PLASTICO_S = '#F4F1E8', '#CFC8B4', '#A79E86'

SEQ = {
    'abertura': (1, 'a pergunta', 'ISSO AGUENTA?', VERMELHO, 'aposta'),
    'contexto': (2, 'o spoiler', 'É INCLINAR', AZUL, 'ironia'),
    'aposta': (3, 'a aposta', 'DOBRA OU REPARTE?', AZUL, 'aposta'),
    'pausa': (4, 'pausa e comenta', 'SEU CHUTE?', AZUL, 'aposta'),
    'exemplo': (6, 'o exemplo', '90 KG PARADO', AZUL, 'neutro'),
    'conta': (7, 'a conta', 'REPARTE EM 4', AZUL, 'neutro'),
    'resultado': (8, 'o reparto', '22,5 POR PERNA', VERDE, 'neutro'),
    'inclinada_conta': (9, 'inclinou', 'SÓ 2 NO CHÃO', VERMELHO, 'espanto'),
    'payoff': (10, 'o pedágio', '45 POR PERNA!', VERMELHO, 'susto'),
    'cta': (11, 'segue aí', 'PRÓXIMO RAIO-X', AZUL, 'veredito'),
    'flexao': (13, 'não é só aperto', 'FLEXÃO!', VERMELHO, 'espanto'),
    'callback': (15, 'de novo?!', 'O APOIO PAGA', AZUL, 'ironia'),
    'opiniao': (17, 'eu acho', 'FIRME NO CHÃO', VERDE, 'ironia'),
    'ressalva': (18, 'ressalva honesta', 'SOL TRINCA', VERMELHO, 'neutro'),
    'fechamento': (19, 'veredito', 'PEDÁGIO ATRÁS', VERMELHO, 'veredito'),
}


def _seq(v):
    m = v.get('modo', 'contexto')
    if m == 'vulnerabilidade':
        return ((5, 'confesso', 'APOSTEI ERRADO', AZUL, 'duvida')
                if v.get('fase') == 'texto' else
                (16, 'a correção', 'A CONTA VENCEU', VERDE, 'vitoria'))
    if m == 'comparador':
        return ((12, 'o ensaio', 'CLASSE A: 154', AZUL, 'neutro')
                if v.get('destaque') == 'a' else
                (14, 'o ensaio', 'IRRESTRITO: 182', VERDE, 'neutro'))
    return SEQ.get(m, SEQ['contexto'])


def _grad(ctx, x0, x1, stops):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for p, c in stops:
        g.add_color_stop_rgb(p, *cor(c))
    ctx.set_source(g)


def _speckle(ctx, x0, y0, x1, y1, n, seed):
    rnd = random.Random(seed)
    for _ in range(n):
        ctx.arc(rnd.uniform(x0, x1), rnd.uniform(y0, y1),
                rnd.uniform(1.5, 4), 0, 2 * math.pi)
        set_cor(ctx, (0.45, .4, .3, rnd.uniform(.05, .16)))
        ctx.fill()


def _perna(ctx, x_topo, y_topo, x_pe, y_pe, larg_topo, larg_pe, c=PLASTICO):
    ctx.move_to(x_topo - larg_topo / 2, y_topo)
    ctx.line_to(x_topo + larg_topo / 2, y_topo)
    ctx.line_to(x_pe + larg_pe / 2, y_pe)
    ctx.line_to(x_pe - larg_pe / 2, y_pe)
    ctx.close_path()
    _grad(ctx, x_pe - larg_pe, x_pe + larg_pe,
          [(0, PLASTICO_E), (.45, c), (1, PLASTICO_S)])
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(7)
    ctx.stroke()
    ctx.move_to(x_topo, y_topo + 14)
    ctx.line_to(x_pe, y_pe - 16)
    set_cor(ctx, (0.55, .5, .4, .45))
    ctx.set_line_width(4)
    ctx.stroke()


def _cadeira_frente(ctx, cx=CX, chao=CHAO, s=1.0, pessoa=False,
                    rachada=False, t=0.0):
    ctx.save()
    ctx.translate(cx, chao)
    ctx.scale(s, s)
    R.sombra_chao(ctx, 0, 6, 330)
    _perna(ctx, -196, -430, -238, 0, 62, 46, PLASTICO_E)
    _perna(ctx, 196, -430, 238, 0, 62, 46, PLASTICO_E)
    topo_y, base_y = -872, -452
    for lado in (-1, 1):
        ctx.move_to(lado * 252, topo_y + 60)
        ctx.curve_to(lado * 238, -680, lado * 214, -540, lado * 202, base_y)
        ctx.line_to(lado * 150, base_y)
        ctx.curve_to(lado * 164, -560, lado * 188, -690, lado * 198, topo_y + 74)
        ctx.close_path()
        _grad(ctx, lado * 150, lado * 260,
              [(0, PLASTICO), (1, PLASTICO_E)] if lado > 0
              else [(0, PLASTICO_E), (1, PLASTICO)])
        ctx.fill_preserve()
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(7)
        ctx.stroke()
    # ripas VERTICAIS vazadas do encosto (declarado no roteiro), com
    # trilho superior curvo ligando os montantes
    ctx.move_to(-252, topo_y + 66)
    ctx.curve_to(-120, topo_y - 6, 120, topo_y - 6, 252, topo_y + 66)
    ctx.line_to(240, topo_y + 138)
    ctx.curve_to(110, topo_y + 72, -110, topo_y + 72, -240, topo_y + 138)
    ctx.close_path()
    _grad(ctx, -250, 250,
          [(0, PLASTICO_E), (.35, PLASTICO), (.62, '#FFFFFF'),
           (1, PLASTICO_S)])
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(7)
    ctx.stroke()
    for i, fx in enumerate((-168, -84, 0, 84, 168)):
        ctx.move_to(fx - 27, topo_y + 118)
        ctx.curve_to(fx - 20, -680, fx - 16, -560, fx - 14, base_y + 6)
        ctx.line_to(fx + 14, base_y + 6)
        ctx.curve_to(fx + 16, -560, fx + 20, -680, fx + 27, topo_y + 118)
        ctx.close_path()
        _grad(ctx, fx - 28, fx + 28,
              [(0, PLASTICO_E), (.45, PLASTICO), (.75, '#FFFFFF'),
               (1, PLASTICO_S)])
        ctx.fill_preserve()
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(6)
        ctx.stroke()
        _speckle(ctx, fx - 20, -740, fx + 20, -520, 10, 10 + i)
    ret_arredondado(ctx, -216, -492, 432, 52, 20)
    preencher(ctx, PLASTICO, lw=7)
    ctx.move_to(-238, -452)
    ctx.line_to(238, -452)
    ctx.line_to(292, -372)
    ctx.curve_to(150, -338, -150, -338, -292, -372)
    ctx.close_path()
    _grad(ctx, -290, 290,
          [(0, PLASTICO_E), (.35, PLASTICO), (.65, '#FFFFFF'),
           (1, PLASTICO_S)])
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(8)
    ctx.stroke()
    for fx in (-150, -50, 50, 150):
        ctx.save()
        ctx.translate(fx, -402)
        ctx.scale(1, .32)
        ctx.arc(0, 0, 34, 0, 2 * math.pi)
        ctx.restore()
        preencher(ctx, PLASTICO_S, lw=5)
    ctx.move_to(-292, -372)
    ctx.curve_to(-150, -338, 150, -338, 292, -372)
    ctx.line_to(284, -318)
    ctx.curve_to(140, -288, -140, -288, -284, -318)
    ctx.close_path()
    preencher(ctx, PLASTICO_E, lw=7)
    for lado in (-1, 1):
        ctx.move_to(lado * 262, -330)
        ctx.line_to(lado * 246, -120)
        set_cor(ctx, PLASTICO_S)
        ctx.set_line_width(26)
        ctx.stroke()
    _perna(ctx, -252, -348, -308, 0, 74, 54)
    _perna(ctx, 252, -348, 308, 0, 74, 54)
    if rachada:
        ctx.move_to(-120, -470)
        for dx, dy in ((46, 52), (-30, 58), (48, 54), (-24, 60), (40, 48)):
            ctx.rel_line_to(dx, dy)
        set_cor(ctx, VERMELHO)
        ctx.set_line_width(8)
        ctx.stroke()
        ctx.move_to(150, -760)
        for dx, dy in ((-38, 44), (26, 40), (-34, 46)):
            ctx.rel_line_to(dx, dy)
        ctx.stroke()
    if pessoa:
        _pessoa_frente(ctx, t)
    ctx.restore()


def _pessoa_frente(ctx, t):
    bob = 4 * math.sin(t * 2.2)
    for lado in (-1, 1):
        ctx.move_to(lado * 128, -330 + bob)
        ctx.line_to(lado * 138, -64)
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(76)
        ctx.stroke()
        ctx.move_to(lado * 128, -330 + bob)
        ctx.line_to(lado * 138, -64)
        set_cor(ctx, '#3155A4')
        ctx.set_line_width(60)
        ctx.stroke()
        ret_arredondado(ctx, lado * 138 - 46, -58, 118, 42, 18)
        preencher(ctx, '#2B2440', lw=7)
    for lado in (-1, 1):
        ctx.move_to(lado * 62, -418 + bob)
        ctx.line_to(lado * 150, -348 + bob)
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(92)
        ctx.stroke()
        ctx.move_to(lado * 62, -418 + bob)
        ctx.line_to(lado * 150, -348 + bob)
        set_cor(ctx, '#3D66B8')
        ctx.set_line_width(74)
        ctx.stroke()
    ctx.move_to(-118, -430 + bob)
    ctx.curve_to(-132, -580, -104, -668, -66, -706 + bob)
    ctx.line_to(66, -706 + bob)
    ctx.curve_to(104, -668, 132, -580, 118, -430 + bob)
    ctx.close_path()
    _grad(ctx, -130, 130, [(0, '#1E7FB8'), (.5, '#3EC6FF'), (1, '#1668A0')])
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(8)
    ctx.stroke()
    for lado in (-1, 1):
        ctx.move_to(lado * 104, -676 + bob)
        ctx.curve_to(lado * 168, -560, lado * 166, -452, lado * 138, -372 + bob)
        set_cor(ctx, R.TINTA)
        ctx.set_line_width(58)
        ctx.stroke()
        ctx.move_to(lado * 104, -676 + bob)
        ctx.curve_to(lado * 168, -560, lado * 166, -452, lado * 138, -372 + bob)
        set_cor(ctx, '#2FA8E0')
        ctx.set_line_width(42)
        ctx.stroke()
        ctx.arc(lado * 136, -362 + bob, 30, 0, 2 * math.pi)
        preencher(ctx, '#F2C49B', lw=7)
    ctx.arc(0, -788 + bob, 72, 0, 2 * math.pi)
    preencher(ctx, '#F2C49B', lw=8)
    ctx.save()
    ctx.arc(0, -788 + bob, 72, math.pi * 1.02, math.pi * 1.98)
    ctx.line_to(0, -788 + bob)
    ctx.close_path()
    preencher(ctx, '#3A2A1E', lw=0)
    ctx.restore()
    for dx in (-26, 26):
        ctx.arc(dx, -792 + bob, 7, 0, 2 * math.pi)
        set_cor(ctx, R.TINTA)
        ctx.fill()
    ctx.arc(0, -748 + bob, 26, math.pi * .15, math.pi * .85)
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(7)
    ctx.stroke()


def _cadeira_lado(ctx, cx=430, chao=CHAO, s=1.0, inclina=0.0,
                  pessoa=True, flexao=0.0, t=0.0):
    balanco = inclina * .014 * math.sin(t * 5) if inclina else 0.0
    ctx.save()
    ctx.translate(cx, chao)
    R.sombra_chao(ctx, 190 * s, 8, 320 * s)
    ctx.rotate(-(inclina + balanco))
    ctx.scale(s, s)
    _perna(ctx, 66, -430, 84, 0, 46, 38, PLASTICO_E)
    _perna(ctx, 452, -430, 486, 0, 52, 42, PLASTICO_E)
    ctx.move_to(28, -438)
    ctx.curve_to(-16, -620, -52, -760, -78, -880)
    ctx.line_to(6, -892)
    ctx.curve_to(38, -748, 72, -600, 104, -448)
    ctx.close_path()
    _grad(ctx, -80, 110, [(0, PLASTICO_E), (.55, PLASTICO), (1, '#FFFFFF')])
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(8)
    ctx.stroke()
    for fy in (-806, -694, -582):
        off = (fy + 806) * .12
        ctx.move_to(-58 + off, fy)
        ctx.line_to(58 + off, fy - 14)
        set_cor(ctx, R.PAPEL)
        ctx.set_line_width(34)
        ctx.stroke()
        ctx.move_to(-58 + off, fy)
        ctx.line_to(58 + off, fy - 14)
        set_cor(ctx, (0.55, .5, .4, .5))
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.move_to(6, -452)
    ctx.line_to(486, -452)
    ctx.line_to(500, -388)
    ctx.line_to(20, -388)
    ctx.close_path()
    _grad(ctx, 0, 500, [(0, PLASTICO_E), (.5, PLASTICO), (1, '#FFFFFF')])
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(8)
    ctx.stroke()
    _perna(ctx, 452, -400, 492, 0, 66, 50)
    if flexao:
        dobra = 58 * flexao * (1 + .07 * math.sin(t * 7))
        ctx.move_to(18, -430)
        ctx.curve_to(18 + dobra, -290, 18 + dobra, -140, 30, 0)
        ctx.line_to(88, 0)
        ctx.curve_to(76 + dobra, -150, 76 + dobra, -300, 82, -430)
        ctx.close_path()
        preencher(ctx, '#F6C9B8', lw=8)
        for fy in (-330, -230, -130):
            ctx.move_to(30 + dobra * .8, fy)
            ctx.line_to(86 + dobra * .8, fy - 16)
            set_cor(ctx, VERMELHO)
            ctx.set_line_width(6)
            ctx.stroke()
    else:
        _perna(ctx, 50, -430, 58, 0, 70, 54)
    if pessoa:
        _pessoa_lado(ctx, t)
    ctx.restore()


def _pessoa_lado(ctx, t):
    bob = 4 * math.sin(t * 2.2)
    ctx.move_to(452, -400 + bob)
    ctx.line_to(458, -70)
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(78)
    ctx.stroke()
    ctx.move_to(452, -400 + bob)
    ctx.line_to(458, -70)
    set_cor(ctx, '#3155A4')
    ctx.set_line_width(62)
    ctx.stroke()
    ret_arredondado(ctx, 420, -64, 128, 44, 18)
    preencher(ctx, '#2B2440', lw=7)
    ctx.move_to(150, -462 + bob)
    ctx.line_to(452, -412 + bob)
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(96)
    ctx.stroke()
    ctx.move_to(150, -462 + bob)
    ctx.line_to(452, -412 + bob)
    set_cor(ctx, '#3D66B8')
    ctx.set_line_width(78)
    ctx.stroke()
    ctx.move_to(96, -470 + bob)
    ctx.curve_to(52, -610, 30, -700, 44, -764 + bob)
    ctx.line_to(176, -748 + bob)
    ctx.curve_to(196, -640, 196, -540, 210, -470 + bob)
    ctx.close_path()
    _grad(ctx, 30, 210, [(0, '#1668A0'), (.6, '#3EC6FF'), (1, '#1E7FB8')])
    ctx.fill_preserve()
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(8)
    ctx.stroke()
    ctx.move_to(150, -706 + bob)
    ctx.curve_to(250, -600, 330, -500, 402, -440 + bob)
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(58)
    ctx.stroke()
    ctx.move_to(150, -706 + bob)
    ctx.curve_to(250, -600, 330, -500, 402, -440 + bob)
    set_cor(ctx, '#2FA8E0')
    ctx.set_line_width(42)
    ctx.stroke()
    ctx.arc(408, -434 + bob, 30, 0, 2 * math.pi)
    preencher(ctx, '#F2C49B', lw=7)
    ctx.arc(118, -848 + bob, 70, 0, 2 * math.pi)
    preencher(ctx, '#F2C49B', lw=8)
    ctx.save()
    ctx.arc(104, -862 + bob, 68, math.pi * .95, math.pi * 1.95)
    ctx.line_to(104, -862 + bob)
    ctx.close_path()
    preencher(ctx, '#3A2A1E', lw=0)
    ctx.restore()
    ctx.arc(148, -852 + bob, 7, 0, 2 * math.pi)
    set_cor(ctx, R.TINTA)
    ctx.fill()
    ctx.arc(150, -812 + bob, 22, math.pi * .1, math.pi * .7)
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(7)
    ctx.stroke()


def _sol(ctx, t, x=892, y=520):
    ctx.arc(x, y, 78, 0, 2 * math.pi)
    preencher(ctx, '#FFD23F', lw=8)
    for i in range(8):
        a = i * math.pi / 4 + t * .3
        ctx.move_to(x + 100 * math.cos(a), y + 100 * math.sin(a))
        ctx.line_to(x + 146 * math.cos(a), y + 146 * math.sin(a))
        set_cor(ctx, '#FF8C42')
        ctx.set_line_width(13)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()


def _barras_ensaio(ctx, t, valores, destaque):
    rotulos = ['EXEMPLO', 'CLASSE A', 'CLASSE B']
    cores = [AZUL, '#D9A400', VERDE]
    nums = [float(str(v).split()[0].replace(',', '.')) for v in valores]
    base, topo = 1180, 560
    for i, (rot, c, n) in enumerate(zip(rotulos, cores, nums)):
        x = 270 + i * 270
        h = (base - topo) * n / max(nums) * min(1.0, .25 + t * .9)
        ativo = (i == 0 or i == destaque)
        ret_arredondado(ctx, x - 96, base - h, 192, h, 22)
        preencher(ctx, c if ativo else '#D8CFBB', lw=8)
        R.placa(ctx, x, base - h - 78, valores[i], tam=54,
                cor_fundo='branco' if ativo else '#EFE6D2')
        texto(ctx, rot, x, base + 58, 42,
              R.TINTA if ativo else R.TEXTO_SUAVE, contorno=0)
    ctx.move_to(90, base)
    ctx.line_to(990, base)
    set_cor(ctx, R.TINTA)
    ctx.set_line_width(7)
    ctx.stroke()


def cadeira(ctx, t, dur, v):
    m = v.get('modo', 'contexto')
    if A.limpa(v):
        A.palco(ctx, v)
        k = A.tranco(t, .05)          # a pessoa acabou de sentar
        ctx.save()
        ctx.translate(CX, CHAO)
        ctx.scale(1 + k * .6, 1 - k)
        ctx.translate(-CX, -CHAO)
        _cadeira_frente(ctx, cx=CX, s=.96, pessoa=True, t=t)
        ctx.restore()
        A.titulo(ctx, v, t)
        return
    seq = _seq(v)
    R.cena_base(ctx, t, seq, REGUA, CLARA)
    R.chao(ctx, CHAO)
    if m == 'abertura':
        _cadeira_frente(ctx, cx=470, s=.92, pessoa=True, t=t)
        for i in range(4):                     # pilha de cadeiras iguais
            _cadeira_frente(ctx, cx=872, chao=CHAO - i * 52, s=.46,
                            pessoa=False, t=t)
        texto(ctx, 'empilhável: peça única', 872, 620, 40,
              R.TEXTO_SUAVE, contorno=0)
        R.etiqueta(ctx, 262, 560, 196, 470,
                   ['encosto vazado', 'monobloco de festa'])
    elif m == 'contexto':
        _cadeira_lado(ctx, cx=400, s=.94, inclina=.15, t=t)
        texto(ctx, 'pernas da frente no ar', 680, 1140, 44, VERMELHO,
              contorno=0)
    elif m in ('aposta', 'pausa'):
        _cadeira_lado(ctx, cx=300, s=.62, inclina=.15, t=t)
        R.opcoes(ctx, [(o[0], o[1]) for o in v.get('opcoes', [])], y=760)
        if m == 'pausa':
            texto(ctx, '⏸ pausa e comenta', CX, 1120, 48, R.TINTA,
                  contorno=0)
    elif m == 'vulnerabilidade':
        _cadeira_frente(ctx, cx=740, s=.66, pessoa=True, t=t)
        txt = v.get('texto', '') if v.get('fase') == 'texto' \
            else v.get('correcao', '')
        palavras, linhas, atual = txt.split(), [], ''
        for p in palavras:
            cand = (atual + ' ' + p).strip()
            if atual and len(cand) > 20:
                linhas.append(atual)
                atual = p
            else:
                atual = cand
        if atual:
            linhas.append(atual)
        for i, l in enumerate(linhas[:4]):
            R.placa(ctx, 330, 620 + i * 128, l, tam=46)
    elif m == 'exemplo':
        _cadeira_frente(ctx, cx=560, s=.9, pessoa=True, t=t)
        pulso = 1 + .1 * math.sin(t * 6)
        seta(ctx, 560, 380, 560, 560, VERMELHO, lw=int(26 * pulso))
        if v.get('valor'):
            R.placa(ctx, 838, 452, v['valor'], tam=72,
                    cor_fundo='#FFD23F', nota='pessoa parada')
    elif m in ('conta', 'inclinada_conta'):
        if m == 'conta':
            _cadeira_frente(ctx, cx=540, s=.52, pessoa=True, t=t)
            for px in (392, 688):
                seta(ctx, px, 1030, px, 1180, VERDE, lw=18)
        else:
            _cadeira_lado(ctx, cx=330, s=.56, inclina=.17, t=t)
        valores = v.get('valores', ['', ''])
        R.conta(ctx, valores, v.get('operador', '÷'),
                v.get('resultado', ''), nota=v.get('nota', ''), y=470,
                cor_resultado=VERDE if m == 'conta' else VERMELHO, t=t)
    elif m == 'resultado':
        _cadeira_frente(ctx, cx=540, s=.9, pessoa=True, t=t)
        for px in (268, 812):
            seta(ctx, px, 820, px, 1150, VERDE, lw=22)
            R.placa(ctx, px, 760, v.get('valor', ''), tam=48,
                    cor_fundo='#DFF3E4')
        texto(ctx, 'reparto perfeito, pessoa parada', CX, 420, 44,
              R.TEXTO_SUAVE, contorno=0)
    elif m == 'payoff':
        _cadeira_lado(ctx, cx=470, s=.9, inclina=.18, t=t)
        seta(ctx, 528, 760, 528, 1150, VERMELHO, lw=30)
        if v.get('valor'):
            R.placa(ctx, 752, 470, v['valor'] + ' POR PERNA', tam=54,
                    cor_fundo=VERMELHO, cor_texto='branco', giro=-.03)
        desenhar_reacao(ctx, t, v.get('reacao', 'capacete_cai'),
                        x=196, y=1470, s=330)
    elif m == 'cta':
        _cadeira_frente(ctx, cx=540, s=.88, pessoa=True, t=t)
        R.placa(ctx, CX, 440, 'SEGUE AÍ →', tam=64, cor_fundo=AZUL,
                cor_texto='branco')
    elif m == 'comparador':
        destaque = {'a': 1, 'b': 2}.get(v.get('destaque'), 0)
        _barras_ensaio(ctx, t, v.get('valores', ['0', '0', '0']), destaque)
        texto(ctx, 'ensaio do Inmetro · cadeira nova em laboratório',
              CX, 420, 42, R.TEXTO_SUAVE, contorno=0)
        if v.get('nota'):
            texto(ctx, v['nota'], CX, 1296, 40, R.TEXTO_SUAVE, contorno=0)
    elif m == 'flexao':
        _cadeira_lado(ctx, cx=420, s=.94, inclina=.16, flexao=1.0, t=t)
        R.etiqueta(ctx, 520, 1010, 820, 900,
                   ['perna entorta', 'não só aperta'])
    elif m == 'callback':
        _cadeira_lado(ctx, cx=420, s=.9, inclina=.14, t=t)
        R.placa(ctx, 790, 500, 'DE NOVO?!', tam=72, cor_fundo='#FFD23F',
                giro=.04)
    elif m == 'opiniao':
        _cadeira_frente(ctx, cx=760, s=.72, pessoa=False, t=t)
        R.placa(ctx, 360, 640, 'OPINIÃO DO', tam=56, cor_fundo='#FFD23F')
        R.placa(ctx, 360, 768, 'CAPITÃO', tam=56, cor_fundo='#FFD23F')
        texto(ctx, 'discorda? conta aí', 360, 920, 46, R.TEXTO_SUAVE,
              contorno=0)
    elif m == 'ressalva':
        _sol(ctx, t)
        _cadeira_frente(ctx, cx=500, s=.9, pessoa=False, rachada=True, t=t)
        if v.get('cartao'):
            R.placa(ctx, CX, 440, v['cartao'], tam=56,
                    cor_fundo='#FFD23F')
    elif m == 'fechamento':
        _cadeira_lado(ctx, cx=430, s=.86, inclina=.16, t=t)
        R.placa(ctx, 706, 520, v.get('veredito', ''), tam=50,
                cor_fundo=VERMELHO, cor_texto='branco', giro=-.03)
        texto(ctx, 'manda a foto ou a pergunta', 740, 680, 46,
              R.TEXTO_SUAVE, contorno=0)
    R.fechar(ctx, t, seq, REGUA, CLARA)
