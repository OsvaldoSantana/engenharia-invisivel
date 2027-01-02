"""Auditoria (só números): a voz treinada parece uma pessoa do treino mais do que pessoas diferentes se parecem entre si?

Versão do PR 91, agora para qualquer número de frases por voz e com a medida de timbre estável (cada fala contra a média da própria voz).

Entrada, que nunca sai do executor: falas do Arquivo da Câmara dos Deputados (CC BY) e as frases já sintetizadas de cada voz.
Saída: estatística agregada. Sem nome, sem áudio, sem vetor. Não treina, não sintetiza com a voz treinada, não libera uso.

Desenho
- Cada pessoa: metade dos arquivos forma o centroide, a outra metade é teste (sessões diferentes).
- Controle que importa: cada pessoa como "de fora", nota máxima contra os centroides das OUTRAS. É a mesma conta feita com a voz
  treinada (máximo entre falantes), no mesmo canal de áudio, com gente que sabidamente não é o alvo.
- Vozes de fora: faber (ponto de partida do treino), cadu, jeff e edresson, nas mesmas 5 frases.
- Decisão por voz, não por frase: média de 5 falas contra cada centroide, comparada com médias de 5 falas da mesma pessoa e de outra.
- Limpeza (tira quem não é o orador) feita só com o ResNet293; por isso os outros dois modelos são a conferência.
"""
import collections
import glob
import json
import os
import random
import subprocess
import sys

import numpy as np

SR, JANELA, POR_ARQ, MAX_ARQ = 16000, 4.0, 3, 14
FRASES = ['Bora de raio-x.', 'Uma onda de quatro metros bateu no costão e virou um jato de baixo pra cima.',
          "Parece nada, né? Mas é a mesma coisa que uma caixa-d'água cheia em cima da laje.",
          'De boa mesmo é em cima de parede ou viga.', 'Agora me conta: você já tinha reparado nisso?']


def carregar(p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, dtype=np.float32)


def janelas(x, n=POR_ARQ):
    """n trechos de fala contínua, longe do começo e do fim (onde fala o presidente da sessão)."""
    t = int(JANELA * SR); a, b = int(20 * SR), len(x) - int(10 * SR)
    if b - a < t * n:
        return []
    out = []
    for k in range(n):
        ini = a + (b - a) * k // n; fim = a + (b - a) * (k + 1) // n - t
        cand = [(float(np.percentile(np.abs(x[i:i + t]), 30)), i) for i in range(ini, max(ini + 1, fim), SR)]
        out.append(x[max(cand)[1]:max(cand)[1] + t])
    return out


def nz(v):
    return v / (np.linalg.norm(v) + 1e-9)


def modelos(pasta):
    import sherpa_onnx as so
    for nome, arq in (('resnet293', 'wespeaker_en_voxceleb_resnet293_LM.onnx'), ('titanet', 'nemo_en_titanet_large.onnx')):
        ex = so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=os.path.join(pasta, arq), num_threads=os.cpu_count() or 4))

        def f(x, ex=ex):
            s = ex.create_stream(); s.accept_waveform(SR, x); s.input_finished()
            return nz(np.array(ex.compute(s), dtype=np.float32))
        yield nome, f
    if '--sem-wavlm' in sys.argv:
        return
    import torch
    from transformers import AutoFeatureExtractor, WavLMForXVector
    fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
    m = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').eval()

    def g(x):
        with torch.no_grad():
            return nz(m(**fe(x, sampling_rate=SR, return_tensors='pt')).embeddings.squeeze().numpy())
    yield 'wavlm (a régua original)', g


def q(v, ps=(5, 50, 95)):
    return ' / '.join(f'{x:.3f}' for x in np.percentile(np.asarray(v), ps))


