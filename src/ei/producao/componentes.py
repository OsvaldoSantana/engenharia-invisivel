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
  com ``cenario(..., palco=True)`` a cena ganha o quadro inteiro: céu com
  parallax, telhados ao fundo e piso em perspectiva até y=1920 — acaba a
  metade inferior vazia que achatava o lote 5 (avaliação do EI-048);
- recebe ``ctx, t`` (segundos desde o início da cena) e parâmetros nomeados;
  nenhum número de conteúdo é inventado aqui — rótulos e valores vêm do
  roteiro/cena chamadora e continuam conferidos por ``fatos.conferir``;
- tem movimento CONTÍNUO (não só entrada): câmera (``camera``), contagem
  animada do número (``numero_contando``/``payoff_grande``), brilho
  viajando, listras andando, pulso — nada assenta e congela;
- só usa as primitivas de ``desenho.py`` (paleta, contorno, texto com margem).
"""
import math
import re
from contextlib import contextmanager

from . import H, W
from .desenho import (boneco, clamp, cor, ease_in_out, ease_out_back, ease_out_cubic, fundo,
                      largura_texto, pop, preencher, raiox_fundo, ret_arredondado, seta, set_cor, texto)

CX = W / 2
CHAO_PALCO = 1500          # linha do piso quando o palco está ligado


@contextmanager
def camera(ctx, t, dur=3.0, modo='push', centro=(540, 880), forca=1.0):
    """Câmera da cena: zoom/pan contínuos (nunca quadro parado).

    ``modo``: 'push' (aproxima 1,00→1,13), 'pull' (afasta 1,15→1,02),
    'pan_dir'/'pan_esq' (desliza ±70 px com zoom leve), 'impacto'
    (zoom rápido + tremida que decai, para o payoff), 'deriva' (micro
    movimento orgânico). Quem chama desenha o fundo FORA da câmera (ou
    com ``parallax`` menor) e o assunto dentro: é o parallax.
    """
    q = ease_in_out(clamp(t / max(dur, .1)))
    if modo == 'push':
        z, dx, dy = 1 + .13 * forca * q, 0, -26 * q
    elif modo == 'pull':
        z, dx, dy = 1 + .15 * forca * (1 - q), 0, 18 * (1 - q)
    elif modo in ('pan_dir', 'pan_esq'):
        sgn = 1 if modo == 'pan_dir' else -1
        z, dx, dy = 1.09, sgn * 76 * forca * (q - .5), -12 * q
    elif modo == 'impacto':
        trem = math.exp(-t * 5) * 14 * forca
        z = 1 + .16 * forca * ease_out_cubic(clamp(t / .5))
        dx, dy = trem * math.sin(t * 47), trem * math.cos(t * 39)
    else:                                   # deriva
        z = 1.045 + .02 * math.sin(t * .55)
        dx, dy = 16 * math.sin(t * .4), 10 * math.cos(t * .33)
    # deriva orgânica por cima de qualquer modo: câmera "na mão"
    dx += 5 * math.sin(t * 1.15)
    dy += 4 * math.cos(t * .9)
    ctx.save()
    ctx.translate(centro[0] + dx, centro[1] + dy)
    ctx.scale(z, z)
    ctx.translate(-centro[0], -centro[1])
    try:
        yield
    finally:
        ctx.restore()


def _telhados(ctx, t, desloc, cor_silhueta, base, escala=1.0):
    """Silhueta de telhados/caixas-d'água deslizando devagar (parallax)."""
    # (largura, altura do corpo, telhado?) — padrão fixo, repete com wrap
    casas = [(300, 210, 1), (240, 300, 0), (340, 180, 1), (220, 260, 1),
             (300, 340, 0), (260, 200, 1)]
    total = sum(c[0] for c in casas) * escala
    x = -((desloc + t * 7) % total) - 60
    i = 0
    while x < W + 60:
        w, h, telhado = [v * escala for v in casas[i % len(casas)]]
        ctx.rectangle(x, base - h, w, h)
        preencher(ctx, cor_silhueta, lw=0)
        if telhado:
            ctx.move_to(x - 18 * escala, base - h)
            ctx.line_to(x + w / 2, base - h - 95 * escala)
            ctx.line_to(x + w + 18 * escala, base - h)
            ctx.close_path(); preencher(ctx, cor_silhueta, lw=0)
        else:                               # caixa-d'água no telhado
            ctx.rectangle(x + w * .3, base - h - 78 * escala, w * .4, 78 * escala)
            preencher(ctx, cor_silhueta, lw=0)
        for j in range(3):                  # janelinhas acesas
            if (i * 3 + j) % 4:
                ctx.rectangle(x + w * (.18 + .3 * j), base - h * .72,
                              34 * escala, 46 * escala)
                preencher(ctx, (1, .82, .3, .5), lw=0)
        x += w + 26 * escala
        i += 1


