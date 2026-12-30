"""Mascote do canal — Capitão Prancheta Viva (conceito C, decisão 30/dez).

A prancheta É a cabeça: rosto de tinta azul desenhado no papel pautado
(presilha vermelha = "cabelo"), capacete minúsculo torto no canto da
prancheta, lápis gigante atrás da "orelha", corpinhos de macacão
vermelho, luvas brancas, botas amarelas gigantes e um carimbo na mão.
Substitui o mascote genérico da prova de dinamismo (EI-048) mantendo a
API e o comportamento que ela provou:

- corpo inteiro que ATUA: cada expressão tem pose própria dos dois
  braços (cotovelo articulado), base das pernas, inclinação da
  prancheta-cabeça e conteúdo desenhado no papel;
- reação física própria do conceito: no ``susto`` ele pula e o papel
  AMASSA (vincos + squash da cabeça ao pousar); no ``veredito`` o
  carimbo bate e deixa a marca carimbada na testa do papel; na
  ``vitoria`` comemora em pulinhos com estrelas; na ``duvida`` coça o
  topo da prancheta com "?" flutuando; na ``aposta`` aponta para quem
  vê; na ``ironia`` o papel mostra "≠" (intuição ≠ conta);
- vida contínua: respiração, piscar, pupila que olha para o objeto
  (``olhar``), boca de tinta que fala (``falando``), capacete
  minúsculo com atraso (follow-through) que descola no susto, lápis
  balançando, sombra no chão que responde ao pulo;
- expressões: as cinco originais + ``susto``/``vitoria``/``duvida``
  da prova de dinamismo (compatível com as cenas do lote 5).

Regras editoriais intactas: sem fantasia regional, ironia só sobre a
intuição errada, mascote reage — quem prova é a conta com fonte.
Tamanho recomendado em cena: 600–780 px de altura (POSICAO_PADRAO);
abaixo de ~450 px a expressão não lê em miniatura. O envelope total
(topos do lápis/capacete ≈ 1,20×s acima dos pés) é o mesmo do
mascote anterior: nenhuma cena precisa reposicionar.
"""
import math

from .desenho import CONTORNO, clamp, cor, pop, preencher, ret_arredondado, set_cor, texto

NOME = 'Capitão Prancheta'
OPCOES_NOME = ('Zé Prumo', 'Capitão Prancheta', 'Mestre Arco')
EXPRESSOES = ('neutro', 'espanto', 'ironia', 'veredito', 'aposta',
              'susto', 'vitoria', 'duvida')

# Paleta: chaves legadas mantidas (ritual/humor/opinião leem CORES) +
# cores próprias do conceito C (tinta, corpo, luva, bota).
CORES = {
    'capacete': '#FFB511',   # amarelo: item-assinatura (agora minúsculo e torto)
    'camisa': '#3155A4',     # azul da faixa-assinatura PE (ritual.py)
    'acento_verde': '#00AD4A',
    'acento_vermelho': '#C34342',
    'pele': '#FFC59E',       # legado; o conceito C usa luva branca
    'calca': '#123B4F',
    'prancheta': '#8A5A33',  # madeira da prancheta-cabeça
    'papel': '#FFF6E0',      # papel pautado onde o rosto é desenhado
    'tinta': '#1D4ED8',      # tinta do rosto/conta no papel
    'corpo': '#E63946',      # macacão vermelho
    'luva': '#FFFFFF',
    'bota': '#FFD23F',
}

# (x, y dos pés, altura) em 1080×1920: corpo grande à esquerda, pés no
# palco (y≈1500), prancheta-cabeça na altura da conta. Quem chama pode
# variar x por cena — reconhecimento é a silhueta, não o canto fixo.
POSICAO_PADRAO = (262, 1500, 680)


def _sombra(ctx, x, y, s, altura_pulo):
    """Elipse no chão: encolhe e clareia quando ele sai do chão."""
    k = clamp(1 - altura_pulo / (s * .45), .35, 1)
    ctx.save(); ctx.translate(x, y + s * .012); ctx.scale(1, .16)
    ctx.arc(0, 0, s * .30 * k, 0, 2 * math.pi); ctx.restore()
    set_cor(ctx, (0, 0, 0, .34 * k)); ctx.fill()


