"""Uma nota de semelhança de voz (cosseno) quer dizer alguma coisa? Calibra o limiar num grupo e mede o erro em outro.

    python scripts/pd/calibrar_similaridade.py notas.json

Entra só número. Pessoa e fala viram código ('F01', 'U0001'); nunca nome, áudio ou embedding, e só de quem autorizou este uso.
  referencia:  {versao, modelo, duracao_s, codec, semente}      congelada antes da medida
  alvos:       [códigos]                                         o painel: pessoas com quem a voz é comparada
  calibracao:  {impostores: [{falante, fala, notas: {alvo: x}}]} escolhe o limiar
  teste:       {impostores: [...], genuinos: [{falante, fala, nota}]}   mede o erro; genuíno = fala inédita de um alvo contra o próprio centroide
  candidatas:  {nome: [{fala, notas: {alvo: x}}]}
Alvos, impostores da calibração e impostores do teste são três grupos sem ninguém em comum.

É triagem. Não prova identidade, não garante anonimato, não libera nem condena voz. Não serve para reidentificar gente de corpus público.
"""
import json
import math
import re
import sys

import numpy as np

MIN_ALVOS, MIN_IMPOSTORES, MIN_NOTAS, MIN_CANDIDATA = 20, 20, 200, 30
FAR_ALVO, FAR_TETO, FRR_MAX, SORTEIOS = .01, .05, .10, 500
COD = re.compile(r'[A-Z]{1,3}\d{2,5}')
REFERENCIA = ('versao', 'modelo', 'duracao_s', 'codec', 'semente')


class Invalido(ValueError):
    """O experimento não tem a forma combinada: não há resultado, nem 'inconclusivo'."""


def _nota(x):
    if type(x) not in (int, float) or not math.isfinite(x) or not -1 <= x <= 1:
        raise Invalido('nota precisa ser número real de -1 a 1')
    return float(x)


def _linhas(ls, chaves, nome):
    if not isinstance(ls, list) or not ls or not all(isinstance(l, dict) and set(l) == chaves for l in ls):
        raise Invalido(f'{nome}: cada linha precisa ter exatamente {sorted(chaves)}')
    for k in chaves & {'falante', 'fala'}:
        if not all(isinstance(l[k], str) and COD.fullmatch(l[k]) for l in ls):
            raise Invalido(f'{nome}: {k} fora do formato de código')
    return ls


def _matriz(ls, alvos, nome):
    if not all(isinstance(l['notas'], dict) and set(l['notas']) == set(alvos) for l in ls):
        raise Invalido(f'{nome}: toda fala precisa de nota contra todos os alvos, sem faltar nem sobrar')
    return np.array([[_nota(l['notas'][a]) for a in alvos] for l in ls])


def ler(d):
    if not isinstance(d, dict) or set(d) != {'referencia', 'alvos', 'calibracao', 'teste', 'candidatas'} or not isinstance(d['calibracao'], dict) or not isinstance(d['teste'], dict) \
            or set(d['calibracao']) != {'impostores'} or set(d['teste']) != {'impostores', 'genuinos'} or not isinstance(d['candidatas'], dict) or not d['candidatas']:
        raise Invalido('blocos do experimento faltando ou sobrando')
    ref = d['referencia']
    if not isinstance(ref, dict) or set(ref) != set(REFERENCIA) or any(v is None or v == '' for v in ref.values()):
        raise Invalido(f'referencia precisa de {list(REFERENCIA)}')
    al = d['alvos']
    if not isinstance(al, list) or not al or not all(isinstance(a, str) and COD.fullmatch(a) for a in al) or len(set(al)) != len(al):
        raise Invalido('alvos precisam ser códigos sem repetição')
    ic = _linhas(d['calibracao']['impostores'], {'falante', 'fala', 'notas'}, 'calibracao'); it = _linhas(d['teste']['impostores'], {'falante', 'fala', 'notas'}, 'teste')
    g = _linhas(d['teste']['genuinos'], {'falante', 'fala', 'nota'}, 'genuinos'); cs = {n: _linhas(ls, {'fala', 'notas'}, 'candidata') for n, ls in d['candidatas'].items()}
    a, c, t = set(al), {l['falante'] for l in ic}, {l['falante'] for l in it}
    if a & c or a & t or c & t:
        raise Invalido('alvos, calibração e teste têm falante em comum')
    if {l['falante'] for l in g} != a:
        raise Invalido('os genuínos precisam ser exatamente os alvos do painel')
    falas = [l['fala'] for ls in (ic, it, g, *cs.values()) for l in ls]
    if len(set(falas)) != len(falas):
        raise Invalido('fala repetida')
    return {'alvos': al, 'mc': _matriz(ic, al, 'calibracao'), 'fc': [l['falante'] for l in ic], 'mt': _matriz(it, al, 'teste'), 'ft': [l['falante'] for l in it],
            'g': np.array([_nota(l['nota']) for l in g]), 'fg': [l['falante'] for l in g], 'cs': {n: ([l['fala'] for l in ls], _matriz(ls, al, 'candidata')) for n, ls in cs.items()}}


def limiar(x, far=FAR_ALVO):
    """Menor nota que aceita no máximo `far` dos impostores."""
    s = np.sort(x); return float(np.nextafter(s[len(s) - 1 - int(np.floor(far * len(s)))], np.inf))


