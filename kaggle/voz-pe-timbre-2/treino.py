"""Kaggle (GPU T4 x2), rodada 2 da voz pernambucana do Engenharia Invisível: segurar a pronúncia.

Rodada 1 (27/12/2026): o timbre ficou mais firme, mas a voz ainda erra mais palavras que a faber (15% contra 9% em 50 falas).
Ideia: a própria faber (CC0) entra como mais um falante, lendo cerca de 1 h de texto, com falas do canal fora do teste. Assim o
modelo não esquece a pronúncia dela, e a voz final pode ser uma mistura: a média dos falantes de PE com um tanto da faber.
  c = parte da melhor da rodada 1 (b), 3 h de PE + faber       d = igual, com as falas de PE limpas antes (eco e ruído)
A limpeza responde à escuta do titular em 30/12 (som de plenário): WPE (eco) e DPDFNet 48 kHz (ruído e resto do eco).
Ensaio com eco fabricado sobre voz limpa: a distância para o original caiu de 2,19 para 0,85 (sala média) e de 3,01 para 1,15 (sala grande).
Cada uma sai em três misturas (100, 70 e 50% de PE) e em dois níveis de ruído na síntese. Modelo final sem vetor individual.
Saída privada. A voz não entra em vídeo antes de o titular ouvir e aprovar.
"""
import glob
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import unicodedata

T0 = time.time()
ENT = os.environ.get('EI_ENT', '/kaggle/input')
W = os.environ.get('EI_W', '/kaggle/working')
TMP = os.environ.get('EI_TMP', '/kaggle/temp')
TESTE = bool(os.environ.get('EI_TESTE'))          # ensaio local, em CPU, com base de mentira
TETO = 0.12
VARIANTES = {'c': (3.0, 100), 'd': (3.0, 100)}     # horas de PE e épocas (cabem em ~9 h)
DPDF = 'https://github.com/k2-fsa/sherpa-onnx/releases/download/speech-enhancement-models/dpdfnet2_48khz_hr.onnx'
TEMPO = '00:00:20:00' if TESTE else '00:09:40:00'
MISTURAS = (100, 70, 50)                            # % da média de PE; o resto é a faber
RUIDOS = {'n': (0.667, 0.8), 'k': (0.333, 0.4)}     # normal e calma
EI_TAR = 'https://codeload.github.com/OsvaldoSantana/engenharia-invisivel/tar.gz/bcfd53d4c17655a02c2f2abeef5d3414c7d6eee1'
FALAS_FABER = 12 if TESTE else 900
# A jsonargparse 5.0.0 (31/12/2026) tirou o que o lightning usa, e o envio de 01/01/2027 caiu por isso. Versões do ensaio, fixas:
FIXOS = '"lightning==2.6.6" "jsonargparse[signatures]==4.55.0"'
PIPER = 'https://github.com/OHF-voice/piper1-gpl.git'
PIPER_SHA = '5c537beb366e6bec94f217a8a8953362d68b9922'
FABER = ('https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/'
         'pt/pt_BR/faber/medium/epoch=1999-step=92000.ckpt')
