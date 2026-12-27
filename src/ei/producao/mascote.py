"""Mascote do canal (Carisma, item 1) — personagem-assinatura opt-in.

Decisão, pesquisa e regras de uso em ``docs/CARISMA_1_PERSONAGEM.md``.
Nome "Capitão Prancheta", escolhido pelo titular em 27/12/2026 entre as
opções em ``OPCOES_NOME`` (provisório era "Zé Prumo"); o código não
depende do nome.

Contrato, no mesmo espírito de ``componentes.py``:
- opt-in por roteiro/cena: nenhum episódio existente importa este módulo,
  e ``estoque.versao()`` só o inclui no hash de quem o usa — vídeo
  homologado e hash de estoque não mudam;
- não substitui o ``componentes.personagem()`` genérico nem os 14
  componentes existentes;
- silhueta simples e consistente: capacete amarelo grande (item-assinatura),
  prancheta na mão, camisa azul; acentos verde/vermelho mínimos (paleta da
  bandeira de Pernambuco). Sem chapéu de cangaceiro nem fantasia regional;
- posição consistente sugerida em ``POSICAO_PADRAO``; nunca cobre conta,
  fonte ou legenda — quem chama posiciona fora da área do conteúdo;
- expressões fechadas em ``EXPRESSOES``; ironia é sobre a intuição errada,
  nunca sobre pessoa, região ou sotaque (regra editorial no documento).
"""
import math

from .desenho import CONTORNO, clamp, cor, pop, preencher, ret_arredondado, set_cor

NOME = 'Capitão Prancheta'
OPCOES_NOME = ('Zé Prumo', 'Capitão Prancheta', 'Mestre Arco')
EXPRESSOES = ('neutro', 'espanto', 'ironia', 'veredito', 'aposta')

# Paleta da bandeira de Pernambuco (docs/CARISMA_1_PERSONAGEM.md).
CORES = {
    'capacete': '#FFB511',   # amarelo: item-assinatura
    'camisa': '#3155A4',     # azul
    'acento_verde': '#00AD4A',
    'acento_vermelho': '#C34342',
    'pele': '#FFC59E',
    'calca': '#2A2450',
    'prancheta': '#5A4632',
    'papel': '#FFFFFF',
}

# (x, y dos pés, altura) sugeridos em 1080×1920: canto inferior esquerdo,
# fora da legenda (~1340) e da área central de conta/fonte.
POSICAO_PADRAO = (215, 1180, 430)


def _olhos(ctx, x, y, s, expressao, t):
    piscar = (t % 3.1) < 0.12 and expressao in ('neutro', 'veredito')
    for lado in (-1, 1):
        ex = x + lado * .085 * s
        if piscar:
            ctx.move_to(ex - .04 * s, y); ctx.line_to(ex + .04 * s, y)
            preencher(ctx, None, lw=s * .02)
            continue
        r = .045 * s * (1.45 if expressao == 'espanto' else 1)
        ctx.arc(ex, y, r, 0, 2 * math.pi); preencher(ctx, 'branco', lw=s * .016)
        olhar = {'aposta': .02, 'ironia': -.015}.get(expressao, 0) * s
        ctx.arc(ex + olhar, y + .006 * s, r * .48, 0, 2 * math.pi)
        set_cor(ctx, CONTORNO); ctx.fill()
        if expressao == 'ironia':      # pálpebra caída: metade do olho
            ctx.save(); ctx.arc(ex, y, r, 0, 2 * math.pi); ctx.clip()
            ctx.rectangle(ex - r, y - r, 2 * r, r * .95)
            preencher(ctx, CORES['pele'], lw=0)
            ctx.restore()
            ctx.move_to(ex - r, y - r * .05); ctx.line_to(ex + r, y - r * .05)
            preencher(ctx, None, lw=s * .016)


def _sobrancelhas(ctx, x, y, s, expressao):
    # (altura esq., altura dir., inclinação) em frações de s
    cfg = {
        'neutro': (0, 0, 0),
        'espanto': (-.022, -.022, 0),
        'ironia': (-.026, .014, 0),         # uma erguida, outra baixa
        'veredito': (.018, .018, .035),     # franzidas para o centro
        'aposta': (-.024, -.004, 0),
    }[expressao]
    for lado, dy in ((-1, cfg[0]), (1, cfg[1])):
        ex = x + lado * .085 * s
        incl = -lado * cfg[2] * s
        ctx.move_to(ex - .05 * s, y + dy * s - incl)
        ctx.line_to(ex + .05 * s, y + dy * s + incl)
        preencher(ctx, None, lw=s * .024)


