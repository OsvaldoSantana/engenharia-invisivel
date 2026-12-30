"""QA de roteiro PESQ-36/37 + objeto-documento/fonte (30/12/2026).

Regras aprovadas pelo Osvaldo em 30/12/2026 (docs/PADRAO_PESQ36_37.md),
no mesmo padrão de planos.py/direcao_arte.py: declaração no roteiro,
legado grandfathered, declaração parcial = erro. Cada roteiro novo
declara no campo ``roteiro_qa``:

- ``gancho`` {tipo: numero|dor, texto, em_s}: dor ou número dito na
  cena 0, começando até 3 s. ``texto`` é trecho literal da fala —
  declaração que não está na fala reprova (não é intenção, é texto).
- ``veredito_parcial`` {texto, em_s}: a direção da resposta entregue
  até 5 s (trecho literal da cena 0 ou 1). Não é o payoff: é o
  veredito parcial que segura quem chegou pelo gancho.
- ``micro_payoffs`` [{cena, em_s, entrega}]: uma entrega a cada
  8–12 s (timestamps absolutos declarados, conferidos contra a cena
  e a duração estimada pela fala, ritmo de planos.py). O primeiro
  vem até 12 s depois do veredito parcial e o último deixa no máximo
  12 s de cauda (fechamento/CTA).
- ``sem_meta_conversa_inicial``: true, e o portão confere as falas
  das cenas 0–1 contra pedidos de interação (pausa/segue/comenta/
  deixa a pergunta). O bordão ritual "Bora fazer a conta!" não é
  meta-conversa: é assinatura, e não pede nada a quem vê.
- ``conclusao`` (trecho literal da conclusão) +
  ``fechamento_sem_cauda_eco``: true; a fala final não repete a
  conclusão (nem literal, nem por sobreposição alta de palavras) —
  cauda de eco é o vídeo dizendo de novo o que já entregou.
- ``objeto_documento`` {objeto, conta_no_objeto, cena,
  legivel_ao_pausar}: a conta desenhada NO objeto (não placa solta
  ao lado), legível ao pausar o vídeo na cena declarada.
- ``fonte`` {bibliografica, na_legenda}: fonte bibliográfica no
  roteiro (``calculos.fontes``, com URL em pelo menos uma) e citada
  na legenda pública (``descricao`` ou ``comentario_fixado`` com
  "Fonte:"). A declaração tem de casar com uma fonte real do
  roteiro: o primeiro termo (autor/órgão) aparece em
  ``calculos.fontes``.

Obrigatório para roteiros novos: EI-058 em diante e variantes novas
(qualquer variante fora das duas legadas abaixo). EI-050–057 ficam
grandfathered NESTA regra — estão em re-render paralelo do lote 5 e
a regra não pode colidir com ele; EI-049 e anteriores e as variantes
legadas também silenciam sem declaração. Declaração presente é
validada inteira em qualquer episódio: opt-in não é declaração pela
metade. Declarado ≠ provado no MP4: quem confere tempo real, conta
no objeto e legibilidade ao pausar é a homologação sobre o MP4
exato. Por isso o módulo mora em estoque.FORA (portão de QA não
desenha e não refaz vídeo pronto).
"""
import re
import unicodedata

from . import planos
from .roteiro import RoteiroInvalido

MAX_GANCHO_S = 3.0
MAX_VEREDITO_S = 5.0
MIN_GAP_MICRO_S = 8.0
MAX_GAP_MICRO_S = 12.0
TIPOS_GANCHO = frozenset({'numero', 'dor'})
# Variantes anteriores à regra: grandfathered sem declaração.
# Qualquer outra variante é nova e declara (ver obrigatorio()).
VARIANTES_LEGADO = frozenset({
    'ei-010-macaneta-curto', 'ei-027-torre-de-pisa-curto',
})
_META_INICIAL = re.compile(
    r'\b(pausa o video|segue o|segue a|comenta|deixa a pergunta|'
    r'curte|compartilha|se inscreve|ativa o sininho)\b')
