"""Vulnerabilidade do personagem (Carisma, item 4) — campo opt-in.

Decisão, pesquisa e regras de escrita em
``docs/CARISMA_4_VULNERABILIDADE.md``.

O personagem erra a intuição, confessa uma mancada ficcional ou admite
que não sabia — e a CONTA SEMPRE VENCE no mesmo vídeo. O deslize é
sobre a intuição dele, nunca sobre a competência central do canal:
número errado, garantia de segurança e veredito jurídico são recusados
por código, e em roteiro ``sensivel`` (caso real com vítimas/
investigação) o campo é proibido por inteiro.

Por que a validação mora aqui e não em ``roteiro.py``: ``roteiro.py``
entra no hash de ``estoque.versao()`` de TODOS os vídeos; editá-lo
mudaria a versão de estoque dos roteiros existentes (inclusive o pino
do EI-006 homologado) — mesmo motivo de ``opiniao.py`` (item 3). Este
módulo é opt-in no hash (só entra no ``estoque.versao()`` de quem o
importa, como ``mascote.py``/``ritual.py``/``opiniao.py``) e os portões
são ``scripts/check.py`` e a suíte de testes.

Diferente da opinião (item 3, obrigatória em roteiro novo), a
vulnerabilidade é OPCIONAL: frequência editorial de ~1 em 3 episódios
(``avaliar_frequencia``), porque deslize em todo vídeo vira maneirismo
e corrói a competência que o pratfall effect pressupõe. Ausente =
nenhum aviso, nenhum roteiro existente muda. Presente = validado por
inteiro.

Formato do campo (schema):
    "vulnerabilidade": {
      "padrao": "aposta_errada" | "confissao" | "duvida",
      "texto": "Eu apostei que ... .",      # o momento vulnerável
      "correcao": "A conta me corrigiu: ... .",  # a conta vence
      "ficcional": true                      # só confissao, obrigatório
    }
- ``texto`` e ``correcao`` são falas EXATAS de cenas distintas, nessa
  ordem: aposta/confissão/dúvida antes da conta, correção no terço
  final e nunca na cena final (depois vem CTA/loop).
- ``aposta_errada``: aposta sobre a INTUIÇÃO, declarada cedo (primeiro
  terço, antes da conta), qualitativa — sem número: chute numérico
  errado falado em voz alta é desinformação repetível, não carisma.
- ``confissao``: mancada do PERSONAGEM, marcada como ficcional no
  campo (``ficcional: true``) e na fala ("nessa história inventada…"
  ou equivalente) — nunca apresentada como fato da vida do titular.
- ``duvida``: pergunta genuína ("será que…?", "eu não sabia…") que a
  conta responde no mesmo vídeo; dúvida sem resolução não entra.
- ``correcao`` cita a conta explicitamente: quem corrige o personagem
  é o número conferido por ``fatos.py``, não um truque de roteiro.
"""
import re

from . import H, W
from .desenho import clamp, ease_out_cubic, fundo, largura_texto, pop, preencher, ret_arredondado, texto
from .fatos import GARANTIA
from .girias import NUMERO, _sem_acento
from .mascote import CORES, NOME_PROVISORIO, mascote
from .opiniao import JURIDICO, REGIAO
from .roteiro import RoteiroInvalido, bloqueios

CX = W / 2

PADROES = ('aposta_errada', 'confissao', 'duvida')
# Frequência editorial: ~1 em 3 episódios. É meta de pauta, não
# obrigação por roteiro — deslize forçado em todo vídeo vira maneirismo.
FREQUENCIA_ALVO = 1 / 3
MIN_PALAVRAS, MAX_PALAVRAS = 6, 24
MIN_CHARS, MAX_CHARS = 30, 170

# Marcadores de abertura por padrão: o momento vulnerável se declara
# como aposta/confissão/dúvida do personagem, não como fato.
MARCADORES = {
    'aposta_errada': ('eu apostei', 'minha aposta era', 'eu jurava',
                      'meu palpite era', 'eu chutaria', 'apostei que'),
    'confissao': ('confesso', 'eu confesso'),
    'duvida': ('sera que', 'eu nao sabia', 'nao sei se', 'eu duvidava',
               'ficava a duvida'),
}
# Confissão é do personagem: a marca ficcional vai na fala, não só no
# JSON — quem assiste não pode sair achando que é fato da vida real.
MARCA_FICCIONAL = re.compile(
    r'\b(historia inventada|nessa historia|do personagem|personagem)\b')