def _boca(ctx, x, y, s, expressao, t):
    if expressao == 'espanto':
        ctx.save(); ctx.translate(x, y); ctx.scale(.8, 1.25)
        ctx.arc(0, 0, .038 * s, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, '#7A1E3A', lw=s * .018)
    elif expressao == 'ironia':        # sorriso de canto
        ctx.move_to(x - .06 * s, y + .012 * s)
        ctx.curve_to(x - .01 * s, y + .03 * s, x + .045 * s, y + .005 * s,
                     x + .075 * s, y - .028 * s)
        preencher(ctx, None, lw=s * .022)
    elif expressao == 'veredito':      # boca firme, reta
        ctx.move_to(x - .055 * s, y + .01 * s); ctx.line_to(x + .055 * s, y + .01 * s)
        preencher(ctx, None, lw=s * .024)
    elif expressao == 'aposta':        # sorriso aberto
        ctx.arc(x, y - .02 * s, .062 * s, math.pi * .12, math.pi * .88)
        ctx.close_path(); preencher(ctx, '#7A1E3A', lw=s * .018)
    else:                              # neutro: sorriso leve
        ctx.arc(x, y - .03 * s, .058 * s, math.pi * .2, math.pi * .8)
        preencher(ctx, None, lw=s * .022)


def _prancheta(ctx, x, y, s, expressao, t):
    """Prancheta inclinada com papel, presilha vermelha e linhas/check verde."""
    giro = -.1 + .03 * math.sin(t * 2.2)
    if expressao == 'veredito':
        giro = -.16
    ctx.save(); ctx.translate(x, y); ctx.rotate(giro)
    w, h = .30 * s, .40 * s
    ret_arredondado(ctx, -w / 2, -h / 2, w, h, .03 * s)
    preencher(ctx, CORES['prancheta'], lw=s * .02)
    ret_arredondado(ctx, -w / 2 + .028 * s, -h / 2 + .04 * s,
                    w - .056 * s, h - .075 * s, .015 * s)
    preencher(ctx, CORES['papel'], lw=s * .012)
    ret_arredondado(ctx, -.055 * s, -h / 2 - .018 * s, .11 * s, .055 * s, .02 * s)
    preencher(ctx, CORES['acento_vermelho'], lw=s * .016)
    if expressao == 'veredito':        # check verde grande: o veredito saiu
        k = clamp(t / .45)
        ctx.move_to(-.075 * s, .01 * s)
        ctx.line_to(-.02 * s, .075 * s)
        if k > .45:
            ctx.line_to(-.02 * s + .115 * s * clamp((k - .45) / .55),
                        .075 * s - .165 * s * clamp((k - .45) / .55))
        preencher(ctx, None, lw=s * .038, stroke=cor(CORES['acento_verde']))
    elif expressao == 'aposta':        # "?" da aposta, desenhado (sem fonte)
        ctx.arc(0, -.045 * s, .055 * s, math.pi * .95, math.pi * 2.05)
        preencher(ctx, None, lw=s * .03, stroke=cor(CORES['camisa']))
        ctx.move_to(.048 * s, -.01 * s); ctx.line_to(0, .045 * s)
        preencher(ctx, None, lw=s * .03, stroke=cor(CORES['camisa']))
        ctx.arc(0, .105 * s, .02 * s, 0, 2 * math.pi)
        preencher(ctx, CORES['camisa'], lw=0)
    else:                              # linhas da conta anotada
        for i in range(3):
            yy = -.09 * s + i * .085 * s
            ctx.move_to(-.085 * s, yy); ctx.line_to((.085 - .03 * i) * s, yy)
            preencher(ctx, None, lw=s * .02, stroke=(.35, .38, .5, .8))
    ctx.restore()


