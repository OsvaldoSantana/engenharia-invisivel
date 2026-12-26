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
MEDIDAS = {'kg': 'quilos', 't': 'toneladas', 'm': 'metros', 'cm': 'centímetros', 'mm': 'milímetros', 'km': 'quilômetros', 'l': 'litros', 'ml': 'mililitros', 'm²': 'metros quadrados', 'm³': 'metros cúbicos',
           'm/s': 'metros por segundo', 'km/h': 'quilômetros por hora', 'tf': 'toneladas', 'kgf': 'quilos', 'tf/m²': 'toneladas por metro quadrado', 't/m²': 'toneladas por metro quadrado'}
UNIDADE = '|'.join(re.escape(u) for u in sorted(MEDIDAS, key=len, reverse=True))
NUMERO = re.compile(r'zero|menos|segundos?|quilometros?|um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|treze|quatorze|catorze|quinze|dezess\w+|dezoito|dezenove|\w+nta|vinte|cem|cento|\w+cent[oa]s|mil|\w+lhao|\w+lhoes|'
                    r'metros?|centimetros?|milimetros?|mililitros?|litros?|quilos?|toneladas?|graus?|vezes|quadrados?|cubicos?|triplo|dobro|metade')


def normal(s):
    from num2words import num2words
    def fala(m):      # '1.000.000' é um milhão; '1,5 kg' é um vírgula cinco quilos
        x = m.group(1).replace('.', '').replace(',', '.'); n = num2words(float(x) if '.' in x else int(x), lang='pt_BR')
        return f" {n} {MEDIDAS[m.group(2)] if m.group(2) else ''} "
    s = re.sub(r'(?<!\w)[-−](?=\d)', ' menos ', s.lower()).replace('-', ' '); s = re.sub(r'(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)(?:\s*(' + UNIDADE + r')(?![a-zà-ú²³/]))?', fala, s)
    s = s.replace('%', ' por cento ').replace('m²', ' metros quadrados ').replace('m³', ' metros cúbicos ')
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9 ]', ' ', s).split()


def juntar(palavras):
    """A transcrição parte o número em pedaços: '7' + '.800' e '5' + 'kg' são uma coisa só; '-' solto vale para o número seguinte."""
    out = []
    for p, t in palavras:
        antes = out[-1][0].strip() if out else ''; q = p.strip()
        if (re.fullmatch(r'[-−]?\d[\d.,]*', antes) and (re.match(r'[.,]\d', q) or re.fullmatch(f'(?:{UNIDADE})[.,;:!?]*', q.lower()))) or (antes in ('-', '−') and q[:1].isdigit()):
            out[-1] = (antes + q, out[-1][1])
        else:
            out.append((p, t))
    return out


def comparar(esperado, ouvido):
    """As duas listas são [(palavra, início)]. Devolve números, trocas e o desvio de tempo das palavras iguais."""
    a = [(w, t) for p, t in juntar(esperado) for w in normal(p)]; b = [(w, t) for p, t in juntar(ouvido) for w in normal(p)]
    sm = difflib.SequenceMatcher(None, [w for w, _ in a], [w for w, _ in b], autojunk=False)
    iguais = [(a[m.a + i][1], b[m.b + i][1]) for m in sm.get_matching_blocks() for i in range(m.size)]; dif = [abs(x - y) for x, y in iguais]
    trocas = [{'aos': round(a[min(i, len(a) - 1)][1], 1), 'esperado': ' '.join(w for w, _ in a[i:j]), 'ouviu': ' '.join(w for w, _ in b[k:m]),
               'numero_ou_unidade': any(NUMERO.fullmatch(w) for w, _ in a[i:j] + b[k:m])} for t, i, j, k, m in sm.get_opcodes() if t != 'equal']
    return {'palavras': len(a), 'iguais': len(iguais), 'desvio_mediano_s': round(statistics.median(dif), 3) if dif else None,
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
        for t in r['trocas']:
            print(f"   {'NÚMERO ' if t['numero_ou_unidade'] else ''}{t['aos']} s: «{t['esperado']}» -> «{t['ouviu']}»")


if __name__ == '__main__':
    main()
