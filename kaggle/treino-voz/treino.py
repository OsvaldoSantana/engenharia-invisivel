"""Kaggle (GPU): ajusta a voz do canal (Piper faber medium) ao sotaque pernambucano.

Base: dataset privado ei-voz-pe-base, gerado pelo workflow preparo-voz-cpu.yml (frases com falante e sexo).
Escolha: só vozes masculinas (o canal é narrado por voz masculina), frases de 2 a 8 s,
~3 h equilibradas entre falantes (ninguém passa de 12%), para caber em sessões do Kaggle.
Treino: piper1-gpl com --model.warmstart_ckpt no checkpoint oficial do faber (dataset CC0).
Sessão limitada por tempo; o last.ckpt fica na saída para a próxima sessão retomar (--ckpt_path).
Saída: treino/ (checkpoints), voz/ (onnx + json do último checkpoint), amostras/ (frases do canal),
relatorio_treino.json.
"""
raise SystemExit('suspenso em 26/12/2026: base com pessoas reais sem autorização para voz sintética; nada foi baixado')

import csv
import glob
import json
import os
import random
import shutil
import subprocess
import sys
import time

import torch

T0 = time.time()
HORAS_ALVO = 3.0
TETO = 0.12
MAX_EPOCAS = 1500          # define o recozimento da taxa de aprendizado do plano inteiro
TEMPO_SESSAO = '00:10:15:00'
W = '/kaggle/working'
TMP = '/kaggle/temp'
FABER = ('https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/'
         'pt/pt_BR/faber/medium/epoch=1999-step=92000.ckpt')


def sh(cmd, **kw):
    print('$', cmd, flush=True)
    subprocess.run(cmd, shell=True, check=True, **kw)


# 1) dados: só masculinos, 2-8 s, ~3 h equilibradas
achados = glob.glob('/kaggle/input/**/metadata_falantes.csv', recursive=True)
if not achados:  # a base vem como base.tar; o Kaggle às vezes desempacota, às vezes não
    for t in glob.glob('/kaggle/input/**/*.tar', recursive=True):
        os.makedirs(f'{TMP}/base', exist_ok=True)
        subprocess.run(['tar', '-xf', t, '-C', f'{TMP}/base'], check=True)
    achados = glob.glob(f'{TMP}/base/**/metadata_falantes.csv', recursive=True)
base = achados[0]
wavdir = os.path.join(os.path.dirname(base), 'wavs')
linhas = [l.rstrip('\n').split('|', 3) for l in open(base, encoding='utf-8') if l.strip()]
import soundfile as sf  # noqa: E402
cand = []
for wav, falante, sexo, texto in linhas:
    if sexo != 'M':
        continue
    d = sf.info(os.path.join(wavdir, wav)).duration
    if 2.0 <= d <= 8.0:
        cand.append((wav, falante, texto, d))
random.seed(11); random.shuffle(cand)
alvo = HORAS_ALVO * 3600
por, sel = {}, []
falantes = sorted({c[1] for c in cand})
cota = max(alvo / max(len(falantes), 1), 0) * 1.6
for wav, falante, texto, d in cand:
    if sum(x[3] for x in sel) >= alvo:
        break
    if por.get(falante, 0) + d <= min(cota, TETO * alvo):
        por[falante] = por.get(falante, 0) + d
        sel.append((wav, falante, texto, d))
os.makedirs(f'{TMP}/dados', exist_ok=True)
with open(f'{TMP}/dados/metadata.csv', 'w', encoding='utf-8') as f:
    for wav, _, texto, _ in sel:
        f.write(f'{wav}|{texto}\n')
info = {'frases': len(sel), 'horas': round(sum(x[3] for x in sel) / 3600, 2), 'falantes': len(por),
        'media_s': round(sum(x[3] for x in sel) / max(len(sel), 1), 2),
        'maior_fatia': round(max(por.values()) / sum(por.values()), 3)}
print('dados:', info, flush=True)

# 2) piper1-gpl
sh('apt-get -qq update >/dev/null && apt-get -qq install -y build-essential cmake ninja-build >/dev/null')
if not os.path.exists(f'{TMP}/piper'):
    sh(f'git clone -q --depth 1 https://github.com/OHF-voice/piper1-gpl.git {TMP}/piper')
sh(f'{sys.executable} -m pip install -q -e ".[train]"', cwd=f'{TMP}/piper')
sh('bash ./build_monotonic_align.sh', cwd=f'{TMP}/piper')
sh(f'{sys.executable} setup.py build_ext --inplace', cwd=f'{TMP}/piper')

# 3) ponto de partida: retomar sessão anterior (se houver) ou partir do faber
anterior = sorted(glob.glob('/kaggle/input/**/last.ckpt', recursive=True))
args_ini = []
if anterior:
    shutil.copy(anterior[-1], f'{TMP}/retomar.ckpt')
    args_ini = ['--ckpt_path', f'{TMP}/retomar.ckpt']
    # o Timer do Lightning volta com o tempo já gasto; o limite precisa somar uma sessão nova
    ck = torch.load(f'{TMP}/retomar.ckpt', map_location='cpu', weights_only=False)
    gasto = 0.0
    for k, v in (ck.get('callbacks') or {}).items():
        if 'Timer' in str(k) and isinstance(v, dict):
            gasto = float((v.get('time_elapsed') or {}).get('train', 0.0))
    total = int(gasto + 10.25 * 3600)
    TEMPO_SESSAO = f'{total // 86400:02d}:{total % 86400 // 3600:02d}:{total % 3600 // 60:02d}:00'
    print('retomando de', anterior[-1], 'época', ck.get('epoch'), '| tempo já gasto', round(gasto / 3600, 2),
          'h | novo limite', TEMPO_SESSAO, flush=True)
    del ck
