"""Preparo da base de voz em CPU, dividido em partes paralelas no GitHub Actions (sem fila de GPU).

Mesma lógica do caderno kaggle/preparo-voz, em duas etapas:
  trecho  — cada parte transcreve 1/N dos MP3 (faster-whisper large-v3-turbo int8, marcação por palavra)
            e corta em frases de 2 a 12 s com os filtros de texto. Saída: JSONL com as frases.
  juntar  — junta as partes, calcula a assinatura de voz (WavLM-SV) de cada frase, tira as que não batem
            com a voz média do deputado (presidente da sessão, apartes), aplica o teto de 12% por falante,
            corta os WAV a 22 050 Hz e grava dataset/, relatorio.json e amostras/.
A assinatura média por deputado (centroides.npz) vai só para o dataset privado do Kaggle, nunca para o Git.

Uso:
  python scripts/voz/preparo_cpu.py trecho --entrada dados_voz --saida partes --parte 3 --partes 20
  python scripts/voz/preparo_cpu.py juntar --entrada dados_voz --partes-dir partes --saida base
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import random
import re
import subprocess
import sys
import urllib.request

SR = 22050
MIN_S, MAX_S = 2.0, 12.0
PROB_MIN = 0.70
COS_MIN = 0.90   # WavLM-SV: mesmo falante 0,95–1,00; outro 0,43–0,93 (ensaio local)
TETO = 0.12
RUIDO = re.compile(r'aplaus|palmas|campainha|\[|\(|♪|música', re.I)


def carregar(caminho: str, sr: int = 16000):
    import numpy as np
    bruto = subprocess.run(['ffmpeg', '-v', 'error', '-i', caminho, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                           capture_output=True, check=True).stdout
    return np.frombuffer(bruto, dtype=np.float32).copy()


def mp3s(entrada: str) -> dict[str, str]:
    return {os.path.basename(p): p for p in glob.glob(os.path.join(entrada, '**', '*.mp3'), recursive=True)}


def alucinacao(texto: str, dur: float) -> bool:
    pal = texto.lower().split()
    if not pal:
        return True
    taxa = len(pal) / max(dur, .1)
    tri = [' '.join(pal[k:k + 3]) for k in range(len(pal) - 2)]
    return not (1.0 <= taxa <= 5.5) or (len(tri) > 3 and len(set(tri)) < .7 * len(tri))


def frases(palavras):
    atual = []
    for k, p in enumerate(palavras):
        atual.append(p)
        dur = atual[-1].end - atual[0].start
        prox = palavras[k + 1].start if k + 1 < len(palavras) else None
        pausa = (prox - p.end) if prox is not None else 9
        if dur >= MAX_S or (dur >= MIN_S and (p.word.strip().endswith(('.', '?', '!')) or pausa > .45)) or prox is None:
            yield atual
            atual = []


def etapa_trecho(entrada: str, saida: str, parte: int, partes: int) -> None:
    from faster_whisper import WhisperModel
    itens = [json.loads(l) for l in open(os.path.join(entrada, 'baixados.jsonl'), encoding='utf-8')]
    meus = [it for k, it in enumerate(itens) if k % partes == parte]
    onde = mp3s(entrada)
    asr = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=os.cpu_count() or 4)
    os.makedirs(saida, exist_ok=True)
    desc = {'arquivo_com_erro': 0, 'curta_ou_longa': 0, 'confianca': 0, 'ruido': 0, 'poucas_palavras': 0}
    with open(os.path.join(saida, f'frases_{parte:02d}.jsonl'), 'w', encoding='utf-8') as f:
        for n, it in enumerate(meus, 1):
            try:
                onda = carregar(onde[it['arquivo']])
                segs, _ = asr.transcribe(onda, language='pt', word_timestamps=True, vad_filter=True, beam_size=1)
                palavras = [w for s in segs for w in (s.words or [])]
            except Exception as e:
                print('falhou', it['arquivo'], e, flush=True)
                desc['arquivo_com_erro'] += 1
                continue
            for g in frases(palavras):
                ini, fim = g[0].start, g[-1].end
                texto = ''.join(w.word for w in g).strip()
                if not (MIN_S <= fim - ini <= MAX_S + .5):
                    desc['curta_ou_longa'] += 1; continue
                if sum(w.probability for w in g) / len(g) < PROB_MIN or alucinacao(texto, fim - ini):
                    desc['confianca'] += 1; continue
                if RUIDO.search(texto):
                    desc['ruido'] += 1; continue
                if len(g) < 4:
                    desc['poucas_palavras'] += 1; continue
                f.write(json.dumps({'deputado': it['deputado'], 'arquivo': it['arquivo'], 'ini': round(ini, 3),
                                    'fim': round(fim, 3), 'texto': texto}, ensure_ascii=False) + '\n')
            print(f'parte {parte}: {n}/{len(meus)}', flush=True)
    json.dump(desc, open(os.path.join(saida, f'descartes_{parte:02d}.json'), 'w'))


def sexo_dos_deputados(uf: str = 'PE') -> dict[str, str]:
    api = 'https://dadosabertos.camara.leg.br/api/v2'
    out = {}
    with urllib.request.urlopen(f'{api}/deputados?siglaUf={uf}&itens=100', timeout=30) as r:
        for d in json.load(r)['dados']:
            with urllib.request.urlopen(f"{api}/deputados/{d['id']}", timeout=30) as r2:
                out[d['nome']] = json.load(r2)['dados'].get('sexo')
    return out


def etapa_juntar(entrada: str, partes_dir: str, saida: str) -> dict:
    import numpy as np
    import soundfile as sf
    import torch
    from transformers import AutoFeatureExtractor, WavLMForXVector
    fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
    spk = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').eval()
    torch.set_num_threads(os.cpu_count() or 4)
    onde = mp3s(entrada)
    frs = [json.loads(l) for p in sorted(glob.glob(os.path.join(partes_dir, '**', 'frases_*.jsonl'), recursive=True))
           for l in open(p, encoding='utf-8') if l.strip()]
    desc = {}
    for p in glob.glob(os.path.join(partes_dir, '**', 'descartes_*.json'), recursive=True):
        for k, v in json.load(open(p)).items():
            desc[k] = desc.get(k, 0) + v
    print(len(frs), 'frases vindas das partes', flush=True)

    # assinatura de voz por frase (16 kHz), arquivo a arquivo
    emb = [None] * len(frs)
    por_arq: dict[str, list[int]] = {}
    for i, fr in enumerate(frs):
        por_arq.setdefault(fr['arquivo'], []).append(i)
    for n, (arq, idx) in enumerate(por_arq.items(), 1):
        onda = carregar(onde[arq])
        for i in idx:
            a, b = int(max(0, frs[i]['ini'] - .05) * 16000), int((frs[i]['fim'] + .12) * 16000)
            x = fe(onda[a:b], sampling_rate=16000, return_tensors='pt')
            with torch.no_grad():
                e = spk(**x).embeddings.squeeze().numpy()
            emb[i] = e / (np.linalg.norm(e) + 1e-9)
        if n % 50 == 0:
            print(f'assinaturas: {n}/{len(por_arq)} arquivos', flush=True)

    cent = {}
    for dep in {f['deputado'] for f in frs}:
        e = np.stack([emb[i] for i, f in enumerate(frs) if f['deputado'] == dep])
        c = np.median(e, axis=0); cent[dep] = c / np.linalg.norm(c)
    bons = [i for i, f in enumerate(frs) if float(emb[i] @ cent[f['deputado']]) >= COS_MIN]
    desc['outro_falante'] = len(frs) - len(bons)

    # teto de 12% num corte só (o equilíbrio final é feito no treino, que escolhe as vozes masculinas)
    random.seed(7); random.shuffle(bons)
    total = sum(frs[i]['fim'] - frs[i]['ini'] for i in bons)
    acum, final = {}, []
    for i in bons:
        d = frs[i]['fim'] - frs[i]['ini']; dep = frs[i]['deputado']
        if acum.get(dep, 0) + d <= TETO * total:
            acum[dep] = acum.get(dep, 0) + d; final.append(i)

    try:
        sexo = sexo_dos_deputados()
    except Exception as e:
        print('sem sexo da API:', e); sexo = {}
    os.makedirs(os.path.join(saida, 'dataset', 'wavs'), exist_ok=True)
    os.makedirs(os.path.join(saida, 'amostras'), exist_ok=True)
    linhas, linhas_f, atual, onda = [], [], None, None
    for k, i in enumerate(sorted(final, key=lambda i: (frs[i]['arquivo'], frs[i]['ini']))):
        fr = frs[i]
        if fr['arquivo'] != atual:
            atual, onda = fr['arquivo'], carregar(onde[fr['arquivo']], SR)
        p = onda[int(max(0, fr['ini'] - .05) * SR):int((fr['fim'] + .12) * SR)]
        p = p / (np.abs(p).max() + 1e-9) * .89
        nome = f'pe{k:06d}'
        sf.write(os.path.join(saida, 'dataset', 'wavs', f'{nome}.wav'), p, SR, subtype='PCM_16')
        texto = fr['texto'].replace('|', ' ')
        linhas.append(f'{nome}|{texto}')
        falante = re.sub(r'\W+', '_', fr['deputado'])
        linhas_f.append(f"{nome}.wav|{falante}|{sexo.get(fr['deputado']) or '?'}|{texto}")
    open(os.path.join(saida, 'dataset', 'metadata.csv'), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
    open(os.path.join(saida, 'dataset', 'metadata_falantes.csv'), 'w', encoding='utf-8').write('\n'.join(linhas_f) + '\n')
    np.savez(os.path.join(saida, 'dataset', 'centroides.npz'), **{re.sub(r'\W+', '_', k): v for k, v in cent.items()})
    for l in random.sample(linhas, min(10, len(linhas))):
        n = l.split('|')[0]
        subprocess.run(['cp', os.path.join(saida, 'dataset', 'wavs', f'{n}.wav'), os.path.join(saida, 'amostras')])
    tot = sum(acum.values()) or 1
    masc = sum(v for k, v in acum.items() if sexo.get(k) == 'M')
    rel = {'frases': len(linhas), 'horas': round(tot / 3600, 2), 'horas_masculinas': round(masc / 3600, 2),
           'falantes': len(acum), 'maior_fatia': round(max(acum.values()) / tot, 3) if acum else None,
           'horas_por_falante': {k: round(v / 3600, 2) for k, v in sorted(acum.items(), key=lambda x: -x[1])},
           'descartes': desc, 'sexo': sexo}
    json.dump(rel, open(os.path.join(saida, 'relatorio.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rel.items() if k != 'sexo'}, ensure_ascii=False, indent=1))
    if not linhas:
        raise SystemExit('nenhuma frase aproveitada')
    return rel


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('etapa', choices=['trecho', 'juntar'])
    ap.add_argument('--entrada', required=True)
    ap.add_argument('--saida', required=True)
    ap.add_argument('--parte', type=int, default=0)
    ap.add_argument('--partes', type=int, default=1)
    ap.add_argument('--partes-dir')
    a = ap.parse_args(argv)
    if a.etapa == 'trecho':
        etapa_trecho(a.entrada, a.saida, a.parte, a.partes)
    else:
        etapa_juntar(a.entrada, a.partes_dir, a.saida)
    return 0


if __name__ == '__main__':
    sys.exit(main())
