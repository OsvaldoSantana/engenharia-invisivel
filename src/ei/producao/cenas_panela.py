"""Panela de pressão que apita (EI-051, F3).

Compõe componentes.py, mascote.py (Capitão Prancheta) e ritual.py
(abertura com bordão e fechamento com veredito/loop). Desenho bespoke
só da panela, da válvula e do vapor. Número na tela vem do visual do
roteiro; constante aqui é só proporção de desenho. Nada aqui instrui
uso indevido: a ressalva da cena é manutenção, não improviso.
"""
import math

from . import componentes as C
from . import ritual
from .desenho import cor, preencher, ret_arredondado, seta, texto
from .mascote import mascote

CX = 540


def _panela(ctx, t, x=CX, y=1010, s=1.0, apito=0.0, forca=False):
    """Panela de pressão de frente; (x, y) = base, s = escala.

    ``apito`` 0..1 liga o jato de vapor da válvula e as ondas do chiado;
    ``forca`` desenha as setas do empurrão sobre a tampa.
    """
    w, h = 620 * s, 430 * s
    # boca do fogão
    ret_arredondado(ctx, x - w * .62, y, w * 1.24, 46 * s, 20 * s)
    preencher(ctx, '#2A2450', lw=9)
    for i in range(5):  # chama tremendo sob a panela
        fx = x + (i - 2) * w * .17
        fh = (54 + 16 * math.sin(t * 11 + i * 1.9)) * s
        ctx.move_to(fx - 26 * s, y); ctx.line_to(fx, y - fh)
        ctx.line_to(fx + 26 * s, y); ctx.close_path()
        preencher(ctx, 'laranja' if i % 2 else 'ciano', lw=6)
    # corpo
    ctx.move_to(x - w / 2, y - h); ctx.line_to(x + w / 2, y - h)
    ctx.line_to(x + w * .42, y); ctx.line_to(x - w * .42, y)
    ctx.close_path()
    preencher(ctx, '#8A93AD', lw=11)
    ctx.move_to(x - w * .3, y - h + 60 * s); ctx.line_to(x - w * .24, y - 50 * s)
    preencher(ctx, None, lw=16 * s, stroke=cor('branco', .45))  # brilho
    # alças laterais
    for lado in (-1, 1):
        ctx.arc(x + lado * (w / 2 + 52 * s), y - h + 110 * s, 62 * s,
                -math.pi / 2, math.pi / 2)
        preencher(ctx, None, lw=30 * s, stroke=cor('#14102A'))
        ctx.arc(x + lado * (w / 2 + 52 * s), y - h + 110 * s, 62 * s,
                -math.pi / 2, math.pi / 2)
        preencher(ctx, None, lw=17 * s, stroke=cor('#2A2450'))
    # tampa (sobe um tico com o empurrão, sem sair do lugar)
    sobe = (6 + 4 * math.sin(t * 9)) * s if forca else 0
    ty = y - h - sobe
    ret_arredondado(ctx, x - w * .54, ty - 74 * s, w * 1.08, 84 * s, 38 * s)
    preencher(ctx, '#5A6078', lw=11)
    # válvula de trabalho: pino central que danca com o chiado
    danca = apito * 7 * s * abs(math.sin(t * 13))
    ret_arredondado(ctx, x - 34 * s, ty - 150 * s - danca, 68 * s, 82 * s,
                    26 * s)
    preencher(ctx, 'vermelho', lw=9)
    ctx.arc(x, ty - 158 * s - danca, 30 * s, 0, 2 * math.pi)
    preencher(ctx, 'amarelo', lw=8)
    if apito > 0:  # jato de vapor + ondas do apito
        for i in range(4):
            tt = (t * .9 + i / 4) % 1
            ctx.arc(x + 40 * s * math.sin(t * 6 + i * 2.1),
                    ty - 210 * s - tt * 300 * s, (30 + 52 * tt) * s,
                    0, 2 * math.pi)
            preencher(ctx, (1, 1, 1, .34 * (1 - tt) * apito), lw=0)
        for i in range(3):
            r = (70 + i * 52 + 10 * math.sin(t * 7 - i)) * s
            ctx.arc(x, ty - 160 * s, r, -math.pi * .78, -math.pi * .22)
            preencher(ctx, None, lw=10 * s, stroke=cor('amarelo', .85))
    if forca:  # empurrão do vapor sobre a tampa inteira
        pulso = 1 + .1 * math.sin(t * 6)
        for dx in (-.32, 0, .32):
            seta(ctx, x + dx * w, ty - 110 * s, x + dx * w,
                  ty - 300 * s * pulso, 'vermelho', lw=int(24 * s * pulso))
    return ty


