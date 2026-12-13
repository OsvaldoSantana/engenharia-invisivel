"""Kaggle (GPU): transforma as falas da Câmara em base de treino de voz (formato LJSpeech do Piper).

Entrada: dataset privado com os MP3 do Arquivo Sonoro e o baixados.jsonl (deputado de cada arquivo).
Saída em /kaggle/working:
  dataset/wavs/*.wav (22 050 Hz, mono), dataset/metadata.csv ("id|texto"),
  relatorio.json (horas por falante e motivos de descarte), amostras/ (10 trechos para ouvir),
  centroides.npz (assinatura de voz média de cada falante; fica só no Kaggle, para o QA de semelhança).

Etapas: reconhecimento de fala com marcação por palavra (faster-whisper large-v3), corte em frases
de 2 a 12 s, filtros (confiança das palavras, aplauso/campainha, fala curta demais) e filtro de
falante (só fica o trecho cuja voz bate com a média do deputado; tira o presidente da sessão
anunciando o orador). Teto de fala por falante igual ao da coleta (12%).
"""
import glob
import json
import os
import random
import re
import subprocess
import sys

subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'faster-whisper==1.1.1', 'speechbrain==1.0.3', 'huggingface_hub<1.0', 'requests'], check=True)

import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
import torch  # noqa: E402
import torchaudio  # noqa: E402

# torchaudio novo (Kaggle) tirou list_audio_backends e o load; o speechbrain 1.0 ainda chama o primeiro.
# O áudio aqui é lido pelo ffmpeg, então basta responder algo plausível.
if not hasattr(torchaudio, 'list_audio_backends'):
    torchaudio.list_audio_backends = lambda: ['ffmpeg']
from faster_whisper import BatchedInferencePipeline, WhisperModel  # noqa: E402
from speechbrain.inference.speaker import EncoderClassifier  # noqa: E402

SR = 22050
MIN_S, MAX_S = 2.0, 12.0
PROB_MIN = 0.75
COS_MIN = 0.50
TETO = 0.12
RUIDO = re.compile(r'aplaus|palmas|campainha|\[|\(|♪|música', re.I)
SAIDA = '/kaggle/working'
os.makedirs(f'{SAIDA}/dataset/wavs', exist_ok=True)
os.makedirs(f'{SAIDA}/amostras', exist_ok=True)

lista = glob.glob('/kaggle/input/**/baixados.jsonl', recursive=True)[0]
pasta = os.path.dirname(lista)
# o Kaggle pode desempacotar o voz.tar numa subpasta; acha cada MP3 pelo nome, onde estiver
tar = os.path.join(pasta, 'voz.tar')
if os.path.isfile(tar):
    os.makedirs('/kaggle/temp/voz', exist_ok=True)
    subprocess.run(['tar', '-xf', tar, '-C', '/kaggle/temp/voz'], check=True)
ONDE = {os.path.basename(p): p for raiz in ('/kaggle/input', '/kaggle/temp/voz')
        for p in glob.glob(os.path.join(raiz, '**', '*.mp3'), recursive=True)}
print(len(ONDE), 'mp3 encontrados', flush=True)
itens = [json.loads(l) for l in open(lista, encoding='utf-8')]
print(len(itens), 'arquivos na lista;', sum(i['arquivo'] in ONDE for i in itens), 'achados', flush=True)
if not any(i['arquivo'] in ONDE for i in itens):
    raise SystemExit('nenhum MP3 da lista foi achado em /kaggle/input: ' + str(sorted(glob.glob('/kaggle/input/**', recursive=True))[:30]))

dev = 'cuda' if torch.cuda.is_available() else 'cpu'
asr = BatchedInferencePipeline(WhisperModel('large-v3', device=dev, compute_type='float16' if dev == 'cuda' else 'int8'))
spk = EncoderClassifier.from_hparams('speechbrain/spkrec-ecapa-voxceleb', run_opts={'device': dev}, savedir='/tmp/ecapa')