def mascote(ctx, x, y, s, t, expressao='neutro', vira=1, entrada=True):
    """Desenha o mascote. (x, y) = pés; s = altura total em px.

    ``expressao`` ∈ ``EXPRESSOES``; ``vira`` = 1 (prancheta à direita de
    quem vê) ou -1 (espelhado); ``entrada`` liga o pop de entrada em t.
    Movimento contínuo (respiração, piscar, prancheta balançando) para não
    congelar o quadro, como nos componentes da biblioteca.
    """
    if expressao not in EXPRESSOES:
        raise ValueError(f'expressão desconhecida: {expressao!r} (use {EXPRESSOES})')
    k = pop(t, .4) if entrada else 1.0
    bob = math.sin(t * 3.4) * s * .008
    inclina = {'espanto': -.045, 'ironia': .05}.get(expressao, 0) \
        + .012 * math.sin(t * 1.7)
    ctx.save(); ctx.translate(x, y + bob); ctx.scale(vira * k, k); ctx.rotate(inclina)
    lw = max(5, s * .02)

    # pernas e botas
    for lado in (-1, 1):
        ret_arredondado(ctx, lado * .085 * s - .05 * s, -.30 * s, .10 * s, .27 * s, .035 * s)
        preencher(ctx, CORES['calca'], lw=lw)
        ret_arredondado(ctx, lado * .085 * s - .062 * s, -.055 * s, .145 * s, .055 * s, .025 * s)
        preencher(ctx, CONTORNO, lw=lw * .8)

    # tronco: camisa azul com faixa verde mínima na barra
    ret_arredondado(ctx, -.185 * s, -.64 * s, .37 * s, .38 * s, .10 * s)
    preencher(ctx, CORES['camisa'], lw=lw)
    ctx.save(); ret_arredondado(ctx, -.185 * s, -.64 * s, .37 * s, .38 * s, .10 * s); ctx.clip()
    ctx.rectangle(-.185 * s, -.315 * s, .37 * s, .045 * s)
    preencher(ctx, CORES['acento_verde'], lw=0)
    ctx.restore()

    # braço esquerdo (de quem vê): gesto muda com a expressão
    ombro = (-.17 * s, -.57 * s)
    mao_esq = {
        'neutro': (-.30 * s, -.34 * s),
        'espanto': (-.33 * s, -.78 * s),    # mão na cabeça/capacete
        'ironia': (-.07 * s, -.40 * s),     # braço cruzado sobre o tronco
        'veredito': (-.30 * s, -.88 * s),   # dedo para cima: veredito
        'aposta': (-.36 * s, -.52 * s),     # palma aberta: "e aí, aposta?"
    }[expressao]
    ctx.move_to(*ombro); ctx.line_to(*mao_esq)
    preencher(ctx, None, lw=s * .085)
    ctx.move_to(*ombro); ctx.line_to(*mao_esq)
    preencher(ctx, None, lw=s * .055, stroke=cor(CORES['camisa']))
    ctx.arc(mao_esq[0], mao_esq[1], .042 * s, 0, 2 * math.pi)
    preencher(ctx, CORES['pele'], lw=lw * .8)
    if expressao == 'veredito':
        ctx.move_to(mao_esq[0], mao_esq[1] - .03 * s)
        ctx.line_to(mao_esq[0], mao_esq[1] - .115 * s)
        preencher(ctx, None, lw=s * .03, stroke=cor(CORES['pele']))

    # cabeça
    hy = -.80 * s
    ctx.arc(0, hy, .185 * s, 0, 2 * math.pi)
    preencher(ctx, CORES['pele'], lw=lw)
    for lado in (-1, 1):               # orelhas
        ctx.arc(lado * .185 * s, hy + .01 * s, .035 * s, 0, 2 * math.pi)
        preencher(ctx, CORES['pele'], lw=lw * .8)
    _sobrancelhas(ctx, 0, hy - .062 * s, s, expressao)
    _olhos(ctx, 0, hy + .005 * s, s, expressao, t)
    ctx.arc(0, hy + .06 * s, .02 * s, math.pi * .1, math.pi * .9)   # nariz
    preencher(ctx, None, lw=s * .016)
    _boca(ctx, 0, hy + .105 * s, s, expressao, t)

    # capacete amarelo GRANDE (assinatura): cúpula + aba larga + listra verde
    # (aba acima das sobrancelhas: expressão precisa ler em 1 segundo)
    ctx.new_path()
    ctx.arc(0, hy - .105 * s, .225 * s, math.pi, 2 * math.pi)
    ctx.close_path(); preencher(ctx, CORES['capacete'], lw=lw)
    ctx.save()
    ctx.new_path(); ctx.arc(0, hy - .105 * s, .225 * s, math.pi, 2 * math.pi)
    ctx.close_path(); ctx.clip()
    ctx.rectangle(-.035 * s, hy - .34 * s, .07 * s, .24 * s)
    preencher(ctx, CORES['acento_verde'], lw=0)
    ctx.restore()
    ret_arredondado(ctx, -.285 * s, hy - .14 * s, .57 * s, .055 * s, .027 * s)
    preencher(ctx, CORES['capacete'], lw=lw)

    # braço direito segurando a prancheta (item-assinatura nº 2)
    px, py = .335 * s, -.47 * s + .012 * s * math.sin(t * 2.2)
    ctx.move_to(.17 * s, -.57 * s); ctx.line_to(px - .06 * s, py + .1 * s)
    preencher(ctx, None, lw=s * .085)
    ctx.move_to(.17 * s, -.57 * s); ctx.line_to(px - .06 * s, py + .1 * s)
    preencher(ctx, None, lw=s * .055, stroke=cor(CORES['camisa']))
    _prancheta(ctx, px, py, s, expressao, t)
    ctx.arc(px - .13 * s, py + .13 * s, .042 * s, 0, 2 * math.pi)   # mão na borda
    preencher(ctx, CORES['pele'], lw=lw * .8)
    ctx.restore()