PRONUNCIA = {'spoiler': 'spóiler', 'rodinha': '[[xɔdʒˈiɲɐ]]', 'rodinhas': '[[xɔdʒˈiɲɐs]]'}   # de config/pronuncia.json
# 50 falas do canal (5 por roteiro), nenhuma na base
FRASES = [
    "E se todo mundo do planeta peidasse ao mesmo tempo?",
    "Agora multiplica isso pela humanidade inteira.",
    "Hidrogênio, gás carbônico, nitrogênio. E, em algumas pessoas, metano.",
    "Agora vem a parte estranha.",
    "E enquanto você via esse vídeo, elas já soltaram mais da metade do pum mundial.",
    "Sabe quanto pesa uma caixa-d'água de mil litros em cima da laje?",
    "E esse canto é um círculo com um metro e dezesseis de largura.",
    "Ele passa pela laje, vai pra viga ou pra parede que foi feita pra isso, e chega na fundação.",
    "Por isso não existe lugar mágico que serve pra toda casa.",
    "Agora me conta: alguém calculou o lugar da sua?",
    "Como uma onda conseguiu arrancar uma ciclovia de concreto?",
    "A pista era feita de placas de concreto, os tabuleiros, apoiadas em cima de pilares.",
    "Com o mar de ressaca, a água sobe espremida entre as pedras e vira um jato.",
    "Foi essa a explicação do conselho de engenharia: a onda bateu por baixo e virou o tabuleiro.",
    "Toda vez que uma onda bater numa pedra, lembra: ela também empurra pra cima.",
    "Pilar redondo ou quadrado: qual aguenta mais?",
    "Num pilar curto, com o mesmo aço e o peso bem no meio, o que manda é a área. E ela é igual.",
    "Terceiro round, o que ninguém vê. Apertado de cima, o concreto quer estufar pros lados.",
    "A água bate de cara no quadrado. No redondo ela desvia, e costuma empurrar menos.",
    "Agora me conta: o pilar da sua casa é de que formato?",
    "Por que a ponte tem um rasgo no asfalto?",
    "Num trecho de cem metros, trinta graus a mais dão uns três centímetros.",
    "É como um adulto inteiro em pé em cima da sua unha.",
    "Os dentes deslizam, e a roda passa por cima sem afundar.",
    "Agora me conta: na sua cidade, qual ponte faz mais tum-tum?",
    "Como fazem um pilar de ponte dentro do rio?",
    "Só que ela ainda tá cheia. E a obra começa assim mesmo.",
    "Esse tampão fecha o fundo. Só quando ele chega na resistência do projeto, e a equipe libera, é que ligam a bomba.",
    "É por isso que tem essas escoras atravessadas, calculadas no projeto. Sem elas, a parede pode fechar.",
    "Agora me conta: qual dessas peças não deixa o rio entrar?",
    "Tábua deitada ou em pé: qual dobra menos?",
    "Em pé, desce três milímetros. Quase nem mexe.",
    "Bem no meio da altura, quase não tem aperto nem esticão.",
    "Só tem um porém. Em pé e solta, ela tomba fácil.",
    "E aí, já reparou que viga costuma ser mais alta que larga?",
    "Por que a tampa do bueiro é redonda?",
    "Só que todo quadrado tem um atalho: a diagonal.",
    "Mede de um lado, mede do outro, mede torto. A largura é sempre a mesma.",
    "E na hora de fechar, qualquer giro encaixa.",
    "Agora me conta: na sua rua, a tampa é redonda ou quadrada?",
    "O que empurra mais uma barragem: um lago gigante ou uma piscina?",
    "Bora de raio-x. Lá em cima, quase nada. Quanto mais fundo, mais ela empurra.",
    "Mesma fundura, mesma largura de parede. O empurrão da água é o mesmo.",
    "Porque tem o dobro de parede molhada, e o dobro de pressão no fundo.",
    "Agora me conta: você tinha apostado no lago?",
    "Por que a maçaneta fica longe da dobradiça?",
    "Ela fica a setenta e cinco centímetros da dobradiça.",
    "Dois com setenta e cinco dá cento e cinquenta. Dez com quinze, a mesma coisa.",
    "Só que nada vem de graça. Sem contar o atrito, na maçaneta a mão faz menos força, mas anda mais.",
    "Agora me conta: já empurrou uma porta do lado errado?",
]


def sh(cmd, **kw):
    print('$', cmd[:200], flush=True)
    subprocess.run(cmd, shell=True, check=True, **kw)


def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', s).split())


def distancia(a, b):
    ant = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        at = [i]
        for j, y in enumerate(b, 1):
            at.append(min(ant[j] + 1, at[-1] + 1, ant[j - 1] + (x != y)))
        ant = at
    return ant[-1]