# A correção nomeia quem venceu: a conta. Sem isso, "errei" solto vira
# autodepreciação sem payoff — e o canal é a conta.
CORRECAO_CONTA = re.compile(r'\bconta\b')


def _frase(r, campo, t, pergunta=False):
    """Forma comum de texto/correcao: uma frase falável, sem número,
    sem garantia, sem jurídico, sem alvo pessoa/região."""
    def falha(msg):
        raise RoteiroInvalido(f"{r.get('id', '?')}: vulnerabilidade {msg}")

    if not isinstance(t, str) or not t.strip():
        falha(f'{campo} vazio: uma frase do personagem')
    t = t.strip()
    if not MIN_CHARS <= len(t) <= MAX_CHARS:
        falha(f'{campo} com {len(t)} caracteres, fora de '
              f'{MIN_CHARS}..{MAX_CHARS} (uma frase curta, falável)')
    palavras = t.split()
    if not MIN_PALAVRAS <= len(palavras) <= MAX_PALAVRAS:
        falha(f'{campo} com {len(palavras)} palavras, fora de '
              f'{MIN_PALAVRAS}..{MAX_PALAVRAS}')
    finais = '.!?' if pergunta else '.!'
    if t[-1] not in finais or re.search(r'[.!?…]', t[:-1]):
        falha(f'{campo} deve ser UMA frase terminada em {finais}')
    if re.search(r'\d', t):
        falha(f'{campo} com número em algarismo: o erro é sobre a '
              'intuição, nunca um número errado falado em voz alta '
              '(número mora nas cenas de conta, conferidas por fatos.py)')
    sem = _sem_acento(t)
    if NUMERO.search(sem):
        falha(f'{campo} com número por extenso: aposta/confissão/dúvida '
              'é qualitativa; a conta com número vem nas cenas de fato')
    if JURIDICO.search(sem):
        falha(f'{campo} soa como veredito jurídico/culpa: o personagem '
              'erra a própria intuição, nunca aponta culpado')
    if REGIAO.search(sem):
        falha(f'{campo} com alvo pessoa/região: a vulnerabilidade é do '
              'personagem, nunca piada sobre gente ou lugar')
    if [p for p in GARANTIA if re.search(p, sem)]:
        falha(f'{campo} soa como garantia de segurança: errar a '
              'intuição não autoriza prometer que aguenta ou é seguro')
    if bloqueios(t):
        falha(f'{campo} com conteúdo bloqueado pela estratégia de conteúdo')
    return t