def cenario(ctx, t, modo='normal', chao=None, cor_chao='#4A3560',
            palco=False, desloc=0.0):
    """Fundo da cena: 'normal' (noite), 'raiox' (varredura) ou 'alerta'.

    ``chao`` = y da faixa de chão simples (legado). ``palco=True`` liga o
    quadro inteiro: lua + estrelas em parallax, duas fileiras de
    telhados (longe/perto, velocidades diferentes = profundidade) e piso
    em perspectiva com tábuas convergindo e poça refletindo — a metade
    inferior deixa de ser um retângulo vazio. ``desloc`` acompanha o pan
    da câmera com fração menor (parallax de verdade).
    """
    if modo == 'raiox':
        raiox_fundo(ctx, W, H, t)
    elif modo == 'alerta':
        fundo(ctx, W, H, '#3A0A1E', '#7A1033', t=t)
    else:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    if palco:
        # lua com halo, deslizando pouquíssimo (camada mais distante)
        lx, ly = 880 - desloc * .12 - t * 2.5, 300
        for r, a in ((150, .10), (105, .16)):
            ctx.arc(lx, ly, r, 0, 2 * math.pi)
            set_cor(ctx, (1, .95, .75, a)); ctx.fill()
        ctx.arc(lx, ly, 62, 0, 2 * math.pi)
        preencher(ctx, '#FFF3C4', lw=7)
        ctx.arc(lx - 20, ly - 12, 13, 0, 2 * math.pi)
        preencher(ctx, (0, 0, 0, .08), lw=0)
        ctx.arc(lx + 22, ly + 20, 9, 0, 2 * math.pi)
        preencher(ctx, (0, 0, 0, .08), lw=0)
        _telhados(ctx, t, desloc * .35, (0.10, 0.09, 0.28, .85), CHAO_PALCO, .8)
        _telhados(ctx, t * 1.7, desloc * .65, (0.13, 0.10, 0.34, .95), CHAO_PALCO, 1.15)
        # piso em perspectiva: tábuas convergindo para o fundo
        ctx.rectangle(-80, CHAO_PALCO, W + 160, H - CHAO_PALCO)
        preencher(ctx, '#3D2A56', lw=0)
        ctx.rectangle(-80, CHAO_PALCO, W + 160, 14)
        preencher(ctx, '#5A4390', lw=0)
        for i in range(-6, 15):
            x_top = CX + (i - 4) * 128 - desloc * .8
            x_bot = CX + (i - 4) * 300 - desloc * 1.15
            ctx.move_to(x_top, CHAO_PALCO + 14); ctx.line_to(x_bot, H)
            preencher(ctx, None, lw=7, stroke=(0, 0, 0, .28))
        for j, yy in enumerate((1585, 1705, 1860)):
            ctx.move_to(-80, yy); ctx.line_to(W + 80, yy)
            preencher(ctx, None, lw=6, stroke=(0, 0, 0, .22))
        # faixa escura atrás da legenda (~1350): leitura + profundidade
        ctx.rectangle(0, 1272, W, 158)
        preencher(ctx, (0.03, 0.02, 0.10, .42), lw=0)
    elif chao:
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


