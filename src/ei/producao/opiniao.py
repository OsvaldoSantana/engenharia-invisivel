"""Opinião do personagem (Carisma, item 3) — campo ``opiniao`` do roteiro.

Decisão, pesquisa e regras de escrita em ``docs/CARISMA_3_OPINIAO.md``.

Por que a validação mora aqui e não em ``roteiro.py``: ``roteiro.py``
entra no hash de ``estoque.versao()`` de TODOS os vídeos; editá-lo
mudaria a versão de estoque dos 47 roteiros existentes (inclusive o
pino do EI-006 homologado) e invalidaria MP4s aprovados — o mesmo
motivo pelo qual a validação das variantes mora em
``scripts/variantes.py``. Este módulo é opt-in no hash (só entra no
``estoque.versao()`` de quem o importa, como ``mascote.py``/
``ritual.py``) e a obrigatoriedade é imposta nos portões que não
entram no hash: ``scripts/check.py`` (portão de merge) e a suíte de
testes. Quem produz roteiro novo roda ``check.py`` antes do merge,
como já vale para o resto.

Regra de transição (fundamentada no documento):
- LEGADO = os 47 ids congelados em ``LEGADOS`` (ei-001..ei-047, em
  27/12/2026). Sem ``opiniao``: aviso, não erro (grandfathered; o
  arquivo não é tocado, hash intacto). Com ``opiniao``: valida igual
  a roteiro novo.
- NOVO = qualquer id fora de ``LEGADOS`` (ei-048 em diante, demo,
  variante nova com slug novo): ``opiniao`` é OBRIGATÓRIA. Não há
  como se declarar legado: a lista é fechada e o id manda.
  ``versao_schema`` é só registro: novo com ``versao_schema: 1`` não
  escapa; legado que declare ``versao_schema: 2`` assume a regra nova.

Formato do campo (schema):
    "opiniao": {"texto": "Eu acho que ... .", "alvo": "intuicao"}
- ``texto``: 1 frase declarativa do personagem (marcador de posição
  no início), 6-24 palavras, sem algarismo, sem número por extenso
  (opinião é juízo, não fato novo: número fica nas cenas de conta,
  conferidas por ``fatos.py``), sem garantia de segurança, sem
  veredito jurídico/culpa, sem alvo pessoa/região.
- ``alvo``: sobre o que se opina — ``intuicao``, ``projeto``,
  ``solucao``, ``material`` ou ``habito``. Nunca pessoa, empresa,
  região ou profissão. Em roteiro ``sensivel`` (caso real com
  vítimas/investigação), só ``intuicao`` ou ``habito`` genéricos.
- A frase tem de ser a fala EXATA de uma cena no terço final (depois
  do payoff, antes da cena final de CTA/loop): opinião declarada no
  JSON mas não falada no vídeo não conta.
"""
import math
import re

from . import H, W
from .desenho import clamp, cor, ease_out_cubic, fundo, largura_texto, pop, preencher, ret_arredondado, texto
from .fatos import GARANTIA
from .girias import NUMERO, _sem_acento
from .mascote import CORES, NOME_PROVISORIO, mascote
from .roteiro import RoteiroInvalido, bloqueios

CX = W / 2

