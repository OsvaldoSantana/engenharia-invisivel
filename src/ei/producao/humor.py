"""Humor executado (Carisma, item 5) — reação visual ao payoff, opt-in.

Decisão, pesquisa e regras em ``docs/CARISMA_5_HUMOR.md``.

O humor aqui não é piada falada: é o personagem REAGINDO ao número do
payoff — pausa cômica antes, reação exagerada (squash/stretch, capacete
que gira/cai, prancheta que voa, olho arregalado, freeze) e, raramente,
callback a episódio anterior. A vítima da gag é sempre o personagem e a
própria intuição dele; nunca pessoa, região ou caso real (``sensivel``
proíbe o campo por inteiro, como no item 4).

Por que a validação mora aqui e não em ``roteiro.py``: ``roteiro.py``
entra no hash de ``estoque.versao()`` de TODOS os vídeos; editá-lo
mudaria a versão dos existentes (inclusive o pino do EI-006) — mesmo
motivo de ``opiniao.py``/``vulnerabilidade.py``. Este módulo é opt-in no
hash (só entra no de quem o importa; quem usa também depende de
``mascote.py`` e ``opiniao.py``) e os portões são ``scripts/check.py`` e
a suíte de testes.

Formato do campo (schema, opcional):
    "humor": {
      "reacao": "capacete_gira",       # catálogo fechado REACOES
      "cena_payoff": 7,                # cena do número/payoff
      "pausa_antes_ms": 450,           # 350..600 (interface item 7)
      "pausa_depois_ms": 600,          # 300..900 (hold da reação)
      "callback": {                    # opcional, raro
        "referencia": "ei-904-demo-vulnerabilidade-garrafa",
        "texto": "Igual à garrafa do congelador, a água de novo ..."
      }
    }
- UMA reação por episódio: gag repetida no mesmo vídeo vira maneirismo
  e atrasa o payoff (risco de skip). Frequência de pauta em
  ``avaliar_frequencia`` (~1 em 2 episódios; callback ~1 em 4).
- Pausa antes do payoff 350–600 ms: é o marcador de timing que o item 7
  (entoação/prosódia) vai consumir via ``pausa_antes_payoff_ms`` — a
  pausa mora no roteiro, não escondida no render. Silêncio total
  (antes+depois) ≤ 1200 ms: pausa longa demais em vídeo curto lê como
  travamento, não como tensão cômica.
- Callback referencia id EXISTENTE (validado contra os ids conhecidos:
  legados + demos por padrão; ``check.py`` passa todos os ids do repo)
  e o ``texto`` é fala exata de cena depois do payoff, com marcador de
  retorno ("igual", "de novo", "lembra"…), sem número/garantia/
  jurídico/região — callback é memória do canal, não fato novo.
- Reações são funções determinísticas de ``t`` (``estado_reacao``):
  antecipação (squash) → impacto (stretch) → hold → recuperação, com
  volume preservado (escala_x · escala_y ≈ 1). Testável sem render.
"""
import math
import re

import cairocffi as cairo

from . import H, W
from .desenho import clamp, ease_in_out, ease_out_cubic, fundo, largura_texto, pop, preencher, ret_arredondado, texto
from .fatos import GARANTIA
from .girias import NUMERO, _sem_acento
from .mascote import CORES, NOME_PROVISORIO, mascote
from .opiniao import JURIDICO, LEGADOS, REGIAO
from .roteiro import RoteiroInvalido, bloqueios

CX = W / 2

