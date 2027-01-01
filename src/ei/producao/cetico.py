"""Seu Achismo — o cético recorrente do canal (mini-série do prédio).

Função dramática (docs/CETICO_SEU_ACHISMO.md): ele DUVIDA da conta,
APOSTA o número da intuição (errado), TRAVA pedindo prova ("peraí")
e, quando a conta fecha, se converte — e já pede a próxima, que é o
motor do cliffhanger entre partes. A vítima da gag é a intuição
dele, nunca uma pessoa real: ele é o vizinho que todo prédio tem.

Silhueta própria, inconfundível em preto e oposta à do Capitão
Prancheta Viva: o Capitão é largo e retangular (prancheta-cabeça,
corpo curto, botas gigantes); o Seu Achismo é ALTO e FINO — chapéu-
coco (domo + aba), nariz comprido e pontudo, cabeça oval alongada,
terno comprido em triângulo até os joelhos, pernas finas e sapato
pontudo comprido. Em silhueta preta lê-se chapéu-coco + nariz +
triângulo; nenhum dos três existe no Capitão.

Expressões mínimas (cada uma com pose própria dos braços):
- ``duvida``: braços cruzados, cabeça inclinada, uma sobrancelha
  erguida atrás dos óculos redondos;
- ``aposta``: dedo levantado, queixo alto, peito estufado — é o
  número da intuição saindo;
- ``trava``: pés plantados e abertos, braços cruzados firmes,
  tremidinha de quem segura a porta: "peraí, prova";
- ``espanto``: chapéu pula da cabeça, olhos arregalados, braços
  abertos, bigode em pé;
- ``convertido``: chapéu na mão, polegar levantado, sorriso — perdeu
  a aposta e gostou.

API espelha a do mascote: ``cetico(ctx, x, y, s, t, expressao,
vira, entrada)`` com (x, y) = pés e s = altura em px (600–780 em
cena; abaixo de ~450 a expressão não lê). ``silhueta=True`` desenha
tudo em tinta preta — é o teste de reconhecimento sem cor nem
etiqueta. Módulo opt-in no hash do estoque (OPCIONAIS): só entra na
versão de quem o importa.
"""
import math

from .desenho import CONTORNO, clamp, cor, pop, preencher, ret_arredondado, set_cor, texto

NOME = 'Seu Achismo'
EXPRESSOES = ('duvida', 'aposta', 'trava', 'espanto', 'convertido')

CORES = {
    'chapeu': '#3A2E4F',     # coco roxo-tinta
    'fita': '#B3371F',       # fita do chapéu, cor da aposta errada
    'pele': '#F2C49B',
    'terno': '#31555E',      # verde-petróleo fechado
    'terno_e': '#223E45',
    'camisa': '#FFF6E0',
    'gravata': '#B3371F',
    'calca': '#2A2438',
    'sapato': '#171233',
    'bigode': '#5A4A3A',
    'oculos': '#171233',
}


def _linha(ctx, pts, lw, c=None):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    preencher(ctx, None, lw=lw, stroke=cor(c) if isinstance(c, str) else (c or CONTORNO))  # c pode ser tupla (silhueta)