def dita(frase):
    return re.sub(r"[\wÀ-ÿ'-]+", lambda m: PRONUNCIA.get(m.group(0).lower(), m.group(0)), frase)


def base():
    """Falas de homens, de 2 a 8 s, na mesma ordem sorteada de 12/12 (semente 11), e as frases que servem de texto para a faber."""
    import soundfile as sf
    achados = glob.glob(f'{ENT}/**/metadata_falantes.csv', recursive=True)
    if not achados:
        for t in glob.glob(f'{ENT}/**/*.tar', recursive=True):
            os.makedirs(f'{TMP}/base', exist_ok=True)
            subprocess.run(['tar', '-xf', t, '-C', f'{TMP}/base'], check=True)
        achados = glob.glob(f'{TMP}/base/**/metadata_falantes.csv', recursive=True)
    wavdir = os.path.join(os.path.dirname(achados[0]), 'wavs')
    cand = []
    for l in open(achados[0], encoding='utf-8'):
        if not l.strip():
            continue
        wav, falante, sexo, texto = l.rstrip('\n').split('|', 3)
        if sexo == 'M':
            d = sf.info(os.path.join(wavdir, wav)).duration
            if 2.0 <= d <= 8.0:
                cand.append((wav, falante, texto, d))
    random.seed(11); random.shuffle(cand)
    return wavdir, cand


def escolher(x, cand, horas, faladas, limpa=None):
    """Seleção equilibrada; a faber entra por último, com o código CANAL, e fica com o último número."""
    alvo = horas * 3600; por, sel = {}, []
    cota = alvo / max(len({c[1] for c in cand}), 1) * 1.6
    for c in cand:
        if sum(por.values()) >= alvo:
            break
        if por.get(c[1], 0) + c[3] <= min(cota, max(TETO * alvo, 0.5 * alvo if TESTE else 0)):
            por[c[1]] = por.get(c[1], 0) + c[3]; sel.append(c)
    cod = {f: f'S{n:02d}' for n, f in enumerate(sorted(por))}
    if limpa:
        limpar([c[0] for c in sel], *limpa); sel = [(f'{limpa[1]}/{c[0]}', *c[1:]) for c in sel]
    with open(f'{TMP}/metadata_{x}.csv', 'w', encoding='utf-8') as fo:
        for wav, f, texto, _ in sel:
            fo.write(f'{wav}|{cod[f]}|{texto.replace("|", " ").replace(chr(34), "")}\n')
        for wav, texto, _ in faladas:
            fo.write(f'{wav}|CANAL|{texto}\n')
    v = sorted(por.values())
    return {'frases': len(sel), 'horas': round(sum(v) / 3600, 2), 'falantes': len(v), 'maior_fatia': round(v[-1] / sum(v), 3),
            'horas_faber': round(sum(z[2] for z in faladas) / 3600, 2)}


LIMPA = '''
import json, sys, os, numpy as np, soundfile as sf, sherpa_onnx as so
from scipy.signal import resample_poly
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft, istft
lista, de, para, modelo, k, n = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
d = so.OfflineSpeechDenoiser(so.OfflineSpeechDenoiserConfig(model=so.OfflineSpeechDenoiserModelConfig(
    dpdfnet=so.OfflineSpeechDenoiserDpdfNetModelConfig(model=modelo), num_threads=1)))
for a in lista[k::n]:
    x, sr = sf.read(f'{de}/{a}', dtype='float32'); m = len(x)
    Y = stft(x[None], size=512, shift=128)
    x = istft(wpe(Y.transpose(2, 0, 1), taps=12, delay=3, iterations=3, statistics_mode='full').transpose(1, 2, 0), size=512, shift=128)[0][:m]
    r = d.run(x.astype('float32'), sr); y = resample_poly(np.array(r.samples), sr, r.sample_rate)[:m]
    y = np.pad(y, (0, m - len(y))); sf.write(f'{para}/{a}', y / (np.abs(y).max() + 1e-9) * .89, sr, subtype='PCM_16')
'''