else:
    sh(f'curl -sL -o {TMP}/faber.ckpt "{FABER}"')
    args_ini = ['--model.warmstart_ckpt', f'{TMP}/faber.ckpt']

cmd = [sys.executable, '-m', 'piper_tts.train', 'fit',
       '--data.voice_name', 'pt_BR-ei_pe-medium',
       '--data.csv_path', f'{TMP}/dados/metadata.csv',
       '--data.audio_dir', wavdir,
       '--model.sample_rate', '22050',
       '--data.espeak_voice', 'pt-br',
       '--data.cache_dir', f'{TMP}/cache',
       '--data.config_path', f'{W}/voz/pt_BR-ei_pe-medium.onnx.json',
       '--data.batch_size', '16',
       '--data.length_bucketing', 'true',
       '--data.num_test_examples', '10',
       '--trainer.max_epochs', str(MAX_EPOCAS),
       '--trainer.max_time', TEMPO_SESSAO,
       '--trainer.default_root_dir', f'{W}/treino',
       '--trainer.accelerator', 'gpu', '--trainer.devices', '1'] + args_ini
os.makedirs(f'{W}/voz', exist_ok=True)
print('$', ' '.join(cmd), flush=True)
r = subprocess.run(cmd, cwd=f'{TMP}/piper')
print('treino terminou com código', r.returncode, flush=True)

# 4) exportar o último checkpoint e sintetizar frases do canal
ultimo = sorted(glob.glob(f'{W}/treino/**/last.ckpt', recursive=True), key=os.path.getmtime)
rel = {'dados': info, 'codigo_treino': r.returncode, 'horas_sessao': round((time.time() - T0) / 3600, 2)}
if not ultimo:
    rel['erro'] = 'treino não salvou checkpoint (nenhuma época rodou?)'
if ultimo:
    sh(f'{sys.executable} -m piper_tts.train.export_onnx --checkpoint "{ultimo[-1]}" '
       f'--output-file {W}/voz/pt_BR-ei_pe-medium.onnx', cwd=f'{TMP}/piper')
    os.makedirs(f'{W}/amostras', exist_ok=True)
    frases = ['Bora de raio-x.',
              'Uma onda de quatro metros bateu no costão e virou um jato de baixo pra cima.',
              'Parece nada, né? Mas é a mesma coisa que uma caixa-d\'água cheia em cima da laje.',
              'De boa mesmo é em cima de parede ou viga.',
              'Agora me conta: você já tinha reparado nisso?']
    for k, fr in enumerate(frases):
        subprocess.run([sys.executable, '-m', 'piper', '-m', f'{W}/voz/pt_BR-ei_pe-medium.onnx',
                        '-f', f'{W}/amostras/frase{k}.wav', '--', fr], cwd=f'{TMP}/piper', check=False)
    rel['checkpoint'] = ultimo[-1]
    try:
        ck = torch.load(ultimo[-1], map_location='cpu', weights_only=False)
        rel['epoca'] = ck.get('epoch'); rel['passo'] = ck.get('global_step')
    except Exception as e:
        rel['epoca'] = f'? ({e})'
# QA de semelhança: a voz gerada não pode soar como nenhum deputado do treino
try:
    import numpy as np
    import soundfile as sf
    from transformers import AutoFeatureExtractor, WavLMForXVector
    cz = glob.glob('/kaggle/input/**/centroides.npz', recursive=True) + glob.glob(f'{TMP}/base/**/centroides.npz', recursive=True)
    cent = dict(np.load(cz[0]))
    fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
    spk = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').eval()
    sims = {}
    for wav in sorted(glob.glob(f'{W}/amostras/*.wav')):
        a, sr = sf.read(wav, dtype='float32')
        a = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                           capture_output=True, check=True).stdout
        x = fe(np.frombuffer(a, dtype=np.float32), sampling_rate=16000, return_tensors='pt')
        with torch.no_grad():
            e = spk(**x).embeddings.squeeze().numpy()
        e = e / np.linalg.norm(e)
        dep, v = max(((k, float(e @ c)) for k, c in cent.items()), key=lambda kv: kv[1])
        sims[os.path.basename(wav)] = {'mais_parecido': dep, 'cos': round(v, 3)}
    rel['qa_semelhanca'] = {'limite': 0.90, 'por_amostra': sims,
                            'aprovado': bool(sims) and all(v['cos'] < 0.90 for v in sims.values())}
except Exception as e:
    rel['qa_semelhanca'] = f'não rodou: {e}'
json.dump(rel, open(f'{W}/relatorio_treino.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(rel, ensure_ascii=False, indent=1))