def _fmt_numero(v, casas=0):
    s = f'{v:,.{casas}f}'.replace(',', '§').replace('.', ',').replace('§', '.')
    return s


def _parse_rotulo(rotulo):
    """'25 kgf' → (25.0, ' kgf', 0); '2,5×' → (2.5, '×', 1); sem número → None."""
    m = re.match(r'\s*([\d.]+(?:,\d+)?)(.*)', str(rotulo))
    if not m:
        return None
    casas = len(m.group(1).split(',')[1]) if ',' in m.group(1) else 0
    return float(m.group(1).replace('.', '').replace(',', '.')), m.group(2), casas


def numero_contando(ctx, t, rotulo, x, y, tam=120, cor_num='amarelo',
                    dur=1.1, atraso=0.0, contorno=20):
    """Número que CONTA até o valor do rótulo e pousa com pop.

    O valor final é o do roteiro (``rotulo``); a contagem é só o caminho
    até ele — acelera no meio, desacelera e "trava" no valor exato com
    um pulso de escala. Devolve a fração contada (0..1) para a cena
    sincronizar reação/barra com a chegada do número.
    """
    tt = clamp((t - atraso) / dur)
    frac = 1 - (1 - tt) ** 3                       # ease-out: chega e firma
    parsed = _parse_rotulo(rotulo)
    if parsed is None:
        texto(ctx, str(rotulo), x, y, tam * pop(t - atraso, .35), cor_num,
              contorno=contorno, largura_max=W - 120)
        return frac
    valor, sufixo, casas = parsed
    atual = valor * frac
    if tt >= 1:
        atual = valor
    pouso = 1 + .16 * math.exp(-max(0.0, t - atraso - dur) * 6) \
        * math.sin(max(0.0, t - atraso - dur) * 18) if t > atraso + dur else 1
    tremor = 1 + .012 * math.sin(t * 31) * (1 - tt)   # vibra contando
    texto(ctx, _fmt_numero(atual, casas) + sufixo, x, y,
          tam * pouso * tremor, cor_num, contorno=contorno,
          largura_max=W - 280)
    return frac


def aneis_choque(ctx, x, y, t, cor_anel='amarelo', n=3):
    """Anéis expandindo do ponto de impacto (payoff/carimbo)."""
    for i in range(n):
        tt = (t * .9 + i / n) % 1
        ctx.arc(x, y, 60 + tt * 420, 0, 2 * math.pi)
        preencher(ctx, None, lw=max(2, 16 * (1 - tt)),
                  stroke=cor(cor_anel, .55 * (1 - tt)))


def confete(ctx, t, x=CX, y=700, n=42, semente=5):
    """Confete procedural caindo/girando (vitória/payoff), determinístico."""
    cores = ['#FFD23F', '#7BE35A', '#FF5D8F', '#3EC6FF', '#FF8C42']
    for i in range(n):
        fase = (i * .618) % 1
        tt = (t * .45 + fase) % 1
        px = x + math.sin(i * 12.9898) * 460 + 60 * math.sin(t * 2.4 + i)
        py = y - 420 + tt * 900
        ctx.save(); ctx.translate(px, py)
        ctx.rotate(t * (2 + i % 5) + i)
        ctx.rectangle(-13, -6, 26, 12)
        preencher(ctx, cor(cores[i % len(cores)], .95 * (1 - tt * .5)), lw=0)
        ctx.restore()


