"""Voz Piper por cena, com o tempo de cada palavra (para a legenda palavra por palavra).

Ritmo: cada frase é sintetizada à parte, com pausa conforme a pontuação e velocidade
conforme o papel da frase (pergunta, impacto, número). Pronúncia: config/pronuncia.json.
"""
import json
import os
import re
from pathlib import Path

from ..audiovisual import PIPER_MODEL_SHA256, PIPER_CONFIG_SHA256, ROOT, RATE, file_sha, word_starts

VELOCIDADE_BASE = 0.92                # length_scale: menor = mais rápido
PAUSA = {'?': .38, '!': .32, '.': .26, ':': .24, ';': .2, '': .16}
NUMEROS = re.compile(r'\b(mil|milh(ão|ões)|bilh(ão|ões)|vezes|metros?|litros?|por cento)\b', re.I)


def carregar_pronuncia(caminho=None):
    p = Path(caminho or ROOT / 'config' / 'pronuncia.json')
    if not p.is_file():
        return {}
    d = json.loads(p.read_text(encoding='utf-8'))
    out = {k.lower(): v for k, v in d.items() if not k.startswith('_')}
    for k, v in out.items():
        if len(v.split()) != 1:
            raise ValueError(f'pronúncia de {k!r} precisa ser uma palavra só (a legenda conta palavras)')
    return out


def aplicar_pronuncia(frase, lex):
    def troca(m):
        w = m.group(0); alvo = lex.get(w.lower())
        return alvo if alvo else w
    return re.sub(r"[\wÀ-ÿ'-]+", troca, frase)


def frases(texto):
    """Divide em frases mantendo a pontuação final; não corta números nem abreviações curtas."""
    partes = re.split(r'(?<=[.?!:;])\s+', texto.strip())
    return [p for p in partes if p]


def velocidade(frase, i, total):
    n = len(frase.split())
    ls = VELOCIDADE_BASE
    if frase.endswith('?'):
        ls += .04                      # pergunta: um pouco mais devagar, com intenção
    if NUMEROS.search(frase):
        ls += .05                      # número grande: dá tempo de entender
    if n <= 4:
        ls += .06                      # frase curta de impacto: mais pausada
    if i == total - 1 and total > 1 and n > 4:
        ls -= .02                      # fecho corrido para emendar
    return round(ls, 3)


class Voz:
    def __init__(self, modelo=None, pronuncia=None):
        from piper_tts import PiperVoice, SynthesisConfig
        self._cfg = SynthesisConfig
        path = Path(modelo or os.environ.get('EI_PIPER_MODEL') or ROOT / 'models/piper/pt_BR-faber-medium.onnx')
        if not (path.is_file() and file_sha(path) == PIPER_MODEL_SHA256):
            raise RuntimeError('modelo Piper ausente ou alterado: rode scripts/baixar_voz.py')
        cfg = Path(str(path) + '.json')
        if not (cfg.is_file() and file_sha(cfg) == PIPER_CONFIG_SHA256):
            raise RuntimeError('config do Piper ausente ou alterada')
        self.voice = PiperVoice.load(path, config_path=cfg, include_alignments=True)
        self.lex = carregar_pronuncia(pronuncia)

    def falar(self, texto, cena=None):  # entonacao-opt-in: def falar(self, texto):
        """Retorna (pcm int16 mono 22050 Hz, ([(palavra, t0, t1)], aproximado: bool))."""
        # entonacao-opt-in:inicio (item 7; fora do hash de quem não usa)
        if cena is not None and (cena.get('entonacao')
                                 or cena.get('intencao')
                                 or cena.get('intent')):
            from . import entonacao
            return entonacao.sintetizar(self, cena)
        # entonacao-opt-in:fim
        lista = frases(texto)
        pecas, inicios, pos, aprox_total = [], [], 0, False
        palavras_out = []
        for i, f in enumerate(lista):
            falada = aplicar_pronuncia(f, self.lex)
            cfg = self._cfg(length_scale=velocidade(f, i, len(lista)))
            ini_frase, ws_frase = pos, []
            for k, ch in enumerate(self.voice.synthesize(falada, syn_config=cfg, include_alignments=True)):
                audio = ch.audio_int16_bytes
                if ch.phoneme_alignments:
                    ws, _ = word_starts(ch.phoneme_alignments, pos); ws_frase += ws
                pecas.append(audio); pos += len(audio) // 2
            fim_fala = pos
            tempos, aprox = tempos_palavras(f.split(), ws_frase, fim_fala, ini_frase)
            palavras_out += tempos; aprox_total |= aprox
            if i < len(lista) - 1:
                pausa = b'\0\0' * round(PAUSA.get(f[-1:], PAUSA['']) * RATE)
                pecas.append(pausa); pos += len(pausa) // 2
        return b''.join(pecas), (palavras_out, aprox_total)


def tempos_palavras(palavras, inicios, fim, inicio_trecho=None):
    """Casa as palavras do texto com os inícios medidos. Se a contagem divergir
    (ex.: "raio-x" lido como duas palavras), distribui pelo tamanho das palavras."""
    if len(inicios) == len(palavras) and inicios:
        marcas = inicios + [fim]
        return [(p, marcas[i] / RATE, marcas[i + 1] / RATE) for i, p in enumerate(palavras)], False
    base = inicios[0] if inicios else (inicio_trecho or 0)
    t0, t1 = base / RATE, fim / RATE
    pesos = [len(p) + 2 for p in palavras]
    total = sum(pesos); out = []; acc = t0
    for p, w in zip(palavras, pesos):
        d = (t1 - t0) * w / total
        out.append((p, acc, acc + d)); acc += d
    return out, True
