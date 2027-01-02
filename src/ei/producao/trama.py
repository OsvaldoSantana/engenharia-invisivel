"""Trama: o formato "obra que dá errado" (docs/FORMATO_OBRA.md).

Por que existe: os portões de 29 e 30/12/2026 (planos, roteiro_qa, opinião, humor) mandam entregar o veredito em até 5 s
e repetem o mesmo molde em todo vídeo. Os Shorts de engenharia que mais cresceram em dezembro/2026 fazem o contrário:
mostram a obra falhando, consertam, mostram a próxima falha, e deixam a surpresa para o fim.

O roteiro declara ``"formato": "obra"`` e o campo ``trama``:

    "trama": {"viradas": [{"falha": 2, "conserto": 4}, ...], "surpresa": 19}

(índices de cena). Quem declara sai dos portões do molde antigo e entra neste; contas, fontes, gíria, bloqueio de
conteúdo e QA do MP4 continuam iguais. Não desenha nada: mora em ``estoque.FORA``.
"""
import re

from . import abertura
from .planos import PALAVRAS_POR_S
from .roteiro import RoteiroInvalido

MIN_VIRADAS = 3
PRIMEIRA_FALHA_S = 12.0       # a primeira coisa a dar errado aparece até aqui
MAX_ENTRE_FALHAS_S = 32.0     # e a seguinte não demora mais que isto
SURPRESA_DEPOIS_DE = .75
DUR_S = (62.0, 100.0)         # acima de 60 s por causa do TikTok; o teto evita arrastar
ENTREGA = re.compile(r'\b(spoiler|confesso|resumindo|bora fazer a conta)\b', re.I)
VIRADA = re.compile(r'\b(s[óo] que|mas|a[íi])\b', re.I)


def obra(r):
    return r.get('formato') == 'obra'


def inicios(r):
    """Início estimado de cada cena pela fala, mais o total. É estimativa de roteiro, não medição do áudio."""
    t, out = 0.0, []
    for c in r['cenas']:
        out.append(t); t += len(c['fala'].split()) / PALAVRAS_POR_S
    return out, t


def validar(r):
    if not obra(r):
        return []

    def falha(msg):
        raise RoteiroInvalido(f"{r['id']}: trama {msg}")
    abertura.validar({**r, 'direcao_arte': None}, variante=True)
    cenas, tr = r['cenas'], r.get('trama') or {}
    vs, surpresa = tr.get('viradas') or [], tr.get('surpresa')
    inteiro = lambda x: type(x) is int and 0 <= x < len(cenas)
    if len(vs) < MIN_VIRADAS or not all(isinstance(v, dict) and inteiro(v.get('falha')) and inteiro(v.get('conserto')) for v in vs):
        falha(f'precisa de {MIN_VIRADAS} viradas com falha e conserto, em índices de cena')
    ordem = [x for v in vs for x in (v['falha'], v['conserto'])]
    if ordem != sorted(ordem) or any(v['falha'] >= v['conserto'] for v in vs):
        falha('fora de ordem: cada falha vem antes do seu conserto, e a próxima falha só depois')
    ini, total = inicios(r)
    if not DUR_S[0] <= total <= DUR_S[1]:
        falha(f'com ~{total:.0f} s estimados (faixa {DUR_S[0]:.0f} a {DUR_S[1]:.0f} s)')
    if ini[vs[0]['falha']] > PRIMEIRA_FALHA_S:
        falha(f"começa a dar errado só aos {ini[vs[0]['falha']]:.0f} s (teto {PRIMEIRA_FALHA_S:.0f} s)")
    for a, b in zip(vs, vs[1:]):
        if ini[b['falha']] - ini[a['falha']] > MAX_ENTRE_FALHAS_S:
            falha(f"fica {ini[b['falha']] - ini[a['falha']]:.0f} s sem nova falha (teto {MAX_ENTRE_FALHAS_S:.0f} s)")
    if not inteiro(surpresa) or surpresa <= vs[-1]['conserto'] or ini[surpresa] < total * SURPRESA_DEPOIS_DE:
        falha(f'entrega a surpresa antes de {SURPRESA_DEPOIS_DE:.0%} do vídeo')
    for i, c in enumerate(cenas[:max(1, len(cenas) * 2 // 3)]):
        if ENTREGA.search(c['fala']):
            falha(f'cena {i} entrega o final ou usa o bordão do molde antigo')
    if sum(bool(VIRADA.search(c['fala'])) for c in cenas) < 2:
        falha('sem conectivo de virada (só que, mas, aí) em pelo menos duas falas')
    for i in range(2, len(cenas)):
        if len({(c['visual']['tipo'], c['visual'].get('modo')) for c in cenas[i - 2:i + 1]}) == 1:
            falha(f'repete o mesmo desenho nas cenas {i - 2} a {i}')
    if not re.search(r'\bsegue\b', cenas[-1]['fala'], re.I):
        falha('sem convite para seguir na última fala')
    return []
