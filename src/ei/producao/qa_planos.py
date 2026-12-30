"""QA de planos e linguagem visual didática — validador mensurável.

Origem: avaliação do titular (29/dez/2026) — "o plano visual do vídeo
foi muito o mesmo e menos dinâmico… o recurso visual para ser mais
intuitivo e didatico é importante e o estímulo visual é o que prende".
Diagnóstico: defeito do sistema de cenas do lote 5 (biblioteca sem
regra de plano), não só de um roteiro — mesma composição repetida,
cortes para o mesmo enquadramento.

Declaração por cena no roteiro JSON (campos da cena, ao lado de
``fala``/``visual``):

    "plano": "geral|close_personagem|close_objeto|diagrama|
              zoom_detalhe|raio_x|comparacao|antes_depois",
    "recurso_didatico": ["seta_proporcional", ...],   # lista, pode ser []
    "estimulo_em_s": [0.0, 1.4],  # instantes relativos à cena em que
                                  # algo visual novo acontece
    "payoff": "mini"|"principal", # opcional: marca mini-revelação e
                                  # número principal (ou mini_payoff/
                                  # payoff_principal: true)
    "duracao_s": 3.6              # opcional; sem ele estima-se pela
                                  # fala (palavras/2,5 + folga, mín. 1,2 s,
                                  # mesma ordem de montagem.planejar)

Itens automáticos (reprovam), medidos só das declarações:

1. planos distintos ≥ 4 por vídeo;
2. nenhum enquadramento repetido em cenas consecutivas;
3. tempo sem estímulo novo ≤ 3,0 s em qualquer trecho (união dos
   ``estimulo_em_s`` + cortes de cena + fim do vídeo);
4. cena de conta (número/cálculo na tela) declara ≥ 1 recurso;
   recurso vazio só em cena de ritual/fechamento (primeira/última ou
   ``papel``/``modo`` de abertura/fechamento/ritual);
5. payoff principal com comparação: plano ``comparacao`` ou recurso
   ``seta_proporcional``/``comparacao_escala``/``comparacao``;
6. tempo-até-payoff: mini-revelação ≤ 25% do vídeo e principal
   ≤ 60% (início da cena marcada / duração total estimada).

Aplicabilidade — não quebra legado: roteiro sem nenhuma declaração e
fora do lote 5 (EI-048–057) é ``aplicavel=False`` e passa. Quem
declara (qualquer cena com plano/recurso/estímulo) ou marca
``"qa_planos": true`` no roteiro é cobrado por inteiro: declaração
parcial reprova. Lote 5 sem declaração é ``aplicavel=True`` neste
validador (reprova aqui), mas o portão de merge (scripts/check.py)
trata como aviso até a re-anotação EI-049–057 entrar — depois disso o
aviso vira erro. Este módulo é opt-in no hash de estoque (como
mascote/humor): só entra no de quem o importa; a validação mora aqui
e em check.py, não em roteiro.py (hash de todos os vídeos).

Fora daqui (precisa de render, não de declaração): personagem varia
com o plano/reação desenhada × declarada, ocupação média do quadro
≥ 32% e composição repetida ≤ 30% das cenas — itens do QA visual
sobre quadros, não deste validador.
"""
import re

PLANOS = ('geral', 'close_personagem', 'close_objeto', 'diagrama',
          'zoom_detalhe', 'raio_x', 'comparacao', 'antes_depois')
RECURSOS = ('seta_proporcional', 'deformacao_exagerada', 'contagem',
            'comparacao_escala', 'objeto_conhecido', 'zoom_ponto_critico',
            'antes_depois', 'raio_x', 'troca_de_escala', 'comparacao')
CAMPOS = ('plano', 'recurso_didatico', 'estimulo_em_s')
PLANOS_MIN = 4
SEM_ESTIMULO_MAX_S = 3.0
MINI_PAYOFF_MAX = 0.25
PAYOFF_MAX = 0.60
LOTE5 = range(48, 58)          # EI-048–057
_MODOS_CONTA = {'conta', 'calculo', 'formula', 'payoff'}
_MODOS_RITUAL = {'abertura', 'fechamento', 'ritual', 'veredito_ritual'}