# Os 47 roteiros existentes em 27/12/2026, congelados. Roteiro novo
# NÃO entra nesta lista: id fora daqui = regra nova (opiniao obrigatória).
LEGADOS = frozenset({
    'ei-001-pum-mundial', 'ei-002-caixa-dagua-laje', 'ei-003-ciclovia-tim-maia',
    'ei-004-pilar-redondo-ou-quadrado', 'ei-005-fresta-da-ponte',
    'ei-006-pilar-dentro-do-rio', 'ei-007-tabua-deitada-ou-em-pe',
    'ei-008-tampa-de-bueiro-redonda', 'ei-009-lago-ou-piscina-na-barragem',
    'ei-010-macaneta-longe-da-dobradica', 'ei-011-torneira-pingando',
    'ei-012-elevador-vazio-quer-subir', 'ei-013-fundo-da-lata',
    'ei-014-elefante-ou-salto-fino', 'ei-015-predio-alto-balanca',
    'ei-016-pedra-no-trilho', 'ei-017-cano-em-s', 'ei-018-muro-com-furinhos',
    'ei-019-ferro-espetado-na-laje', 'ei-020-roda-levantada-do-caminhao',
    'ei-021-quanto-pesa-uma-nuvem', 'ei-022-descarga-ao-mesmo-tempo',
    'ei-023-geladeira-aberta', 'ei-024-ponte-que-balancava',
    'ei-025-predios-tortos-de-santos', 'ei-026-guindaste-cresce-sozinho',
    'ei-027-torre-de-pisa', 'ei-028-todo-mundo-pula', 'ei-029-chuveiro-pouca-agua',
    'ei-030-degrau-diferente', 'ei-031-fio-de-alta-tensao',
    'ei-032-ponte-de-pedra-sem-cola', 'ei-033-concreto-nao-seca',
    'ei-034-isopor-dentro-da-laje', 'ei-035-risco-do-pneu',
    'ei-036-isso-aguenta-rede', 'ei-037-colher-de-metal-ou-de-pau',
    'ei-038-ponte-na-correnteza', 'ei-039-caixa-dagua-na-rajada',
    'ei-040-muro-e-terra-encharcada', 'ei-041-engenheiro-achou-a-falha',
    'ei-042-prateleira-de-livros', 'ei-043-suporte-do-ar-condicionado',
    'ei-044-todo-mundo-no-chuveiro', 'ei-045-torre-eiffel-cresce-no-verao',
    'ei-046-rede-de-protecao-aguenta', 'ei-047-vidro-temperado-do-box',
})

# Variantes existentes na mesma data (Fase 2/E1), também congeladas:
# variante NOVA de legado não entra aqui e cai na regra nova.
LEGADOS_VARIANTES = frozenset({'ei-010-macaneta-curto', 'ei-027-torre-de-pisa-curto'})

ALVOS = ('intuicao', 'projeto', 'solucao', 'material', 'habito')
ALVOS_SENSIVEL = ('intuicao', 'habito')   # caso real: só juízo genérico
MARCADORES = ('eu acho', 'pra mim', 'para mim', 'minha aposta', 'eu apostaria',
              'eu prefiro', 'na minha leitura', 'eu desconfio', 'meu palpite')
MIN_PALAVRAS, MAX_PALAVRAS = 6, 24
MIN_CHARS, MAX_CHARS = 30, 170

# Veredito jurídico / culpa: opinião do canal nunca aponta culpado.
JURIDICO = re.compile(
    r'\b(culpa|culpad\w*|negligen\w*|impruden\w*|impericia|crime|criminos\w*|'
    r'assassin\w*|homicidio|condenad\w*|reus?\b|'
    r'responsavel (pela|pelo|por))\b')
# Alvo pessoa/região: gentílicos e "povo de..." não são alvo de opinião.
REGIAO = re.compile(
    r'\b(nordestin\w*|sulista\w*|paulista\w*|carioca\w*|baiano\w*|pernambucano\w*|'
    r'goiano\w*|mineiro\w*|gaucho\w*|cearense\w*|paraense\w*|amazonense\w*|'
    r'(povo|gente) (de|do|da|desse|dessa|deste|desta|daquele|daquela))\b')


def legado(r):
    return r.get('id') in LEGADOS or r.get('id') in LEGADOS_VARIANTES


def obrigatoria(r):
    """Opinião é obrigatória para roteiro novo (id fora dos 47 legados)
    e para legado que declare versao_schema >= 2."""
    if not legado(r):
        return True
    v = r.get('versao_schema')
    return isinstance(v, int) and not isinstance(v, bool) and v >= 2


