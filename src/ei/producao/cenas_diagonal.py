"""Citicorp e o vento diagonal (EI-041, F4). Só componentes.py + prédio bespoke mínimo."""
import math

from . import componentes as C

CX = 540


def _cor(ctx, hexs, a=1.0):
    h = hexs.lstrip('#')
    ctx.set_source_rgba(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)), a)


def _predio(ctx, t, vento='frente', reforco=0.0, rotulo=''):
    x0, x1, topo, base = 300, 780, 330, 980
    # corpo com topo inclinado
    ctx.move_to(x0, base); ctx.line_to(x0, topo + 130); ctx.line_to(x1, topo)
    ctx.line_to(x1, base); ctx.close_path()
    _cor(ctx, '#2A4A7A'); ctx.fill_preserve()
    _cor(ctx, '#0B1030'); ctx.set_line_width(11); ctx.stroke()
    # chevrons empilhados
    _cor(ctx, '#FFD23F'); ctx.set_line_width(17); ctx.set_line_cap(1)
    for i in range(4):
        yb = base - i * 155
        ctx.move_to(x0 + 26, yb); ctx.line_to(CX, yb - 140); ctx.line_to(x1 - 26, yb)
    ctx.stroke()
    if reforco:  # placas de reforço nas juntas
        for i in range(4):
            yb = base - i * 155
            for xx, yy in ((x0 + 26, yb), (CX, yb - 140), (x1 - 26, yb)):
                ctx.arc(xx, yy, 20 + 16 * reforco * (1 + .1 * math.sin(t * 5)), 0, 2 * math.pi)
                _cor(ctx, '#5EE08A'); ctx.fill_preserve()
                _cor(ctx, '#0B1030'); ctx.set_line_width(6); ctx.stroke()
    # colunas no meio das faces (pernas)
    for x in (CX - 190, CX + 190):
        ctx.rectangle(x - 42, base, 84, 200)
        _cor(ctx, '#9AA3B8'); ctx.fill_preserve()
        _cor(ctx, '#0B1030'); ctx.set_line_width(9); ctx.stroke()
    # vento
    _cor(ctx, '#BFE6FF', .9); ctx.set_line_width(14)
    for i in range(4):
        if vento == 'diagonal':
            xx = (t * 520 + i * 300) % 1150 - 80
            yy = 300 + i * 170 + (xx % 300) * .35
            ctx.move_to(xx, yy); ctx.line_to(xx + 170, yy + 95)
            ctx.line_to(xx + 105, yy + 92)
        elif vento == 'frente':
            yy = 430 + i * 160
            xx = (t * 640 + i * 280) % 1250 - 260
            ctx.move_to(xx, yy); ctx.line_to(xx + 190, yy)
            ctx.line_to(xx + 150, yy - 28)
    ctx.stroke()
    if rotulo:
        C.cartao(ctx, CX, 250, 780, 145, rotulo, 'amarelo', tam=60, t=t)


def diagonal(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    raiox = m in ('corte', 'conta', 'comparador', 'barra')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal', chao=None if raiox else 1180)
    if m == 'gancho':
        _predio(ctx, t, vento='diagonal')
        C.personagem(ctx, 150, 1180, 330, t, expressao='surpreso', epi=True)
    elif m == 'contexto':
        _predio(ctx, t, vento='frente')
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('FRENTE', 'ciano'), ('DIAGONAL', 'rosa')],
                        pergunta='QUAL VENTO CASTIGA MAIS?', pausa=False)
        C.personagem(ctx, CX, 1180, 400, t, expressao='surpreso')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('FRENTE', 'ciano'), ('DIAGONAL', 'rosa')], y=560)
    elif m == 'pergunta':
        _predio(ctx, t, vento='frente')
        C.personagem(ctx, 920, 1180, 340, t, expressao='feliz', vira=-1, acao='aponta')
        C.cartao(ctx, 300, 300, 520, 150, 'E NA DIAGONAL?', 'ciano', tam=62, t=t)
    elif m == 'corte':
        C.corte_transversal(ctx, t, [
            {'rotulo': 'vento de frente', 'fracao': .34, 'cor': 'ciano'},
            {'rotulo': 'vento diagonal', 'fracao': .33, 'cor': 'rosa'},
            {'rotulo': 'juntas das diagonais', 'fracao': .33, 'cor': 'cinza', 'hachura': True}],
            titulo='O RAIO-X DO VENTO')
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'ciano'), (v['valores'][1], 'verde')],
                        operador=v.get('operador', '='), resultado=v.get('resultado', ''),
                        y=600, nota=v.get('nota', ''))
    elif m == 'comparador':
        C.comparador_escala(ctx, t, [
            {'rotulo': 'FRENTE', 'valor': 100, 'texto': v['valores'][0], 'cor': 'verde'},
            {'rotulo': 'DIAGONAL', 'valor': 140, 'texto': v['valores'][1], 'cor': 'vermelho'}],
            nota='tração nas diagonais afetadas, índice')
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=140, maximo=160, marca=100, marca_rotulo='FRENTE = 100',
                      rotulo=v.get('valor', ''), titulo='TRAÇÃO NAS DIAGONAIS', y=440)
        C.personagem(ctx, CX, 1210, 320, t, expressao='surpreso')
    elif m == 'junta':
        _predio(ctx, t, vento='diagonal', rotulo='SOLDA VIROU PARAFUSO')
    elif m == 'reforco':
        _predio(ctx, t, vento='frente', reforco=1.0, rotulo='REFORÇO NAS JUNTAS')
        C.personagem(ctx, 150, 1180, 320, t, expressao='feliz', epi=True)
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'DIAGONAL'))
    elif m == 'ressalva':
        _predio(ctx, t, vento='frente')
        C.cartao(ctx, CX, 250, 860, 155, 'CONTA NOVA: VENTO DE FRENTE', 'amarelo', tam=58, t=t)
    C.tela(ctx, v, t, y=290)
