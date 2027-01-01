"""QA de planos e linguagem visual didática (regra de 29/12/2026).

Origem: avaliação do Osvaldo — "o plano visual do vídeo foi muito o
mesmo e menos dinâmico… o recurso visual para ser mais intuitivo e
didatico é importante e o estímulo visual é o que prende". O defeito
era do sistema de cenas (biblioteca sem regra de plano): corte para o
mesmo enquadramento. Cada cena declara no roteiro:

- ``plano``: enquadramento da cena (catálogo fechado PLANOS);
- ``recurso_didatico``: lista de recursos que a cena de fato desenha
  (ou passará a desenhar via componentes.py — a pendência de desenho
  fica registrada no PR, nunca declarada como pronta);
- ``estimulo_em_s``: instantes relativos à cena em que algo visual
  novo acontece — entrada/pouso de elemento (cartão, resultado,
  barras), reação do personagem ou ciclo do objeto bespoke (chuva,
  cascata, degrau passando, multidão pulando). Respiração/piscar do
  mascote não conta como estímulo.

Itens automáticos (reprovam): planos distintos >= 4; nenhum plano
repetido em cenas consecutivas; tempo sem estímulo novo <= 3,0 s
(união dos estimulo_em_s + cortes, duração estimada pela fala);
cena de conta com >= 1 recurso; payoff em plano de comparação ou
com seta_proporcional/comparacao_escala e reação do Capitão
Prancheta Viva (conceito C) declarada; mini-revelação (spoiler) na
cena 1 terminando até 25% do vídeo e payoff principal começando até
60%; sem meta-conversa de abertura nem fala repetida (cauda de eco).

Duração estimada: palavras / 2,75 (ritmo medido do lote 5, ~200
palavras em ~73 s) + pausa declarada antes do payoff. É estimativa
de roteiro, não medição de áudio: o render confere o tempo real.
"""
import re
import unicodedata

from .roteiro import RoteiroInvalido

PLANOS = frozenset({
    'geral', 'close_personagem', 'close_objeto', 'diagrama',
    'zoom_detalhe', 'raio_x', 'comparacao', 'antes_depois',
})
RECURSOS = frozenset({
    'seta_proporcional', 'deformacao_exagerada', 'contagem',
    'comparacao_escala', 'objeto_conhecido', 'zoom_ponto_critico',
    'antes_depois', 'raio_x', 'troca_de_escala',
})
RECURSOS_PAYOFF = frozenset({'seta_proporcional', 'comparacao_escala'})
PALAVRAS_POR_S = 2.75
MAX_SEM_ESTIMULO_S = 3.0
MIN_PLANOS_DISTINTOS = 4
MAX_MINI_REVELACAO = 0.25
MAX_PAYOFF = 0.60
# Mini-revelação se declara: spoiler direto ou a confissão/aposta do
# personagem que já entrega a direção da resposta na cena 1.
_MARCADOR_MINI = re.compile(r'\b(spoiler|confesso|apostei)\b')
_META_ABERTURA = re.compile(
    r'^(pausa o video|segue o|comenta|deixa a pergunta)\b')


def _sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower())
                   if unicodedata.category(c) != 'Mn')


def _numero_episodio(r):
    m = re.fullmatch(r'ei-(\d{3})-[a-z0-9-]+', r.get('id', ''))
    return int(m.group(1)) if m else None


def obrigatorio(r):
    """Declaração de planos exigida do lote 5 restante (EI-049+) em
    diante; EI-048 já publicado e legados ficam grandfathered."""
    n = _numero_episodio(r)
    return n is not None and 49 <= n < 900  # demos ei-9xx fora


def duracao_estimada_cena(r, i, cena):
    dur = len(cena.get('fala', '').split()) / PALAVRAS_POR_S
    ent = cena.get('entonacao') or {}
    dur += (ent.get('pausa_antes_ms') or 0) / 1000
    humor = r.get('humor') or {}
    if humor.get('cena_payoff') == i:
        dur += (humor.get('pausa_antes_ms') or 0) / 1000
        dur += (humor.get('pausa_depois_ms') or 0) / 1000
    return dur


def _cena_de_conta(cena):
    ent = cena.get('entonacao') or {}
    if ent.get('intencao') in ('conta', 'payoff'):
        return True
    v = cena.get('visual') or {}
    return bool(v.get('valor') or v.get('valores') or v.get('resultado'))


