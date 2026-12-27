"""Biblioteca de cenas parametrizadas (Fase 3, item 2).

Componentes reutilizáveis extraídos dos padrões que se repetiam nos módulos
``cenas_*.py`` (barra de carga da rede/cura, comparador de escala do arco/
cura, corte transversal de barbacã/brita/isopor/tábua, conta em cartões da
porta/rede, gráfico da descarga, pausa binária da rede/quiz, cota da porta/
medida_base, carimbo do veredito). Os módulos existentes NÃO foram
refatorados: isto é para episódio novo nascer compondo componentes em vez de
redesenhar cada padrão. Catálogo e regras em ``docs/FASE3_BIBLIOTECA.md``.

Contrato de cada componente:
- desenha dentro da área útil (y 220–1180; legenda em ~1340), 1080×1920;
- recebe ``ctx, t`` (segundos desde o início da cena) e parâmetros nomeados;
  nenhum número de conteúdo é inventado aqui — rótulos e valores vêm do
  roteiro/cena chamadora e continuam conferidos por ``fatos.conferir``;
- tem movimento próprio (entrada com pop, crescimento, pulso) para não
  congelar o quadro (QA de congelamento), mesmo depois de assentar;
- só usa as primitivas de ``desenho.py`` (paleta, contorno, texto com margem).
"""
import math

from . import H, W
from .desenho import (boneco, clamp, cor, ease_in_out, ease_out_back, ease_out_cubic, fundo,
                      largura_texto, pop, preencher, raiox_fundo, ret_arredondado, seta, texto)

CX = W / 2


def cenario(ctx, t, modo='normal', chao=None, cor_chao='#4A3560'):
    """Fundo da cena: 'normal' (noite), 'raiox' (varredura) ou 'alerta' (vermelho).

    ``chao`` = y da faixa de chão opcional. Padrão repetido em todo cenas_*:
    ``raiox_fundo(...) if raio-x else fundo(...)`` + retângulo de chão.
    """
    if modo == 'raiox':
        raiox_fundo(ctx, W, H, t)
    elif modo == 'alerta':
        fundo(ctx, W, H, '#3A0A1E', '#7A1033', t=t)
    else:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    if chao:
        ctx.rectangle(0, chao, W, H - chao)
        preencher(ctx, cor_chao, lw=8)


def _quebra(ctx, s, tam, larg):
    linhas, atual = [], ''
    for p in s.split():
        cand = (atual + ' ' + p).strip()
        if atual and largura_texto(ctx, cand, tam) > larg:
            linhas.append(atual)
            atual = p
        else:
            atual = cand
    if atual:
        linhas.append(atual)
    return linhas


def tela(ctx, v, t, y=290, tam=104, cor_texto='amarelo'):
    """Texto de gancho da cena (``visual.tela``) com pop, quebra e rodapé opcional.

    Equivale ao ``_tela`` privado de cenas.py, sem importar cenas.py (que
    importa os cenas_*; importar de volta seria ciclo). ``visual.rodape``
    entra pequeno em y=1262, acima da legenda.
    """
    if v.get('rodape'):
        texto(ctx, v['rodape'], CX, 1262, 44, 'branco', contorno=10)
    s = (v.get('tela') or '').strip()
    if not s:
        return
    k = pop(t, .4)
    ctx.save(); ctx.translate(CX, y); ctx.scale(k, k); ctx.translate(-CX, -y)
    linhas = _quebra(ctx, s, tam, 900)
    for i, l in enumerate(linhas):
        texto(ctx, l, CX, y + (i - (len(linhas) - 1) / 2) * tam * 1.05, tam,
              cor_texto, contorno=18, largura_max=W - 100)
    ctx.restore()


def personagem(ctx, x, y, s, t, expressao='feliz', acao=None, cor_corpo='ciano', vira=1, epi=False):
    """O boneco recorrente, via biblioteca (cena nova não importa desenho direto)."""
    boneco(ctx, x, y, s, expressao, acao, t, cor_corpo=cor_corpo, vira=vira, epi=epi)


def cartao(ctx, x, y, w, h, rotulo, cor_cartao='ciano', tam=80, t=0.0, atraso=0.0):
    """Cartão arredondado com rótulo escuro e entrada com pop (rede._cartao)."""
    q = pop(max(0.0, t - atraso), .4)
    ctx.save(); ctx.translate(x, y); ctx.scale(q, q); ctx.translate(-x, -y)
    ret_arredondado(ctx, x - w / 2, y - h / 2, w, h, 36)
    preencher(ctx, cor_cartao, lw=10)
    texto(ctx, rotulo, x, y, tam, '#14102A', contorno=0, largura_max=w - 40)
    ctx.restore()