# Sobreposição de palavras (Jaccard) a partir da qual a fala final é
# considerada repetição da conclusão.
MAX_SOBREPOSICAO_ECO = 0.6


def _sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', str(s).lower())
                   if unicodedata.category(c) != 'Mn')


def _numero_episodio(r):
    m = re.fullmatch(r'ei-(\d{3})-[a-z0-9-]+', r.get('id', ''))
    return int(m.group(1)) if m else None


def obrigatorio(r, variante=False):
    """Declaração exigida de roteiro novo: EI-058+ ou variante nova.
    EI-050–057 grandfathered nesta regra (re-render paralelo do
    lote 5), legados e demos ei-9xx fora."""
    if r.get('id') in VARIANTES_LEGADO:
        return False
    n = _numero_episodio(r)
    if n is None or n >= 900:
        return False
    return variante or n >= 58


def _inicio_estimado_s(cenas, cena_i, trecho):
    """Instante estimado (s) em que ``trecho`` começa na fala da cena
    ``cena_i``: duração estimada das cenas anteriores + palavras
    antes do trecho no ritmo de planos.py. None se não está lá."""
    fala = _sem_acento(cenas[cena_i].get('fala', ''))
    alvo = _sem_acento(trecho).strip()
    pos = fala.find(alvo)
    if pos < 0:
        return None
    antes = len(fala[:pos].split())
    return antes / planos.PALAVRAS_POR_S


