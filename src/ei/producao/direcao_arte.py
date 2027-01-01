"""Direção de arte com rigor (regra de 30/12/2026).

Origem: prova-rigor da abertura do EI-049 aprovada pelo Osvaldo em
30/12/2026 (docs/DIRECAO_ARTE_RIGOR.md). A prova anterior foi
rejeitada porque o objeto central era um retângulo laranja
irreconhecível com etiqueta por cima. A regra que fica:

- objeto central desenhado pela geometria real dele, reconhecível
  em ~1 s sem etiqueta (a etiqueta didática pode existir, mas não
  pode ser o que identifica o objeto);
- assinatura de marca presente: faixa tinta com grade de projeto,
  Capitão Prancheta Viva (conceito C) e carimbo;
- cena pensada para o conteúdo (não template), fundo claro quente,
  placas, palavra gigante e cena numerada.

Cada roteiro declara isso no campo ``direcao_arte``; este módulo é
o portão verificável da declaração (ligado no scripts/check.py).
Declarado é compromisso de desenho, não prova de desenho: quem
confere o frame é a homologação sobre o MP4 exato, como no QA de
planos (docs/QA_PLANOS.md). Por isso o módulo mora em
estoque.FORA: portão de QA não desenha e não refaz vídeo pronto.

Obrigatório do EI-050 em diante. EI-049 é a própria prova aprovada
e os anteriores já estão publicados/legados: sem declaração, é
silêncio (grandfather). Declaração presente é validada inteira em
qualquer episódio — opt-in não é declaração pela metade.
"""
import re

from .roteiro import RoteiroInvalido

# Assinatura de marca: catálogo fechado; os quatro são obrigatórios.
ASSINATURA = frozenset({
    'faixa_tinta', 'grade_projeto', 'capitao_prancheta_viva',
    'carimbo',
})
# Elementos de cena da direção aprovada: todos declarados true.
CENA = ('cena_do_conteudo', 'fundo_claro_quente', 'placas',
        'palavra_gigante', 'cena_numerada')
MIN_TRACOS_GEOMETRIA = 3
MIN_CARACTERES_TRACO = 20


def _numero_episodio(r):
    m = re.fullmatch(r'ei-(\d{3})-[a-z0-9-]+', r.get('id', ''))
    return int(m.group(1)) if m else None


def obrigatorio(r):
    """Declaração exigida do EI-050 em diante; EI-049 (a prova
    aprovada) e legados ficam grandfathered, demos ei-9xx fora."""
    n = _numero_episodio(r)
    return n is not None and 50 <= n < 900


def validar(r):
    """Valida a declaração ``direcao_arte`` do roteiro. Sem
    declaração e fora da faixa obrigatória devolve [] (legado);
    declaração ausente na faixa, parcial ou inválida levanta
    RoteiroInvalido."""
    def falha(msg):
        raise RoteiroInvalido(f"{r.get('id', '?')}: direcao_arte {msg}")

    d = r.get('direcao_arte')
    if d is None:
        if obrigatorio(r):
            falha('ausente (obrigatória do EI-050 em diante, '
                  'docs/DIRECAO_ARTE_RIGOR.md)')
        return []
    if not isinstance(d, dict):
        falha(f'deve ser objeto, não {type(d).__name__}')

    obj = d.get('objeto_central')
    if not isinstance(obj, dict):
        falha('sem objeto_central {nome, geometria_real, '
              'reconhecivel_sem_etiqueta, teste_1s}')
    nome = obj.get('nome')
    if not isinstance(nome, str) or not nome.strip():
        falha('objeto_central.nome vazio — nomeie o objeto que a '
              'cena desenha')
    tracos = obj.get('geometria_real')
    if not isinstance(tracos, list) or \
            len(tracos) < MIN_TRACOS_GEOMETRIA or \
            any(not isinstance(t, str) or
                len(t.strip()) < MIN_CARACTERES_TRACO
                for t in tracos) or \
            len({t.strip().lower() for t in tracos}) != len(tracos):
        falha(f'objeto_central.geometria_real {tracos!r} deve '
              f'listar >= {MIN_TRACOS_GEOMETRIA} traços distintos e '
              'concretos da geometria real do objeto (o que o '
              'desenho mostra, não o nome dele)')
    if obj.get('reconhecivel_sem_etiqueta') is not True:
        falha('objeto_central.reconhecivel_sem_etiqueta não é true '
              '— objeto que só se reconhece pela etiqueta reprova; '
              'redesenhar pela geometria real, não declarar')
    teste = obj.get('teste_1s')
    if not isinstance(teste, str) or len(teste.strip()) < 20:
        falha('objeto_central.teste_1s deve dizer o que quem vê '
              'identifica em ~1 s sem ler etiqueta nenhuma')

    assinatura = d.get('assinatura_marca')
    if not isinstance(assinatura, list) or \
            not set(assinatura) <= ASSINATURA:
        falha(f'assinatura_marca {assinatura!r} inválida (lista de '
              f'{sorted(ASSINATURA)})')
    faltam = sorted(ASSINATURA - set(assinatura))
    if faltam:
        falha(f'assinatura_marca sem {faltam} — faixa tinta com '
              'grade, Capitão Prancheta Viva e carimbo são a '
              'assinatura, não enfeite opcional')

    for elemento in CENA:
        if d.get(elemento) is not True:
            falha(f'{elemento} não declarado true (cena do '
                  'conteúdo, fundo claro quente, placas, palavra '
                  'gigante e cena numerada fazem parte da direção '
                  'aprovada)')
    return []
