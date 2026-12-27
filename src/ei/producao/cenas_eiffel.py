"""Torre Eiffel que cresce no verão (EI-045, F4 história).

Compõe componentes.py; desenho bespoke só da torre (objeto central).
Números na tela vêm do visual do roteiro (conferidos por fatos).
"""
import math

from . import componentes as C
from .desenho import clamp, ease_out_cubic, preencher, seta, texto

CX = 540


def _torre(ctx, t, cx, base, altura, inclina=0.0, cor_torre='#8A5A3B', antena=True):
    """Treliça esquemática: pernas curvas, plataformas, topo e antena."""
    k = ease_out_cubic(clamp(t / .8))
    topo_y = base - altura * k
    dx = inclina * (1 + .15 * math.sin(t * 2.2))
    larg_base, larg_topo = altura * .42, altura * .07

    def x_em(frac, lado):
        # frac 0 na base, 1 no topo; perna curva para dentro
        larg = larg_base + (larg_topo - larg_base) * frac ** .72
        return cx + lado * larg / 2 + dx * frac ** 1.6

    for lado in (-1, 1):                       # pernas
        ctx.new_path()
        for i in range(21):
            f = i / 20
            y = base - altura * k * f
            ctx.move_to(x_em(f, lado), y) if i == 0 else ctx.line_to(x_em(f, lado), y)
        preencher(ctx, None, lw=max(7, altura * .022), stroke=cor_torre)
    for i in range(1, 9):                      # treliças horizontais e diagonais
        f = i / 9
        y = base - altura * k * f
        ctx.move_to(x_em(f, -1), y); ctx.line_to(x_em(f, 1), y)
        preencher(ctx, None, lw=max(4, altura * .011), stroke=cor_torre)
        if i < 9:
            f2 = (i + 1) / 9
            y2 = base - altura * k * f2
            ctx.move_to(x_em(f, -1), y); ctx.line_to(x_em(f2, 1), y2)
            ctx.move_to(x_em(f, 1), y); ctx.line_to(x_em(f2, -1), y2)
            preencher(ctx, None, lw=max(3, altura * .008), stroke=cor_torre)
    ctx.save(); ctx.translate(cx, base); ctx.scale(1, .42)   # arco entre as pernas
    ctx.arc(0, 0, larg_base * .46, math.pi, 2 * math.pi); ctx.restore()
    preencher(ctx, None, lw=max(6, altura * .018), stroke=cor_torre)
    for f in (.30, .58):                       # plataformas
        y = base - altura * k * f
        ctx.rectangle(x_em(f, -1) - 16, y - 13, x_em(f, 1) - x_em(f, -1) + 32, 26)
        preencher(ctx, cor_torre, lw=6)
    ctx.move_to(cx + dx - larg_topo / 2, topo_y)   # topo afunilado
    ctx.line_to(cx + dx, topo_y - altura * .07)
    ctx.line_to(cx + dx + larg_topo / 2, topo_y)
    ctx.close_path(); preencher(ctx, cor_torre, lw=6)
    if antena:
        ctx.move_to(cx + dx, topo_y - altura * .07)
        ctx.line_to(cx + dx, topo_y - altura * .16)
        preencher(ctx, None, lw=7, stroke='cinza')
        ctx.arc(cx + dx, topo_y - altura * .16, 10 + 3 * math.sin(t * 6), 0, 2 * math.pi)
        preencher(ctx, 'vermelho', lw=5)
    return topo_y - altura * .16


def _sol(ctx, t, x=880, y=430):
    r = 78 + 8 * math.sin(t * 4)
    for i in range(8):
        a = i * math.pi / 4 + t * .25
        seta(ctx, x + math.cos(a) * (r + 58), y + math.sin(a) * (r + 58),
             x + math.cos(a) * (r + 14), y + math.sin(a) * (r + 14), 'amarelo', lw=11)
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=9)


