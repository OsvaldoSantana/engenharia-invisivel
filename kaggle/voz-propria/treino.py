"""SUSPENSO em 26/12/2026: main() para antes de qualquer download. A base abaixo não tem autorização específica para voz
sintética. Fica só como registro do método. Para um treino novo, ver o portão em docs/M1_VOZ.md.

Kaggle (GPU): voz própria do canal, em português do Brasil com sotaque natural, sem ser a voz de ninguém.

Base: Common Voice 22 (CC0-1.0), gravado por voluntários que doaram a voz ao domínio público. Nenhum áudio de
deputado, podcast ou YouTube. A regra do Common Voice proíbe identificar falante: aqui eles são só B00, B01…
Método: Piper com vários falantes, partindo da faber. Os homens que declararam sotaque nordestino formam UM grupo
("NE"); os outros brasileiros entram separados. No fim, a voz do canal é a média dos vetores de falante, com peso
maior no grupo NE: um timbre que não existe na base.
Avaliação: 60 falas inéditas do canal, erro de transcrição contra a faber e pior semelhança com qualquer doador.
O áudio fica só na saída privada do Kaggle. O relatório tem números agregados, sem código de falante.
"""
import csv
import glob
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time

HF = 'https://huggingface.co/datasets/fsicoli/common_voice_22_0/resolve/main'
FABER = ('https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/'
         'pt/pt_BR/faber/medium/epoch=1999-step=92000.ckpt')
ROTEIROS = 'https://raw.githubusercontent.com/OsvaldoSantana/engenharia-invisivel/main/roteiros/'
IDS = ['ei-001-pum-mundial', 'ei-002-caixa-dagua-laje', 'ei-003-ciclovia-tim-maia', 'ei-004-pilar-redondo-ou-quadrado']
W, TMP = '/kaggle/working', '/kaggle/temp'
NORDESTE = re.compile(r'nordest|baian|cear|pernamb|para[ií]ba|alago|potiguar|recif|sergip|piau|maranh')
BRASIL = re.compile(r'brasil|paul|sul|ga[uú]ch|carioc|minei|neutro|parana|catarin')
MIN_FALANTE, TETO_FALANTE = 8 * 60, 20 * 60
PESO_NE = 0.6
MAX_EPOCAS, TEMPO = 400, '00:08:45:00'


AUTORIZADO = False      # só muda com base nova, direitos conferidos por pessoa e revisão independente


def grupo(linha):
    """'NE', 'BR' ou None. Só homens, porque a voz do canal é masculina."""
    if not (linha.get('gender') or '').startswith('male'):
        return None
    a = (linha.get('accents') or '').lower()
    if NORDESTE.search(a) and 'paranaense' not in a:
        return 'NE'
    return 'BR' if linha.get('variant') == 'Portuguese (Brasil)' or BRASIL.search(a) else None


def escolher(linhas, dur, semente=11):
    """Devolve [(arquivo, falante, texto, validado)]: NE junto; BR com 8 min ou mais, até 20 min cada."""
    rnd = random.Random(semente); linhas = list(linhas); rnd.shuffle(linhas); por, ne = {}, []
    for r, validado in linhas:
        g, d = grupo(r), dur.get(r['path'], 0)
        if not g or not 2 <= d <= 9 or '|' in r['sentence']:
            continue
        if g == 'NE':
            ne.append((r['path'], 'NE', r['sentence'], validado))
        elif validado:
            por.setdefault(r['client_id'], []).append((r['path'], r['sentence'], d))
    sel = ne
    bons = sorted(k for k, v in por.items() if sum(x[2] for x in v) >= MIN_FALANTE)
    for n, k in enumerate(bons):
        soma = 0
        for path, frase, d in por[k]:
            if soma + d > TETO_FALANTE:
                break
            soma += d; sel.append((path, f'B{n:02d}', frase, True))
    return sel


def misturar(emb, mapa, peso_ne=PESO_NE):
    """Média dos vetores de falante; o resultado ocupa a posição 0."""
    ne = emb[mapa['NE']]; outros = [emb[i] for f, i in sorted(mapa.items()) if f != 'NE']
    novo = emb.clone(); novo[0] = peso_ne * ne + (1 - peso_ne) * sum(outros) / len(outros)
    return novo


def norm(s):
    import unicodedata
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', s).split())


def cer(ref, hip):
    a, b = norm(ref), norm(hip); ant = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        at = [i]
        for j, y in enumerate(b, 1):
            at.append(min(ant[j] + 1, at[-1] + 1, ant[j - 1] + (x != y)))
        ant = at
    return ant[-1] / max(1, len(a))


def sh(cmd, **kw):
    print('$', cmd.split('&&')[0][:160], flush=True); subprocess.run(cmd, shell=True, check=True, **kw)


