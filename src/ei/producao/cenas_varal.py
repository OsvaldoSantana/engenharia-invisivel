"""Varal cheio de roupa molhada (EI-048, Isso aguenta?).

Compõe componentes.py + Capitão Prancheta (mascote.py) + ritual.py
(abertura com bordão na cena 0, fechamento com veredito e eco do bordão
na última). Desenho bespoke só do objeto central: dois postes, fio em
parábola com flecha e roupas penduradas pingando. Número na tela vem do
visual do roteiro; constante aqui é só proporção de desenho.
"""
import math

from . import componentes as C
from . import ritual
from .desenho import cor, preencher, ret_arredondado, seta, texto
from .mascote import mascote

CX = 540
CORES_ROUPA = ['vermelho', 'ciano', 'amarelo', 'verde', 'rosa', 'laranja']
X0, X1, Y_FIO = 150, 930, 600


def _y_fio(u, flecha):
    """Parábola do fio: pontas em Y_FIO, barriga desce `flecha` px no meio."""
    return Y_FIO + flecha * (1 - (2 * u - 1) ** 2)


def _varal(ctx, t, flecha=90, roupas=6, setas=False, pinga=True):
    for x in (X0, X1):                       # postes e ganchos
        ret_arredondado(ctx, x - 22, Y_FIO - 60, 44, 640, 16)
        preencher(ctx, 'cinza', lw=9)
        ctx.arc(x, Y_FIO, 26, 0, 2 * math.pi)
        preencher(ctx, 'amarelo', lw=8)
    ctx.new_path()                           # fio em parábola
    for i in range(41):
        u = i / 40
        x, y = X0 + u * (X1 - X0), _y_fio(u, flecha)
        ctx.move_to(x, y) if i == 0 else ctx.line_to(x, y)
    preencher(ctx, None, lw=10, stroke=cor('branco'))
    for i in range(roupas):                  # roupas seguindo a barriga
        u = (i + .5) / roupas
        x, y = X0 + u * (X1 - X0), _y_fio(u, flecha)
        balanco = 6 * math.sin(t * 2.2 + i * 1.3)
        ctx.save(); ctx.translate(x, y); ctx.rotate(balanco / 300)
        ret_arredondado(ctx, -52, 8, 104, 190, 18)
        preencher(ctx, CORES_ROUPA[i % len(CORES_ROUPA)], lw=8)
        ctx.move_to(-52, 52); ctx.line_to(52, 52)
        preencher(ctx, None, lw=6, stroke=cor('branco', .7))
        ctx.restore()
        if pinga:                            # gota caindo em ciclo
            tt = (t * .7 + i / roupas) % 1
            ctx.arc(x + balanco, y + 230 + tt * 190, 13 * (1 - tt * .4),
                    0, 2 * math.pi)
            preencher(ctx, (0.24, 0.78, 1, .85 * (1 - tt)), lw=0)
    if setas:                                # tração puxando as pontas p/ fora
        pulso = 1 + .12 * math.sin(t * 6)
        seta(ctx, X0 + 30, Y_FIO, X0 - 70, Y_FIO + 60, 'vermelho',
             lw=int(20 * pulso))
        seta(ctx, X1 - 30, Y_FIO, X1 + 70, Y_FIO + 60, 'vermelho',
             lw=int(20 * pulso))
        seta(ctx, CX, _y_fio(.5, flecha) + 210, CX,
             _y_fio(.5, flecha) + 360, 'amarelo', lw=20)


def _num(s):
    return float(str(s).replace('.', '').replace(',', '.').split()[0])


