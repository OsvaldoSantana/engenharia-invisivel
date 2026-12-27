"""Ponte e correnteza (EI-038, F1). Só componentes.py + ponte bespoke mínima."""
import math

from . import componentes as C

CX = 540


def _cor(ctx, hexs, a=1.0):
    h = hexs.lstrip('#')
    ctx.set_source_rgba(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)), a)


def _ponte(ctx, t, nivel=.45, cava=0.0, rotulo=''):
    # água ondulada subindo
    y_agua = 1010 - 260 * nivel
    ctx.move_to(0, 1180)
    for x in range(0, 1081, 40):
        ctx.line_to(x, y_agua + 16 * math.sin(t * 3 + x / 90))
    ctx.line_to(1080, 1180); ctx.close_path()
    _cor(ctx, '#1E7FD9', .92); ctx.fill_preserve()
    _cor(ctx, '#0B1030'); ctx.set_line_width(8); ctx.stroke()
    # correnteza: riscos horizontais correndo
    _cor(ctx, '#BFE6FF', .8); ctx.set_line_width(10); ctx.set_line_cap(1)
    for i in range(6):
        yy = y_agua + 50 + i * 34
        xx = (t * 260 + i * 190) % 1250 - 120
        ctx.move_to(xx, yy); ctx.line_to(xx + 130, yy)
    ctx.stroke()
    # tabuleiro e pilares
    for x in (300, 780):
        ctx.rectangle(x - 46, 760, 92, 420)
        _cor(ctx, '#9AA3B8'); ctx.fill_preserve()
        _cor(ctx, '#0B1030'); ctx.set_line_width(9); ctx.stroke()
    if cava:  # buraco de erosão ao redor do pilar (desenho sem escala)
        ctx.save(); ctx.translate(780, 1140); ctx.scale(1, .32)
        ctx.arc(0, 0, 90 + 130 * cava * (1 + .04 * math.sin(t * 4)), 0, 2 * math.pi)
        ctx.restore(); _cor(ctx, '#3A2A18'); ctx.fill()
    ctx.rectangle(60, 690, 960, 74)
    _cor(ctx, '#5A6078'); ctx.fill_preserve()
    _cor(ctx, '#0B1030'); ctx.set_line_width(10); ctx.stroke()
    for x in range(110, 1000, 110):  # guarda-corpo
        ctx.move_to(x, 690); ctx.line_to(x, 620)
    ctx.move_to(70, 620); ctx.line_to(1010, 620)
    _cor(ctx, '#FFD23F'); ctx.set_line_width(12); ctx.stroke()
    if rotulo:
        C.cartao(ctx, CX, 480, 720, 150, rotulo, 'amarelo', tam=62, t=t)


def _chuva(ctx, t):
    _cor(ctx, '#9FD8FF', .75); ctx.set_line_width(7); ctx.set_line_cap(1)
    for i in range(26):
        x = (i * 173) % 1080
        y = (i * 211 + t * 620) % 760 + 240
        ctx.move_to(x, y); ctx.line_to(x - 22, y + 64)
    ctx.stroke()


def correnteza(ctx, t, dur, v):
    m = v.get('modo', 'gancho')
    raiox = m in ('corte', 'conta', 'comparador', 'barra')
    C.cenario(ctx, t, 'raiox' if raiox else 'normal', chao=None if raiox else 1180)
    if m == 'gancho':
        _chuva(ctx, t); _ponte(ctx, t, nivel=.8)
        C.personagem(ctx, 150, 1180, 330, t, expressao='surpreso')
    elif m == 'contexto':
        _chuva(ctx, t); _ponte(ctx, t, nivel=.62)
    elif m == 'aposta':
        C.pausa_binaria(ctx, t, [('PARADA', 'ciano'), ('CORRENTEZA', 'rosa')],
                        pergunta='QUEM EMPURRA O PILAR?', pausa=False)
        C.personagem(ctx, CX, 1180, 400, t, expressao='surpreso')
    elif m == 'pausa':
        C.pausa_binaria(ctx, t, [('PARADA', 'ciano'), ('CORRENTEZA', 'rosa')], y=560)
    elif m == 'chuva':
        _chuva(ctx, t); _ponte(ctx, t, nivel=.55)
        C.cartao(ctx, CX, 430, 800, 170, v.get('texto', ''), 'ciano', tam=76, t=t)
    elif m == 'corte':
        C.corte_transversal(ctx, t, [
            {'rotulo': 'chuva acumulada', 'fracao': .34, 'cor': 'ciano'},
            {'rotulo': 'correnteza', 'fracao': .33, 'cor': '#1E7FD9'},
            {'rotulo': 'apoio da ponte', 'fracao': .33, 'cor': 'cinza', 'hachura': True}],
            titulo='O RAIO-X DA CHEIA')
    elif m == 'conta':
        C.conta_na_tela(ctx, t, [(v['valores'][0], 'ciano'), (v['valores'][1], 'verde')],
                        operador=v.get('operador', '='), resultado=v.get('resultado', ''),
                        y=600, nota=v.get('nota', ''))
    elif m == 'comparador':
        C.comparador_escala(ctx, t, [
            {'rotulo': 'A 1 m/s', 'valor': 1, 'texto': v['valores'][0], 'cor': 'verde'},
            {'rotulo': 'A 3 m/s', 'valor': 9, 'texto': v['valores'][1], 'cor': 'vermelho'}],
            nota='força cresce com o quadrado da velocidade')
    elif m == 'barra':
        C.barra_carga(ctx, t, valor=918, maximo=1200,
                      rotulo=v.get('valor', ''), titulo='ARRASTO NO PILAR DO EXEMPLO', y=520)
        C.personagem(ctx, CX, 1210, 330, t, expressao='surpreso')
    elif m == 'erosao':
        _ponte(ctx, t, nivel=.7, cava=min(1, t / 2.2), rotulo='CAVA O APOIO')
    elif m == 'defesa':
        _ponte(ctx, t, nivel=.4, rotulo='FUNDAÇÃO E PROTEÇÃO')
        C.personagem(ctx, 920, 1180, 330, t, expressao='feliz', epi=True, vira=-1)
    elif m == 'veredito':
        C.veredito(ctx, t, v.get('texto', 'CORRENTEZA'))
    elif m == 'ressalva':
        _ponte(ctx, t, nivel=.5)
        C.cartao(ctx, CX, 430, 820, 170, 'SEM LAUDO, SEM VEREDITO', 'amarelo', tam=60, t=t)
    C.tela(ctx, v, t, y=290)