def payoff_grande(ctx, t, rotulo, x=CX, y=760, tam=230, cor_num='vermelho',
                  dur_contagem=1.15, atraso=0.0, rotulo_cima='', rotulo_baixo=''):
    """Payoff visual GRANDE: raios girando + número contando + anéis.

    É o momento que a avaliação do EI-048 achou pequeno: o número final
    ocupa a tela, conta até pousar e a cena reage na chegada (devolve a
    fração; fração=1 é o instante do impacto para susto/shake/ding).
    """
    tt = t - atraso
    if tt < 0:
        return 0.0
    # raios de fundo girando devagar atrás do número
    ctx.save(); ctx.translate(x, y)
    for i in range(12):
        a = i * math.pi / 6 + t * .35
        ctx.move_to(math.cos(a) * tam * .75, math.sin(a) * tam * .75)
        ctx.line_to(math.cos(a + .13) * tam * 1.65, math.sin(a + .13) * tam * 1.65)
        ctx.line_to(math.cos(a + .26) * tam * .75, math.sin(a + .26) * tam * .75)
        ctx.close_path()
        preencher(ctx, (1, .82, .25, .13), lw=0)
    ctx.restore()
    if rotulo_cima:
        texto(ctx, rotulo_cima, x, y - tam * .78, 54, 'branco',
              contorno=14, largura_max=W - 340)
    frac = numero_contando(ctx, t, rotulo, x, y, tam=tam, cor_num=cor_num,
                           dur=dur_contagem, atraso=atraso, contorno=26)
    if frac >= 1:
        aneis_choque(ctx, x, y, tt - dur_contagem, cor_num)
    if rotulo_baixo and frac > .85:
        texto(ctx, rotulo_baixo, x, y + tam * .72, 50 * pop(tt - dur_contagem * .85, .35),
              'amarelo', contorno=14, largura_max=W - 340)
    return frac


def personagem(ctx, x, y, s, t, expressao='feliz', acao=None, cor_corpo='ciano', vira=1, epi=False):
    """O boneco recorrente, via biblioteca (cena nova não importa desenho direto)."""
    boneco(ctx, x, y, s, expressao, acao, t, cor_corpo=cor_corpo, vira=vira, epi=epi)


def cartao(ctx, x, y, w, h, rotulo, cor_cartao='ciano', tam=80, t=0.0, atraso=0.0):
    """Cartão com pop, assentamento inclinado e brilho viajando (nunca parado)."""
    q = pop(max(0.0, t - atraso), .4)
    giro = -.05 * math.exp(-max(0.0, t - atraso) * 4) * math.cos(max(0.0, t - atraso) * 11) \
        + .008 * math.sin(t * 1.8 + x)
    ctx.save(); ctx.translate(x, y + 4 * math.sin(t * 2.1 + x)); ctx.rotate(giro)
    ctx.scale(q, q)
    ret_arredondado(ctx, -w / 2 + 8, -h / 2 + 12, w, h, 36)
    preencher(ctx, (0, 0, 0, .3), lw=0)
    ret_arredondado(ctx, -w / 2, -h / 2, w, h, 36)
    preencher(ctx, cor_cartao, lw=10)
    ctx.save(); ret_arredondado(ctx, -w / 2, -h / 2, w, h, 36); ctx.clip()
    bx = -w / 2 + ((t * 340 + x) % (w + 320)) - 160      # brilho varrendo
    ctx.move_to(bx, -h / 2); ctx.line_to(bx + 90, -h / 2)
    ctx.line_to(bx + 30, h / 2); ctx.line_to(bx - 60, h / 2)
    ctx.close_path(); preencher(ctx, (1, 1, 1, .22), lw=0)
    ctx.rectangle(-w / 2, h / 2 - 16, w, 16)
    preencher(ctx, (0, 0, 0, .16), lw=0)
    ctx.restore()
    texto(ctx, rotulo, 0, 0, tam, '#14102A', contorno=0, largura_max=w - 40)
    ctx.restore()