# Catálogo fechado de reações: duração da janela animada, expressão do
# mascote (item 1) e amplitude do squash/stretch. Durações curtas de
# propósito: reação que passa de ~1 s compete com a próxima fala.
REACOES = {
    'espanto_exagerado': {'duracao_ms': 700, 'expressao': 'espanto',
                          'amplitude': .16, 'rotulo': 'ESPANTO'},
    'capacete_gira': {'duracao_ms': 800, 'expressao': 'espanto',
                      'amplitude': .10, 'rotulo': 'CAPACETE GIROU'},
    'capacete_cai': {'duracao_ms': 900, 'expressao': 'espanto',
                     'amplitude': .10, 'rotulo': 'CAPACETE CAIU'},
    'prancheta_voa': {'duracao_ms': 900, 'expressao': 'espanto',
                      'amplitude': .10, 'rotulo': 'PRANCHETA VOOU'},
    'olho_arregalado': {'duracao_ms': 600, 'expressao': 'espanto',
                        'amplitude': .06, 'rotulo': 'OLHO ARREGALADO'},
    'freeze': {'duracao_ms': 800, 'expressao': 'espanto',
               'amplitude': .08, 'rotulo': 'CONGELOU'},
}
# Pausa cômica parametrizável. Antes do payoff: faixa da pesquisa de
# prosódia (item 7 consome este marcador). Depois: hold para a reação
# ler antes da próxima fala. Total com teto anti-skip.
PAUSA_ANTES_MIN, PAUSA_ANTES_MAX, PAUSA_ANTES_PADRAO = 350, 600, 450
PAUSA_DEPOIS_MIN, PAUSA_DEPOIS_MAX, PAUSA_DEPOIS_PADRAO = 300, 900, 600
SILENCIO_TOTAL_MAX = 1200
# Frequência editorial: reação em ~1 em 2 episódios novos (alternar com
# episódio "seco" mantém o contraste que faz a gag ler), callback raro
# (~1 em 4) porque exige memória de episódio anterior.
FREQUENCIA_ALVO = 1 / 2
CALLBACK_ALVO = 1 / 4
MIN_PALAVRAS, MAX_PALAVRAS = 6, 24
MIN_CHARS, MAX_CHARS = 30, 170

# Demos existentes (fora da fila): callback pode referenciá-los; o
# check.py passa o conjunto completo de ids do repositório.
IDS_DEMO = frozenset({
    'ei-901-demo-opiniao-degrau', 'ei-902-demo-opiniao-calha',
    'ei-903-demo-opiniao-varal', 'ei-904-demo-vulnerabilidade-garrafa',
    'ei-905-demo-vulnerabilidade-porta', 'ei-906-demo-humor-balde',
    'ei-907-demo-humor-bicicleta',
})
IDS_CONHECIDOS_PADRAO = LEGADOS | IDS_DEMO
# Marcador de retorno: callback se declara como memória, não como fato.
MARCADOR_CALLBACK = re.compile(
    r'\b(igual|de novo|outra vez|lembra|lembram|mesma historia|'
    r'da outra vez|voltou|repetiu)\b')
_ID = re.compile(r'ei-\d{3}-[a-z0-9-]+$')


def _inteiro(v):
    return isinstance(v, int) and not isinstance(v, bool)


