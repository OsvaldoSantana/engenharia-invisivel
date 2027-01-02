"""Textos livres: placas, contas e rótulos da direção rigor que não caem em cima do desenho nem da legenda.

Por que existe (01/01/2027): nos EI-054 a 057 a placa cobria o rosto, a nota ficava atrás do corpo ou escura sobre azul,
e a segunda opção encostava na legenda falada. Aqui o texto mora numa faixa própria, logo abaixo do título, e o desenho
entra menor, do fim dessa faixa até o chão. ``rigor.py`` não muda: outros vídeos dependem dele, e mexer nele os refaz.
O nome começa com ``rigor`` para entrar no hash só de quem o importa.

Zonas (1080×1920, antes do zoom de câmera): título até 312; textos de 340 em diante; chão em 1240; legenda falada a
partir de 1280. Placa e rótulo ficam entre ``X0`` e ``X1``, que sobrevivem ao soco de zoom da montagem.
"""
import contextlib

from . import rigor as R
from .desenho import largura_texto, pop, preencher, ret_arredondado, set_cor, texto

X0, X1 = 70, 1010
TOPO_TEXTO, BASE = 340, 1236


@contextlib.contextmanager
def encaixe(ctx, topo, y0, y1, xc=540, cx=540, base=BASE, s_max=1.0):
    """Encolhe o desenho que nasceu entre ``y0`` e ``y1`` (centro ``xc``) para caber de ``topo`` até ``base``."""
    s = min(s_max, (base - topo) / (y1 - y0))
    ctx.save()
    ctx.translate(cx, base)
    ctx.scale(s, s)
    ctx.translate(-xc, -y1)
    yield s
    ctx.restore()


def _claro(c):
    """Fundo escuro pede nota clara: a nota marrom sumia nas placas azul, verde e chumbo."""
    from .desenho import cor
    r, g, b = cor(c)[:3]
    return .299 * r + .587 * g + .114 * b > .55


def placa(ctx, x, y, txt, tam=60, cor_fundo='branco', cor_texto=None, nota=None, giro=0.0, pad_x=40, pad_y=24):
    """Como ``R.placa``, mas a largura conta a nota, a nota contrasta com o fundo e a placa nunca passa da margem."""
    claro = _claro(cor_fundo)
    cor_texto = cor_texto or (R.TINTA if claro else 'branco')
    larg = max(largura_texto(ctx, txt, tam), largura_texto(ctx, nota, 36) if nota else 0) + 2 * pad_x
    w = min(larg, X1 - X0)
    h = tam + 2 * pad_y + (46 if nota else 0)
    x = min(max(x, X0 + w / 2), X1 - w / 2)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(giro)
    ret_arredondado(ctx, -w / 2 + 10, -h / 2 + 14, w, h, 26)
    set_cor(ctx, (0.09, .07, .2, .18))
    ctx.fill()
    ret_arredondado(ctx, -w / 2, -h / 2, w, h, 26)
    preencher(ctx, cor_fundo, lw=8)
    texto(ctx, txt, 0, -23 if nota else 0, tam, cor_texto, contorno=0, largura_max=w - 40)
    if nota:
        texto(ctx, nota, 0, tam / 2 + 14, 36, R.TEXTO_SUAVE if claro else 'branco', contorno=0, largura_max=w - 40)
    ctx.restore()
    return w, h


def opcoes(ctx, pares, pausa=False):
    """Aposta: as duas placas juntas abaixo do título. Devolve onde a faixa de texto termina."""
    cores = {'vermelho': '#D93A2B', 'ciano': '#1E7FB8', 'verde': '#1E8A4C', 'amarelo': '#D9A400', 'rosa': '#D94F7A'}
    y = 408
    if pausa:
        texto(ctx, 'pausa e comenta', 540, 364, 46, R.TINTA, contorno=0)
        y = 470
    for i, (rot, c) in enumerate(pares[:2]):
        placa(ctx, 540, y + i * 134, rot, tam=56, cor_fundo=cores.get(c, '#2456C8'), cor_texto='branco',
              giro=-.012 if i == 0 else .012)
    return y + 134 + 76