def validar(r):
    """Valida o campo vulnerabilidade quando presente (opt-in).
    Ausente devolve [] sem aviso — frequência é meta de pauta
    (~1 em 3), não obrigação. Presente e inválido levanta
    RoteiroInvalido com mensagem acionável."""
    def falha(msg):
        raise RoteiroInvalido(f"{r.get('id', '?')}: vulnerabilidade {msg}")

    v = r.get('vulnerabilidade')
    if v is None:
        return []
    if r.get('sensivel'):
        falha('proibida em caso real sensível: com vítima ou '
              'investigação em curso não há aposta, confissão nem '
              'dúvida encenada — só a conta e o respeito')
    if not isinstance(v, dict):
        falha('deve ser objeto {"padrao": ..., "texto": ..., '
              '"correcao": ...}, não texto solto')
    extras = set(v) - {'padrao', 'texto', 'correcao', 'ficcional'}
    if extras:
        falha(f'chaves desconhecidas: {sorted(extras)} '
              '(só padrao, texto, correcao e ficcional)')
    padrao = v.get('padrao')
    if padrao not in PADROES:
        falha(f'padrao {padrao!r} inválido: use {PADROES}')
    ficcional = v.get('ficcional')
    if padrao == 'confissao':
        if ficcional is not True:
            falha('confissao exige "ficcional": true: a mancada é do '
                  'personagem, marcada como história inventada — nunca '
                  'apresentada como fato da vida do titular')
    elif ficcional is not None:
        falha(f'ficcional só cabe em confissao, não em {padrao}')
    t = _frase(r, 'texto', v.get('texto'), pergunta=(padrao == 'duvida'))
    correcao = _frase(r, 'correcao', v.get('correcao'))
    sem = _sem_acento(t)
    marcadores = MARCADORES[padrao]
    if not any(sem.startswith(m + ' ') or sem.startswith(m + ',')
               or sem.startswith(m + ':') for m in marcadores):
        falha(f'texto de {padrao} deve abrir com marcador {marcadores} '
              '(o personagem se declara; fato não se disfarça de deslize)')
    if padrao == 'confissao' and not MARCA_FICCIONAL.search(sem):
        falha('confissao sem marca ficcional na fala: diga "nessa '
              'história inventada" (ou equivalente) — quem assiste não '
              'pode sair achando que é fato da vida real')
    if padrao == 'duvida' and not (t.endswith('?') or 'nao sabia' in sem
                                   or 'duvidava' in sem):
        falha('duvida deve ser pergunta genuína ou admissão de não '
              'saber, resolvida pela conta no mesmo vídeo')
    if not CORRECAO_CONTA.search(_sem_acento(correcao)):
        falha('correcao deve citar a conta ("a conta me corrigiu…"): '
              'quem vence o personagem é o número conferido, e a '
              'correção vem no mesmo vídeo, sempre')
    if t == correcao:
        falha('texto e correcao iguais: sem virada não há vulnerabilidade')
    falas = [c.get('fala', '').strip() for c in r.get('cenas') or []]
    onde_t = [i for i, f in enumerate(falas) if f == t]
    onde_c = [i for i, f in enumerate(falas) if f == correcao]
    if not onde_t:
        falha('texto não é a fala exata de nenhuma cena: deslize '
              'declarado mas não falado no vídeo não conta')
    if not onde_c:
        falha('correcao não é a fala exata de nenhuma cena: a conta '
              'vence em voz alta, não só no JSON')
    if len(onde_t) > 1 or len(onde_c) > 1:
        falha('texto/correcao repetidos nas cenas: entra uma vez cada')
    i, j, n = onde_t[0], onde_c[0], len(falas)
    if i >= j:
        falha(f'ordem invertida (texto na cena {i}, correcao na {j}): '
              'primeiro o personagem erra/duvida, depois a conta corrige')
    if padrao == 'aposta_errada' and i > n // 3:
        falha(f'aposta na cena {i} é tarde demais: aposta é sobre a '
              f'intuição ANTES da conta (primeiro terço, cena <= {n // 3} '
              f'de {n}); depois do número não é aposta, é encenação')
    if j < (2 * n) // 3:
        falha(f'correcao na cena {j} é cedo demais: a conta vence '
              f'depois do payoff, no terço final (cena >= {(2 * n) // 3} '
              f'de {n})')
    if j >= n - 1:
        falha('correcao não é a cena final: depois dela vem CTA/loop')
    return []


def avaliar_frequencia(roteiros):
    """Meta editorial ~1 em 3 episódios com vulnerabilidade.

    Devolve avisos (não erros): pauta é decisão do titular, o código
    só aponta desvio grosseiro numa janela de roteiros novos. Janela
    curta (< 6) não gera aviso — 1 em 3 é média, não cota por vídeo.
    """
    rs = list(roteiros)
    if len(rs) < 6:
        return []
    com = sum(1 for r in rs if r.get('vulnerabilidade'))
    frac = com / len(rs)
    if frac > FREQUENCIA_ALVO + 1 / 6:
        return [f'vulnerabilidade em {com} de {len(rs)} roteiros '
                f'({frac:.0%}): acima da meta de ~1 em 3 — deslize em '
                'todo vídeo vira maneirismo e corrói a competência']
    if com == 0:
        return [f'vulnerabilidade em 0 de {len(rs)} roteiros: abaixo da '
                'meta de ~1 em 3 episódios (item 4 do carisma)']
    return []