def _linha(ctx, pts, lw, c=None):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    preencher(ctx, None, lw=lw, stroke=cor(c) if isinstance(c, str) else (c or CONTORNO))


def _olhos(ctx, x, y, s, expressao, t, olhar):
    """Olhos de tinta no papel: grandes, com brilho e pupila que mira."""
    piscar = (t % 2.9) < 0.11 and expressao in ('neutro', 'veredito', 'aposta', 'vitoria')
    padrao = {'duvida': (-.4, -.8), 'susto': (.9, -.2), 'espanto': (.6, -.3),
              'ironia': (-.7, .1)}.get(expressao, (0, 0))
    ox, oy = olhar if olhar is not None else padrao
    for lado in (-1, 1):
        ex = x + lado * .115 * s
        if expressao == 'vitoria':     # olhos felizes fechados (^^), em tinta
            ctx.arc(ex, y + .012 * s, .058 * s, math.pi * 1.08, math.pi * 1.92)
            preencher(ctx, None, lw=s * .03, stroke=cor(CORES['tinta']))
            continue
        if piscar:
            _linha(ctx, [(ex - .055 * s, y), (ex + .055 * s, y)], s * .024,
                   CORES['tinta'])
            continue
        r = .062 * s * {'susto': 1.45, 'espanto': 1.25}.get(expressao, 1)
        ctx.arc(ex, y, r, 0, 2 * math.pi)
        preencher(ctx, 'branco', lw=s * .017, stroke=cor(CORES['tinta']))
        px = ex + ox * r * .42 + .006 * s * math.sin(t * 1.6 + lado)
        py = y + oy * r * .42
        ctx.arc(px, py, r * .48, 0, 2 * math.pi)
        set_cor(ctx, CORES['tinta']); ctx.fill()
        ctx.arc(px - r * .16, py - r * .18, r * .16, 0, 2 * math.pi)
        set_cor(ctx, (1, 1, 1, .95)); ctx.fill()          # brilho: olho vivo
        if expressao == 'ironia':      # pálpebra de papel: metade do olho
            ctx.save(); ctx.arc(ex, y, r, 0, 2 * math.pi); ctx.clip()
            ctx.rectangle(ex - r, y - r, 2 * r, r * .92)
            preencher(ctx, CORES['papel'], lw=0)
            ctx.restore()
            _linha(ctx, [(ex - r, y - r * .08), (ex + r, y - r * .08)],
                   s * .018, CORES['tinta'])


def _sobrancelhas(ctx, x, y, s, expressao):
    # (altura esq., altura dir., inclinação p/ centro) em frações de s
    cfg = {
        'neutro': (-.004, -.004, 0),
        'espanto': (-.04, -.04, -.02),
        'susto': (-.052, -.052, -.03),
        'ironia': (-.042, .012, 0),         # uma erguida, outra baixa
        'veredito': (.016, .016, .045),     # franzidas: convicção
        'aposta': (-.036, -.01, 0),
        'vitoria': (-.03, -.03, -.015),
        'duvida': (-.042, .006, .028),      # uma sobe, outra franze
    }[expressao]
    for lado, dy in ((-1, cfg[0]), (1, cfg[1])):
        ex = x + lado * .115 * s
        incl = -lado * cfg[2] * s
        _linha(ctx, [(ex - .06 * s, y + dy * s - incl),
                     (ex + .06 * s, y + dy * s + incl)],
               s * .032, CORES['tinta'])