def pausa_binaria(ctx, t, opcoes, y=620, pergunta=None, pausa=True):
    """Pausa de aposta: dois cartões + 'OU' e, opcional, o símbolo de pausa.

    Padrão da rede (modos aposta/pausa) e do quiz Isso aguenta?: a pergunta
    binária entra antes da conta, para o comentário. ``opcoes`` = [(rótulo, cor)].
    """
    if pergunta:
        texto(ctx, pergunta, CX, y - 300 + 6 * math.sin(t * 2.6), 72, 'branco',
              contorno=14, largura_max=W - 120)
    for i, (rotulo, c) in enumerate(opcoes[:2]):
        x = CX - 275 if i == 0 else CX + 275
        # os cartões disputam: um cresce enquanto o outro encolhe, com balanço
        pulso = 1 + .055 * math.sin(t * 4.2 + i * math.pi)
        balanco = 14 * math.sin(t * 2.8 + i * math.pi)
        cartao(ctx, x, y + balanco, 410 * pulso, 210 * pulso, rotulo, c,
               tam=80, t=t, atraso=i * .15)
    # selo OU/VS pulsando entre os cartões
    r = 74 * (1 + .09 * math.sin(t * 6))
    ctx.arc(CX, y, r, 0, 2 * math.pi)
    preencher(ctx, 'amarelo', lw=10)
    texto(ctx, 'OU', CX, y, 66, '#14102A', contorno=0)
    if pausa:
        for dx in (-70, 70):
            pulso = 1 + .05 * math.sin(t * 7)
            ret_arredondado(ctx, CX + dx - 42 * pulso, y + 210 - 120 * pulso,
                            84 * pulso, 240 * pulso, 26)
            preencher(ctx, 'amarelo', lw=10)