def validar(r, ids_conhecidos=None):
    """Valida o campo humor quando presente (opt-in).

    Ausente devolve [] sem aviso. Presente e inválido levanta
    RoteiroInvalido acionável. ``ids_conhecidos`` é o conjunto de ids
    que o callback pode referenciar (padrão: legados + demos;
    ``check.py`` passa todos os ids do repo)."""
    def falha(msg):
        raise RoteiroInvalido(f"{r.get('id', '?')}: humor {msg}")

    h = r.get('humor')
    if h is None:
        return []
    if r.get('sensivel'):
        falha('proibido em caso real sensível: com vítima ou '
              'investigação em curso não há gag nem pausa cômica — '
              'só a conta e o respeito')
    if not isinstance(h, dict):
        falha('deve ser objeto {"reacao": ..., "cena_payoff": ...}, '
              'não texto solto')
    extras = set(h) - {'reacao', 'cena_payoff', 'pausa_antes_ms',
                       'pausa_depois_ms', 'callback'}
    if extras:
        falha(f'chaves desconhecidas: {sorted(extras)} (só reacao, '
              'cena_payoff, pausa_antes_ms, pausa_depois_ms, callback)')
    reacao = h.get('reacao')
    if reacao not in REACOES:
        falha(f'reacao {reacao!r} inválida: use o catálogo '
              f'{tuple(REACOES)} (uma reação por episódio)')
    n = len(r.get('cenas') or [])
    cena = h.get('cena_payoff')
    if not _inteiro(cena) or not 0 <= cena < n:
        falha(f'cena_payoff {cena!r} inválida: índice da cena do '
              f'payoff, entre 0 e {n - 1}')
    if cena < 2:
        falha(f'cena_payoff {cena} é cedo demais: reação precisa de '
              'setup antes (regra de três: estabelece, reforça, quebra '
              'no payoff); gancho não tem payoff ainda')
    if cena >= n - 1:
        falha('cena_payoff não é a cena final: depois da reação vem '
              'veredito/CTA/loop, não o fim seco')
    antes = h.get('pausa_antes_ms', PAUSA_ANTES_PADRAO)
    depois = h.get('pausa_depois_ms', PAUSA_DEPOIS_PADRAO)
    if not _inteiro(antes) or not PAUSA_ANTES_MIN <= antes <= PAUSA_ANTES_MAX:
        falha(f'pausa_antes_ms {antes!r} fora de '
              f'{PAUSA_ANTES_MIN}..{PAUSA_ANTES_MAX}: pausa antes do '
              'payoff é o marcador do item 7 (prosódia); curta demais '
              'não cria expectativa, longa demais convida o skip')
    if not _inteiro(depois) or not PAUSA_DEPOIS_MIN <= depois <= PAUSA_DEPOIS_MAX:
        falha(f'pausa_depois_ms {depois!r} fora de '
              f'{PAUSA_DEPOIS_MIN}..{PAUSA_DEPOIS_MAX}: hold da reação '
              'para ela ler antes da próxima fala')
    if antes + depois > SILENCIO_TOTAL_MAX:
        falha(f'silêncio total {antes + depois} ms acima de '
              f'{SILENCIO_TOTAL_MAX} ms: pausa cômica longa demais em '
              'vídeo curto lê como travamento e atrasa o payoff')
    cb = h.get('callback')
    if cb is not None:
        _validar_callback(r, cb, cena, ids_conhecidos, falha)
    return []