def eiffel(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    C.cenario(ctx, t, 'raiox' if m in ('corte', 'conta', 'comparador') else 'normal',
              chao=1180 if m not in ('corte', 'conta', 'comparador', 'barra') else None)
    if m == 'gancho':
        _sol(ctx, t)
        _torre(ctx, t, 470, 1180, 760, inclina=-26)
        C.personagem(ctx, 905, 1180, 330, t, expressao='surpreso')
    elif m == 'duas':
        _torre(ctx, t, 300, 1180, 660, cor_torre='#5A7FA8')
        _torre(ctx, t, 790, 1180, 706, cor_torre='#B06A35')
        _sol(ctx, t, 920, 360)
        texto(ctx, 'INVERNO', 300, 1245, 54, 'ciano', contorno=12)
        texto(ctx, 'VERÃO', 790, 1245, 54, 'laranja', contorno=12)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('CRESCE', 'ciano'), ('ENCOLHE', 'rosa')],
                        pergunta='NO VERÃO, ELA...?', pausa=False)
        _torre(ctx, t, CX, 1180, 430)
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('CRESCE', 'ciano'), ('ENCOLHE', 'rosa')], y=560)
        _torre(ctx, t, CX, 1180, 300)
    elif m == 'historia':
        _torre(ctx, t, CX, 1180, 800, antena=False)
        C.personagem(ctx, 180, 1180, 360, t, expressao='feliz', acao='aponta', epi=True)
    elif m == 'ferro':
        _torre(ctx, t, 430, 1180, 790)
        C.cartao(ctx, 800, 560, 420, 180, 'FERRO', 'cinza', tam=88, t=t)
        C.personagem(ctx, 850, 1180, 340, t, expressao='feliz', vira=-1)
    elif m == 'corte':
        C.corte_transversal(ctx, t, [
            {'rotulo': 'sol esquenta', 'fracao': .3, 'cor': 'laranja'},
            {'rotulo': 'ferro dilata', 'fracao': .4, 'cor': 'cinza', 'hachura': True},
            {'rotulo': 'topo sobe', 'fracao': .3, 'cor': 'amarelo'}],
            titulo='O CALOR ESTICA O FERRO')
        seta(ctx, 430, 1120, 430, 1010, 'verde', lw=16)
    elif m == 'comparador':
        valores = v.get('valores', ['12', '24'])
        C.comparador_escala(ctx, t, [
            {'rotulo': 'FERRO', 'valor': 12, 'texto': valores[0], 'cor': 'ciano'},
            {'rotulo': 'ALUMÍNIO', 'valor': 24, 'texto': valores[1], 'cor': 'laranja'}],
            nota='dilatação · milionésimos por grau')
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'ciano'), (v['valores'][1], 'laranja')],
                        operador='×', resultado=v.get('resultado', ''), y=600,
                        nota='dilatação do ferro, no exemplo declarado')
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=28.8 if '28' in v.get('valor','') else 14.4, maximo=30, marca=28.8,
                      marca_rotulo='ALUMÍNIO', rotulo=v.get('valor', ''),
                      titulo='CRESCIMENTO NO EXEMPLO', y=460)
        _torre(ctx, t, CX, 1180, 320, inclina=-18)
    elif m == 'veredito':
        _torre(ctx, t, CX, 1180, 700, inclina=-22)
        C.veredito(ctx, t, v.get('texto', 'DILATAÇÃO'), y=620)
    elif m == 'sol':
        _sol(ctx, t, 890, 470)
        _torre(ctx, t, 450, 1180, 780, inclina=-44)
        for i in range(3):
            seta(ctx, 760, 620 + i * 170, 590, 660 + i * 170, 'laranja', lw=13)
    elif m == 'inclina':
        _sol(ctx, t, 900, 400)
        _torre(ctx, t, 470, 1180, 780, inclina=-58)
        C.cota(ctx, 470, 412, 330, rotulo=v.get('valor', ''), tam=64)
        C.personagem(ctx, 900, 1180, 320, t, expressao='surpreso', vira=-1)
    elif m == 'ressalva':
        _torre(ctx, t, CX, 1180, 720, inclina=-20)
        C.cartao(ctx, CX, 430, 820, 170, 'CONTA DE EXEMPLO', 'amarelo', tam=66, t=t)
    C.tela(ctx, v, t, y=290)