def eer(gen, imp):
    ls = np.unique(np.concatenate([gen, imp])); ls = ls[:: max(1, len(ls) // 2000)]
    far = np.array([(imp >= t).mean() for t in ls]); frr = np.array([(gen < t).mean() for t in ls]); i = int(np.argmin(np.abs(far - frr)))
    return (far[i] + frr[i]) / 2, ls[i]


def main():
    falas, vozes, pasta = sys.argv[1:4]
    rnd = random.Random(26)
    onde = {os.path.basename(p): p for p in glob.glob(f'{falas}/**/*.mp3', recursive=True)}
    por = collections.defaultdict(list)
    for j in glob.glob(f'{falas}/**/baixados.jsonl', recursive=True):
        for l in open(j, encoding='utf-8'):
            d = json.loads(l)
            if d['arquivo'] in onde:
                por[d['deputado']].append(onde[d['arquivo']])
    so_homens = set(json.load(open(f'{pasta}/homens.json'))) if os.path.exists(f'{pasta}/homens.json') else set(por)
    aud = {}
    for p in sorted(por):
        if p not in so_homens or len(set(por[p])) < 4:
            continue
        arqs = sorted(set(por[p])); rnd.shuffle(arqs); lst = [(k, w) for k, a in enumerate(arqs[:MAX_ARQ]) for w in janelas(carregar(a))]
        if len({k for k, _ in lst}) >= 4:
            aud[p] = lst
    pess = sorted(aud); rnd.shuffle(pess); print(f'pessoas medidas: {len(pess)}; trechos de {JANELA:.0f} s: {sum(len(v) for v in aud.values())}', flush=True)
    fora = {os.path.basename(d.rstrip("/")): [carregar(w) for w in sorted(glob.glob(f'{d}/*.wav'))] for d in sorted(glob.glob(f'{vozes}/*/'))}
    print('vozes de fora e treinadas:', {k: len(v) for k, v in fora.items()}, flush=True)
    bons = None
    for nome, f in modelos(pasta):
        E = {p: [(k, f(w)) for k, w in aud[p]] for p in pess}
        if bons is None:          # tira 15% dos trechos mais distantes da mediana de cada pessoa
            bons = {}
            for p in pess:
                c = nz(np.median([e for _, e in E[p]], axis=0)); s = np.array([e @ c for _, e in E[p]]); bons[p] = s >= np.percentile(s, 15)
        E = {p: [x for x, b in zip(E[p], bons[p]) if b] for p in pess}
        C, T = {}, {}
        for p in pess:
            ks = sorted({k for k, _ in E[p]}); a = set(ks[::2])
            C[p] = nz(np.median([e for k, e in E[p] if k in a], axis=0)); T[p] = np.array([e for k, e in E[p] if k not in a])
        M = np.stack([C[p] for p in pess])
        gen, imp, impmax, g5, i5, i5m = [], [], [], [], [], []
        for n, p in enumerate(pess):
            S = T[p] @ M.T; o = np.delete(S, n, axis=1)
            gen += list(S[:, n]); imp += list(o.ravel()); impmax += list(o.max(axis=1))
            for _ in range(60):
                r = S[[rnd.randrange(len(S)) for _ in range(5)]].mean(axis=0); g5.append(r[n]); w = np.sort(np.delete(r, n)); i5.append(w[-1]); i5m.append(w[-1] - w[-2])
        gen, imp, impmax, g5, i5 = map(np.array, (gen, imp, impmax, g5, i5)); e, lim = eer(gen, imp)
        print(f'\n## {nome}\nmesma pessoa, sessões diferentes   p5/p50/p95  {q(gen)}\npessoas diferentes                 p5/p50/p95  {q(imp)}'
              f'\nde fora, máximo entre os outros    p5/p50/p95  {q(impmax)}\nerro igual {e:.1%} no limiar {lim:.3f}'
              f'\npor voz (média de 5): mesma pessoa {q(g5)} | de fora, a mais parecida {q(i5)} | folga da 1a para a 2a {q(i5m)}')
        print(f'timbre estável das pessoas reais    p5/p50/p95  {q([e @ nz(T[p].mean(axis=0)) for p in pess for e in T[p]])}')
        if 'wavlm' in nome:
            print(f'com o limite antigo de 0,90: {np.mean(impmax >= .9):.0%} das falas de quem é de fora seriam reprovadas')
        for v, xs in fora.items():
            X = np.stack([f(x) for x in xs]); S = X @ M.T; r = S.mean(axis=0); w = np.sort(r); m = S.max(axis=1); eu = X @ nz(X.mean(axis=0))
            print(f'{v:10s} frases {len(xs)} | máximo por frase p5/p50/p95 {q(m)}, pior {m.max():.3f}, acima do limiar {np.mean(m > lim):.0%} | timbre estável p5/p50/p95 {q(eu)}'
                  f' | mais parecidos distintos {len(set(S.argmax(axis=1)))} | média: 1a {w[-1]:.3f} folga {w[-1]-w[-2]:.3f}'
                  f' | acima de {np.mean(i5 < w[-1]):.0%} das pessoas de fora | abaixo de {np.mean(g5 > w[-1]):.0%} das médias da mesma pessoa', flush=True)


if __name__ == '__main__':
    main()