def _validar_callback(r, cb, cena_payoff, ids_conhecidos, falha):
    if not isinstance(cb, dict):
        falha('callback deve ser objeto {"referencia": id, "texto": ...}')
    extras = set(cb) - {'referencia', 'texto'}
    if extras:
        falha(f'callback com chaves desconhecidas: {sorted(extras)} '
              '(só referencia e texto)')
    ref = cb.get('referencia')
    if not isinstance(ref, str) or not _ID.fullmatch(ref):
        falha(f'callback referencia {ref!r} inválida: id no padrão '
              'ei-NNN-slug de episódio anterior')
    if ref == r.get('id'):
        falha('callback referencia o próprio episódio: callback é '
              'memória de episódio ANTERIOR, não autorreferência')
    conhecidos = (IDS_CONHECIDOS_PADRAO if ids_conhecidos is None
                  else set(ids_conhecidos))
    if ref not in conhecidos:
        falha(f'callback referencia {ref!r} inexistente: só referencia '
              'episódio que existe (id conferido, não inventado)')
    t = cb.get('texto')
    if not isinstance(t, str) or not t.strip():
        falha('callback texto vazio: uma frase de retorno do personagem')
    t = t.strip()
    if not MIN_CHARS <= len(t) <= MAX_CHARS:
        falha(f'callback texto com {len(t)} caracteres, fora de '
              f'{MIN_CHARS}..{MAX_CHARS} (uma frase curta, falável)')
    if not MIN_PALAVRAS <= len(t.split()) <= MAX_PALAVRAS:
        falha(f'callback texto com {len(t.split())} palavras, fora de '
              f'{MIN_PALAVRAS}..{MAX_PALAVRAS}')
    if t[-1] not in '.!' or re.search(r'[.!?…]', t[:-1]):
        falha('callback texto deve ser UMA frase terminada em . ou !')
    if re.search(r'\d', t):
        falha('callback texto com número em algarismo: callback é '
              'memória qualitativa; número mora nas cenas de conta')
    sem = _sem_acento(t)
    if NUMERO.search(sem):
        falha('callback texto com número por extenso: não recite a '
              'conta do episódio anterior, só lembre a história')
    if not MARCADOR_CALLBACK.search(sem):
        falha('callback texto sem marcador de retorno ("igual", "de '
              'novo", "lembra"…): quem não viu o episódio anterior '
              'precisa entender que é memória, não fato novo')
    if JURIDICO.search(sem):
        falha('callback texto soa como veredito jurídico/culpa: humor '
              'nunca aponta culpado')
    if REGIAO.search(sem):
        falha('callback texto com alvo pessoa/região: a gag é do '
              'personagem, nunca piada sobre gente ou lugar')
    if [p for p in GARANTIA if re.search(p, sem)]:
        falha('callback texto soa como garantia de segurança: lembrar '
              'episódio não autoriza prometer que aguenta ou é seguro')
    if bloqueios(t):
        falha('callback texto com conteúdo bloqueado pela estratégia')
    falas = [c.get('fala', '').strip() for c in r.get('cenas') or []]
    onde = [i for i, f in enumerate(falas) if f == t]
    if not onde:
        falha('callback texto não é a fala exata de nenhuma cena: '
              'callback declarado mas não falado não conta')
    if len(onde) > 1:
        falha('callback texto repetido nas cenas: entra uma vez só')
    i, n = onde[0], len(falas)
    if i <= cena_payoff:
        falha(f'callback na cena {i}, antes/no payoff (cena '
              f'{cena_payoff}): callback vem depois da reação, como '
              'retorno — antes vira spoiler da própria gag')
    if i >= n - 1:
        falha('callback não é a cena final: depois dele vem CTA/loop')


def avaliar_frequencia(roteiros):
    """Metas de pauta: reação ~1 em 2, callback ~1 em 4 episódios.

    Avisos, não erros. Janela curta (< 6) não gera aviso."""
    rs = list(roteiros)
    if len(rs) < 6:
        return []
    avisos = []
    com = sum(1 for r in rs if r.get('humor'))
    frac = com / len(rs)
    if frac > FREQUENCIA_ALVO + 1 / 6:
        avisos.append(
            f'humor em {com} de {len(rs)} roteiros ({frac:.0%}): acima '
            'da meta de ~1 em 2 — reação exagerada em todo vídeo perde '
            'o contraste e vira maneirismo')
    elif com == 0:
        avisos.append(
            f'humor em 0 de {len(rs)} roteiros: abaixo da meta de '
            '~1 em 2 episódios (item 5 do carisma)')
    cb = sum(1 for r in rs if (r.get('humor') or {}).get('callback'))
    if cb / len(rs) > CALLBACK_ALVO + 1 / 6:
        avisos.append(
            f'callback em {cb} de {len(rs)} roteiros '
            f'({cb / len(rs):.0%}): acima da meta de ~1 em 4 — '
            'callback frequente exige memória que o público novo não tem')
    return avisos


def pausa_antes_payoff_ms(r):
    """Interface com o item 7 (entoação): pausa antes do payoff em ms,
    ou None se o roteiro não declara humor. A prosódia consome o
    marcador do roteiro em vez de inventar pausa no render."""
    h = r.get('humor') if isinstance(r, dict) else None
    if not h:
        return None
    return h.get('pausa_antes_ms', PAUSA_ANTES_PADRAO)