def _balde(ctx, x, y, s, t):
    """Balde do callback ao episódio da piscina."""
    ctx.save(); ctx.translate(x, y + 6 * math.sin(t * 3.2))
    ctx.move_to(-.42 * s, -s); ctx.line_to(.42 * s, -s)
    ctx.line_to(.32 * s, 0); ctx.line_to(-.32 * s, 0); ctx.close_path()
    preencher(ctx, 'laranja', lw=10)
    ctx.save(); ctx.translate(0, -s + 8); ctx.scale(1, .2)
    ctx.arc(0, 0, .4 * s, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, 'ciano', lw=7)
    ctx.restore()


def _mascote_se(ctx, t, v, x=875, s=350):
    if v.get('mascote'):
        mascote(ctx, x, 1180, s, t, expressao=v['mascote'], vira=-1)


def panela(ctx, t, dur, v):
    m = v.get('modo', 'contexto')
    if m == 'abertura':
        C.cenario(ctx, t, 'normal', chao=1180)
        _panela(ctx, t, x=690, y=1120, s=.82, apito=1.0)
        # hook (visual.tela) desde t=0 + bordão no balão do ritual
        ritual.abertura(ctx, t, titulo=v.get('tela', ''), fundo_cena=False)
        return
    if m == 'fechamento':
        C.cenario(ctx, t, 'normal', chao=1180)
        _panela(ctx, t, x=770, y=1140, s=.68, apito=.7)
        ritual.fechamento(ctx, t, v.get('texto', ''), fundo_cena=False)
        return
    raiox = m in ('conta', 'payoff', 'forca_kgf', 'sensibilidade', 'area')
    C.cenario(ctx, t, 'alerta' if m == 'ressalva' else
              'raiox' if raiox else 'normal',
              chao=None if raiox or m in ('aposta', 'pausa', 'faixa',
                                           'fervura') else 1180)
    if m == 'aposta':
        C.pausa_binaria(ctx, t, [tuple(o) for o in v.get(
            'opcoes', [['DEFEITO', 'vermelho'], ['TRABALHANDO', 'verde']])],
            pergunta=v.get('pergunta', ''), pausa=False)
        _mascote_se(ctx, t, v, x=CX, s=380)
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [tuple(o) for o in v.get(
            'opcoes', [['DEFEITO', 'vermelho'], ['TRABALHANDO', 'verde']])],
            y=560)
    elif m in ('faixa', 'fervura'):
        valores = v.get('valores', [])
        rotulos = v.get('rotulos', [])
        cores = ['ciano', 'amarelo', 'vermelho']
        itens = [{'rotulo': rotulos[i] if i < len(rotulos) else '',
                  'valor': float(str(valores[i]).split()[0].replace(',', '.')),
                  'texto': valores[i], 'cor': cores[i % len(cores)]}
                 for i in range(len(valores))]
        C.comparador_escala(ctx, t, itens, nota=v.get('nota', ''))
    elif m == 'conta':
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador='×', resultado=v.get('resultado', ''),
                        y=600, nota=v.get('nota', ''))
    elif m == 'cta':
        _panela(ctx, t, x=700, y=1080, s=.9, apito=.8)
        C.cartao(ctx, CX, 520, 820, 190, v.get('texto', ''), 'verde',
                  tam=72, t=t)
        _mascote_se(ctx, t, v, x=215, s=420)
    elif m == 'callback':
        _panela(ctx, t, x=430, y=1060, s=.85, apito=.8)
        _balde(ctx, 800, 1060, 300, t)
        _mascote_se(ctx, t, v, x=215, s=380)
    else:
        apito = {'vapor': .45, 'valvula': 1.0, 'confissao': .7,
                 'correcao': .8, 'opiniao': .6, 'ressalva': .25}.get(m, .55)
        forca = m in ('payoff', 'forca_kgf', 'sensibilidade', 'area')
        _panela(ctx, t, x=470 if v.get('mascote') else CX,
                y=1120 if forca else 1080, s=.8 if forca else .95,
                apito=apito, forca=forca)
        if m == 'diametro':
            C.cota(ctx, 180, 760, 520, rotulo=v.get('valor', ''))
        elif v.get('valor'):
            C.cartao(ctx, CX, 400, 760, 175, v['valor'],
                      'vermelho' if m == 'payoff' else 'amarelo',
                      tam=82, t=t)
        if v.get('nota'):
            texto(ctx, v['nota'], CX, 545, 52, 'branco', contorno=11,
                  largura_max=920)
        _mascote_se(ctx, t, v)
    C.tela(ctx, v, t, y=290)