def pausa_binaria(ctx, t, opcoes, y=620, pergunta=None, pausa=True):
    """Pausa de aposta: dois cartões + 'OU' e, opcional, o símbolo de pausa.

    Padrão da rede (modos aposta/pausa) e do quiz Isso aguenta?: a pergunta
    binária entra antes da conta, para o comentário. ``opcoes`` = [(rótulo, cor)].
    """
    if pergunta:
        texto(ctx, pergunta, CX, y - 300, 72, 'branco', contorno=14, largura_max=W - 120)
    for i, (rotulo, c) in enumerate(opcoes[:2]):
        x = CX - 275 if i == 0 else CX + 275
        pulso = 1 + .03 * math.sin(t * 5 + i * math.pi)
        cartao(ctx, x, y, 400 * pulso, 200 * pulso, rotulo, c, tam=84, t=t, atraso=i * .15)
    texto(ctx, 'OU', CX, y, 84, 'amarelo', contorno=16)
    if pausa:
        for dx in (-70, 70):
            ret_arredondado(ctx, CX + dx - 42, y + 190, 84, 240, 26)
            preencher(ctx, 'amarelo', lw=10)


def barra_carga(ctx, t, valor, maximo, rotulo='', marca=None, marca_rotulo='',
                cor_barra='verde', cor_acima='vermelho', y=430, titulo=''):
    """Barra horizontal de carga com marca de referência (rede modo barra).

    ``valor``/``maximo`` na mesma unidade (só proporção); acima da ``marca``
    a barra troca para ``cor_acima``. O rótulo do valor entra depois de a
    barra crescer, para o número não ser lido antes de ser falado.
    """
    if titulo:
        texto(ctx, titulo, CX, y - 90, 58, 'branco', contorno=12, largura_max=W - 160)
    x0, x1 = 150, W - 150
    ret_arredondado(ctx, x0, y, x1 - x0, 120, 36)
    preencher(ctx, '#2A2450', lw=10, stroke=cor('branco'))
    frac = clamp(valor / maximo) if maximo else 0
    largura = (x1 - x0 - 24) * frac * ease_out_cubic(clamp(t / 1.1))
    acima = marca is not None and valor > marca
    if largura > 8:
        ret_arredondado(ctx, x0 + 12, y + 12, largura, 96, 28)
        preencher(ctx, cor_acima if acima else cor_barra, lw=0)
    if marca is not None:
        xm = x0 + 12 + (x1 - x0 - 24) * clamp(marca / maximo)
        ctx.move_to(xm, y - 34); ctx.line_to(xm, y + 154)
        preencher(ctx, None, lw=9, stroke=cor('amarelo'))
        if marca_rotulo:
            texto(ctx, marca_rotulo, xm, y + 205, 48, 'amarelo', contorno=12)
    if rotulo and t > .55:
        texto(ctx, rotulo, CX, y + 320, 88 * pop(t - .55, .35),
              cor_acima if acima else 'amarelo', contorno=18, largura_max=W - 140)


def comparador_escala(ctx, t, itens, base=1080, altura_max=580, escala='linear', nota=''):
    """Barras verticais lado a lado na mesma escala (arco 'barras', cura 'metade').

    ``itens`` = [{'rotulo', 'valor' (número, só proporção), 'texto' (o que se
    lê), 'cor'}]. ``escala``: 'linear' (honesta por padrão), 'raiz' ou 'log'
    quando a razão é grande demais para caber — nesses casos ``nota`` é
    obrigatória na prática: declarar o truque na tela (ex.: 'escala de raiz').
    """
    def altura(v, vmax):
        if escala == 'raiz':
            return altura_max * math.sqrt(max(v, 0) / vmax)
        if escala == 'log':
            return altura_max * math.log10(1 + max(v, 0)) / math.log10(1 + vmax)
        return altura_max * max(v, 0) / vmax

    vmax = max((i['valor'] for i in itens), default=1) or 1
    n = len(itens)
    larg = min(300, (W - 180) / max(n, 1) - 60)
    k = ease_in_out(clamp(t / 1.1))
    for i, item in enumerate(itens):
        x = CX + (i - (n - 1) / 2) * (larg + 110)
        h = max(6, altura(item['valor'], vmax) * k)
        ctx.rectangle(x - larg / 2, base - h, larg, h)
        preencher(ctx, item.get('cor', 'verde'), lw=12)
        texto(ctx, item.get('texto', ''), x, base - h - 70, 92, item.get('cor', 'verde'),
              contorno=18, largura_max=larg + 130)
        texto(ctx, item.get('rotulo', ''), x, base + 68, 56, 'branco',
              contorno=12, largura_max=larg + 130)
    ctx.move_to(80, base); ctx.line_to(W - 80, base)
    preencher(ctx, None, lw=12, stroke=cor('branco'))
    if nota:
        texto(ctx, nota, CX, base - altura_max - 185, 48, 'cinza', contorno=10,
              largura_max=W - 140)