def varal(ctx, t, dur, v):
    m = v.get('modo', 'abertura')
    raiox = m in ('corte', 'conta', 'formula', 'comparador', 'grafico')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal',
              chao=None if raiox or m in ('barra', 'aposta', 'pausa') else 1180)
    if m == 'abertura':                      # ritual: hook desde t=0 + bordão
        _varal(ctx, t, flecha=110)
        ritual.abertura(ctx, t, titulo=v.get('tela', 'ISSO AGUENTA?'),
                        fundo_cena=False)
        return
    if m == 'fechamento':                    # veredito + eco do bordão (loop)
        _varal(ctx, t, flecha=110)
        ritual.fechamento(ctx, t, v.get('texto', 'MAIS QUE O DOBRO'),
                          fundo_cena=False)
        return
    if m == 'aposta_capitao':
        _varal(ctx, t, flecha=50)
        mascote(ctx, 215, 1180, 430, t, expressao='aposta')
        C.cartao(ctx, 660, 430, 560, 160, 'MINHA APOSTA:', 'amarelo',
                 tam=72, t=t)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('METADE', 'ciano'),
                                 ('MAIS QUE O DOBRO', 'vermelho')],
                        pergunta='CADA PONTA SENTE QUANTO?', pausa=False)
        mascote(ctx, 215, 1180, 360, t, expressao='aposta')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('METADE', 'ciano'),
                                 ('MAIS QUE O DOBRO', 'vermelho')], y=560)
        mascote(ctx, 215, 1180, 360, t, expressao='aposta')
    elif m in ('roupa', 'resumo', 'ressalva', 'callback', 'opiniao',
               'correcao'):
        _varal(ctx, t, flecha=110 if m != 'opiniao' else 130)
        expr = {'correcao': 'espanto', 'opiniao': 'ironia',
                'callback': 'ironia', 'resumo': 'veredito'}.get(m, 'neutro')
        mascote(ctx, 215, 1180, 400, t, expressao=expr)
        rotulo = v.get('valor') or {'ressalva': 'DEPENDE DO GANCHO',
                                    'callback': 'DE NOVO?!',
                                    'correcao': 'APOSTEI ERRADO',
                                    'opiniao': 'EU ACHO:'}.get(m, '')
        if rotulo:
            C.cartao(ctx, 660, 430, 600, 170, rotulo,
                     'vermelho' if m == 'correcao' else 'amarelo',
                     tam=76, t=t)
    elif m == 'vao':
        _varal(ctx, t, flecha=90)
        C.cota(ctx, X0, X1, 1245, rotulo=v.get('valor', ''))
    elif m == 'flecha':
        _varal(ctx, t, flecha=110)
        ctx.move_to(X0, Y_FIO); ctx.line_to(X1, Y_FIO)
        preencher(ctx, None, lw=6, stroke=cor('cinza', .8))
        seta(ctx, CX + 130, Y_FIO, CX + 130, _y_fio(.5, 110), 'ciano', lw=12)
        if v.get('valor'):
            C.cartao(ctx, CX, 420, 520, 160, v['valor'], 'ciano', tam=80, t=t)
    elif m == 'corte':
        _varal(ctx, t, flecha=70, setas=True)
        texto(ctx, 'FIO QUASE RETO PUXA DE LADO', CX, 420, 60, 'branco',
              contorno=13, largura_max=940)
        mascote(ctx, 215, 1180, 360, t, expressao='espanto')
    elif m in ('conta', 'formula'):
        valores = v.get('valores', ['', ''])
        C.conta_na_tela(ctx, t, [(valores[0], 'ciano'), (valores[1], 'rosa')],
                        operador=v.get('operador', '÷'),
                        resultado=v.get('resultado', ''), y=560,
                        nota=v.get('nota', ''))
        mascote(ctx, 215, 1180, 360, t, expressao='neutro')
    elif m == 'barra':                       # payoff: reação de espanto
        C.barra_carga(ctx, t, valor=v.get('amp', 0) * 100, maximo=100,
                      marca=v.get('_marca_amp', 0) * 100,
                      marca_rotulo=v.get('marca_rotulo', ''),
                      rotulo=v.get('valor', ''), titulo=v.get('titulo', ''),
                      y=440)
        mascote(ctx, CX, 1210, 380, t, expressao='espanto')
    elif m == 'comparador':
        valores = v.get('valores', ['0', '0'])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'PESO DA ROUPA', 'valor': _num(valores[0]),
             'texto': valores[0], 'cor': 'ciano'},
            {'rotulo': 'TRAÇÃO NO FIO', 'valor': _num(valores[1]),
             'texto': valores[1], 'cor': 'vermelho'}],
            nota=v.get('nota', ''))
    elif m == 'grafico':
        C.grafico_sensibilidade(
            ctx, t,
            [{'rotulo': 'TRAÇÃO', 'cor': 'vermelho',
              'pontos': [(0, .95), (.25, .62), (.5, .42), (.75, .3),
                         (1, .22)]}],
            eixo_x='BARRIGA DO FIO →', eixo_y='TRAÇÃO',
            nota='desenho sem escala: barriga menor, tração maior')
        mascote(ctx, 215, 1180, 360, t, expressao='ironia')
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'MAIS QUE O DOBRO'))
        mascote(ctx, 215, 1180, 400, t, expressao='veredito')
    else:
        _varal(ctx, t)
        mascote(ctx, 215, 1180, 400, t, expressao='neutro')
    C.tela(ctx, v, t, y=290)