def plano_timing(r):
    """Plano de timing da gag (determinístico, p/ render e teste):
    pausa → payoff → reação (janela do catálogo) → hold. O silêncio
    adicionado é antes+depois; a reação anima durante o hold e o
    começo da fala seguinte, sem empurrar o payoff."""
    validar(r)
    h = r['humor']
    antes = h.get('pausa_antes_ms', PAUSA_ANTES_PADRAO)
    depois = h.get('pausa_depois_ms', PAUSA_DEPOIS_PADRAO)
    return {
        'cena_payoff': h['cena_payoff'],
        'pausa_antes_ms': antes,
        'reacao': h['reacao'],
        'reacao_ms': REACOES[h['reacao']]['duracao_ms'],
        'pausa_depois_ms': depois,
        'silencio_total_ms': antes + depois,
        'batidas': ('setup', 'reforco', 'quebra_reacao'),
        'callback': (h.get('callback') or {}).get('referencia'),
    }


def cena_reacao(r):
    """Cena pronta p/ o autor inserir logo após o payoff (visual
    existente 'boneco': renderiza sem tocar montagem/cenas). A fala é a
    do payoff — a reação é visual, sem fala nova competindo."""
    validar(r)
    h = r['humor']
    return {'fala': r['cenas'][h['cena_payoff']]['fala'],
            'visual': {'tipo': 'boneco', 'expressao': 'surpreso',
                       'acao': 'aponta',
                       'tela': REACOES[h['reacao']]['rotulo']},
            'som': ['pop']}


def cena_callback(r):
    """Cena pronta do callback (fala = texto validado), ou None."""
    validar(r)
    cb = r['humor'].get('callback')
    if not cb:
        return None
    return {'fala': cb['texto'].strip(),
            'visual': {'tipo': 'boneco', 'expressao': 'feliz',
                       'acao': 'aponta', 'tela': 'DE NOVO?!'},
            'som': ['pop']}


def rotulo(r):
    h = r['humor']
    base = (f"{NOME_PROVISORIO} reage ({h['reacao']}) ao payoff da "
            f"cena {h['cena_payoff']}")
    if h.get('callback'):
        base += f"; callback: {h['callback']['referencia']}"
    return base


# --- animação determinística da reação ---------------------------------

def estado_reacao(reacao, t):
    """Estado da reação em ``t`` segundos desde o payoff.

    Fases (u = t/duração): antecipação u<.15 (squash, prepara),
    impacto .15–.35 (stretch + deslocamentos da gag), hold .35–.75
    (pose segura p/ ler, oscilação amortecida), recuperação .75–1.
    Volume preservado: escala_x = 1/escala_y. Determinístico: mesmo
    (reacao, t) → mesmo estado, sem relógio nem aleatório."""
    if reacao not in REACOES:
        raise ValueError(f'reação desconhecida: {reacao!r} '
                         f'(use {tuple(REACOES)})')
    dur = REACOES[reacao]['duracao_ms'] / 1000
    amp = REACOES[reacao]['amplitude']
    u = clamp(t / dur) if dur else 1.0
    if u < .15:
        fase, k = 'antecipacao', ease_out_cubic(u / .15)
        sy = 1 - .75 * amp * k
    elif u < .35:
        fase, k = 'impacto', ease_out_cubic((u - .15) / .20)
        sy = 1 - .75 * amp + 1.75 * amp * k
    elif u < .75:
        fase = 'hold'
        sy = 1 + amp * (1 - .55 * (u - .35) / .40) \
            + .18 * amp * math.sin((u - .35) * 22) * (1 - u)
    else:
        fase, k = 'recuperacao', ease_in_out((u - .75) / .25)
        sy = (1 + .45 * amp) * (1 - k) + k
    est = {
        'fase': fase, 'u': u, 'duracao_s': dur,
        'escala_y': sy, 'escala_x': 1 / sy,
        'desloc_y': 0.0,            # fração da altura do mascote
        'giro_capacete': 0.0, 'desloc_capacete_x': 0.0,
        'desloc_capacete_y': 0.0,
        'giro_prancheta': 0.0, 'desloc_prancheta_x': 0.0,
        'desloc_prancheta_y': 0.0,
        'olho': 1.0, 'congelado': False,
    }
    salto = math.sin(clamp((u - .15) / .45) * math.pi) if u > .15 else 0
    if reacao == 'espanto_exagerado':
        est['desloc_y'] = -.07 * salto
        est['olho'] = 1 + .8 * salto
    elif reacao == 'olho_arregalado':
        est['olho'] = 1 + 1.2 * (salto if u < .75 else
                                 max(0.0, 1 - (u - .75) / .25) * .55)
    elif reacao == 'freeze':
        est['congelado'] = .15 <= u < .80
        if est['congelado']:
            est['escala_y'] = 1 + amp      # pose travada no stretch
            est['escala_x'] = 1 / est['escala_y']
            est['olho'] = 1.7
    elif reacao == 'capacete_gira':
        est['desloc_y'] = -.04 * salto
        giro = clamp((u - .15) / .60)
        est['giro_capacete'] = 2 * math.pi * ease_in_out(giro) \
            + .14 * clamp((u - .75) / .25)     # assenta torto
        est['desloc_capacete_y'] = -.10 * salto
    elif reacao == 'capacete_cai':
        est['desloc_y'] = -.04 * salto
        # pula pra cima, cai de volta torto sobre os olhos e quica
        if u < .35:
            est['desloc_capacete_y'] = -.26 * ease_out_cubic(
                clamp((u - .15) / .20)) if u > .15 else 0.0
        else:
            k = clamp((u - .35) / .40)
            est['desloc_capacete_y'] = -.26 + .33 * ease_in_out(k) \
                - .03 * math.sin(k * math.pi * 2) * (1 - k)
        est['desloc_capacete_x'] = .07 * clamp((u - .35) / .40)
        est['giro_capacete'] = .38 * clamp((u - .35) / .40) \
            * (1 - .3 * clamp((u - .75) / .25))
    elif reacao == 'prancheta_voa':
        est['desloc_y'] = -.04 * salto
        k = clamp((u - .15) / .70) if u > .15 else 0.0
        arco = math.sin(k * math.pi)
        est['desloc_prancheta_x'] = .40 * arco
        est['desloc_prancheta_y'] = -.46 * arco
        est['giro_prancheta'] = 2.6 * arco
    return est


