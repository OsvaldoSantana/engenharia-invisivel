"""Kaggle (GPU T4 x2): voz pernambucana do Engenharia Invisível com UM timbre só.

Pedido do titular em 26/12/2026 ("Retomar o treino"), depois da medição do PR 91: a voz de 14/12 não copia ninguém no
conjunto, mas o timbre muda de frase para frase, porque 17 vozes entraram num modelo de falante único.

Aqui a base é a mesma (Arquivo da Câmara dos Deputados, CC BY; ~3 h, só homens, ninguém acima de 12%), e o modelo sabe
quem é quem (S00, S01…). No fim, todos os vetores de falante viram a média deles: a voz que sai é uma só, não é de
ninguém da base, e o modelo final não guarda vetor individual.

Dois treinos ao mesmo tempo, um por GPU, na mesma sessão (a cota conta a sessão, não a placa):
  a = parte da faber (CC0)      b = parte do ponto salvo da sessão 2 (já tem o sotaque)
Saída privada: voz/<x>/ (onnx + json), pontos/<x>/last.ckpt, amostras/<x>_NN.wav, relatorio.json (só números).
A voz não entra em vídeo antes de o titular ouvir e aprovar.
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
HORAS_ALVO, TETO = 3.0, 0.12
EPOCAS, TEMPO = (1, '00:00:20:00') if TESTE else (140, '00:09:40:00')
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


def escolher():
    """Mesma escolha do treino de 12/12 (semente 11), agora guardando quem fala, em código."""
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
    alvo = HORAS_ALVO * 3600; por, sel = {}, []
    cota = alvo / max(len({c[1] for c in cand}), 1) * 1.6
    for c in cand:
        if sum(por.values()) >= alvo:
            break
        if por.get(c[1], 0) + c[3] <= min(cota, TETO * alvo):
            por[c[1]] = por.get(c[1], 0) + c[3]; sel.append(c)
    cod = {f: f'S{n:02d}' for n, f in enumerate(sorted(por))}
    with open(f'{TMP}/metadata.csv', 'w', encoding='utf-8') as fo:
        for wav, f, texto, _ in sel:
            fo.write(f'{wav}|{cod[f]}|{texto.replace("|", " ")}\n')
    v = sorted(por.values())
    return wavdir, {'frases': len(sel), 'horas': round(sum(v) / 3600, 2), 'falantes': len(v),
                    'maior_fatia': round(v[-1] / sum(v), 3), 'menor_min': round(v[0] / 60, 1), 'maior_min': round(v[-1] / 60, 1)}


def treinar(x, inicio, wavdir, n, gpu, p):
    """Sobe um treino preso a uma GPU; o registro vai para arquivo."""
    os.makedirs(f'{W}/voz/{x}', exist_ok=True)
    cmd = [sys.executable, '-m', 'piper_tts.train', 'fit', '--data.voice_name', f'ei_pe_{x}',
           '--data.csv_path', f'{TMP}/metadata.csv', '--data.audio_dir', wavdir, '--model.sample_rate', '22050',
           '--data.espeak_voice', 'pt-br', '--data.cache_dir', f'{TMP}/cache_{x}', '--data.config_path', f'{W}/voz/{x}/voz.onnx.json',
           '--data.batch_size', '2' if TESTE else '16', '--data.length_bucketing', 'true', '--data.num_test_examples', '1' if TESTE else '10',
           '--model.num_speakers', str(n),            # data.num_speakers vem ligado a este; passar os dois derruba o treino
           '--trainer.max_epochs', str(EPOCAS), '--trainer.max_time', TEMPO, '--trainer.default_root_dir', f'{TMP}/treino_{x}',
           '--trainer.accelerator', 'cpu' if TESTE else 'gpu', '--trainer.devices', '1', '--trainer.enable_progress_bar', 'false',
           '--model.warmstart_ckpt', inicio] + (['--model.mos_metric', 'none'] if TESTE else [])
    env = {**os.environ, 'CUDA_VISIBLE_DEVICES': str(gpu), 'OMP_NUM_THREADS': '2'}
    print('treino', x, 'na placa', gpu, flush=True)
    return subprocess.Popen(cmd, cwd=p, env=env, stdout=open(f'{W}/treino_{x}.log', 'w'), stderr=subprocess.STDOUT)


def ultimo(x):
    u = sorted(glob.glob(f'{TMP}/treino_{x}/**/last.ckpt', recursive=True), key=os.path.getmtime)
    return u[-1] if u else None


def exportar(x, ponto, p, rel):
    """Troca todos os vetores de falante pela média e exporta."""
    import torch
    ck = torch.load(ponto, map_location='cpu', weights_only=False)
    rel[x].update(epoca=ck.get('epoch'), passo=ck.get('global_step'))
    ks = [k for k in ck['state_dict'] if k.endswith('emb_g.weight')]
    for k in ks:
        e = ck['state_dict'][k]; ck['state_dict'][k] = e.mean(dim=0, keepdim=True).expand_as(e).clone()
    alvo = f'{TMP}/final_{x}.ckpt'; torch.save(ck, alvo); del ck
    sh(f'{sys.executable} -m piper_tts.train.export_onnx --checkpoint {alvo} --output-file {W}/voz/{x}/voz.onnx', cwd=p)
    os.remove(alvo)
    if ks:       # um nome só na configuração final
        c = f'{W}/voz/{x}/voz.onnx.json'; d = json.load(open(c)); d['speaker_id_map'] = {'ei': 0}
        json.dump(d, open(c, 'w'), ensure_ascii=False)


def falar(x, onnx, p):
    lista = f'{TMP}/falas.json'; json.dump([dita(f) for f in FRASES], open(lista, 'w'))
    prog = ('import json,sys,wave\nfrom piper_tts import PiperVoice\nv=PiperVoice.load(sys.argv[1])\n'
            'for k,f in enumerate(json.load(open(sys.argv[2]))):\n'
            ' with wave.open(f"{sys.argv[3]}_{k:02d}.wav","wb") as w: v.synthesize_wav(f,w)\n')
    subprocess.run([sys.executable, '-c', prog, onnx, lista, f'{W}/amostras/{x}'], cwd=p, check=True)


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
    rel = {'a': {'partida': 'faber'}, 'b': {'partida': 'sessao 2'}}
    wavdir, rel['dados'] = escolher(); print('dados:', rel['dados'], flush=True); gravar(rel)
    p = os.environ.get('EI_PIPER', f'{TMP}/piper')
    if not TESTE:
        sh('apt-get -qq update >/dev/null && apt-get -qq install -y build-essential cmake ninja-build >/dev/null')
        sh(f'git clone -q {PIPER} {p} && git -C {p} checkout -q {PIPER_SHA}')
        sh(f'{sys.executable} -m pip install -q -e ".[train]"', cwd=p); sh('bash ./build_monotonic_align.sh', cwd=p)
        sh(f'{sys.executable} setup.py build_ext --inplace', cwd=p)
        sh(f'curl -sSL --retry 5 -f -o {TMP}/faber.ckpt "{FABER}"')
    antigo = sorted(glob.glob(f'{ENT}/**/last.ckpt', recursive=True))[-1]
    faber = os.environ.get('EI_FABER_CKPT', f'{TMP}/faber.ckpt')
    n = rel['dados']['falantes']; ini = time.time(); proc = {}
    for gpu, (x, de) in enumerate((('a', faber), ('b', antigo))):
        proc[x] = treinar(x, de, wavdir, n, gpu, p)
        time.sleep(5 if TESTE else 240)               # o segundo pega pronto o que o primeiro baixou
    guardado = time.time()
    while any(q.poll() is None for q in proc.values()):
        time.sleep(5 if TESTE else 120)
        if time.time() - guardado > 5400:             # cópia de segurança a cada hora e meia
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
        rel[x].update(codigo=q.returncode, horas=round((time.time() - ini) / 3600, 2)); u = ultimo(x)
        print(open(f'{W}/treino_{x}.log', errors='replace').read()[-1500:], flush=True)
        if not u:
            rel[x]['erro'] = 'sem ponto salvo'; continue
        shutil.copy(u, f'{W}/pontos/{x}.ckpt')
        try:
            exportar(x, u, p, rel); falar(x, f'{W}/voz/{x}/voz.onnx', p); vozes.append(x)
        except Exception as e:
            rel[x]['erro'] = f'{type(e).__name__}: {str(e)[:200]}'
        gravar(rel)
    # comparação nas mesmas 50 falas: a voz de 14/12 e a faber de hoje
    for x, f in (('antiga', antigo), ('faber', faber)):
        try:
            rel[x] = {}; os.makedirs(f'{W}/voz/{x}', exist_ok=True)
            c = json.load(open(f'{W}/voz/{(vozes or ["a"])[0]}/voz.onnx.json')); c.update(num_speakers=1, speaker_id_map={})
            json.dump(c, open(f'{W}/voz/{x}/voz.onnx.json', 'w'), ensure_ascii=False)
            exportar(x, f, p, rel); falar(x, f'{W}/voz/{x}/voz.onnx', p); vozes.append(x)
        except Exception as e:
            rel[x]['erro'] = f'{type(e).__name__}: {str(e)[:200]}'
        gravar(rel)
    if not TESTE:
        try:
            transcrever(rel, vozes)
        except Exception as e:
            rel['erro_transcricao'] = f'{type(e).__name__}: {str(e)[:200]}'
    gravar(rel); print(json.dumps(rel, ensure_ascii=False, indent=1))
    if 'erro' in rel['a'] and 'erro' in rel['b']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
