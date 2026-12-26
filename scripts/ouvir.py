"""Ouve o MP4 pronto com um segundo programa e compara com o roteiro e com a legenda. NÃO homologa: aponta onde escutar.

    pip install faster-whisper num2words
    python scripts/ouvir.py saida/ei-001-pum-mundial [...]        # pastas com o MP4 e o relatorio.json

A transcrição é cega: o programa não recebe o roteiro nem lista de palavras. Modelo: Whisper large-v3-turbo (MIT), local.
"""
import difflib
import hashlib
import json
import re
import statistics
import subprocess
import sys
import unicodedata
from pathlib import Path

MODELO, REVISAO = 'deepdml/faster-whisper-large-v3-turbo-ct2', '4df90f75321148c3a29a9e2351b7ddf8f5b115a8'
# Força e massa são grandezas diferentes: 'tf' nunca vira só 'toneladas'. Se o locutor diz 'cinco toneladas' e a tela diz
# '5 tf', isto acusa a diferença, e uma pessoa decide se é o jeito informal de falar ou erro.
MEDIDAS = {'kg': 'quilos', 't': 'toneladas', 'm': 'metros', 'cm': 'centímetros', 'mm': 'milímetros', 'km': 'quilômetros', 'l': 'litros', 'ml': 'mililitros', 'm²': 'metros quadrados', 'm³': 'metros cúbicos',
           'm/s': 'metros por segundo', 'km/h': 'quilômetros por hora', 't/m²': 'toneladas por metro quadrado', 'kg/m³': 'quilos por metro cúbico',
           'tf': 'toneladas de força', 'kgf': 'quilos de força', 'tf/m²': 'toneladas de força por metro quadrado', 'kgf/cm²': 'quilos de força por centímetro quadrado',
           'kgf·cm': 'quilos de força centímetro', 'n·m': 'newtons metro', 'n': 'newtons'}
UNIDADE = '|'.join(re.escape(u) for u in sorted(MEDIDAS, key=len, reverse=True))
CARDINAL = re.compile(r'zero|um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|treze|quatorze|catorze|quinze|dezess\w+|dezoito|dezenove|\w+nta|vinte|cem|cento|\w+(?:c|z|nh)ent[oa]s|mil|\w+lhao|\w+lhoes')
PLURAL = {x: x + 's' for x in 'quilo tonelada metro centimetro milimetro quilometro litro mililitro newton grau'.split()} | {'quilograma': 'quilos', 'quilogramas': 'quilos', 'vez': 'vezes'}
UNIDADES = set(PLURAL.values())
NUMERO = re.compile(CARDINAL.pattern + r'|menos|virgula|forca|segundos?|horas?|' + '|'.join([*PLURAL, *UNIDADES]) + r'|quadrados?|cubicos?|triplo|dobro|metade|minutos?')


def _extenso(inteiro, fracao=''):
    """Número por extenso a partir dos dígitos, sem passar por float: 1,0000000000000001 não vira 1."""
    from num2words import num2words
    fala = num2words(int(inteiro), lang='pt_BR')
    return fala + (' vírgula ' + ' '.join(num2words(int(d), lang='pt_BR') for d in fracao) if fracao.strip('0') else '')


def _padrao(ws):
    """Depois de número, 'um quilo' = '1 kg' e 'duas toneladas' = '2 t'. Fora de número, singular e gênero ficam como estão."""
    out = []
    for w in ws:
        ant = out[-1] if out else ''
        if CARDINAL.fullmatch(ant) and (w in PLURAL or w in UNIDADES):
            w = PLURAL.get(w, w); i = len(out) - 1
            while i >= 0 and (CARDINAL.fullmatch(out[i]) or out[i] in ('e', 'virgula')):
                out[i] = {'uma': 'um', 'duas': 'dois'}.get(out[i], re.sub(r'(c|z|nh)entas$', r'\1entos', out[i])); i -= 1
        elif ant in ('metros', 'centimetros') and w in ('quadrado', 'cubico') and len(out) > 1 and CARDINAL.fullmatch(out[-2]):
            w += 's'
        elif w == 'forca' and ant in ('quilos', 'toneladas'):      # 'quilograma-força' é 'quilo de força'
            out.append('de')
        out.append(w)
    return out


def normal(s):
    def fala(m):      # '1.000.000' é um milhão; '1,5 kg' é um vírgula cinco quilos
        inteiro, _, fracao = m.group(1).replace('.', '').partition(',')
        return f" {_extenso(inteiro, fracao)} {MEDIDAS[m.group(2)] if m.group(2) else ''} "
    s = re.sub(r'(?<!\w)[-−](?=\d)', ' menos ', s.lower()).replace('-', ' ')
    s = re.sub(r'(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)(?:\s*(' + UNIDADE + r')(?![a-zà-ú²³/·]))?', fala, s)
    s = s.replace('%', ' por cento ').replace('m²', ' metros quadrados ').replace('m³', ' metros cúbicos ')
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    return _padrao(re.sub(r'[^a-z0-9 ]', ' ', s).split())