def declara(roteiro):
    """True se alguma cena declara plano/recurso/estímulo (opt-in)."""
    return any(any(k in c for k in CAMPOS) for c in roteiro.get('cenas', []))


def lote5(roteiro):
    m = re.match(r'ei-(\d{3})-', str(roteiro.get('id', '')))
    return bool(m) and int(m.group(1)) in LOTE5


def aplicavel(roteiro):
    return bool(roteiro.get('qa_planos')) or declara(roteiro) or lote5(roteiro)


def _duracao(cena, duracoes, i):
    if duracoes is not None:
        return float(duracoes[i])
    if cena.get('duracao_s'):
        return float(cena['duracao_s'])
    palavras = len(str(cena.get('fala', '')).split())
    return max(1.2, palavras / 2.5 + 0.12)   # estimativa tipo montagem


def _eh_conta(cena):
    v = cena.get('visual', {})
    if cena.get('conta') or v.get('modo') in _MODOS_CONTA:
        return True
    if any(k in v for k in ('valores', 'resultado')):
        return True
    return bool(re.search(r'\d', str(v.get('tela', ''))))


def _eh_ritual(cena, i, n):
    v = cena.get('visual', {})
    return (i == 0 or i == n - 1 or cena.get('papel') in _MODOS_RITUAL
            or v.get('modo') in _MODOS_RITUAL)


def _payoffs(roteiro):
    """(índice mini, índice principal) pelas marcas do roteiro."""
    mini = principal = None
    for i, c in enumerate(roteiro['cenas']):
        marca = c.get('payoff')
        if marca == 'mini' or c.get('mini_payoff'):
            mini = i if mini is None else mini
        if marca in ('principal', True) or c.get('payoff_principal'):
            principal = i if principal is None else principal
    if principal is None:      # marcas legadas: humor.cena_payoff / modo
        principal = (roteiro.get('humor') or {}).get('cena_payoff')
    if principal is None:
        principal = next((i for i, c in enumerate(roteiro['cenas'])
                          if c.get('visual', {}).get('modo') == 'payoff'), None)
    return mini, principal