def limpar(arqs, de, para, modelo):
    """Limpa as falas em 4 processos; quem falhar derruba a rodada logo no começo, antes de gastar GPU."""
    t = time.time(); os.makedirs(para, exist_ok=True); json.dump(arqs, open(f'{para}/lista.json', 'w'))
    env = {**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}
    ps = [subprocess.Popen([sys.executable, '-c', LIMPA, f'{para}/lista.json', de, para, modelo, str(k), '4'], env=env,
                           stdout=subprocess.DEVNULL, stderr=open(f'{W}/limpeza_{k}.log', 'w')) for k in range(4)]
    assert all(q.wait() == 0 for q in ps), 'limpeza falhou'
    assert all(os.path.getsize(f'{para}/{a}') > 1000 for a in arqs)
    print('limpas', len(arqs), 'falas em', round((time.time() - t) / 60, 1), 'min', flush=True)


def faber_le(onnx, cand, p):
    """A faber lê falas do canal que não estão no teste e frases variadas da base; devolve [(arquivo, texto, segundos)]."""
    import soundfile as sf
    textos = []
    if not TESTE:
        sh(f'mkdir -p {TMP}/ei && curl -sSL --retry 5 -f "{EI_TAR}" | tar xz -C {TMP}/ei --strip-components 1')
        for r in sorted(glob.glob(f'{TMP}/ei/roteiros/*.json')):
            textos += [c.get('fala') or '' for c in json.load(open(r, encoding='utf-8')).get('cenas', [])]
    teste = {norm(f) for f in FRASES}
    textos = [t for t in dict.fromkeys(textos) if 12 <= len(t) <= 160 and norm(t) not in teste]
    rel = len(textos); r = random.Random(5); outros = [c[2] for c in cand if 40 <= len(c[2]) <= 130]; r.shuffle(outros)
    textos = [dita(t.replace('|', ' ').replace('"', '')) for t in (textos + outros)[:FALAS_FABER]]
    d = f'{TMP}/faber_le'; os.makedirs(d, exist_ok=True); json.dump(textos, open(f'{d}/t.json', 'w'))
    prog = ('import json,sys,wave\nfrom piper_tts import PiperVoice\nv=PiperVoice.load(sys.argv[1])\n'
            'for k,f in enumerate(json.load(open(sys.argv[2]))):\n'
            ' with wave.open(f"{sys.argv[3]}/f{k:04d}.wav","wb") as w: v.synthesize_wav(f,w)\n')
    subprocess.run([sys.executable, '-c', prog, onnx, f'{d}/t.json', d], cwd=p, check=True)
    print('faber leu', len(textos), 'textos,', min(rel, len(textos)), 'do canal', flush=True)
    return [(f'{d}/f{k:04d}.wav', t, sf.info(f'{d}/f{k:04d}.wav').duration) for k, t in enumerate(textos)]


def partida(ponto, n):
    """Ponto da rodada 1 com um lugar a mais na tabela de falantes: o da faber começa na média dos outros."""
    import torch
    ck = torch.load(ponto, map_location='cpu', weights_only=False)
    for k in [k for k in ck['state_dict'] if k.endswith('emb_g.weight')]:
        e = ck['state_dict'][k]; assert len(e) == n, (len(e), n)
        ck['state_dict'][k] = torch.cat([e, e.mean(dim=0, keepdim=True)])
    alvo = f'{TMP}/partida.ckpt'; torch.save({'state_dict': ck['state_dict']}, alvo); return alvo


