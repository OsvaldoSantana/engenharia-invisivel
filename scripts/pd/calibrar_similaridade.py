"""Uma nota de semelhança de voz (cosseno) quer dizer alguma coisa? Calibra o limiar antes de concluir.

    python scripts/pd/calibrar_similaridade.py notas.json

Entra só número, com falante trocado por código ('F01'). Nunca áudio, nome nem embedding:
  genuinos:   [[falante, nota], ...]            falas inéditas de F contra o centroide de F, montado com OUTRAS falas
  impostores: [[falante, falante_alvo, nota]]   falas de F contra o centroide de cada outro falante
  candidatas: {nome: [[nota contra o alvo 1, alvo 2, ...], ...]}   uma linha por fala da voz sintética

Três resultados: 'parece_um_falante', 'nao_parece_nenhum' e 'inconclusivo'. Nenhum deles prova autoria nem libera voz.
"""
import json
import sys

import numpy as np

MIN_FALANTES, MIN_NOTAS, FAR_ALVO, FRR_MAX = 20, 200, .01, .10


def taxas(gen, imp, lim):
    """FRR: genuíno recusado. FAR: impostor aceito."""
    return float(np.mean(gen < lim)), float(np.mean(imp >= lim))


def eer(gen, imp):
    ls = np.unique(np.r_[gen, imp]); r = [taxas(gen, imp, x) for x in ls]; k = int(np.argmin([abs(a - b) for a, b in r]))
    return float(np.mean(r[k])), float(ls[k])


def limiar(imp, far=FAR_ALVO):
    """Menor nota que aceita no máximo `far` dos impostores."""
    s = np.sort(imp); k = int(np.floor(far * len(s))); return float(np.nextafter(s[len(s) - 1 - k], np.inf))


def por_fala(impostores):
    """A candidata é comparada com o MAIOR dos K alvos. O impostor precisa passar pela mesma conta, senão o limiar sai baixo."""
    d = {}
    for f, _, x, *fala in impostores:
        d.setdefault((f, fala[0] if fala else None), []).append(x)
    return [(k[0], max(v), len(v)) for k, v in d.items()]


def intervalo(pares, f, n=1000, semente=7):
    """IC 95% sorteando FALANTES, não falas: falas da mesma pessoa não são independentes."""
    g = {}
    for q, x in pares:
        g.setdefault(q, []).append(x)
    g = [np.array(v) for v in g.values()]; r = np.random.default_rng(semente)
    v = [f(np.concatenate([g[i] for i in r.integers(0, len(g), len(g))])) for _ in range(n)]
    return [float(x) for x in np.percentile(v, [2.5, 97.5])]


def analisar(d):
    gen = [(f, float(x)) for f, x in d['genuinos']]; mx = por_fala(d['impostores']); K = {k for *_, k in mx}
    todos = [x for _, x in gen] + [float(i[2]) for i in d['impostores']] + [float(x) for ls in d['candidatas'].values() for l in ls for x in l]
    if not np.isfinite(todos).all() or max(map(abs, todos)) > 1.000001:
        raise ValueError('nota fora de -1 a 1')
    g = np.array([x for _, x in gen]); i = np.array([x for _, x, _ in mx]); lim = limiar(i); frr, far = taxas(g, i, lim); e, _ = eer(g, i)
    ic = intervalo([(f, x) for f, x, _ in mx], limiar)
    faltas = [t for t, ruim in ((f'menos de {MIN_FALANTES} falantes', min(len({f for f, _ in gen}), len({f for f, *_ in mx})) < MIN_FALANTES), (f'menos de {MIN_NOTAS} notas', min(len(g), len(i)) < MIN_NOTAS),
                                ('número de alvos varia entre as falas', len(K) != 1), (f'a medida não separa: recusa {frr:.0%} das falas da própria pessoa', frr > FRR_MAX)) if ruim]
    r = {'limiar': lim, 'limiar_ic95': ic, 'far': far, 'frr': frr, 'eer': e, 'alvos': max(K), 'faltas': faltas, 'candidatas': {},
         'genuinos_p5_p50_p95': [float(x) for x in np.percentile(g, [5, 50, 95])], 'impostores_p5_p50_p95': [float(x) for x in np.percentile(i, [5, 50, 95])]}
    for nome, linhas in d['candidatas'].items():
        m = np.array([max(l) for l in linhas]); ps = float(np.mean(m >= ic[0]))
        ruim = list(faltas) + (['número de alvos diferente do calibrado'] if {len(l) for l in linhas} != K else []) + (['menos de 30 falas'] if len(m) < 30 else [])
        r['candidatas'][nome] = {'mediana': float(np.median(m)), 'maxima': float(m.max()), 'acima_do_limiar': float(np.mean(m >= lim)), 'faltas': ruim,
                                 'percentil_entre_impostores': float(np.mean(i <= np.median(m))),
                                 'resultado': 'inconclusivo' if ruim else 'parece_um_falante' if np.median(m) >= ic[1] else 'nao_parece_nenhum' if ps <= 2 * FAR_ALVO else 'inconclusivo'}
    return r


if __name__ == '__main__':
    print(json.dumps(analisar(json.load(open(sys.argv[1], encoding='utf-8'))), ensure_ascii=False, indent=1))