def validar(roteiro, duracoes=None):
    """Relatório do QA de planos: {aplicavel, aprovado, problemas, metricas}.

    ``duracoes`` (lista de segundos por cena, ex.: do planejamento da
    montagem) substitui a estimativa por fala quando disponível.
    Roteiro legado sem declaração e fora do lote 5: aplicavel=False,
    aprovado=True, sem problemas — nada quebra.
    """
    cenas = roteiro.get('cenas', [])
    rel = {'aplicavel': aplicavel(roteiro), 'aprovado': True,
           'problemas': [], 'metricas': {}}
    if not rel['aplicavel']:
        return rel
    prob = rel['problemas']
    n = len(cenas)
    durs = [_duracao(c, duracoes, i) for i, c in enumerate(cenas)]
    inicios, t = [], 0.0
    for d in durs:
        inicios.append(t); t += d
    total = t or 1.0

    # --- declaração completa e vocabulário fechado -------------------
    planos = []
    for i, c in enumerate(cenas):
        for k in CAMPOS:
            if k not in c:
                prob.append(f'cena {i}: sem declaração de {k} '
                            f'(QA de planos cobra plano/recurso_didatico/'
                            f'estimulo_em_s em toda cena)')
        plano = c.get('plano')
        planos.append(plano)
        if plano is not None and plano not in PLANOS:
            prob.append(f'cena {i}: plano desconhecido {plano!r} (use {PLANOS})')
        rec = c.get('recurso_didatico')
        if rec is not None:
            if not isinstance(rec, list):
                prob.append(f'cena {i}: recurso_didatico precisa ser lista')
                rec = []
            for r in rec:
                if r not in RECURSOS:
                    prob.append(f'cena {i}: recurso_didatico desconhecido '
                                f'{r!r} (use {RECURSOS})')
            if not rec and not _eh_ritual(c, i, n):
                prob.append(f'cena {i}: recurso_didatico vazio fora de '
                            f'cena de ritual/fechamento')
            if _eh_conta(c) and not rec:
                prob.append(f'cena {i}: cena de conta sem recurso_didatico')
        est = c.get('estimulo_em_s')
        if est is not None:
            if not isinstance(est, list) or not all(
                    isinstance(e, (int, float)) for e in est):
                prob.append(f'cena {i}: estimulo_em_s precisa ser lista de segundos')
            else:
                for e in est:
                    if e < 0 or e > durs[i] + 0.01:
                        prob.append(f'cena {i}: estimulo_em_s {e} fora da '
                                    f'cena (0..{durs[i]:.2f} s)')

    # --- 1/2: variedade e não-repetição de planos --------------------
    distintos = sorted({p for p in planos if p in PLANOS})
    rel['metricas']['planos_distintos'] = len(distintos)
    rel['metricas']['planos'] = distintos
    if len(distintos) < PLANOS_MIN:
        prob.append(f'planos distintos {len(distintos)} < {PLANOS_MIN} '
                    f'({distintos}): variar enquadramento '
                    f'(geral/close/diagrama/zoom/comparação…)')
    for i in range(1, n):
        if planos[i] is not None and planos[i] == planos[i - 1]:
            prob.append(f'cenas {i - 1}–{i}: plano repetido em cenas '
                        f'consecutivas ({planos[i]})')

    # --- 3: tempo sem estímulo novo ----------------------------------
    instantes = sorted(
        [0.0, total]
        + inicios                                   # cortes de cena
        + [inicios[i] + float(e) for i, c in enumerate(cenas)
           for e in (c.get('estimulo_em_s') or [])
           if isinstance(e, (int, float)) and 0 <= e <= durs[i] + 0.01])
    maior_gap, onde = 0.0, 0.0
    for a, b in zip(instantes, instantes[1:]):
        if b - a > maior_gap:
            maior_gap, onde = b - a, a
    rel['metricas']['maior_tempo_sem_estimulo_s'] = round(maior_gap, 2)
    if maior_gap > SEM_ESTIMULO_MAX_S + 1e-9:
        prob.append(f'tempo sem estímulo novo {maior_gap:.2f} s > '
                    f'{SEM_ESTIMULO_MAX_S:.1f} s a partir de {onde:.2f} s')

    # --- 5/6: payoff com comparação + tempo-até-payoff ---------------
    mini, principal = _payoffs(roteiro)
    rel['metricas']['duracao_estimada_s'] = round(total, 2)
    if mini is None:
        prob.append('mini-revelação não declarada (marque "payoff": "mini" '
                    'na cena da primeira revelação parcial)')
    else:
        frac = inicios[mini] / total
        rel['metricas']['mini_payoff_frac'] = round(frac, 3)
        if frac > MINI_PAYOFF_MAX:
            prob.append(f'mini-revelação aos {frac:.0%} do vídeo > '
                        f'{MINI_PAYOFF_MAX:.0%} (cena {mini})')
    if principal is None:
        prob.append('payoff principal não declarado (marque '
                    '"payoff": "principal" na cena do número principal)')
    else:
        frac = inicios[principal] / total
        rel['metricas']['payoff_frac'] = round(frac, 3)
        if frac > PAYOFF_MAX:
            prob.append(f'payoff principal aos {frac:.0%} do vídeo > '
                        f'{PAYOFF_MAX:.0%} (cena {principal})')
        c = cenas[principal]
        rec = c.get('recurso_didatico') or []
        if c.get('plano') != 'comparacao' and not (
                {'seta_proporcional', 'comparacao_escala', 'comparacao'}
                & set(rec)):
            prob.append(f'cena {principal}: payoff sem comparação '
                        f'(plano "comparacao" ou recurso '
                        f'seta_proporcional/comparacao_escala)')

    rel['aprovado'] = not prob
    return rel


def problemas(roteiro, duracoes=None):
    """Só a lista de problemas ([] = aprovado ou não aplicável)."""
    return validar(roteiro, duracoes)['problemas']