def validar(r, variante=False):
    """Valida a declaração ``roteiro_qa``. Sem declaração e fora da
    faixa obrigatória devolve [] (legado/grandfathered); ausente na
    faixa, parcial ou inválida levanta RoteiroInvalido."""
    def falha(msg):
        raise RoteiroInvalido(f"{r.get('id', '?')}: roteiro_qa {msg}")

    q = r.get('roteiro_qa')
    if q is None:
        if obrigatorio(r, variante=variante):
            falha('ausente (obrigatória para roteiro novo: EI-058+ e '
                  'variantes novas, docs/PADRAO_PESQ36_37.md; '
                  'EI-050–057 grandfathered nesta regra)')
        return []
    if not isinstance(q, dict):
        falha(f'deve ser objeto, não {type(q).__name__}')
    cenas = r.get('cenas') or []
    if len(cenas) < 2:
        falha('roteiro sem cenas suficientes para o QA')
    duracoes = [planos.duracao_estimada_cena(r, i, c)
                for i, c in enumerate(cenas)]
    inicios = [sum(duracoes[:i]) for i in range(len(cenas))]
    total_s = sum(duracoes)

    # --- gancho: dor/número ≤ 3 s, trecho literal da cena 0 --------
    g = q.get('gancho')
    if not isinstance(g, dict) or g.get('tipo') not in TIPOS_GANCHO:
        falha(f'gancho {g!r} deve ser {{tipo: numero|dor, texto, '
              'em_s} — dor ou número declarado, não tema genérico')
    if not isinstance(g.get('texto'), str) or not g['texto'].strip():
        falha('gancho.texto vazio — declare o trecho literal da fala')
    ini = _inicio_estimado_s(cenas, 0, g['texto'])
    if ini is None:
        falha(f'gancho.texto {g["texto"]!r} não está na fala da '
              'cena 0 — declaração tem de ser o texto dito')
    if ini > MAX_GANCHO_S:
        falha(f'gancho começa ~{ini:.1f} s (teto {MAX_GANCHO_S} s) '
              '— dor/número tarde não segura quem chegou')
    if not isinstance(g.get('em_s'), (int, float)) or \
            isinstance(g.get('em_s'), bool) or \
            not 0 <= g['em_s'] <= MAX_GANCHO_S:
        falha(f'gancho.em_s {g.get("em_s")!r} fora de '
              f'0–{MAX_GANCHO_S} s')

    # --- veredito parcial ≤ 5 s, trecho da cena 0 ou 1 -------------
    v = q.get('veredito_parcial')
    if not isinstance(v, dict) or \
            not isinstance(v.get('texto'), str) or \
            not v['texto'].strip():
        falha('veredito_parcial deve ser {texto, em_s} com o trecho '
              'literal que entrega a direção da resposta')
    ini_v = None
    for i in (0, 1):
        ini = _inicio_estimado_s(cenas, i, v['texto'])
        if ini is not None:
            ini_v = inicios[i] + ini
            break
    if ini_v is None:
        falha(f'veredito_parcial.texto {v["texto"]!r} não está nas '
              'falas das cenas 0–1')
    if ini_v > MAX_VEREDITO_S:
        falha(f'veredito parcial começa ~{ini_v:.1f} s (teto '
              f'{MAX_VEREDITO_S} s)')
    if not isinstance(v.get('em_s'), (int, float)) or \
            isinstance(v.get('em_s'), bool) or \
            not 0 <= v['em_s'] <= MAX_VEREDITO_S:
        falha(f'veredito_parcial.em_s {v.get("em_s")!r} fora de '
              f'0–{MAX_VEREDITO_S} s')

    # --- micro-payoffs a cada 8–12 s -------------------------------
    micros = q.get('micro_payoffs')
    if not isinstance(micros, list) or not micros:
        falha('micro_payoffs vazio — declare [{cena, em_s, entrega}] '
              'com uma entrega a cada 8–12 s')
    tempos = []
    for m in micros:
        if not isinstance(m, dict) or \
                not isinstance(m.get('cena'), int) or \
                isinstance(m.get('cena'), bool) or \
                not 0 <= m['cena'] < len(cenas) or \
                not isinstance(m.get('em_s'), (int, float)) or \
                isinstance(m.get('em_s'), bool) or \
                not isinstance(m.get('entrega'), str) or \
                len(m['entrega'].strip()) < 10:
            falha(f'micro_payoff {m!r} inválido ({{cena, em_s, '
                  'entrega}} com entrega concreta)')
        i, em = m['cena'], float(m['em_s'])
        if not inicios[i] - 0.5 <= em <= inicios[i] + duracoes[i] + 0.5:
            falha(f'micro_payoff em {em} s fora da cena {i} '
                  f'(~{inicios[i]:.1f}–{inicios[i] + duracoes[i]:.1f} '
                  's estimados) — timestamp declarado tem de cair '
                  'na cena declarada')
        tempos.append(em)
    if tempos != sorted(tempos) or len(set(tempos)) != len(tempos):
        falha(f'micro_payoffs fora de ordem ou repetidos: {tempos}')
    if tempos[0] - float(v['em_s']) > MAX_GAP_MICRO_S:
        falha(f'primeiro micro-payoff {tempos[0] - float(v["em_s"]):.1f} s '
              f'depois do veredito parcial (teto {MAX_GAP_MICRO_S} s '
              'sem entrega nova)')
    for a, b in zip(tempos, tempos[1:]):
        if not MIN_GAP_MICRO_S <= b - a <= MAX_GAP_MICRO_S:
            falha(f'micro-payoffs a {b - a:.1f} s um do outro '
                  f'({a} s → {b} s): cadência é '
                  f'{MIN_GAP_MICRO_S:.0f}–{MAX_GAP_MICRO_S:.0f} s')
    if total_s - tempos[-1] > MAX_GAP_MICRO_S:
        falha(f'cauda de {total_s - tempos[-1]:.1f} s depois do '
              f'último micro-payoff (teto {MAX_GAP_MICRO_S} s de '
              'fechamento/CTA)')

    # --- sem meta-conversa inicial ---------------------------------
    if q.get('sem_meta_conversa_inicial') is not True:
        falha('sem_meta_conversa_inicial não declarado true')
    for i in (0, 1):
        if _META_INICIAL.search(_sem_acento(cenas[i].get('fala', ''))):
            falha(f'cena {i}: meta-conversa inicial — gancho e '
                  'veredito vêm antes de pedir interação')

    # --- sem cauda eco ----------------------------------------------
    if q.get('fechamento_sem_cauda_eco') is not True:
        falha('fechamento_sem_cauda_eco não declarado true')
    conclusao = q.get('conclusao')
    if not isinstance(conclusao, str) or len(conclusao.strip()) < 10:
        falha('conclusao deve declarar o trecho literal da conclusão '
              'do payoff (para conferir a cauda de eco)')
    if not any(_sem_acento(conclusao).strip() in
               _sem_acento(c.get('fala', '')) for c in cenas[:-1]):
        falha(f'conclusao {conclusao!r} não está em nenhuma fala '
              'antes da final — declare a conclusão dita')
    final = _sem_acento(cenas[-1].get('fala', ''))
    if _sem_acento(conclusao).strip() in final:
        falha('fala final repete a conclusão (cauda de eco) — '
              'feche com CTA/bordão, não com o veredito de novo')
    palavras_conc = set(_sem_acento(conclusao).split())
    palavras_final = set(final.split())
    if palavras_conc and palavras_final:
        jaccard = len(palavras_conc & palavras_final) / \
            len(palavras_conc | palavras_final)
        if jaccard >= MAX_SOBREPOSICAO_ECO:
            falha(f'fala final repete a conclusão por paráfrase '
                  f'(sobreposição {jaccard:.0%}, cauda de eco)')

    # --- objeto-documento -------------------------------------------
    od = q.get('objeto_documento')
    if not isinstance(od, dict):
        falha('sem objeto_documento {objeto, conta_no_objeto, cena, '
              'legivel_ao_pausar}')
    if not isinstance(od.get('objeto'), str) or \
            not od['objeto'].strip():
        falha('objeto_documento.objeto vazio — nomeie o objeto onde '
              'a conta é desenhada')
    if not isinstance(od.get('conta_no_objeto'), str) or \
            len(od['conta_no_objeto'].strip()) < 20:
        falha('objeto_documento.conta_no_objeto deve dizer o que é '
              'desenhado no objeto (a conta nele, não placa solta '
              'ao lado)')
    if not isinstance(od.get('cena'), int) or \
            isinstance(od.get('cena'), bool) or \
            not 0 <= od['cena'] < len(cenas):
        falha(f'objeto_documento.cena {od.get("cena")!r} fora das '
              'cenas do roteiro')
    if od.get('legivel_ao_pausar') is not True:
        falha('objeto_documento.legivel_ao_pausar não é true — conta '
              'que não lê ao pausar reprova; redesenhar, não '
              'declarar')

    # --- fonte bibliográfica no roteiro e na legenda ----------------
    f = q.get('fonte')
    if not isinstance(f, dict) or \
            not isinstance(f.get('bibliografica'), str) or \
            len(f['bibliografica'].strip()) < 10:
        falha('fonte deve ser {bibliografica, na_legenda} com a '
              'referência declarada')
    if f.get('na_legenda') is not True:
        falha('fonte.na_legenda não declarado true')
    fontes = (r.get('calculos') or {}).get('fontes') or []
    if not fontes or not any('http' in str(s) for s in fontes):
        falha('calculos.fontes sem fonte com URL — fonte '
              'bibliográfica rastreável é obrigatória no roteiro')
    autor = _sem_acento(f['bibliografica']).split()[0].strip('.,;:')
    if autor not in _sem_acento(' '.join(str(s) for s in fontes)):
        falha(f'fonte.bibliografica {f["bibliografica"]!r} não casa '
              'com calculos.fontes — declare a fonte que o roteiro '
              'de fato usa')
    legenda = _sem_acento(' '.join(str(r.get(k) or '') for k in
                                   ('descricao', 'comentario_fixado')))
    if 'fonte' not in legenda:
        falha('legenda pública (descricao/comentario_fixado) sem '
              'citar a fonte — fonte no roteiro não basta')
    return []