def _boca(ctx, x, y, s, expressao, t, falando):
    """Boca de tinta no papel; falando, abre/fecha com a fala."""
    tinta = cor(CORES['tinta'])
    if falando:
        a = .02 + .045 * abs(math.sin(t * 11)) * (0.6 + 0.4 * math.sin(t * 3.7))
        ctx.save(); ctx.translate(x, y); ctx.scale(1, a / .04)
        ctx.arc(0, 0, .052 * s, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, '#7A1E3A', lw=s * .018, stroke=tinta)
        ctx.save(); ctx.translate(x, y + a * s * .5); ctx.scale(1, .45)
        ctx.arc(0, 0, .034 * s, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, '#FF7A9E', lw=0)             # língua
        return
    if expressao in ('susto', 'espanto'):  # "O" de tinta (maior no susto)
        r = .052 * s if expressao == 'susto' else .042 * s
        ctx.save(); ctx.translate(x, y + .01 * s); ctx.scale(.9, 1.35)
        ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, '#7A1E3A', lw=s * .02, stroke=tinta)
    elif expressao == 'ironia':        # sorriso de canto
        ctx.move_to(x - .085 * s, y + .015 * s)
        ctx.curve_to(x - .01 * s, y + .04 * s, x + .04 * s, y + .005 * s,
                     x + .098 * s, y - .035 * s)
        preencher(ctx, None, lw=s * .026, stroke=tinta)
    elif expressao == 'veredito':      # boca firme, reta
        _linha(ctx, [(x - .072 * s, y + .01 * s), (x + .072 * s, y + .01 * s)],
               s * .028, CORES['tinta'])
    elif expressao == 'duvida':        # boca torta de quem não sabe
        pts = [(x - .068 * s + i * .034 * s, y + (.02 if i % 2 else 0) * s)
               for i in range(5)]
        _linha(ctx, pts, s * .024, CORES['tinta'])
    elif expressao in ('aposta', 'vitoria'):   # sorriso aberto com dentes
        ctx.arc(x, y - .02 * s, .085 * s, math.pi * .08, math.pi * .92)
        ctx.close_path(); preencher(ctx, '#7A1E3A', lw=s * .02, stroke=tinta)
        ctx.save()
        ctx.arc(x, y - .02 * s, .085 * s, math.pi * .08, math.pi * .92)
        ctx.close_path(); ctx.clip()
        ctx.rectangle(x - .085 * s, y - .02 * s, .17 * s, .03 * s)
        preencher(ctx, 'branco', lw=0)
        ctx.restore()
    else:                              # neutro: sorriso leve de tinta
        ctx.arc(x, y - .03 * s, .076 * s, math.pi * .18, math.pi * .82)
        preencher(ctx, None, lw=s * .026, stroke=tinta)


def _braco(ctx, ombro, cotovelo, mao, s):
    """Braço em dois segmentos com contorno: manga vermelha + luva branca."""
    for a, b in ((ombro, cotovelo), (cotovelo, mao)):
        ctx.move_to(*a); ctx.line_to(*b)
        preencher(ctx, None, lw=s * .087)
    ctx.move_to(*ombro); ctx.line_to(*cotovelo)
    preencher(ctx, None, lw=s * .055, stroke=cor(CORES['corpo']))
    ctx.move_to(*cotovelo); ctx.line_to(*mao)
    preencher(ctx, None, lw=s * .046, stroke=cor(CORES['corpo']))
    ctx.arc(mao[0], mao[1], .05 * s, 0, 2 * math.pi)
    preencher(ctx, CORES['luva'], lw=s * .017)


def _carimbo(ctx, x, y, s, t, expressao):
    """Carimbo na mão esquerda; bate no veredito/vitória."""
    bate = .05 * s * abs(math.sin(t * 7)) if expressao in ('veredito', 'vitoria') else 0
    ctx.save(); ctx.translate(x, y - bate); ctx.rotate(-.3)
    ret_arredondado(ctx, -.055 * s, -.02 * s, .11 * s, .045 * s, .015 * s)
    preencher(ctx, '#5A4632', lw=s * .015)
    _linha(ctx, [(0, -.02 * s), (0, -.075 * s)], s * .04, '#5A4632')
    ctx.arc(0, -.085 * s, .032 * s, 0, 2 * math.pi)
    preencher(ctx, CORES['corpo'], lw=s * .013)
    ctx.restore()


# Poses por expressão: (cotovelo esq., mão esq. [carimbo],
# cotovelo dir., mão dir.) em frações de s, origem nos pés.
_POSES = {
    'neutro':   ((-0.30, -0.44), (-0.34, -0.24), (0.30, -0.44), (0.34, -0.26)),
    'espanto':  ((-0.36, -0.60), (-0.40, -0.86), (0.36, -0.60), (0.42, -0.84)),
    'susto':    ((-0.38, -0.64), (-0.42, -0.94), (0.38, -0.62), (0.44, -0.90)),
    'ironia':   ((-0.28, -0.40), (-0.06, -0.36), (0.28, -0.40), (0.10, -0.38)),
    'veredito': ((-0.34, -0.62), (-0.30, -0.90), (0.34, -0.60), (0.36, -0.88)),
    'aposta':   ((-0.34, -0.52), (-0.44, -0.34), (0.34, -0.52), (0.48, -0.36)),
    'vitoria':  ((-0.36, -0.66), (-0.34, -0.96), (0.36, -0.64), (0.38, -0.94)),
    'duvida':   ((-0.34, -0.58), (-0.24, -0.86), (0.32, -0.56), (0.30, -0.82)),
}