def _capacete(ctx, cx, cy, s, giro=0.0):
    """Capacete-assinatura solto (mesma geometria do mascote.py), p/
    girar/cair sem duplicar o da cabeça (quem chama recorta o original)."""
    lw = max(5, s * .02)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(giro)
    ctx.new_path()
    ctx.arc(0, -.105 * s, .225 * s, math.pi, 2 * math.pi)
    ctx.close_path(); preencher(ctx, CORES['capacete'], lw=lw)
    ctx.save()
    ctx.new_path(); ctx.arc(0, -.105 * s, .225 * s, math.pi, 2 * math.pi)
    ctx.close_path(); ctx.clip()
    ctx.rectangle(-.035 * s, -.34 * s, .07 * s, .24 * s)
    preencher(ctx, CORES['acento_verde'], lw=0)
    ctx.restore()
    ret_arredondado(ctx, -.285 * s, -.14 * s, .57 * s, .055 * s, .027 * s)
    preencher(ctx, CORES['capacete'], lw=lw)
    ctx.restore()


def _prancheta_voando(ctx, cx, cy, s, giro, t):
    """Prancheta solta girando + folhas esvoaçando (determinístico)."""
    for i in range(3):
        fx = cx + (i - 1) * .16 * s + .05 * s * math.sin(t * 9 + i * 2)
        fy = cy + .18 * s + i * .09 * s + .04 * s * math.cos(t * 7 + i)
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(.5 * math.sin(t * 6 + i))
        ret_arredondado(ctx, -.07 * s, -.09 * s, .14 * s, .18 * s, .015 * s)
        preencher(ctx, CORES['papel'], lw=max(4, s * .012))
        ctx.restore()
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(giro)
    w, h = .30 * s, .40 * s
    ret_arredondado(ctx, -w / 2, -h / 2, w, h, .03 * s)
    preencher(ctx, CORES['prancheta'], lw=max(5, s * .02))
    ret_arredondado(ctx, -w / 2 + .028 * s, -h / 2 + .04 * s,
                    w - .056 * s, h - .075 * s, .015 * s)
    preencher(ctx, CORES['papel'], lw=max(4, s * .012))
    ret_arredondado(ctx, -.055 * s, -h / 2 - .018 * s, .11 * s, .055 * s,
                    .02 * s)
    preencher(ctx, CORES['acento_vermelho'], lw=max(4, s * .016))
    ctx.restore()