def validar(r):
    """Valida o campo opiniao. Devolve avisos (legado sem opinião);
    levanta RoteiroInvalido com mensagem acionável no resto."""
    def falha(msg):
        raise RoteiroInvalido(f"{r.get('id', '?')}: opiniao {msg}")

    v = r.get('versao_schema')
    if v is not None and (not isinstance(v, int) or isinstance(v, bool) or v not in (1, 2)):
        falha(f'versao_schema desconhecida: {v!r} (use 1 ou 2)')
    op = r.get('opiniao')
    if op is None:
        if obrigatoria(r):
            falha('obrigatória em roteiro novo (regra de 27/12/2026, '
                  'docs/CARISMA_3_OPINIAO.md): declare '
                  '"opiniao": {"texto": "Eu acho que ...", "alvo": "intuicao"} '
                  'e fale a frase numa cena do terço final')
        return [f"{r.get('id', '?')}: legado sem opiniao (grandfathered, "
                'só aviso; roteiro novo exige o campo)']
    if not isinstance(op, dict):
        falha('deve ser objeto {"texto": ..., "alvo": ...}, não texto solto')
    extras = set(op) - {'texto', 'alvo'}
    if extras:
        falha(f'chaves desconhecidas: {sorted(extras)} (só texto e alvo)')
    alvo = op.get('alvo')
    if alvo not in ALVOS:
        falha(f'alvo {alvo!r} inválido: opina-se sobre {ALVOS}, '
              'nunca sobre pessoa, empresa, região ou profissão')
    if r.get('sensivel') and alvo not in ALVOS_SENSIVEL:
        falha(f'em caso real sensível o alvo só pode ser {ALVOS_SENSIVEL} '
              '(juízo genérico; nada de opinar sobre o projeto/caso em si)')
    t = op.get('texto')
    if not isinstance(t, str) or not t.strip():
        falha('texto vazio: uma frase com a posição do personagem')
    t = t.strip()
    if not MIN_CHARS <= len(t) <= MAX_CHARS:
        falha(f'texto com {len(t)} caracteres, fora de {MIN_CHARS}..{MAX_CHARS} '
              '(uma frase curta, falável em ~4 s)')
    palavras = t.split()
    if not MIN_PALAVRAS <= len(palavras) <= MAX_PALAVRAS:
        falha(f'texto com {len(palavras)} palavras, fora de '
              f'{MIN_PALAVRAS}..{MAX_PALAVRAS}')
    if t[-1] not in '.!' or re.search(r'[.!?…]', t[:-1]):
        falha('deve ser UMA frase declarativa terminada em . ou ! '
              '(pergunta binária é o comentario_fixado, não a opinião)')
    sem = _sem_acento(t)
    if not any(sem.startswith(m + ' ') or sem.startswith(m + ',') for m in MARCADORES):
        falha(f'deve abrir com marcador de posição {MARCADORES} '
              '(é o personagem opinando, não fato disfarçado)')
    if re.search(r'\d', t):
        falha('número em algarismo: opinião não traz número (conta fica '
              'nas cenas de fato, conferidas por fatos.py)')
    if NUMERO.search(sem):
        falha('número por extenso: opinião é juízo, não fato novo; '
              'cite a conta nas cenas anteriores, não aqui')
    if JURIDICO.search(sem):
        falha('soa como veredito jurídico/culpa: o canal opina sobre '
              'intuição e projeto, nunca aponta culpado')
    if REGIAO.search(sem):
        falha('alvo pessoa/região: opina-se sobre intuição, projeto, '
              'solução, material ou hábito — nunca sobre gente ou lugar')
    garantia = [p for p in GARANTIA if re.search(p, sem)]
    if garantia:
        falha('soa como garantia de segurança: opinião não promete '
              'que aguenta, que é seguro ou que nunca cai')
    if bloqueios(t):
        falha('conteúdo bloqueado pela estratégia de conteúdo')
    falas = [c.get('fala', '').strip() for c in r.get('cenas') or []]
    onde = [i for i, f in enumerate(falas) if f == t]
    if not onde:
        falha('texto não é a fala exata de nenhuma cena: opinião '
              'declarada mas não falada no vídeo não conta')
    if len(onde) > 1:
        falha(f'texto repetido nas cenas {onde}: opinião entra uma vez só')
    i, n = onde[0], len(falas)
    if i < (2 * n) // 3:
        falha(f'cena {i} é cedo demais: opinião vem depois do payoff, '
              f'no terço final (cena >= {(2 * n) // 3} de {n})')
    if i >= n - 1:
        falha('opinião não é a cena final: depois dela vem CTA/loop '
              '(e o convite a discordar)')
    return []