def treinar(x, inicio, wavdir, n, gpu, p, epocas):
    """Sobe um treino preso a uma GPU; o registro vai para arquivo."""
    os.makedirs(f'{W}/voz/{x}', exist_ok=True)
    cmd = [sys.executable, '-m', 'piper_tts.train', 'fit', '--data.voice_name', f'ei_pe_{x}',
           '--data.csv_path', f'{TMP}/metadata_{x}.csv', '--data.audio_dir', wavdir, '--model.sample_rate', '22050',
           '--data.espeak_voice', 'pt-br', '--data.cache_dir', f'{TMP}/cache_{x}', '--data.config_path', f'{W}/voz/{x}/voz.onnx.json',
           '--data.batch_size', '2' if TESTE else '16', '--data.length_bucketing', 'true', '--data.num_test_examples', '1' if TESTE else '10',
           '--model.num_speakers', str(n),            # data.num_speakers vem ligado a este; passar os dois derruba o treino
           '--trainer.max_epochs', str(epocas), '--trainer.max_time', TEMPO, '--trainer.default_root_dir', f'{TMP}/treino_{x}',
           '--trainer.accelerator', 'cpu' if TESTE else 'gpu', '--trainer.devices', '1', '--trainer.enable_progress_bar', 'false',
           '--model.warmstart_ckpt', inicio] + (['--model.mos_metric', 'none'] if TESTE else [])
    env = {**os.environ, 'CUDA_VISIBLE_DEVICES': str(gpu), 'OMP_NUM_THREADS': '2'}
    print('treino', x, 'na placa', gpu, flush=True)
    return subprocess.Popen(cmd, cwd=p, env=env, stdout=open(f'{W}/treino_{x}.log', 'w'), stderr=subprocess.STDOUT)


def prova(de, n, wavdir, p):
    """Uma época com poucas falas de cada falante, na placa, antes da limpeza: se o treino não roda, a sessão acaba aqui."""
    linhas = open(f'{TMP}/metadata_c.csv', encoding='utf-8').read().splitlines(); por = {}
    for l in linhas:
        por.setdefault(l.split('|')[1], []).append(l)
    assert len(por) == n, (len(por), n)
    with open(f'{TMP}/metadata_prova.csv', 'w', encoding='utf-8') as fo:
        fo.write('\n'.join(l for v in por.values() for l in v[:6]) + '\n')
    t = time.time(); q = treinar('prova', de, wavdir, n, 0, p, 1).wait()
    if q or not ultimo('prova'):
        print(open(f'{W}/treino_prova.log', errors='replace').read()[-3000:], flush=True)
        raise SystemExit('a prova do treino falhou; parei antes de gastar a sessão')
    shutil.rmtree(f'{TMP}/treino_prova'); shutil.rmtree(f'{W}/voz/prova')
    print('prova do treino ok em', round((time.time() - t) / 60, 1), 'min', flush=True)


def ultimo(x):
    u = sorted(glob.glob(f'{TMP}/treino_{x}/**/last.ckpt', recursive=True), key=os.path.getmtime)
    return u[-1] if u else None


def exportar(nome, ponto, p, pe=100, config=None):
    """Troca todos os vetores pela mesma mistura (pe% da média de PE + o resto da faber, a última linha) e exporta."""
    import torch
    os.makedirs(f'{W}/voz/{nome}', exist_ok=True)
    ck = torch.load(ponto, map_location='cpu', weights_only=False)
    for k in [k for k in ck['state_dict'] if k.endswith('emb_g.weight')]:
        e = ck['state_dict'][k]; m = e[:-1].mean(dim=0) * pe / 100 + e[-1] * (1 - pe / 100)
        ck['state_dict'][k] = m.unsqueeze(0).expand_as(e).clone()
    alvo = f'{TMP}/final.ckpt'; torch.save(ck, alvo); del ck
    sh(f'{sys.executable} -m piper_tts.train.export_onnx --checkpoint {alvo} --output-file {W}/voz/{nome}/voz.onnx 2>/dev/null', cwd=p)
    os.remove(alvo)
    if config:
        d = json.load(open(config)); d['speaker_id_map'] = {'ei': 0} if d.get('num_speakers', 1) > 1 else {}
        json.dump(d, open(f'{W}/voz/{nome}/voz.onnx.json', 'w'), ensure_ascii=False)