def _mascote_recortado(ctx, x, y, s, t, expressao, excluir=None):
    """Mascote sem a região ``excluir`` (x0, y0, w, h): o capacete ou a
    prancheta originais somem p/ a versão animada da gag entrar."""
    if excluir is None:
        mascote(ctx, x, y, s, t, expressao=expressao, entrada=False)
        return
    ctx.save()
    ctx.new_path()
    ctx.rectangle(-400, -400, W + 800, H + 800)
    ctx.rectangle(*excluir)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.clip()
    mascote(ctx, x, y, s, t, expressao=expressao, entrada=False)
    ctx.restore()


def desenhar_reacao(ctx, t, reacao, x=CX, y=1420, s=640):
    """Componente da reação: mascote grande reagindo em ``t`` s desde o
    payoff, com squash/stretch em volta dos pés. Sem fundo nem selo —
    quem chama compõe a cena. Opt-in: só desenha quando chamado."""
    est = estado_reacao(reacao, t)
    expressao = REACOES[reacao]['expressao']
    # freeze: relógio do mascote travado (sem respiro nem piscar)
    t_mascote = .30 if est['congelado'] else t
    yy = y + est['desloc_y'] * s
    ctx.save()
    ctx.translate(x, y); ctx.scale(est['escala_x'], est['escala_y'])
    ctx.translate(-x, -y)
    excluir = None
    if reacao in ('capacete_gira', 'capacete_cai'):
        excluir = (x - .31 * s, yy - 1.18 * s, .62 * s, .26 * s)
    elif reacao == 'prancheta_voa':
        excluir = (x + .16 * s, yy - .72 * s, .38 * s, .50 * s)
    _mascote_recortado(ctx, x, yy, s, t_mascote, expressao, excluir)
    if reacao in ('capacete_gira', 'capacete_cai'):
        _capacete(ctx, x + est['desloc_capacete_x'] * s,
                  yy - .80 * s + est['desloc_capacete_y'] * s, s,
                  giro=est['giro_capacete'])
    elif reacao == 'prancheta_voa':
        _prancheta_voando(
            ctx, x + (.335 + est['desloc_prancheta_x']) * s,
            yy + (-.47 + est['desloc_prancheta_y']) * s, s,
            est['giro_prancheta'], t)
    if est['olho'] > 1.05:      # olho arregalado por cima do desenho
        for lado in (-1, 1):
            ex, ey = x + lado * .085 * s, yy - .795 * s
            r = .045 * s * est['olho']
            ctx.arc(ex, ey, r, 0, 2 * math.pi)
            preencher(ctx, 'branco', lw=max(4, s * .014))
            ctx.arc(ex, ey + .01 * s, r * .34, 0, 2 * math.pi)
            preencher(ctx, '#14102A', lw=0)
    ctx.restore()
    if reacao == 'espanto_exagerado' and est['fase'] in ('impacto', 'hold'):
        for i in range(8):      # linhas de impacto determinísticas
            a = i * math.pi / 4 + .2
            r0, r1 = .52 * s, .66 * s
            ctx.move_to(x + r0 * math.cos(a), yy - .55 * s + r0 * math.sin(a))
            ctx.line_to(x + r1 * math.cos(a), yy - .55 * s + r1 * math.sin(a))
            preencher(ctx, None, lw=10, stroke=(1, .85, .25, .9))
    if est['congelado']:        # gelo nos pés + cristais
        for i, dx in enumerate((-.30, -.12, .08, .26)):
            bx, by = x + dx * s, y + 6
            ctx.move_to(bx, by); ctx.line_to(bx + .05 * s, by - .16 * s)
            ctx.line_to(bx + .10 * s, by); ctx.close_path()
            preencher(ctx, (0.62, 0.87, 1.0, .85), lw=5)
    return est