def cena_opiniao(r):
    """Cena pronta para o autor inserir no terço final (fala = opinião,
    visual existente 'boneco': renderiza sem tocar montagem/cenas)."""
    validar(r)
    return {'fala': r['opiniao']['texto'].strip(),
            'visual': {'tipo': 'boneco', 'expressao': 'feliz', 'acao': 'aponta',
                       'tela': 'EU ACHO:'},
            'som': ['pop']}


def rotulo(r):
    """Rótulo da opinião p/ tela/descrição: separa juízo de fato."""
    return f"Opinião do {NOME_PROVISORIO}: {r['opiniao']['texto'].strip()}"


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


def desenhar(ctx, t, r, fundo_cena=True):
    """Quadro opt-in da opinião: selo OPINIÃO + frase + mascote (ironia
    sobre a intuição, nunca sobre pessoa). Só desenha quando chamado;
    nenhum roteiro existente o usa. Movimento contínuo p/ QA."""
    op = r['opiniao'] if isinstance(r, dict) and 'opiniao' in r else r
    texto_op = op['texto'].strip() if isinstance(op, dict) else str(op)
    if fundo_cena:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    # selo que separa juízo de fato, mesmo lugar sempre
    k = pop(t, .35)
    ctx.save(); ctx.translate(CX, 330); ctx.scale(k, k); ctx.translate(-CX, -330)
    ret_arredondado(ctx, CX - 330, 262, 660, 136, 68)
    preencher(ctx, CORES['capacete'], lw=10)
    texto(ctx, 'OPINIÃO DO ZÉ', CX, 330, 76, '#14102A', contorno=0,
          largura_max=600)
    ctx.restore()
    # frase da opinião em balão, entrada com pop depois do selo
    if t > .25:
        kb = pop(t - .25, .35)
        linhas = _quebra(ctx, texto_op, 58, 700)
        h = len(linhas) * 74 + 60
        # balão deslocado p/ a direita e p/ cima: o mascote nunca cobre a frase
        ctx.save(); ctx.translate(CX + 80, 620); ctx.scale(kb, kb)
        ret_arredondado(ctx, -400, -h / 2, 800, h, 44)
        preencher(ctx, 'branco', lw=9)
        for i, l in enumerate(linhas):
            texto(ctx, l, 0, (i - (len(linhas) - 1) / 2) * 74, 58,
                  '#14102A', contorno=0)
        ctx.restore()
    # mascote desliza e assenta; respiro contínuo via t
    x = -160 + (200 + 160) * ease_out_cubic(clamp(t / .55))
    mascote(ctx, x, 1180, 380, t, expressao='ironia', entrada=False)
    texto(ctx, 'discorda? conta aí nos comentários', CX + 130, 1280, 50,
          'branco', contorno=12, largura_max=W - 420)
    # brilho viajando no selo: movimento mesmo com tudo assentado
    bx = CX - 300 + ((t * 300) % 600)
    ctx.rectangle(bx, 278, 40, 104)
    preencher(ctx, (1, 1, 1, .22), lw=0)