def corte_transversal(ctx, t, camadas, x=150, y=430, largura=560, altura=560, titulo=''):
    """Corte em camadas empilhadas com rótulo e seta por camada.

    Padrão de barbacã/brita/isopor/tábua ('corte'): retângulos empilhados,
    hachura opcional e etiqueta ao lado. ``camadas`` = [{'rotulo', 'fracao'
    (da altura total), 'cor', 'hachura': bool}], de cima para baixo. As
    frações são do chamador; se não somarem 1, são normalizadas.
    """
    if titulo:
        texto(ctx, titulo, CX, y - 80, 60, 'branco', contorno=12, largura_max=W - 140)
    total = sum(c['fracao'] for c in camadas) or 1
    yy = y
    for i, c in enumerate(camadas):
        h = altura * c['fracao'] / total
        k = ease_out_cubic(clamp((t - i * .18) / .6))
        ctx.rectangle(x, yy, largura * k, h)
        preencher(ctx, c.get('cor', 'cinza'), lw=9)
        if c.get('hachura'):
            ctx.save(); ctx.rectangle(x, yy, largura * k, h); ctx.clip()
            for dx in range(-int(h), int(largura), 46):
                ctx.move_to(x + dx, yy + h); ctx.line_to(x + dx + h, yy)
                preencher(ctx, None, lw=5, stroke=(0.08, 0.07, 0.16, .45))
            ctx.restore()
        if k > .7 and c.get('rotulo'):
            seta(ctx, x + largura + 130, yy + h / 2, x + largura + 24, yy + h / 2, 'amarelo', lw=10)
            texto(ctx, c['rotulo'], x + largura + 150, yy + h / 2, 52, 'branco',
                  ancora='esquerda', contorno=11, largura_max=W - x - largura - 170)
        yy += h


def conta_na_tela(ctx, t, termos, operador='÷', resultado='', nota='', y=560):
    """Conta em cartões no raio-x: termo operador termo = resultado (porta/rede).

    ``termos`` = [(rótulo, cor)]; o resultado entra com pop depois dos
    termos e a ``nota`` (ressalva curta) fecha embaixo. Os números são
    texto do roteiro — conferidos por fatos, não calculados aqui.
    """
    n = len(termos)
    for i, (rotulo, c) in enumerate(termos):
        x = CX + (i - (n - 1) / 2) * 460
        cartao(ctx, x, y, 400, 190, rotulo, c, tam=88, t=t, atraso=i * .2)
        if i < n - 1:
            texto(ctx, operador, x + 230, y, 96, 'branco', contorno=14)
    if resultado and t > .6:
        texto(ctx, '= ' + resultado, CX, y + 240, 110 * pop(t - .6, .35),
              'amarelo', contorno=20, largura_max=W - 120)
    if nota and t > 1.0:
        texto(ctx, nota, CX, y + 390, 52, 'branco', contorno=11, largura_max=W - 140)


def grafico_sensibilidade(ctx, t, curvas, eixo_x='', eixo_y='', nota='',
                          caixa=(120, 470, 840, 560)):
    """Gráfico de curvas que se desenham com o tempo (descarga 'grafico').

    ``curvas`` = [{'rotulo', 'cor', 'pontos': [(x, y) em 0..1]}]. Serve para
    sensibilidade ('e se dobrar?') sem fingir medição: a ``nota`` declara
    'desenho sem escala' quando os pontos são ilustrativos.
    """
    x0, y0, w, h = caixa
    ctx.rectangle(x0, y0, w, h)
    preencher(ctx, '#121A3E', lw=8)
    for f in (.25, .5, .75):                      # grade
        ctx.move_to(x0, y0 + h * f); ctx.line_to(x0 + w, y0 + h * f)
        preencher(ctx, None, lw=3, stroke=(1, 1, 1, .18))
    for curva in curvas:
        pts = curva['pontos']
        ate = max(2, int(len(pts) * clamp(t / 1.4)))
        ctx.new_path()
        for j, (px, py) in enumerate(pts[:ate]):
            X, Y = x0 + px * w, y0 + h - py * h
            ctx.move_to(X, Y) if j == 0 else ctx.line_to(X, Y)
        preencher(ctx, None, lw=14, stroke=cor(curva.get('cor', 'ciano')))
        px, py = pts[min(ate, len(pts)) - 1]
        ctx.arc(x0 + px * w, y0 + h - py * h, 20 + 4 * math.sin(t * 9), 0, 2 * math.pi)
        preencher(ctx, 'branco', lw=7)
        if curva.get('rotulo'):
            texto(ctx, curva['rotulo'], x0 + px * w, y0 + h - py * h - 62, 54,
                  curva.get('cor', 'ciano'), contorno=12, largura_max=420)
    if eixo_y:
        texto(ctx, eixo_y, x0, y0 - 48, 52, 'ciano', ancora='esquerda', contorno=11)
    if eixo_x:
        texto(ctx, eixo_x, x0 + w, y0 + h + 58, 52, 'branco', ancora='direita', contorno=11)
    if nota:
        texto(ctx, nota, CX, y0 + h + 130, 44, 'cinza', contorno=9)