def eer(gen, imp):
    """Ponto em que os dois erros se cruzam, interpolado entre os dois limiares vizinhos, que vão junto na resposta."""
    ls = np.unique(np.r_[gen, imp]); ls = np.r_[ls, np.nextafter(ls[-1], np.inf)]; frr = np.array([np.mean(gen < x) for x in ls]); far = np.array([np.mean(imp >= x) for x in ls])
    k = int(np.argmax(frr >= far)); d0, d1 = (far - frr)[k - 1] if k else 0., (far - frr)[k]; w = 0. if k == 0 else d0 / (d0 - d1); j = max(k - 1, 0)
    return {'eer_interpolado': float(frr[j] + w * (frr[k] - frr[j])), 'entre_limiares': [float(ls[j]), float(ls[k])]}


def _sorteia(f, m, fn, r, alvos=True):
    """Sorteia pessoas de origem e também alvos: notas que dividem pessoa ou alvo não são independentes.
    Sortear alvos deixa o painel menor, então o lado de baixo do intervalo sai largo demais. Só o de cima decide."""
    g = {}
    for i, q in enumerate(f):
        g.setdefault(q, []).append(i)
    g = [np.array(v) for v in g.values()]; out = []
    for _ in range(SORTEIOS):
        li = np.concatenate([g[i] for i in r.integers(0, len(g), len(g))]); x = m[li]
        out.append(fn(x[:, np.unique(r.integers(0, m.shape[1], m.shape[1]))].max(1) if alvos else x))
    return [float(v) for v in np.percentile(out, [2.5, 97.5])]


def teto_por_pessoa(k, n, conf=.95):
    """Limite superior exato (Clopper-Pearson unilateral) da fração de pessoas acusadas por engano. Zero erro em 20 pessoas ainda permite 14%."""
    if k >= n:
        return 1.
    a, b = 0., 1.
    for _ in range(60):
        p = (a + b) / 2; ac = sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1)); a, b = (p, b) if ac > 1 - conf else (a, p)
    return b


def analisar(d):
    x = ler(d); r = np.random.default_rng(7); ic, it = x['mc'].max(1), x['mt'].max(1); lim = limiar(ic); lim_ic = _sorteia(x['fc'], x['mc'], limiar, r)
    # a decisão é pela mediana das falas; o erro por pessoa é medido com a mesma regra
    por = {}
    for f, v in zip(x['ft'], it):
        por.setdefault(f, []).append(v)
    erram = [f for f, v in por.items() if np.median(v) >= lim_ic[1]]; n = len(por); far, frr = float(np.mean(it >= lim)), float(np.mean(x['g'] < lim)); teto = teto_por_pessoa(len(erram), n)
    faltas = [t for t, ruim in ((f"menos de {MIN_ALVOS} alvos", len(x['alvos']) < MIN_ALVOS), (f'menos de {MIN_IMPOSTORES} impostores em calibração ou teste', min(len(set(x['fc'])), n) < MIN_IMPOSTORES),
                                (f'menos de {MIN_NOTAS} falas em algum grupo', min(len(ic), len(it), len(x['g'])) < MIN_NOTAS), (f'acusação errada ainda pode chegar a {teto:.0%} das pessoas (teto aceito: {FAR_TETO:.0%})', teto > FAR_TETO),
                                (f'a medida não separa: recusa {frr:.0%} das falas da própria pessoa', frr > FRR_MAX)) if ruim]
    r_ = {'limiar': lim, 'limiar_ic95': lim_ic, 'medido_no_teste': {'far': far, 'far_ic95': _sorteia(x['ft'], x['mt'], lambda v: float(np.mean(v >= lim)), r), 'pessoas_acusadas_por_engano': f'{len(erram)} de {n}', 'teto_95_por_pessoa': teto,
          'frr': frr, 'frr_ic95': _sorteia(x['fg'], x['g'][:, None], lambda v: float(np.mean(v < lim)), r, alvos=False), **eer(x['g'], it)}, 'faltas': faltas, 'candidatas': {}}
    for nome, (falas, m) in x['cs'].items():
        mx = m.max(1); fora = [{'fala': falas[i], 'alvo': x['alvos'][int(m[i].argmax())], 'nota': float(mx[i])} for i in np.flatnonzero(mx >= lim)]; ruim = faltas + ([f'menos de {MIN_CANDIDATA} falas'] if len(mx) < MIN_CANDIDATA else [])
        r_['candidatas'][nome] = {'mediana': float(np.median(mx)), 'maxima': float(mx.max()), 'percentil_entre_impostores': float(np.mean(it <= np.median(mx))), 'concentracao_no_mesmo_alvo': float(np.bincount(m.argmax(1)).max() / len(mx)), 'correspondencias_a_revisar': fora, 'faltas': ruim,
                                 'resultado': 'inconclusivo' if ruim else 'semelhanca_sistematica' if np.median(mx) >= lim_ic[1] else 'correspondencia_isolada_revisar' if fora else 'sem_evidencia_de_semelhanca_sistematica_neste_painel'}
    return r_


if __name__ == '__main__':
    try:
        print(json.dumps(analisar(json.load(open(sys.argv[1], encoding='utf-8'))), ensure_ascii=False, indent=1))
    except Invalido as e:
        raise SystemExit(f'experimento inválido: {e}')