def _cabeca(ctx, s, t, expressao, falando, olhar, amassa):
    """Prancheta-cabeça: madeira, papel pautado, rosto de tinta, presilha,
    capacete minúsculo torto e lápis gigante. Origem nos pés (0,0)."""
    giro = {'duvida': .13, 'ironia': -.08, 'susto': -.06, 'espanto': -.04,
            'vitoria': .05}.get(expressao, 0) + .02 * math.sin(t * 1.8)
    if expressao == 'susto':           # tremida enquanto o papel amassa
        giro += .03 * math.sin(t * 30) * clamp(1.2 - t)
    ctx.save(); ctx.translate(0, -.52 * s); ctx.rotate(giro)
    # susto: o papel amassa — cabeça achata e alarga ao pousar
    ctx.scale(1 + .10 * amassa, 1 - .13 * amassa)
    ctx.translate(0, .52 * s)
    lw = max(5, s * .022)
    bx, by, bw, bh = 0, -.80 * s, .62 * s, .58 * s
    ret_arredondado(ctx, bx - bw / 2 + .014 * s, by - bh / 2 + .018 * s, bw, bh, .045 * s)
    preencher(ctx, (0, 0, 0, .25), lw=0)                    # sombra
    ret_arredondado(ctx, bx - bw / 2, by - bh / 2, bw, bh, .045 * s)
    preencher(ctx, CORES['prancheta'], lw=lw)
    # papel pautado
    px, py, pw, ph = bx - bw / 2 + .045 * s, by - bh / 2 + .06 * s, bw - .09 * s, bh - .10 * s
    ret_arredondado(ctx, px, py, pw, ph, .02 * s)
    preencher(ctx, CORES['papel'], lw=lw * .7)
    ctx.save(); ret_arredondado(ctx, px, py, pw, ph, .02 * s); ctx.clip()
    for i in range(6):                                      # pauta azul
        yy = by - bh / 2 + .13 * s + i * .075 * s
        _linha(ctx, [(px + .005 * s, yy), (px + pw - .005 * s, yy)], s * .007, '#B9D2F2')
    _linha(ctx, [(bx - bw / 2 + .10 * s, py), (bx - bw / 2 + .10 * s, py + ph)],
           s * .007, '#F2A9B8')                             # margem rosa
    if amassa > 0:                                          # vincos do amassado
        for i in range(5):
            _linha(ctx, [(bx - .22 * s + i * .1 * s, by - .2 * s),
                         (bx - .16 * s + i * .09 * s, by + .18 * s)],
                   s * .008, '#D8CBA8')
    ctx.restore()
    # presilha vermelha no topo = "cabelo"
    ret_arredondado(ctx, bx - .09 * s, by - bh / 2 - .035 * s, .18 * s, .085 * s, .03 * s)
    preencher(ctx, CORES['corpo'], lw=lw * .8)
    ctx.arc(bx, by - bh / 2 + .005 * s, .022 * s, 0, 2 * math.pi)
    preencher(ctx, '#B9BED1', lw=lw * .5)
    # capacete MINÚSCULO torto no canto (assinatura cômica), com atraso;
    # no susto descola da prancheta e volta com quique
    descola = s * .06 * math.sin(math.pi * clamp(t / .6)) \
        if expressao == 'susto' and t < .9 else 0
    ctx.save()
    ctx.translate(bx + bw / 2 - .06 * s, by - bh / 2 + .01 * s - descola)
    ctx.rotate(.38 + .06 * math.sin(t * 3 - .9) + (0.25 if descola else 0))
    ctx.new_path(); ctx.arc(0, 0, .105 * s, math.pi, 2 * math.pi); ctx.close_path()
    preencher(ctx, CORES['capacete'], lw=lw * .8)
    ret_arredondado(ctx, -.135 * s, -.014 * s, .27 * s, .03 * s, .015 * s)
    preencher(ctx, CORES['capacete'], lw=lw * .8)
    ctx.restore()
    # LÁPIS gigante atrás da "orelha" esquerda, balançando
    ctx.save(); ctx.translate(bx - bw / 2 + .02 * s, by - .05 * s)
    ctx.rotate(.5 + .04 * math.sin(t * 2.4))
    ctx.rectangle(-.028 * s, -.30 * s, .056 * s, .34 * s)
    preencher(ctx, '#FF8C42', lw=lw * .7)
    ctx.move_to(-.028 * s, -.30 * s); ctx.line_to(.028 * s, -.30 * s)
    ctx.line_to(0, -.40 * s); ctx.close_path()
    preencher(ctx, '#F5DEB3', lw=lw * .7)
    ctx.move_to(-.011 * s, -.365 * s); ctx.line_to(.011 * s, -.365 * s)
    ctx.line_to(0, -.40 * s); ctx.close_path()
    preencher(ctx, CONTORNO, lw=0)
    ctx.rectangle(-.028 * s, .02 * s, .056 * s, .035 * s)
    preencher(ctx, '#FF7A9E', lw=lw * .6)                   # borracha
    ctx.restore()
    # ROSTO DE TINTA no papel (olhos/boca enormes, desenhados)
    fy = by - .06 * s
    _sobrancelhas(ctx, bx, fy - .115 * s, s, expressao)
    _olhos(ctx, bx, fy - .02 * s, s, expressao, t, olhar)
    _boca(ctx, bx, fy + .115 * s, s, expressao, t, falando)
    for lado in (-1, 1):                                    # bochecha de tinta
        ctx.arc(bx + lado * .19 * s, fy + .07 * s, .04 * s, 0, 2 * math.pi)
        preencher(ctx, (1, .45, .45, .35), lw=0)
    # conteúdo do papel conforme a expressão (embaixo do rosto)
    if expressao == 'veredito':
        # o carimbo bateu na TESTA do papel: marca com check + anéis
        k = clamp((t - .2) / .25)
        if k > 0:
            ctx.save(); ctx.translate(bx + .18 * s, by - .20 * s); ctx.rotate(-.18)
            esc = 1 + .6 * (1 - k)                          # pousa grande, assenta
            ctx.scale(esc, esc)
            ret_arredondado(ctx, -.07 * s, -.042 * s, .14 * s, .085 * s, .018 * s)
            preencher(ctx, None, lw=s * .02,
                      stroke=(*cor(CORES['acento_verde']), .35 + .65 * k))
            _linha(ctx, [(-.038 * s, 0), (-.01 * s, .026 * s), (.042 * s, -.03 * s)],
                   s * .026, CORES['acento_verde'])
            ctx.restore()
            if t < .9:                                      # anéis de impacto
                for i in range(2):
                    q = clamp((t - .2 - i * .15) / .5)
                    if 0 < q < 1:
                        ctx.arc(bx + .18 * s, by - .20 * s, (.09 + .15 * q) * s,
                                0, 2 * math.pi)
                        preencher(ctx, None, lw=s * .012,
                                  stroke=(*cor(CORES['acento_verde']), .6 * (1 - q)))
        _check_papel(ctx, bx, by, s, t)
    elif expressao in ('vitoria',):
        _check_papel(ctx, bx, by, s, t)
    elif expressao in ('susto', 'espanto'):
        texto(ctx, '!', bx + .16 * s, by + .19 * s, .15 * s, CORES['corpo'],
              contorno=s * .025)
    elif expressao in ('aposta', 'duvida'):
        texto(ctx, '?', bx + .16 * s, by + .19 * s, .15 * s, CORES['tinta'],
              contorno=s * .025)
    elif expressao == 'ironia':
        texto(ctx, '≠', bx + .16 * s, by + .19 * s, .16 * s, CORES['corpo'],
              contorno=s * .025)
    else:                                                   # conta anotada, desenhando
        for i in range(3):
            yy = by + .13 * s + i * .065 * s
            fim = (.16 - .03 * (i % 3)) * s * clamp((t - i * .18) / .3)
            if fim > .01 * s:
                _linha(ctx, [(bx - .02 * s, yy), (bx - .02 * s + fim, yy)],
                       s * .02, '#59617F')
    ctx.restore()