def cena_vulnerabilidade(r, fase='correcao'):
    """Cena pronta para o autor inserir (fala = texto/correcao, visual
    existente 'boneco': renderiza sem tocar montagem/cenas)."""
    validar(r)
    v = r['vulnerabilidade']
    if fase == 'texto':
        tela = {'aposta_errada': 'MINHA APOSTA:', 'confissao': 'CONFESSO:',
                'duvida': 'EU NÃO SABIA:'}[v['padrao']]
        return {'fala': v['texto'].strip(),
                'visual': {'tipo': 'boneco', 'expressao': 'surpreso',
                           'acao': 'aponta', 'tela': tela},
                'som': ['pop']}
    tela = {'aposta_errada': 'APOSTEI ERRADO', 'confissao': 'A CONTA VENCEU',
            'duvida': 'A CONTA RESPONDEU'}[v['padrao']]
    return {'fala': v['correcao'].strip(),
            'visual': {'tipo': 'boneco', 'expressao': 'surpreso',
                       'acao': 'aponta', 'tela': tela},
            'som': ['pop']}


def rotulo(r):
    """Rótulo p/ tela/descrição: separa o deslize do fato."""
    v = r['vulnerabilidade']
    return (f"{NOME_PROVISORIO} ({v['padrao']}): {v['texto'].strip()} "
            f"— {v['correcao'].strip()}")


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


_SELOS = {
    ('aposta_errada', 'texto'): 'MINHA APOSTA',
    ('aposta_errada', 'correcao'): 'APOSTEI ERRADO',
    ('confissao', 'texto'): 'CONFISSÃO DO ZÉ',
    ('confissao', 'correcao'): 'A CONTA VENCEU',
    ('duvida', 'texto'): 'EU NÃO SABIA',
    ('duvida', 'correcao'): 'A CONTA RESPONDEU',
}


def desenhar(ctx, t, r, fase='correcao', fundo_cena=True):
    """Quadro opt-in da vulnerabilidade: selo + frase + mascote.

    ``fase='texto'``: mascote em expressão ``aposta`` (confiança antes
    da conta). ``fase='correcao'``: mascote em ``espanto`` sob o selo
    "APOSTEI ERRADO" (ou equivalente do padrão) — o espanto é com a
    própria intuição, nunca com pessoa. Só desenha quando chamado;
    nenhum roteiro existente o usa. Movimento contínuo p/ QA.
    """
    v = r['vulnerabilidade'] if isinstance(r, dict) and 'vulnerabilidade' in r else r
    padrao = v.get('padrao', 'aposta_errada') if isinstance(v, dict) else 'aposta_errada'
    frase = (v[fase].strip() if isinstance(v, dict) else str(v))
    selo = _SELOS[(padrao, fase)]
    expressao = 'aposta' if fase == 'texto' else 'espanto'
    if fundo_cena:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    # selo no mesmo lugar sempre: o público aprende onde o deslize mora
    k = pop(t, .35)
    ctx.save(); ctx.translate(CX, 330); ctx.scale(k, k); ctx.translate(-CX, -330)
    ret_arredondado(ctx, CX - 360, 262, 720, 136, 68)
    preencher(ctx, CORES['acento_vermelho'] if fase == 'correcao'
              else CORES['capacete'], lw=10)
    texto(ctx, selo, CX, 330, 72,
          'branco' if fase == 'correcao' else '#14102A', contorno=0,
          largura_max=660)
    ctx.restore()
    # frase em balão, entrada com pop depois do selo
    if t > .25:
        kb = pop(t - .25, .35)
        linhas = _quebra(ctx, frase, 58, 700)
        h = len(linhas) * 74 + 60
        ctx.save(); ctx.translate(CX + 80, 620); ctx.scale(kb, kb)
        ret_arredondado(ctx, -400, -h / 2, 800, h, 44)
        preencher(ctx, 'branco', lw=9)
        for i, l in enumerate(linhas):
            texto(ctx, l, 0, (i - (len(linhas) - 1) / 2) * 74, 58,
                  '#14102A', contorno=0)
        ctx.restore()
    # mascote desliza e assenta; respiro contínuo via t
    x = -160 + (200 + 160) * ease_out_cubic(clamp(t / .55))
    mascote(ctx, x, 1180, 380, t, expressao=expressao, entrada=False)
    rodape = ('e aí, você apostaria igual?' if fase == 'texto'
              else 'a conta sempre vence')
    texto(ctx, rodape, CX + 130, 1280, 50, 'branco', contorno=12,
          largura_max=W - 420)
    # brilho viajando no selo: movimento mesmo com tudo assentado
    bx = CX - 330 + ((t * 300) % 660)
    ctx.rectangle(bx, 278, 40, 104)
    preencher(ctx, (1, 1, 1, .22), lw=0)