def _quebra(ctx, s, tam, larg):
    linhas, atual = [], ''
    for p in s.split():
        cand = (atual + ' ' + p).strip()
        if atual and largura_texto(ctx, cand, tam) > larg:
            linhas.append(atual); atual = p
        else:
            atual = cand
    if atual:
        linhas.append(atual)
    return linhas


def _selo_e_balao(ctx, t, selo, frase, cor_selo):
    k = pop(t, .35)
    ctx.save(); ctx.translate(CX, 300); ctx.scale(k, k); ctx.translate(-CX, -300)
    ret_arredondado(ctx, CX - 380, 232, 760, 136, 68)
    preencher(ctx, cor_selo, lw=10)
    texto(ctx, selo, CX, 300, 68, 'branco', contorno=0, largura_max=700)
    ctx.restore()
    if frase and t > .2:
        kb = pop(t - .2, .35)
        linhas = _quebra(ctx, frase, 56, 720)
        h = len(linhas) * 72 + 56
        ctx.save(); ctx.translate(CX, 560); ctx.scale(kb, kb)
        ret_arredondado(ctx, -420, -h / 2, 840, h, 44)
        preencher(ctx, 'branco', lw=9)
        for i, l in enumerate(linhas):
            texto(ctx, l, 0, (i - (len(linhas) - 1) / 2) * 72, 56,
                  '#14102A', contorno=0)
        ctx.restore()


def desenhar(ctx, t, r, fundo_cena=True):
    """Quadro opt-in da reação: selo + fala do payoff + mascote reagindo
    (``t`` em segundos desde o payoff). Nenhum roteiro existente o usa."""
    h = r['humor']
    if fundo_cena:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    _selo_e_balao(ctx, t, REACOES[h['reacao']]['rotulo'],
                  r['cenas'][h['cena_payoff']]['fala'],
                  CORES['acento_vermelho'])
    desenhar_reacao(ctx, t, h['reacao'])
    plano = plano_timing(r)
    texto(ctx, f"pausa {plano['pausa_antes_ms']} ms → payoff → "
               f"hold {plano['pausa_depois_ms']} ms",
          CX, 1620, 46, 'branco', contorno=12, largura_max=W - 160)


def desenhar_pausa(ctx, t, r, fundo_cena=True):
    """Quadro da pausa cômica ANTES do payoff: mascote em aposta,
    reticências acendendo e a duração do marcador (item 7)."""
    h = r['humor']
    antes = pausa_antes_payoff_ms(r)
    if fundo_cena:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    _selo_e_balao(ctx, t, 'E A CONTA DISSE…', None, CORES['capacete'])
    mascote(ctx, CX - 60, 1400, 620, t, expressao='aposta', entrada=False)
    acesos = 1 + int(clamp(t / (antes / 1000)) * 2.99)
    for i in range(3):
        ctx.arc(CX + 300 + (i - 1) * 110, 980, 34, 0, 2 * math.pi)
        preencher(ctx, 'branco' if i < acesos else (1, 1, 1, .25), lw=8)
    texto(ctx, f'pausa cômica: {antes} ms antes do payoff', CX, 1620, 48,
          'branco', contorno=12, largura_max=W - 160)


def desenhar_callback(ctx, t, r, fundo_cena=True):
    """Quadro opt-in do callback: selo + frase de retorno + referência."""
    cb = r['humor']['callback']
    if fundo_cena:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    _selo_e_balao(ctx, t, 'DE NOVO?!', cb['texto'].strip(),
                  CORES['acento_verde'])
    mascote(ctx, CX - 60, 1400, 620, t, expressao='ironia', entrada=False)
    texto(ctx, f"callback: {cb['referencia']}", CX, 1620, 44, 'branco',
          contorno=12, largura_max=W - 160)