def cota(ctx, x1, x2, y, rotulo='', cor_cota='ciano', tam=76):
    """Cota de medida: duas setas opostas + rótulo (porta 'medida', medida_base)."""
    meio = (x1 + x2) / 2
    seta(ctx, meio, y, x1, y, cor_cota, lw=10)
    seta(ctx, meio, y, x2, y, cor_cota, lw=10)
    if rotulo:
        texto(ctx, rotulo, meio, y - 72, tam, cor_cota, contorno=14)


def veredito(ctx, t, texto_veredito, cor_veredito='amarelo', y=760):
    """Carimbo inclinado de veredito (cenas.veredito), parametrizado."""
    k = ease_out_back(t / .35)
    ctx.save(); ctx.translate(CX, y); ctx.rotate(-.12)
    ctx.scale(k * (1 + .1 * max(0, .3 - t)), k)
    linhas = _quebra(ctx, texto_veredito, 130, 820)
    meia = max(170, len(linhas) * 70 + 50)
    ret_arredondado(ctx, -470, -meia, 940, 2 * meia, 40)
    preencher(ctx, None, lw=26, stroke=cor(cor_veredito))
    for i, l in enumerate(linhas):
        texto(ctx, l, 0, (i - (len(linhas) - 1) / 2) * 140, 130, cor_veredito, contorno=18)
    ctx.restore()


def panela(ctx, x, y, largura, t, rotulo=''):
    """Panela com vapor animado; (x, y) = centro da boca. Objeto doméstico reutilizável."""
    h = largura * .62
    ctx.move_to(x - largura / 2, y); ctx.line_to(x + largura / 2, y)
    ctx.line_to(x + largura * .42, y + h); ctx.line_to(x - largura * .42, y + h)
    ctx.close_path(); preencher(ctx, '#5A6078', lw=11)
    ctx.save(); ctx.translate(x, y); ctx.scale(1, .22)
    ctx.arc(0, 0, largura / 2, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, 'laranja', lw=9)
    for i in range(3):                            # vapor subindo em ciclo
        tt = (t * .55 + i / 3) % 1
        ctx.arc(x + (i - 1) * largura * .22 + 26 * math.sin(t * 3 + i),
                y - 60 - tt * 300, 34 + 44 * tt, 0, 2 * math.pi)
        preencher(ctx, (1, 1, 1, .32 * (1 - tt)), lw=0)
    if rotulo:
        texto(ctx, rotulo, x, y + h / 2, 58, 'branco', contorno=12, largura_max=largura - 60)


def colher(ctx, x, y, comprimento, t, cor_colher='cinza', calor=0.0, rotulo='', vira=1):
    """Colher deitada: cabo + concha; ``calor`` 0..1 acende setas de calor no cabo.

    (x, y) = ponta do cabo; a concha fica na outra extremidade. Serve para
    condução térmica sem redesenhar utensílio em cada episódio de cozinha.
    """
    ctx.save(); ctx.translate(x, y); ctx.scale(vira, 1)
    cabo = comprimento * .72
    ret_arredondado(ctx, 0, -26, cabo, 52, 26)
    preencher(ctx, cor_colher, lw=9)
    ctx.save(); ctx.translate(cabo + comprimento * .15, 0); ctx.scale(1.2, .62)
    ctx.arc(0, 0, comprimento * .13, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, cor_colher, lw=9)
    if calor > 0:
        n = max(1, round(4 * calor))
        for i in range(n):
            xx = cabo - i * (cabo / 4.5) - 30
            pulso = .6 + .4 * math.sin(t * 8 - i)
            seta(ctx, xx + 72, -78, xx, -78, 'vermelho', lw=int(14 + 12 * calor * pulso))
    ctx.restore()
    if rotulo:
        texto(ctx, rotulo, x + vira * comprimento / 2, y + 110, 58, 'branco', contorno=12)