def _check_papel(ctx, bx, by, s, t):
    """Check verde desenhando embaixo do rosto (veredito/vitória)."""
    k = clamp(t / .45)
    ctx.save(); ctx.translate(bx + .13 * s, by + .19 * s); ctx.rotate(-.18)
    ctx.move_to(-.07 * s, 0); ctx.line_to(-.02 * s, .06 * s)
    if k > .45:
        q = clamp((k - .45) / .55)
        ctx.line_to(-.02 * s + .11 * s * q, .06 * s - .14 * s * q)
    preencher(ctx, None, lw=s * .04, stroke=cor(CORES['acento_verde']))
    ctx.restore()


def mascote(ctx, x, y, s, t, expressao='neutro', vira=1, entrada=True,
            falando=False, olhar=None):
    """Desenha o Capitão Prancheta Viva. (x, y) = pés; s = altura em px.

    ``expressao`` ∈ ``EXPRESSOES``; ``vira`` espelha; ``entrada`` liga o
    pop de entrada; ``falando`` anima a boca de tinta; ``olhar`` =
    (ox, oy) em -1..1 para a pupila mirar o objeto da cena (None =
    padrão da expressão). Movimento contínuo sempre: respiração,
    piscar, balanço da prancheta/lápis/capacete e micro-gestos — o
    quadro nunca congela nele.
    """
    if expressao not in EXPRESSOES:
        raise ValueError(f'expressão desconhecida: {expressao!r} (use {EXPRESSOES})')
    k = pop(t, .4) if entrada else 1.0

    # --- física do corpo: pulo, squash, respiração -------------------
    pulo = 0.0
    if expressao == 'susto':                    # salto inicial + tremida
        pulo = s * .16 * math.sin(math.pi * clamp(t / .55)) if t < .55 else 0
        pulo += s * .006 * math.sin(t * 34) * clamp(1.4 - t)
    elif expressao == 'espanto':
        pulo = s * .07 * math.sin(math.pi * clamp(t / .45)) if t < .45 else 0
    elif expressao == 'vitoria':                # pulinhos de comemoração
        pulo = s * .085 * abs(math.sin(t * 5.2))
    elif expressao == 'aposta':
        pulo = s * .018 * abs(math.sin(t * 3.6))
    # papel amassando: cresce no pouso do susto e relaxa devagar
    amassa = clamp((t - .45) / .2) * clamp(1.6 - t) if expressao == 'susto' else 0.0
    respiro = math.sin(t * 2.6) * .008
    squash_y = 1 + respiro
    if expressao == 'vitoria':
        squash_y += .05 * math.sin(t * 10.4)
    bob = math.sin(t * 3.4) * s * .007 - pulo
    inclina = .014 * math.sin(t * 1.7)
    if expressao == 'duvida':                   # balança pensando
        inclina += .04 * math.sin(t * 2.3)
    elif expressao == 'ironia':
        inclina += .02 * math.sin(t * 1.3)

    _sombra(ctx, x, y, s * k, pulo)
    ctx.save(); ctx.translate(x, y + bob)
    ctx.scale(vira * k / math.sqrt(squash_y), k * squash_y); ctx.rotate(inclina)
    lw = max(5, s * .022)

    # --- perninhas + botas amarelas gigantes --------------------------
    abertura = .16 if expressao in ('susto', 'espanto', 'vitoria') else \
        .14 if expressao in ('aposta', 'veredito') else .12
    for lado in (-1, 1):
        fx = lado * abertura
        fy = -.03 if expressao in ('susto', 'vitoria') and lado > 0 else 0
        _linha(ctx, [(lado * .07 * s, -.34 * s), (lado * .10 * s, -.18 * s),
                     (fx * s, (fy - .07) * s)], s * .08)
        _linha(ctx, [(lado * .07 * s, -.34 * s), (lado * .10 * s, -.18 * s),
                     (fx * s, (fy - .07) * s)], s * .055, CORES['calca'])
        ret_arredondado(ctx, fx * s - .06 * s, (fy - .085) * s, .20 * s, .085 * s, .035 * s)
        preencher(ctx, CORES['bota'], lw=lw * .85)
        ctx.rectangle(fx * s - .06 * s, (fy - .028) * s, .20 * s, .028 * s)
        preencher(ctx, CONTORNO, lw=0)          # sola

    # --- corpinhos: macacão vermelho curto ----------------------------
    ret_arredondado(ctx, -.15 * s, -.52 * s, .30 * s, .22 * s, .07 * s)
    preencher(ctx, CORES['corpo'], lw=lw)
    ctx.rectangle(-.15 * s, -.38 * s, .30 * s, .04 * s)
    preencher(ctx, CORES['bota'], lw=0)         # faixa amarela
    ctx.arc(0, -.45 * s, .02 * s, 0, 2 * math.pi)
    preencher(ctx, 'branco', lw=0)              # botão

    # --- braços: gesto da expressão (esq. segura o carimbo) -----------
    cot_e, mao_e, cot_d, mao_d = _POSES[expressao]
    mao_e, mao_d = list(mao_e), list(mao_d)
    if expressao == 'aposta':                   # palma/carimbo balançando p/ quem vê
        mao_e[1] += .025 * math.sin(t * 6)
        mao_d[1] += .025 * math.sin(t * 6 + 1)
    elif expressao == 'duvida':                 # coçando o topo da prancheta
        mao_e[0] += .03 * math.sin(t * 9)
        mao_e[1] += .018 * math.cos(t * 9)
    elif expressao == 'vitoria':                # braços vibrando no alto
        mao_e[0] += .03 * math.sin(t * 10.4)
        mao_d[0] += .03 * math.cos(t * 10.4)
    elif expressao == 'veredito':               # carimbo sobe e firma p/ bater
        mao_e[1] -= .03 * clamp(t / .3)
    _braco(ctx, (-.14 * s, -.47 * s), (cot_e[0] * s, cot_e[1] * s),
           (mao_e[0] * s, mao_e[1] * s), s)
    _carimbo(ctx, mao_e[0] * s, mao_e[1] * s, s, t, expressao)
    if expressao == 'aposta':                   # linhas de atenção na palma
        for a in (-.7, 0, .7):
            _linha(ctx, [((mao_d[0] + .07) * s, (mao_d[1] + a * .05) * s),
                         ((mao_d[0] + .13) * s, (mao_d[1] + a * .085) * s)],
                   s * .02, CORES['bota'])

    # --- prancheta-cabeça ---------------------------------------------
    _cabeca(ctx, s, t, expressao, falando, olhar, amassa)

    # braço direito por cima da borda da prancheta (aponta/acena)
    _braco(ctx, (.14 * s, -.47 * s), (cot_d[0] * s, cot_d[1] * s),
           (mao_d[0] * s, mao_d[1] * s), s)

    # --- símbolos da reação flutuando ---------------------------------
    if expressao in ('susto', 'espanto'):       # gotas de suor voando
        for i, a in enumerate((-2.4, -1.9, -.7, -.2)):
            tt = (t * 1.4 + i * .27) % 1
            gx = math.cos(a) * (.30 + .16 * tt) * s
            gy = -1.02 * s + math.sin(a) * .16 * s + .22 * s * tt * tt
            ctx.save(); ctx.translate(gx, gy); ctx.scale(.7, 1.25)
            ctx.arc(0, 0, .026 * s * (1 - tt * .4), 0, 2 * math.pi); ctx.restore()
            preencher(ctx, (0.24, 0.78, 1, .9 * (1 - tt)), lw=0)
    elif expressao == 'vitoria':                # estrelas/confete ao redor
        for i in range(7):
            a = i * 2.4 + t * 1.8
            gx, gy = math.cos(a) * .46 * s, -.82 * s + math.sin(a) * .36 * s
            r = .03 * s * (0.7 + 0.5 * math.sin(t * 7 + i * 2))
            _linha(ctx, [(gx - r, gy), (gx + r, gy)], s * .016,
                   ['#FFD23F', '#7BE35A', '#FF5D8F'][i % 3])
            _linha(ctx, [(gx, gy - r), (gx, gy + r)], s * .016,
                   ['#FFD23F', '#7BE35A', '#FF5D8F'][i % 3])
    elif expressao == 'duvida':                 # "?" flutuando e girando
        qx = -.40 * s + .02 * s * math.sin(t * 2.3)
        qy = -1.12 * s + .025 * s * math.sin(t * 3.1)
        ctx.save(); ctx.translate(qx, qy); ctx.rotate(.18 * math.sin(t * 2.3))
        texto(ctx, '?', 0, 0, .17 * s, CORES['bota'], contorno=s * .03)
        ctx.restore()
    ctx.restore()