def conta(ctx, valores, operador, resultado, nota='', cor_resultado='#B3371F', t=0.0, y=398):
    """Conta em duas linhas (A op B / = resultado) e a nota solta embaixo. Devolve onde a faixa de texto termina."""
    tam, folga, sinal = 60, 26, 62
    def larguras(k):
        return [largura_texto(ctx, v, k) + 80 for v in valores[:2]]
    while sum(larguras(tam)) + sinal + 2 * folga > X1 - X0:
        tam -= 2
    a, b = larguras(tam)
    x = 540 - (a + b + sinal + 2 * folga) / 2
    placa(ctx, x + a / 2, y, valores[0], tam=tam)
    texto(ctx, operador, x + a + folga + sinal / 2, y, 80, R.TINTA, contorno=0)
    placa(ctx, x + a + 2 * folga + sinal + b / 2, y, valores[1], tam=tam)
    yr = y + 146
    wr = largura_texto(ctx, resultado, 78) + 80
    x = 540 - (sinal + folga + wr) / 2
    texto(ctx, '=', x + sinal / 2, yr, 80, R.TINTA, contorno=0)
    k = max(.001, pop(max(0.0, t - .35), .4))
    ctx.save()
    ctx.translate(x + sinal + folga + wr / 2, yr)
    ctx.scale(k, k)
    _resultado(ctx, resultado, wr, cor_resultado)
    ctx.restore()
    fim = yr + 78
    if nota:
        texto(ctx, nota, 540, fim + 28, 40, R.TEXTO_SUAVE, contorno=0, largura_max=880)
        fim += 60
    return fim


def _resultado(ctx, txt, w, cor_fundo):
    ret_arredondado(ctx, -w / 2, -63, w, 126, 26)
    preencher(ctx, cor_fundo, lw=8)
    texto(ctx, txt, 0, 0, 78, 'branco', contorno=0)


def painel(ctx, txt, y=TOPO_TEXTO + 10, tam=50, chars=30, cor_fundo='branco'):
    """Frase inteira num cartão só, em linhas. Devolve onde a faixa de texto termina."""
    linhas, atual = [], ''
    for p in txt.split():
        cand = (atual + ' ' + p).strip()
        if atual and len(cand) > chars:
            linhas.append(atual)
            atual = p
        else:
            atual = cand
    linhas.append(atual)
    passo = tam + 16
    w = min(max(largura_texto(ctx, l, tam) for l in linhas) + 88, X1 - X0)
    h = passo * len(linhas) + 44
    ret_arredondado(ctx, 540 - w / 2 + 10, y + 14, w, h, 26)
    set_cor(ctx, (0.09, .07, .2, .18))
    ctx.fill()
    ret_arredondado(ctx, 540 - w / 2, y, w, h, 26)
    preencher(ctx, cor_fundo, lw=8)
    for i, l in enumerate(linhas):
        texto(ctx, l, 540, y + 22 + passo * (i + .5), tam, R.TINTA, contorno=0, largura_max=w - 50)
    return y + h + 20


def rotulo(ctx, x, y, linhas, alvo=None, claro=False, cor_linha=None):
    """Etiqueta de uma ou duas linhas; o fio sai de baixo (ou de cima) do texto, nunca por dentro dele."""
    c1, c2 = ('branco', 'branco') if claro else (R.TINTA, R.TEXTO_SUAVE)
    fim = y + 46 * (len(linhas) - 1)
    if alvo:
        ctx.move_to(*alvo)
        ctx.line_to(x, fim + 36 if alvo[1] > y else y - 40)
        set_cor(ctx, cor_linha or c1)
        ctx.set_line_width(5)
        ctx.stroke()
        ctx.arc(alvo[0], alvo[1], 10, 0, 6.2832)
        set_cor(ctx, cor_linha or c1)
        ctx.fill()
    for j, l in enumerate(linhas):
        texto(ctx, l, x, y + 46 * j, 42 if j == 0 else 38, c1 if j == 0 else c2, contorno=10 if claro else 0)