def main():
    if not AUTORIZADO:
        raise SystemExit('treino suspenso: base sem autorização específica para voz sintética; nada foi baixado')
    import urllib.request
    import numpy as np
    import torch
    t0 = time.time(); rel = {'base': 'Common Voice 22, CC0-1.0 (voz doada por voluntários)', 'peso_ne': PESO_NE}
    for d in (f'{TMP}/cv', f'{TMP}/wav', f'{W}/voz', f'{W}/amostras'):
        os.makedirs(d, exist_ok=True)
    csv.field_size_limit(10 ** 9)

    # 1) dados
    for s in ('train', 'dev', 'test', 'other', 'clip_durations'):
        sh(f'curl -sSL --retry 5 -f -o {TMP}/{s}.tsv {HF}/transcript/pt/{s}.tsv')
    dur = {r[0]: float(r[1]) / 1000 for r in csv.reader(open(f'{TMP}/clip_durations.tsv'), delimiter='\t') if r[1:] and r[1].isdigit()}
    linhas = [(r, s != 'other') for s in ('train', 'dev', 'test', 'other')
              for r in csv.DictReader(open(f'{TMP}/{s}.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)]
    sel = escolher(linhas, dur)
    for s in ('train', 'dev', 'test', 'other'):
        sh(f'curl -sSL --retry 5 -f {HF}/audio/pt/{s}/pt_{s}_0.tar | tar xf - -C {TMP}/cv')
    onde = {os.path.basename(p): p for p in glob.glob(f'{TMP}/cv/**/*.mp3', recursive=True)}

    # transcrição confere as frases que a comunidade ainda não validou, e depois mede a voz pronta
    from transformers import AutoFeatureExtractor, WavLMForXVector, pipeline
    asr = pipeline('automatic-speech-recognition', 'openai/whisper-large-v3-turbo', torch_dtype=torch.float16, device=0)

    def ouvir(arqs):
        return [o['text'] for o in asr(arqs, batch_size=16, generate_kwargs={'language': 'portuguese', 'task': 'transcribe'})]
    duvida = [x for x in sel if not x[3] and x[0] in onde]
    ruins = {x[0] for x, t in zip(duvida, ouvir([onde[x[0]] for x in duvida])) if cer(x[2], t) > 0.12} if duvida else set()
    usados = []
    for path, f, texto, _ in sel:
        if path in ruins or path not in onde:
            continue
        w = f'{TMP}/wav/{path[:-4]}.wav'
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', onde[path], '-af',
                            'highpass=f=60,silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
                            'silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-20:TP=-3',
                            '-ac', '1', '-ar', '22050', w])
        if r.returncode == 0 and os.path.getsize(w) > 44100:
            usados.append((os.path.basename(w), f, texto, os.path.getsize(w) / 44100))
    falantes = sorted({u[1] for u in usados})
    with open(f'{TMP}/metadata.csv', 'w', encoding='utf-8') as fo:
        for u in usados:
            fo.write('|'.join(u[:3]) + '\n')
    por = {f: sum(u[3] for u in usados if u[1] == f) for f in falantes}
    rel['dados'] = {'frases': len(usados), 'horas': round(sum(por.values()) / 3600, 2), 'vozes_no_modelo': len(falantes),
                    'minutos_nordeste': round(por.get('NE', 0) / 60, 1), 'descartadas_por_transcricao': len(ruins)}
    print(json.dumps(rel, ensure_ascii=False), flush=True)
    del asr; torch.cuda.empty_cache()

    # 2) treino
    sh('apt-get -qq update >/dev/null && apt-get -qq install -y build-essential cmake ninja-build >/dev/null')
    sh(f'git clone -q --depth 1 https://github.com/OHF-voice/piper1-gpl.git {TMP}/piper')
    p = f'{TMP}/piper'
    sh(f'{sys.executable} -m pip install -q -e ".[train]"', cwd=p); sh('bash ./build_monotonic_align.sh', cwd=p)
    sh(f'{sys.executable} setup.py build_ext --inplace', cwd=p)
    sh(f'curl -sSL --retry 5 -f -o {TMP}/faber.ckpt "{FABER}"')
    cfg = f'{W}/voz/ei_propria.onnx.json'
    ini = time.time()
    r = subprocess.run([sys.executable, '-m', 'piper_tts.train', 'fit', '--data.voice_name', 'ei_propria',
                        '--data.csv_path', f'{TMP}/metadata.csv', '--data.audio_dir', f'{TMP}/wav', '--model.sample_rate', '22050',
                        '--data.espeak_voice', 'pt-br', '--data.cache_dir', f'{TMP}/cache', '--data.config_path', cfg,
                        '--data.batch_size', '16', '--data.length_bucketing', 'true', '--data.num_test_examples', '5',
                        '--data.num_speakers', str(len(falantes)), '--model.num_speakers', str(len(falantes)),
                        '--trainer.max_epochs', str(MAX_EPOCAS), '--trainer.max_time', TEMPO,
                        '--trainer.default_root_dir', f'{W}/treino', '--trainer.accelerator', 'gpu', '--trainer.devices', '1',
                        '--model.warmstart_ckpt', f'{TMP}/faber.ckpt'], cwd=p)
    rel['treino'] = {'codigo': r.returncode, 'horas': round((time.time() - ini) / 3600, 2)}
    ult = sorted(glob.glob(f'{W}/treino/**/last.ckpt', recursive=True), key=os.path.getmtime)
    if not ult:
        rel['erro'] = 'sem checkpoint'
    else:
        try:
            avaliar(rel, ult[-1], cfg, usados, p)
        except Exception as e:
            rel['erro'] = f'avaliação: {type(e).__name__}: {str(e)[:200]}'
    rel['horas_total'] = round((time.time() - t0) / 3600, 2)
    json.dump(rel, open(f'{W}/relatorio.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(rel, ensure_ascii=False, indent=1))
    if rel.get('erro'):
        raise SystemExit(1)


def avaliar(rel, ckpt, cfg, usados, p):
    import urllib.request
    import numpy as np
    import torch
    from transformers import AutoFeatureExtractor, WavLMForXVector, pipeline
    ck = torch.load(ckpt, map_location='cpu', weights_only=False)
    rel['treino'].update(epoca=ck.get('epoch'), passo=ck.get('global_step'))
    mapa = json.load(open(cfg))['speaker_id_map']
    chave = next(k for k in ck['state_dict'] if k.endswith('emb_g.weight'))
    ck['state_dict'][chave] = misturar(ck['state_dict'][chave], mapa)
    torch.save(ck, f'{TMP}/mistura.ckpt')
    onnx = f'{W}/voz/ei_propria.onnx'
    sh(f'{sys.executable} -m piper_tts.train.export_onnx --checkpoint {TMP}/mistura.ckpt --output-file {onnx}', cwd=p)
    rel['sha256'] = hashlib.sha256(open(onnx, 'rb').read()).hexdigest()
    # a faber sai do mesmo programa, para a comparação ser justa
    sh(f'{sys.executable} -m piper.download_voices --download-dir {TMP}/faber pt_BR-faber-medium', cwd=p)
    falas = []
    for i in IDS:
        falas += [c['fala'] for c in json.load(urllib.request.urlopen(ROTEIROS + i + '.json'))['cenas']]
    treino = {norm(u[2]) for u in usados}
    falas = [f for f in dict.fromkeys(falas) if norm(f) not in treino and len(f) > 25][:60]
    asr = pipeline('automatic-speech-recognition', 'openai/whisper-large-v3-turbo', torch_dtype=torch.float16, device=0)
    fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
    spk = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').eval().cuda()

    def vetor(wav):
        a = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        x = fe(np.frombuffer(a, dtype=np.float32), sampling_rate=16000, return_tensors='pt')
        with torch.no_grad():
            e = spk(**{k: v.cuda() for k, v in x.items()}).embeddings.squeeze().cpu().numpy()
        return e / np.linalg.norm(e)
    cent = {}
    for f in sorted({u[1] for u in usados}):
        vs = [vetor(f'{TMP}/wav/{u[0]}') for u in [u for u in usados if u[1] == f][:40]]
        m = np.mean(vs, axis=0); cent[f] = m / np.linalg.norm(m)
    rel['frases'] = len(falas); rel['frases_ineditas'] = True
    for nome, modelo in (('propria', onnx), ('faber', f'{TMP}/faber/pt_BR-faber-medium.onnx')):
        arqs = []
        for k, fala in enumerate(falas):
            w = f'{W}/amostras/{nome}_{k:02d}.wav'; arqs.append(w)
            extra = ['--speaker', '0'] if nome == 'propria' else []
            subprocess.run([sys.executable, '-m', 'piper', '-m', modelo, *extra, '-f', w, '--', fala], cwd=p, check=True)
        txt = [o['text'] for o in asr(arqs, batch_size=16, generate_kwargs={'language': 'portuguese', 'task': 'transcribe'})]
        vs = [vetor(a) for a in arqs]; pior = [max(float(v @ c) for c in cent.values()) for v in vs]
        eu = np.mean(vs, axis=0); eu /= np.linalg.norm(eu)
        rel[nome] = {'cer': round(float(np.mean([cer(a, b) for a, b in zip(falas, txt)])), 4),
                     'semelhanca_max': round(max(pior), 3), 'semelhanca_mediana': round(float(np.median(pior)), 3),
                     'semelhanca_da_voz_media': round(max(float(eu @ c) for c in cent.values()), 3),
                     'consistencia': round(float(np.mean([v @ eu for v in vs])), 3)}


if __name__ == '__main__':
    main()