def falar(nome, modelo, p):
    """50 falas do teste em cada nível de ruído: amostras/<nome>n_NN.wav e <nome>k_NN.wav."""
    lista = f'{TMP}/falas.json'; json.dump([dita(f) for f in FRASES], open(lista, 'w'))
    prog = ('import json,sys,wave\nfrom piper_tts import PiperVoice,SynthesisConfig\nv=PiperVoice.load(sys.argv[1])\n'
            'for r,(a,b) in json.loads(sys.argv[4]).items():\n c=SynthesisConfig(noise_scale=a,noise_w_scale=b)\n'
            ' for k,f in enumerate(json.load(open(sys.argv[2]))):\n'
            '  with wave.open(f"{sys.argv[3]}{r}_{k:02d}.wav","wb") as w: v.synthesize_wav(f,w,syn_config=c)\n')
    subprocess.run([sys.executable, '-c', prog, modelo, lista, f'{W}/amostras/{nome}', json.dumps(RUIDOS)], cwd=p, check=True)
    return [nome + r for r in RUIDOS]


def transcrever(rel, vozes):
    import torch
    from transformers import pipeline
    asr = pipeline('automatic-speech-recognition', 'openai/whisper-large-v3-turbo', dtype=torch.float16, device=0)
    for x in vozes:
        arqs = sorted(glob.glob(f'{W}/amostras/{x}_*.wav'))
        txt = [o['text'] for o in asr(arqs, batch_size=8, generate_kwargs={'language': 'portuguese', 'task': 'transcribe'})]
        pe = pt = ce = ct = 0; ruins = []
        for f, t in zip(FRASES, txt):
            a, b = norm(f), norm(t); d = distancia(a.split(), b.split()); pe += d; pt += len(a.split()); ce += distancia(a, b); ct += len(a)
            if d:
                ruins.append({'fala': f, 'ouvido': t.strip()})
        rel.setdefault(x, {}).update(erro_palavra=round(pe / pt, 4), erro_letra=round(ce / ct, 4))
        json.dump(ruins, open(f'{W}/ouvido_{x}.json', 'w'), ensure_ascii=False, indent=1)


def gravar(rel):
    rel['horas_total'] = round((time.time() - T0) / 3600, 2)
    json.dump(rel, open(f'{W}/relatorio.json', 'w'), ensure_ascii=False, indent=1)