def carregar(caminho, sr=16000):
    """Decodifica com o ffmpeg para mono float32 na taxa pedida."""
    bruto = subprocess.run(['ffmpeg', '-v', 'error', '-i', caminho, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                           capture_output=True, check=True).stdout
    return np.frombuffer(bruto, dtype=np.float32).copy(), sr


def frases(palavras):
    """Agrupa palavras em frases de 2 a 12 s, cortando em pontuação ou pausa."""
    atual = []
    for k, p in enumerate(palavras):
        atual.append(p)
        dur = atual[-1].end - atual[0].start
        prox = palavras[k + 1].start if k + 1 < len(palavras) else None
        pausa = (prox - p.end) if prox is not None else 9
        fim_frase = p.word.strip().endswith(('.', '?', '!'))
        if dur >= MAX_S or (dur >= MIN_S and (fim_frase or pausa > .45)) or prox is None:
            yield atual
            atual = []


descartes = {'arquivo_com_erro': 0, 'curta_ou_longa': 0, 'confianca': 0, 'ruido': 0, 'poucas_palavras': 0, 'outro_falante': 0}
trechos = []  # (deputado, arquivo, ini, fim, texto, embedding)
for n, it in enumerate(itens, 1):
    cam = ONDE.get(it['arquivo'], os.path.join(pasta, it['arquivo']))
    try:
        onda, sr = carregar(cam, 16000)  # áudio já decodificado: o av novo quebra a leitura do faster-whisper
        segs, _ = asr.transcribe(onda, language='pt', batch_size=16, word_timestamps=True, vad_filter=True)
        palavras = [w for s in segs for w in (s.words or [])]
    except Exception as e:
        print('falhou', it['arquivo'], e, flush=True)
        descartes['arquivo_com_erro'] = descartes.get('arquivo_com_erro', 0) + 1
        continue
    for grupo in frases(palavras):
        ini, fim = grupo[0].start, grupo[-1].end
        texto = ''.join(w.word for w in grupo).strip()
        if not (MIN_S <= fim - ini <= MAX_S + .5):
            descartes['curta_ou_longa'] += 1; continue
        if np.mean([w.probability for w in grupo]) < PROB_MIN:
            descartes['confianca'] += 1; continue
        if RUIDO.search(texto):
            descartes['ruido'] += 1; continue
        if len(grupo) < 4:
            descartes['poucas_palavras'] += 1; continue
        a, b = int(max(0, ini - .05) * sr), int((fim + .12) * sr)
        p16 = torch.from_numpy(onda[a:b])
        with torch.no_grad():
            emb = spk.encode_batch(p16.unsqueeze(0).to(dev)).squeeze().cpu().numpy()
        trechos.append([it['deputado'], it['arquivo'], ini, fim, texto, emb / (np.linalg.norm(emb) + 1e-9)])
    if n % 20 == 0:
        print(f'{n}/{len(itens)} arquivos, {len(trechos)} frases', flush=True)

# filtro de falante: compara cada frase com a voz média do deputado
cent = {}
for dep in {t[0] for t in trechos}:
    e = np.stack([t[5] for t in trechos if t[0] == dep])
    c = np.median(e, axis=0); cent[dep] = c / np.linalg.norm(c)
bons = []
for t in trechos:
    if float(t[5] @ cent[t[0]]) >= COS_MIN:
        bons.append(t)
    else:
        descartes['outro_falante'] += 1

# teto por falante
random.seed(7); random.shuffle(bons)
total = sum(t[3] - t[2] for t in bons)
acum, final = {}, []
for t in bons:
    d = t[3] - t[2]
    if acum.get(t[0], 0) + d <= TETO * total:
        acum[t[0]] = acum.get(t[0], 0) + d
        final.append(t)

# sexo de cada deputado (API aberta da Câmara), para o treino poder ficar só com vozes masculinas como a do canal
import urllib.request  # noqa: E402
sexo = {}
try:
    with urllib.request.urlopen('https://dadosabertos.camara.leg.br/api/v2/deputados?siglaUf=PE&itens=100', timeout=30) as r:
        for d in json.load(r)['dados']:
            with urllib.request.urlopen(f"https://dadosabertos.camara.leg.br/api/v2/deputados/{d['id']}", timeout=30) as r2:
                sexo[d['nome']] = json.load(r2)['dados'].get('sexo')
except Exception as e:
    print('sem sexo da API:', e, flush=True)

linhas, linhas_falante = [], []
cache = {}
for k, (dep, arq, ini, fim, texto, _) in enumerate(sorted(final, key=lambda t: (t[1], t[2]))):
    if arq not in cache:
        cache.clear(); cache[arq] = carregar(ONDE.get(arq, os.path.join(pasta, arq)), SR)
    onda, sr = cache[arq]
    p = onda[int(max(0, ini - .05) * sr):int((fim + .12) * sr)]
    p = p / (np.abs(p).max() + 1e-9) * .89
    nome = f'pe{k:06d}'
    sf.write(f'{SAIDA}/dataset/wavs/{nome}.wav', p, SR, subtype='PCM_16')
    linhas.append(f'{nome}|{texto.replace("|", " ")}')
    linhas_falante.append(f'{nome}.wav|{re.sub(r"\W+", "_", dep)}|{sexo.get(dep) or "?"}|{texto.replace("|", " ")}')
open(f'{SAIDA}/dataset/metadata.csv', 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
open(f'{SAIDA}/dataset/metadata_falantes.csv', 'w', encoding='utf-8').write('\n'.join(linhas_falante) + '\n')

for nome in random.sample(linhas, min(10, len(linhas))):
    i = nome.split('|')[0]
    subprocess.run(['cp', f'{SAIDA}/dataset/wavs/{i}.wav', f'{SAIDA}/amostras/{i}.wav'])

np.savez(f'{SAIDA}/centroides.npz', **{re.sub(r'\W+', '_', k): v for k, v in cent.items()})
horas = {k: round(v / 3600, 2) for k, v in sorted(acum.items(), key=lambda x: -x[1])}
if not linhas:
    raise SystemExit(f'nenhuma frase aproveitada: {descartes}')
rel = {'frases': len(linhas), 'horas': round(sum(acum.values()) / 3600, 2), 'falantes': len(acum),
       'horas_por_falante': horas, 'descartes': descartes, 'sexo': sexo,
       'maior_fatia': round(max(acum.values()) / sum(acum.values()), 3) if acum else None}
json.dump(rel, open(f'{SAIDA}/relatorio.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(rel, ensure_ascii=False, indent=1))
