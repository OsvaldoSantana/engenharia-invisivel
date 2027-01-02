"""Muro, terra encharcada e empuxo (EI-040, F1). Só componentes.py + muro bespoke mínimo."""
import math

from . import componentes as C

CX = 540


def _cor(ctx, hexs, a=1.0):
    h = hexs.lstrip('#')
    ctx.set_source_rgba(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)), a)


def _muro(ctx, t, agua=0.0, dreno=False, rotulo=''):
    # terra atrás (direita), muro no meio, rua à esquerda
    ctx.rectangle(640, 520, 440, 660)
    _cor(ctx, '#7A4A24'); ctx.fill_preserve()
    _cor(ctx, '#0B1030'); ctx.set_line_width(9); ctx.stroke()
    if agua:  # nível de água subindo na terra
        y = 1180 - 560 * agua + 8 * math.sin(t * 3)
        ctx.rectangle(640, y, 440, 1180 - y)
        _cor(ctx, '#1E7FD9', .72); ctx.fill()
        _cor(ctx, '#BFE6FF'); ctx.set_line_width(8)
        ctx.move_to(640, y); ctx.line_to(1080, y); ctx.stroke()
    for i in range(14):  # pedrinhas da terra
        ctx.arc(690 + (i * 97) % 360, 580 + (i * 131) % 540, 13, 0, 2 * math.pi)
        _cor(ctx, '#9A6A3A'); ctx.fill()
    inclina = agua * .035 * (1 + .15 * math.sin(t * 2))
    ctx.save(); ctx.translate(560, 1180); ctx.rotate(-inclina)
    ctx.rectangle(-70, -680, 140, 680)
    _cor(ctx, '#B8BDC9'); ctx.fill_preserve()
    _cor(ctx, '#0B1030'); ctx.set_line_width(11); ctx.stroke()
    for i in range(6):  # fiadas
        ctx.move_to(-70, -680 + i * 114); ctx.line_to(70, -680 + i * 114)
    _cor(ctx, '#0B1030', .45); ctx.set_line_width(6); ctx.stroke()
    for yy in (-180, -420):  # barbacãs
        ctx.arc(0, yy, 34, 0, 2 * math.pi)
        _cor(ctx, '#14102A'); ctx.fill_preserve()
        _cor(ctx, '#FFD23F'); ctx.set_line_width(8); ctx.stroke()
    ctx.restore()
    # setas de empurrão crescendo com a água
    _cor(ctx, '#FF5A5A'); ctx.set_line_width(16); ctx.set_line_cap(1)
    for i, yy in enumerate((700, 900, 1080)):
        comp = 120 + 260 * agua * (0.5 + i / 2) + 14 * math.sin(t * 5 + i)
        ctx.move_to(640 + comp, yy); ctx.line_to(640, yy)
        ctx.line_to(680, yy - 30); ctx.move_to(640, yy); ctx.line_to(680, yy + 30)
    ctx.stroke()
    if dreno:  # água saindo pelo barbacã
        _cor(ctx, '#7FD0FF', .9); ctx.set_line_width(13)
        for yy in (760, 1000):
            xx = 490 - (t * 240) % 190
            ctx.move_to(490, yy); ctx.curve_to(390, yy + 26, 340, yy + 70, xx, yy + 120)
        ctx.stroke()
    if rotulo:
        C.cartao(ctx, 300, 420, 560, 150, rotulo, 'amarelo', tam=60, t=t)


def _chuva(ctx, t):
    _cor(ctx, '#9FD8FF', .75); ctx.set_line_width(7); ctx.set_line_cap(1)
    for i in range(24):
        x = (i * 179) % 1080
        y = (i * 197 + t * 640) % 560 + 220
        ctx.move_to(x, y); ctx.line_to(x - 22, y + 64)
    ctx.stroke()


def empuxo(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    raiox = m in ('corte', 'conta', 'comparador', 'barra')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal', chao=None if raiox else 1180)
    if m == 'gancho':
        _chuva(ctx, t); _muro(ctx, t, agua=.85)
        C.personagem(ctx, 150, 1180, 320, t, expressao='surpreso')
    elif m == 'contexto':
        _chuva(ctx, t); _muro(ctx, t, agua=.6)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('SECA', 'ciano'), ('ENCHARCADA', 'rosa')],
                        pergunta='QUAL TERRA EMPURRA MAIS?', pausa=False)
        C.personagem(ctx, CX, 1180, 400, t, expressao='surpreso')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('SECA', 'ciano'), ('ENCHARCADA', 'rosa')], y=560)
    elif m == 'chuva':
        _chuva(ctx, t); _muro(ctx, t, agua=v.get('_agua', .75))
        C.cartao(ctx, CX, 320, 820, 160, v.get('texto', ''), 'ciano', tam=70, t=t)
    elif m == 'corte':
        C.corte_transversal(ctx, t, [
            {'rotulo': 'terra atrás', 'fracao': .34, 'cor': '#7A4A24'},
            {'rotulo': 'água nos vazios', 'fracao': .33, 'cor': '#1E7FD9'},
            {'rotulo': 'muro', 'fracao': .33, 'cor': 'cinza', 'hachura': True}],
            titulo='O RAIO-X DO MURO')
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'ciano'), (v['valores'][1], 'verde')],
                        operador=v.get('operador', '='), resultado=v.get('resultado', ''),
                        y=600, nota=v.get('nota', ''))
    elif m == 'comparador':
        C.comparador_escala(ctx, t, [
            {'rotulo': 'SECO', 'valor': 12, 'texto': v['valores'][0], 'cor': 'verde'},
            {'rotulo': 'ENCHARCADO', 'valor': 26.7, 'texto': v['valores'][1], 'cor': 'vermelho'}],
            nota='empuxo por metro de muro, no exemplo')
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=26.7, maximo=30, marca=12, marca_rotulo='SECO',
                      rotulo=v.get('valor', ''), titulo='EMPUXO NO EXEMPLO', y=440)
        C.personagem(ctx, CX, 1210, 330, t, expressao='surpreso')
    elif m == 'dreno':
        _muro(ctx, t, agua=.45, dreno=True, rotulo='BARBACÃ')
    elif m == 'defesa':
        _muro(ctx, t, agua=.25, dreno=True, rotulo='DRENAR É DEFESA')
        C.personagem(ctx, 180, 1180, 320, t, expressao='feliz', epi=True)
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'EMPUXO'))
    elif m == 'ressalva':
        _muro(ctx, t, agua=.5)
        C.cartao(ctx, CX, 320, 840, 160, 'EXEMPLO NÃO É LAUDO', 'amarelo', tam=62, t=t)
    C.tela(ctx, v, t, y=290)