def main():
    for d in (TMP, f'{W}/amostras', f'{W}/pontos'):
        os.makedirs(d, exist_ok=True)
    rel = {x: {'horas_alvo': h, 'epocas': e} for x, (h, e) in VARIANTES.items()}; gravar(rel)
    p = os.environ.get('EI_PIPER', f'{TMP}/piper')
    if not TESTE:
        sh('apt-get -qq update >/dev/null && apt-get -qq install -y build-essential cmake ninja-build >/dev/null')
        sh(f'git clone -q {PIPER} {p} && git -C {p} checkout -q {PIPER_SHA}')
        sh(f'{sys.executable} -m pip install -q -e ".[train]" {FIXOS}', cwd=p); sh('bash ./build_monotonic_align.sh', cwd=p)
        sh(f'{sys.executable} setup.py build_ext --inplace', cwd=p)
        sh(f'{sys.executable} -c "from lightning.pytorch.cli import LightningArgumentParser as P; P().add_instantiator"')   # cai aqui, no 1º minuto
        sh(f'curl -sSL --retry 5 -f -o {TMP}/faber.ckpt "{FABER}"')
        sh(f'{sys.executable} -m pip install -q nara_wpe sherpa-onnx'); sh(f'curl -sSL --retry 5 -f -o {TMP}/dpdf.onnx "{DPDF}"')
    faber = os.environ.get('EI_FABER_CKPT', f'{TMP}/faber.ckpt')
    melhor = [g for g in glob.glob(f'{ENT}/**/b.ckpt', recursive=True)][0]
    cfg1 = [g for g in glob.glob(f'{ENT}/**/b/voz.onnx.json', recursive=True)][0]
    c = json.load(open(cfg1)); c.update(num_speakers=1, speaker_id_map={}); json.dump(c, open(f'{TMP}/cfg_faber.json', 'w'), ensure_ascii=False)
    exportar('faber', faber, p, config=f'{TMP}/cfg_faber.json')
    wavdir, cand = base(); faladas = faber_le(f'{W}/voz/faber/voz.onnx', cand, p)
    de = None
    for x, (h, _) in VARIANTES.items():
        rel[x].update(escolher(x, cand, 0.03 if TESTE else h, faladas,
                               (wavdir, f'{TMP}/limpas', os.environ.get('EI_DPDF', f'{TMP}/dpdf.onnx')) if x == 'd' else None)); print(x, rel[x], flush=True)
        if not de:
            n = rel[x]['falantes']; de = partida(melhor, n); prova(de, n + 1, wavdir, p)
    gravar(rel)
    assert all(rel[x]['falantes'] == n for x in VARIANTES)
    ini = time.time(); proc = {}
    for gpu, x in enumerate(VARIANTES):
        proc[x] = treinar(x, de, wavdir, n + 1, gpu, p, 1 if TESTE else VARIANTES[x][1])
        time.sleep(5 if TESTE else 240)
    guardado = time.time()
    while any(q.poll() is None for q in proc.values()):
        time.sleep(5 if TESTE else 120)
        if time.time() - guardado > 5400:
            guardado = time.time()
            for x in proc:
                if ultimo(x):
                    try:
                        shutil.copy(ultimo(x), f'{W}/pontos/{x}.tmp'); os.replace(f'{W}/pontos/{x}.tmp', f'{W}/pontos/{x}.ckpt')
                    except OSError as e:
                        print('cópia falhou:', type(e).__name__, flush=True)
            print(f'{(time.time() - ini) / 3600:.1f} h', {x: q.poll() for x, q in proc.items()}, flush=True)
    vozes = []
    for x, q in proc.items():
        rel[x].update(codigo=q.returncode, horas_treino=round((time.time() - ini) / 3600, 2)); u = ultimo(x)
        print(open(f'{W}/treino_{x}.log', errors='replace').read()[-1000:], flush=True)
        if not u:
            rel[x]['erro'] = 'sem ponto salvo'; continue
        shutil.copy(u, f'{W}/pontos/{x}.ckpt')
        for pe in MISTURAS:
            try:
                exportar(f'{x}{pe}', u, p, pe, f'{W}/voz/{x}/voz.onnx.json'); vozes += falar(f'{x}{pe}', f'{W}/voz/{x}{pe}/voz.onnx', p)
            except Exception as e:
                rel[x]['erro'] = f'{type(e).__name__}: {str(e)[:200]}'
        gravar(rel)
    for nome, modelo in (('faber', f'{W}/voz/faber/voz.onnx'), ('b', cfg1[:-5])):       # comparação nas mesmas 50 falas
        try:
            vozes += falar(nome, modelo, p)
        except Exception as e:
            rel['erro_' + nome] = f'{type(e).__name__}: {str(e)[:200]}'
    if not TESTE:
        try:
            transcrever(rel, vozes)
        except Exception as e:
            rel['erro_transcricao'] = f'{type(e).__name__}: {str(e)[:200]}'
    gravar(rel); print(json.dumps(rel, ensure_ascii=False, indent=1))
    if all('erro' in rel[x] for x in VARIANTES):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