def validar(r):
    """Valida as declarações de plano. Roteiro sem nenhuma declaração
    e fora da faixa obrigatória devolve [] (legado); declaração
    parcial ou inválida levanta RoteiroInvalido."""
    def falha(msg):
        raise RoteiroInvalido(f"{r.get('id', '?')}: planos {msg}")

    cenas = r.get('cenas') or []
    declaradas = [i for i, c in enumerate(cenas) if 'plano' in c]
    if not declaradas:
        if obrigatorio(r):
            falha('sem declaração de plano/recurso_didatico/'
                  'estimulo_em_s por cena (obrigatório do EI-049 em '
                  'diante)')
        return []
    if len(declaradas) != len(cenas):
        faltam = [i for i in range(len(cenas)) if i not in declaradas]
        falha(f'declaração parcial: cenas sem plano {faltam}')

    planos = []
    for i, c in enumerate(cenas):
        plano = c.get('plano')
        if plano not in PLANOS:
            falha(f'cena {i}: plano {plano!r} inválido (use '
                  f'{sorted(PLANOS)})')
        planos.append(plano)
        recursos = c.get('recurso_didatico')
        if not isinstance(recursos, list) or \
                not set(recursos) <= RECURSOS:
            falha(f'cena {i}: recurso_didatico {recursos!r} inválido '
                  f'(lista de {sorted(RECURSOS)})')
        if _cena_de_conta(c) and not recursos:
            falha(f'cena {i}: cena de conta sem recurso_didatico — '
                  'número sem recurso visual não entra')
        estimulos = c.get('estimulo_em_s')
        if not isinstance(estimulos, list) or not estimulos or \
                any(not isinstance(x, (int, float)) or
                    isinstance(x, bool) or x < 0 for x in estimulos) or \
                estimulos != sorted(estimulos):
            falha(f'cena {i}: estimulo_em_s {estimulos!r} deve ser '
                  'lista crescente de instantes >= 0')
        if estimulos[0] > 0.1:
            falha(f'cena {i}: primeiro estímulo em '
                  f'{estimulos[0]} s — o corte já é estímulo, '
                  'declare 0')

    distintos = set(planos)
    if len(distintos) < MIN_PLANOS_DISTINTOS:
        falha(f'só {len(distintos)} planos distintos '
              f'{sorted(distintos)} (mínimo {MIN_PLANOS_DISTINTOS})')
    for i in range(1, len(planos)):
        if planos[i] == planos[i - 1]:
            falha(f'cenas {i - 1} e {i} repetem o plano '
                  f'{planos[i]!r} — corte para o mesmo '
                  'enquadramento reprova')

    # Tempo sem estímulo novo: estimulos da cena + corte seguinte.
    for i, c in enumerate(cenas):
        dur = duracao_estimada_cena(r, i, c)
        pontos = [0.0] + [float(x) for x in c['estimulo_em_s']
                          if x <= dur] + [dur]
        for a, b in zip(pontos, pontos[1:]):
            if b - a > MAX_SEM_ESTIMULO_S + 0.05:
                falha(f'cena {i}: {b - a:.1f} s sem estímulo novo '
                      f'(de {a:.1f} s a {b:.1f} s da cena, duração '
                      f'estimada {dur:.1f} s; teto '
                      f'{MAX_SEM_ESTIMULO_S} s)')

    palavras = [len(c.get('fala', '').split()) for c in cenas]
    total = sum(palavras) or 1
    if len(cenas) > 1:
        mini = _sem_acento(cenas[1].get('fala', ''))
        if not _MARCADOR_MINI.search(mini):
            falha('cena 1 sem mini-revelação declarada (spoiler ou '
                  'confissão/aposta que entrega a direção cedo)')
        fim_mini = sum(palavras[:2]) / total
        if fim_mini > MAX_MINI_REVELACAO:
            falha(f'mini-revelação termina em {fim_mini:.0%} do '
                  f'vídeo (teto {MAX_MINI_REVELACAO:.0%})')
    for i in (0, 1):
        if i < len(cenas) and _META_ABERTURA.search(
                _sem_acento(cenas[i].get('fala', ''))):
            falha(f'cena {i}: meta-conversa de abertura — gancho e '
                  'mini-revelação vêm antes de pedir interação')
    falas = [c.get('fala', '').strip() for c in cenas]
    repetidas = sorted({f for f in falas if falas.count(f) > 1})
    if repetidas:
        falha(f'fala repetida no vídeo (cauda de eco): {repetidas}')

    humor = r.get('humor') or {}
    payoff = humor.get('cena_payoff')
    if payoff is not None:
        if not 0 <= payoff < len(cenas):
            falha(f'cena_payoff {payoff} fora das cenas')
        inicio = sum(palavras[:payoff]) / total
        if inicio > MAX_PAYOFF:
            falha(f'payoff principal começa em {inicio:.0%} do '
                  f'vídeo (teto {MAX_PAYOFF:.0%})')
        cena = cenas[payoff]
        if cena['plano'] != 'comparacao' and \
                not set(cena['recurso_didatico']) & RECURSOS_PAYOFF:
            falha(f'cena {payoff} (payoff) sem comparação: plano '
                  'comparacao ou recurso seta_proporcional/'
                  'comparacao_escala')
        reacao = cena.get('reacao_capitao')
        if not isinstance(reacao, dict) or \
                reacao.get('personagem') != 'capitao_prancheta_viva' or \
                reacao.get('conceito') != 'C' or \
                not reacao.get('gesto'):
            falha(f'cena {payoff} (payoff) sem reação do Capitão '
                  'Prancheta Viva (conceito C) declarada em '
                  'reacao_capitao {personagem, conceito, gesto}')
    return []