def juntar(palavras):
    """A transcrição parte o número em pedaços: '7' + '.800', '5' + 'kg', '10' + 'm' + '/' + 's', '-' + '5'.

    '7 . 800' e '1 , 5' ficam separados de propósito: podem ser dois números. A diferença aparece e uma pessoa ouve."""
    ps = [(p.strip(), t) for p, t in palavras]; out = []; i = 0
    while i < len(ps):
        q, t = ps[i]; i += 1
        if q in ('-', '−', '+') and i < len(ps) and ps[i][0][:1].isdigit():
            q += ps[i][0]; i += 1
        if re.fullmatch(r'[-−+]?\d[\d.,]*', q):
            if i < len(ps) and re.match(r'[.,]\d', ps[i][0]):
                q += ps[i][0]; i += 1
            for n in (3, 2, 1):      # unidade inteira ou em até três pedaços
                u = ''.join(p for p, _ in ps[i:i + n]).lower()
                if len(ps[i:i + n]) == n and re.fullmatch(f'(?:{UNIDADE})[.,;:!?]*', u):
                    q += ' ' + u; i += n; break
        out.append((q, t))
    return out


def _palavras(lista):
    """[(palavra normalizada, início ou None)]. Só a primeira palavra de cada pedaço tem tempo medido de verdade."""
    return [(w, t if k == 0 else None) for p, t in juntar(lista) for k, w in enumerate(normal(p))]


def _canonico(ps):
    """Aplica o padrão de número e unidade também entre palavras vizinhas ('um' + 'quilo')."""
    out, k = [], 0
    for w in _padrao([w for w, _ in ps]):
        if w == 'de' and k < len(ps) and ps[k][0] == 'forca':      # 'de' acrescentado por _padrao
            out.append((w, None)); continue
        out.append((w, ps[k][1])); k += 1
    return out


def comparar(esperado, ouvido):
    """As duas listas são [(palavra, início)]. Devolve números, trocas e o desvio de tempo das palavras iguais.

    O desvio só usa palavras com tempo próprio nos dois lados. É indício de sincronia, não prova por palavra."""
    a, b = _canonico(_palavras(esperado)), _canonico(_palavras(ouvido))
    sm = difflib.SequenceMatcher(None, [w for w, _ in a], [w for w, _ in b], autojunk=False)
    iguais = [(a[m.a + i][1], b[m.b + i][1]) for m in sm.get_matching_blocks() for i in range(m.size)]; dif = [abs(x - y) for x, y in iguais if x is not None and y is not None]

    def quando(ps, i):
        return next((t for _, t in reversed(ps[:i + 1]) if t is not None), None)
    trocas = []
    for t, i, j, k, m in sm.get_opcodes():
        if t != 'equal':
            aos = quando(a, i) if a else quando(b, k)
            trocas.append({'aos': None if aos is None else round(aos, 1), 'esperado': ' '.join(w for w, _ in a[i:j]), 'ouviu': ' '.join(w for w, _ in b[k:m]),
                           'numero_ou_unidade': any(NUMERO.fullmatch(w) for w, _ in a[i:j] + b[k:m])})
    return {'palavras': len(a), 'iguais': len(iguais), 'aviso': None if a and b else 'sem palavras no roteiro' if not a else 'nada foi ouvido',
            'com_tempo': len(dif), 'desvio_mediano_s': round(statistics.median(dif), 3) if dif else None,
            'fora_de_meio_segundo': sum(1 for d in dif if d > .5), 'trocas': trocas}


def main():
    import numpy as np
    from faster_whisper import WhisperModel
    m = WhisperModel(MODELO, revision=REVISAO, device='cpu', compute_type='int8')
    for pasta in map(Path, sys.argv[1:]):
        mp4 = next(pasta.glob('*.mp4')); rel = json.loads((pasta / 'relatorio.json').read_text(encoding='utf-8'))
        pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp4), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        trechos, _ = m.transcribe(np.frombuffer(pcm, np.float32), language='pt', beam_size=5, word_timestamps=True, condition_on_previous_text=False)
        ouvido = [(w.word, float(w.start)) for t in trechos for w in t.words]
        r = {'id': rel['id'], 'mp4_sha256': hashlib.sha256(mp4.read_bytes()).hexdigest(), 'modelo': f'{MODELO}@{REVISAO}', 'situacao': 'não é homologação',
             **comparar([(p['palavra'], p['inicio']) for p in rel['palavras']], ouvido)}
        (pasta / 'escuta.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f"{r['id']}: {r['iguais']}/{r['palavras']} iguais, desvio mediano {r['desvio_mediano_s']} s, {r['fora_de_meio_segundo']} fora de 0,5 s")
        if r['aviso']:
            print(f"   AVISO: {r['aviso']}")
        for t in r['trocas']:
            print(f"   {'NÚMERO ' if t['numero_ou_unidade'] else ''}{t['aos']} s: «{t['esperado']}» -> «{t['ouviu']}»")


if __name__ == '__main__':
    main()