def cetico(ctx, x, y, s, t, expressao='duvida', vira=1, entrada=True,
           silhueta=False):
    """Desenha o Seu Achismo. (x, y) = pés; s = altura em px.

    ``vira`` espelha (o nariz aponta para onde ele olha); ``entrada``
    liga o pop; ``silhueta`` pinta tudo de tinta (teste em preto).
    Movimento contínuo: respiração, balanço do chapéu, bigode que
    treme na dúvida e tremidinha de trava — o quadro não congela.
    """
    if expressao not in EXPRESSOES:
        raise ValueError(f'expressão desconhecida: {expressao!r} (use {EXPRESSOES})')
    C = {k: CONTORNO for k in CORES} if silhueta else CORES
    k = pop(t, .4) if entrada else 1.0
    respiro = math.sin(t * 2.2) * .006
    bob = math.sin(t * 2.8) * s * .005
    if expressao == 'trava':            # plantado, tremendo de teimosia
        bob += s * .004 * math.sin(t * 26)
    inclina = {'duvida': .05 * math.sin(t * 1.9) - .03,
               'aposta': -.02, 'trava': .015 * math.sin(t * 13),
               'espanto': -.04, 'convertido': .02 * math.sin(t * 3.4)}[expressao]

    # sombra
    ctx.save(); ctx.translate(x, y + s * .012); ctx.scale(1, .16)
    ctx.arc(0, 0, s * .26 * k, 0, 2 * math.pi); ctx.restore()
    set_cor(ctx, (0, 0, 0, .30)); ctx.fill()

    ctx.save(); ctx.translate(x, y + bob)
    ctx.scale(vira * k, k * (1 + respiro)); ctx.rotate(inclina)
    lw = max(5, s * .02)

    # --- pernas finas + sapato pontudo comprido ----------------------
    abertura = .13 if expressao == 'trava' else .085
    for lado in (-1, 1):
        fx = lado * abertura * s
        _linha(ctx, [(lado * .045 * s, -.30 * s), (fx, -.06 * s)], s * .062)
        _linha(ctx, [(lado * .045 * s, -.30 * s), (fx, -.06 * s)], s * .04, C['calca'])
        # sapato: bico comprido apontando para fora (silhueta!)
        ctx.move_to(fx - .045 * s, 0)
        ctx.line_to(fx + .16 * s, 0)
        ctx.curve_to(fx + .17 * s, -.035 * s, fx + .05 * s, -.055 * s,
                     fx - .01 * s, -.06 * s)
        ctx.line_to(fx - .045 * s, -.06 * s)
        ctx.close_path(); preencher(ctx, C['sapato'], lw=lw * .8)

    # --- terno comprido em triângulo (ombro estreito, barra larga) --
    ombro_y, barra_y = -.72 * s, -.28 * s
    ctx.move_to(-.105 * s, ombro_y)
    ctx.curve_to(-.13 * s, -.55 * s, -.17 * s, -.38 * s, -.185 * s, barra_y)
    ctx.line_to(.185 * s, barra_y)
    ctx.curve_to(.17 * s, -.38 * s, .13 * s, -.55 * s, .105 * s, ombro_y)
    ctx.curve_to(.05 * s, -.755 * s, -.05 * s, -.755 * s, -.105 * s, ombro_y)
    ctx.close_path(); preencher(ctx, C['terno'], lw=lw)
    # abertura do terno: camisa + gravata fina
    ctx.move_to(-.045 * s, -.735 * s); ctx.line_to(.045 * s, -.735 * s)
    ctx.line_to(0, -.52 * s); ctx.close_path()
    preencher(ctx, C['camisa'], lw=lw * .7)
    ctx.move_to(-.016 * s, -.73 * s); ctx.line_to(.016 * s, -.73 * s)
    ctx.line_to(.010 * s, -.56 * s); ctx.line_to(0, -.52 * s)
    ctx.line_to(-.010 * s, -.56 * s); ctx.close_path()
    preencher(ctx, C['gravata'], lw=lw * .5)
    # botões e bolso com lenço (detalhe de vizinho arrumado)
    for by in (-.46, -.38):
        ctx.arc(0, by * s, .013 * s, 0, 2 * math.pi)
        preencher(ctx, C['fita'], lw=0)
    ctx.move_to(.085 * s, -.60 * s); ctx.line_to(.135 * s, -.60 * s)
    ctx.line_to(.11 * s, -.645 * s); ctx.close_path()
    preencher(ctx, C['camisa'], lw=lw * .5)

    # --- braços: pose da expressão ------------------------------------
    def braco(ombro, cotovelo, mao):
        _linha(ctx, [ombro, cotovelo, mao], s * .058)
        _linha(ctx, [ombro, cotovelo, mao], s * .038, C['terno_e'])
        ctx.arc(mao[0], mao[1], .032 * s, 0, 2 * math.pi)
        preencher(ctx, C['pele'], lw=lw * .7)

    omb_e, omb_d = (-.10 * s, -.70 * s), (.10 * s, -.70 * s)
    if expressao in ('duvida', 'trava'):        # braços cruzados
        aperto = .012 * s * math.sin(t * 5) if expressao == 'trava' else 0
        braco(omb_e, (-.17 * s, -.55 * s), (.10 * s, -.50 * s - aperto))
        braco(omb_d, (.17 * s, -.55 * s), (-.10 * s, -.57 * s + aperto))
    elif expressao == 'aposta':                 # dedo levantado
        braco(omb_e, (-.16 * s, -.56 * s), (-.06 * s, -.44 * s))
        mao = (.20 * s, -.92 * s + .01 * s * math.sin(t * 6))
        braco(omb_d, (.19 * s, -.74 * s), mao)
        _linha(ctx, [mao, (mao[0] + .012 * s, mao[1] - .085 * s)], s * .026, C['pele'])
        for a in (-.8, -.25, .3):               # linhas de atenção no dedo
            _linha(ctx, [(mao[0] + .05 * s, mao[1] - .07 * s + a * .04 * s),
                         (mao[0] + .11 * s, mao[1] - .09 * s + a * .07 * s)],
                   s * .014, C['fita'])
    elif expressao == 'espanto':                # braços abertos
        trem = .012 * s * math.sin(t * 18)
        braco(omb_e, (-.24 * s, -.66 * s), (-.30 * s, -.84 * s + trem))
        braco(omb_d, (.24 * s, -.66 * s), (.30 * s, -.84 * s - trem))
    else:                                       # convertido: polegar
        braco(omb_e, (-.17 * s, -.55 * s), (-.20 * s, -.40 * s))
        mao = (.21 * s, -.78 * s + .012 * s * math.sin(t * 7))
        braco(omb_d, (.19 * s, -.62 * s), mao)
        _linha(ctx, [mao, (mao[0] - .01 * s, mao[1] - .07 * s)], s * .028, C['pele'])

    # --- cabeça oval alongada + nariz pontudo (silhueta!) -------------
    cab_y = -.86 * s
    ctx.save(); ctx.translate(0, cab_y); ctx.scale(.78, 1.0)
    ctx.arc(0, 0, .115 * s, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, C['pele'], lw=lw)
    # nariz comprido apontando para a frente (+x local)
    ctx.move_to(.055 * s, cab_y - .015 * s)
    ctx.line_to(.175 * s, cab_y + .028 * s)
    ctx.line_to(.06 * s, cab_y + .05 * s)
    ctx.close_path(); preencher(ctx, C['pele'], lw=lw * .8)
    # orelha
    ctx.arc(-.085 * s, cab_y + .01 * s, .028 * s, 0, 2 * math.pi)
    preencher(ctx, C['pele'], lw=lw * .7)

    # olhos atrás dos óculos redondos
    olho_y = cab_y - .02 * s
    for lado in (-1, 1):
        ex = lado * .042 * s
        ctx.arc(ex, olho_y, .040 * s, 0, 2 * math.pi)
        preencher(ctx, None, lw=s * .013, stroke=cor(C['oculos']) if isinstance(C['oculos'], str) else C['oculos'])
        if expressao == 'convertido':          # olhos felizes ^^
            ctx.arc(ex, olho_y + .008 * s, .024 * s, math.pi * 1.1, math.pi * 1.9)
            preencher(ctx, None, lw=s * .014, stroke=cor(C['oculos']) if isinstance(C['oculos'], str) else C['oculos'])
        else:
            r = .013 * s * (1.7 if expressao == 'espanto' else 1)
            olhar_x = .012 * s if expressao in ('duvida', 'trava') else 0
            ctx.arc(ex + olhar_x, olho_y, r, 0, 2 * math.pi)
            set_cor(ctx, C['oculos']); ctx.fill()
    _linha(ctx, [(-.002 * s, olho_y - .01 * s), (.002 * s, olho_y - .01 * s)],
           s * .012, C['oculos'])               # ponte dos óculos
    # sobrancelhas: uma erguida na dúvida, as duas no espanto
    sob = {'duvida': (-.055, -.085), 'aposta': (-.075, -.075),
           'trava': (-.038, -.038), 'espanto': (-.095, -.095),
           'convertido': (-.07, -.07)}[expressao]
    for lado, dy in zip((-1, 1), sob):
        ex = lado * .042 * s
        incl = .018 * s if expressao == 'trava' else 0
        _linha(ctx, [(ex - .032 * s, cab_y + dy * s + (incl if lado < 0 else 0)),
                     (ex + .032 * s, cab_y + dy * s + (incl if lado > 0 else 0))],
               s * .016, C['bigode'])
    # bigode fino caído (treme na dúvida, em pé no espanto)
    treme = .006 * s * math.sin(t * 9) if expressao == 'duvida' else 0
    sobe = -.03 * s if expressao == 'espanto' else .012 * s
    for lado in (-1, 1):
        ctx.move_to(lado * .008 * s, cab_y + .062 * s)
        ctx.curve_to(lado * .05 * s, cab_y + .05 * s + treme,
                     lado * .085 * s, cab_y + .062 * s + sobe + treme,
                     lado * .095 * s, cab_y + .085 * s + sobe)
        preencher(ctx, None, lw=s * .022, stroke=cor(C['bigode']) if isinstance(C['bigode'], str) else C['bigode'])
    # boca: linha torta / aberta / sorriso
    if expressao == 'espanto':
        ctx.save(); ctx.translate(.01 * s, cab_y + .105 * s); ctx.scale(.8, 1.15)
        ctx.arc(0, 0, .030 * s, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, C['fita'], lw=lw * .6)
    elif expressao == 'convertido':
        ctx.arc(.01 * s, cab_y + .085 * s, .038 * s, math.pi * .15, math.pi * .85)
        preencher(ctx, None, lw=s * .016, stroke=cor(C['oculos']) if isinstance(C['oculos'], str) else C['oculos'])
    else:
        torta = .014 * s if expressao in ('duvida', 'trava') else 0
        _linha(ctx, [(-.03 * s, cab_y + .105 * s + torta),
                     (.045 * s, cab_y + .105 * s - torta)], s * .015, C['oculos'])

    # --- chapéu-coco: domo + aba (pula no espanto; na mão se convertido)
    if expressao == 'convertido':
        hx, hy, giro = -.22 * s, -.36 * s, -.5   # segurado na mão esquerda
    else:
        pula = .10 * s * abs(math.sin(math.pi * clamp(t / .9))) if expressao == 'espanto' else 0
        hx, hy = -.01 * s, cab_y - .105 * s - pula
        giro = -.06 + .03 * math.sin(t * 2.4) + (.30 * math.sin(math.pi * clamp(t / .9)) if expressao == 'espanto' else 0)
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(giro)
    ctx.save(); ctx.scale(1, .22)               # aba elíptica
    ctx.arc(0, 0, .145 * s, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, C['chapeu'], lw=lw * .9)
    ctx.move_to(-.085 * s, 0)
    ctx.curve_to(-.085 * s, -.11 * s, -.04 * s, -.145 * s, 0, -.145 * s)
    ctx.curve_to(.04 * s, -.145 * s, .085 * s, -.11 * s, .085 * s, 0)
    ctx.close_path(); preencher(ctx, C['chapeu'], lw=lw * .9)
    ctx.rectangle(-.085 * s, -.038 * s, .17 * s, .034 * s)
    preencher(ctx, C['fita'], lw=0)             # fita vermelha da aposta
    ctx.restore()

    # símbolo da função flutuando
    if expressao == 'duvida':
        ctx.save(); ctx.translate(-.30 * s, -.98 * s + .02 * s * math.sin(t * 3))
        ctx.rotate(.16 * math.sin(t * 2.2))
        texto(ctx, '?', 0, 0, .15 * s, C['fita'], contorno=s * .026)
        ctx.restore()
    elif expressao == 'trava':                  # linhas de plantado
        for lado in (-1, 1):
            for i in range(3):
                _linha(ctx, [(lado * (.20 + i * .045) * s, -.05 * s),
                             (lado * (.20 + i * .045) * s, -.16 * s)],
                       s * .014, C['fita'])
    ctx.restore()