def barra_carga(ctx, t, valor, maximo, rotulo='', marca=None, marca_rotulo='',
                cor_barra='verde', cor_acima='vermelho', y=430, titulo=''):
    """Barra horizontal de carga com marca de referência (rede modo barra).

    ``valor``/``maximo`` na mesma unidade (só proporção); acima da ``marca``
    a barra troca para ``cor_acima``. O rótulo do valor entra depois de a
    barra crescer, para o número não ser lido antes de ser falado.
    """
    acima = marca is not None and valor > marca
    # acima da marca a barra inteira treme de tensão depois de encher
    tremor = 5 * math.sin(t * 42) * clamp((t - 1.0) / .4) if acima else 0
    ctx.save(); ctx.translate(tremor, 0)
    if titulo:
        texto(ctx, titulo, CX, y - 90, 58, 'branco', contorno=12, largura_max=W - 160)
    x0, x1 = 110, W - 110
    ret_arredondado(ctx, x0, y, x1 - x0, 132, 38)
    preencher(ctx, '#2A2450', lw=10, stroke=cor('branco'))
    frac = clamp(valor / maximo) if maximo else 0
    q = ease_out_cubic(clamp(t / 1.15))
    largura = (x1 - x0 - 24) * frac * q
    if largura > 8:
        ret_arredondado(ctx, x0 + 12, y + 12, largura, 108, 30)
        preencher(ctx, cor_acima if acima else cor_barra, lw=0)
        ctx.save()                                   # listras andando dentro
        ret_arredondado(ctx, x0 + 12, y + 12, largura, 108, 30); ctx.clip()
        for i in range(16):
            sx = x0 + ((i * 92 + t * 260) % (x1 - x0 + 120)) - 60
            ctx.move_to(sx, y + 120); ctx.line_to(sx + 52, y + 12)
            preencher(ctx, None, lw=26, stroke=(1, 1, 1, .20))
        ctx.rectangle(x0 + 12, y + 12, largura, 30)
        preencher(ctx, (1, 1, 1, .28), lw=0)
        ctx.restore()
        # ponta da barra brilhando enquanto enche
        ctx.arc(x0 + 12 + largura, y + 66, 26 + 7 * math.sin(t * 14), 0, 2 * math.pi)
        preencher(ctx, (1, 1, 1, .75), lw=0)
    if marca is not None:
        xm = x0 + 12 + (x1 - x0 - 24) * clamp(marca / maximo)
        ctx.move_to(xm, y - 40); ctx.line_to(xm, y + 172)
        preencher(ctx, None, lw=10, stroke=cor('amarelo'))
        for dy in (-40, 172):                        # bandeirinhas da marca
            ctx.move_to(xm, y + dy); ctx.line_to(xm + 44, y + dy + (16 if dy < 0 else -16))
            ctx.line_to(xm, y + dy + (32 if dy < 0 else -32)); ctx.close_path()
            preencher(ctx, 'amarelo', lw=6)
        if marca_rotulo:
            texto(ctx, marca_rotulo, xm + 58, y + 225, 50, 'amarelo', contorno=12, ancora='esquerda')
    ctx.restore()
    if rotulo:                                       # número CONTA até o valor
        numero_contando(ctx, t, rotulo, CX, y + 360, tam=106,
                        cor_num=cor_acima if acima else 'amarelo',
                        dur=1.15, atraso=0.0)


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
    larg = min(320, (W - 180) / max(n, 1) - 60)
    for i, item in enumerate(itens):
        x = CX + (i - (n - 1) / 2) * (larg + 110)
        # sobe com quique (ease_out_back) e respira depois de assentar
        k = ease_out_back(clamp((t - i * .22) / 1.0))
        h = max(6, altura(item['valor'], vmax) * k
                * (1 + .008 * math.sin(t * 3 + i * 2)))
        ret_arredondado(ctx, x - larg / 2, base - h, larg, h, 26)
        preencher(ctx, item.get('cor', 'verde'), lw=12)
        ctx.save()
        ret_arredondado(ctx, x - larg / 2, base - h, larg, h, 26); ctx.clip()
        for j in range(8):                   # listras subindo dentro da barra
            sy = base - ((j * 110 + t * 190) % (altura_max + 160))
            ctx.rectangle(x - larg / 2, sy, larg, 34)
            preencher(ctx, (1, 1, 1, .16), lw=0)
        ctx.rectangle(x - larg / 2, base - h, larg * .34, h)
        preencher(ctx, (1, 1, 1, .20), lw=0)
        ctx.restore()
        if item.get('texto'):
            numero_contando(ctx, t, item['texto'], x, base - h - 78, tam=96,
                            cor_num=item.get('cor', 'verde'), dur=1.05,
                            atraso=i * .22)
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
    passo = min(460, (W - 140) / max(n, 1))
    for i, (rotulo, c) in enumerate(termos):
        x = CX + (i - (n - 1) / 2) * passo
        desliza = (1 - ease_out_cubic(clamp((t - i * .2) / .55))) * 340
        cartao(ctx, x, y - desliza, passo - 70, 200, rotulo, c, tam=92,
               t=t, atraso=i * .2)
        if i < n - 1:
            op = operador[i] if isinstance(operador, (list, tuple)) else operador
            ctx.save(); ctx.translate(x + passo / 2, y)
            ctx.rotate(.5 * math.sin(t * 3.4 + i) * clamp(1.2 - t))
            texto(ctx, op, 0, 0, 104 * pop(t - i * .2 - .15, .35), 'branco',
                  contorno=16)
            ctx.restore()
    if resultado and t > .55:
        texto(ctx, '=', CX - 30, y + 255, 110, 'branco', contorno=18)
        numero_contando(ctx, t, resultado, CX + 230, y + 255, tam=150,
                        cor_num='amarelo', dur=1.0, atraso=.55)
    if nota and t > 1.1:
        texto(ctx, nota, CX + 120, y + 385, 50, 'branco', contorno=11, largura_max=W - 260)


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
        # interpola a curva (Catmull-Rom simples) e revela com o tempo;
        # depois de desenhada, um ponto viaja por ela em loop com rastro
        def ponto(u):
            seg = clamp(u) * (len(pts) - 1)
            j = min(int(seg), len(pts) - 2)
            f = seg - j
            p0, p1, p2, p3 = (pts[max(0, j - 1)], pts[j], pts[j + 1],
                              pts[min(len(pts) - 1, j + 2)])
            return tuple(.5 * ((2 * p1[d]) + (-p0[d] + p2[d]) * f
                               + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * f * f
                               + (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * f ** 3)
                         for d in (0, 1))
        revela = clamp(t / 1.5)
        amostras = [ponto(revela * i / 60) for i in range(61)]
        ctx.new_path()                       # área sob a curva
        for j, (px, py) in enumerate(amostras):
            X, Y = x0 + px * w, y0 + h - py * h
            ctx.move_to(X, Y) if j == 0 else ctx.line_to(X, Y)
        ctx.line_to(x0 + amostras[-1][0] * w, y0 + h)
        ctx.line_to(x0 + amostras[0][0] * w, y0 + h)
        ctx.close_path()
        preencher(ctx, cor(curva.get('cor', 'ciano'), .18), lw=0)
        ctx.new_path()
        for j, (px, py) in enumerate(amostras):
            X, Y = x0 + px * w, y0 + h - py * h
            ctx.move_to(X, Y) if j == 0 else ctx.line_to(X, Y)
        preencher(ctx, None, lw=15, stroke=cor(curva.get('cor', 'ciano')))
        u = revela if revela < 1 else (t * .22) % 1
        for k in range(6):                   # rastro do ponto viajante
            px, py = ponto(clamp(u - k * .035))
            ctx.arc(x0 + px * w, y0 + h - py * h, 20 - k * 2.6, 0, 2 * math.pi)
            preencher(ctx, cor(curva.get('cor', 'ciano'), .75 - k * .12), lw=0)
        px, py = ponto(u)
        ctx.arc(x0 + px * w, y0 + h - py * h, 23 + 5 * math.sin(t * 9), 0, 2 * math.pi)
        preencher(ctx, 'branco', lw=8)
        if curva.get('rotulo'):
            texto(ctx, curva['rotulo'], x0 + 150, y0 + 64, 56,
                  curva.get('cor', 'ciano'), contorno=12, largura_max=420)
    if eixo_y:
        texto(ctx, eixo_y, x0, y0 - 48, 52, 'ciano', ancora='esquerda', contorno=11)
    if eixo_x:
        texto(ctx, eixo_x, x0 + w, y0 + h + 58, 52, 'branco', ancora='direita', contorno=11)
    if nota:
        texto(ctx, nota, CX, y0 + h + 130, 40, 'cinza', contorno=9, largura_max=W - 320)


def cota(ctx, x1, x2, y, rotulo='', cor_cota='ciano', tam=76, t=9.9):
    """Cota que se estica do centro às pontas, com o rótulo contando."""
    meio = (x1 + x2) / 2
    q = ease_out_cubic(clamp(t / .8))
    seta(ctx, meio, y, meio + (x1 - meio) * q, y, cor_cota, lw=11)
    seta(ctx, meio, y, meio + (x2 - meio) * q, y, cor_cota, lw=11)
    for i in range(1, 8):                    # marcas de trena aparecendo
        mx = x1 + (x2 - x1) * i / 8
        if abs(mx - meio) < abs(x2 - meio) * q:
            ctx.move_to(mx, y - 20); ctx.line_to(mx, y + 20)
            preencher(ctx, None, lw=6, stroke=cor(cor_cota, .8))
    if rotulo:
        numero_contando(ctx, t, rotulo, meio, y - 78, tam=tam,
                        cor_num=cor_cota, dur=.9)


def veredito(ctx, t, texto_veredito, cor_veredito='amarelo', y=760):
    """Carimbo de veredito com impacto: cai grande, assenta e solta anéis."""
    if t > .32:
        aneis_choque(ctx, CX, y, t - .32, cor_veredito, n=2)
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
