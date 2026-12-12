"""Voz Piper por cena, com o tempo de cada palavra (para a legenda palavra por palavra)."""
import os
from pathlib import Path

from ..audiovisual import PIPER_MODEL_SHA256, PIPER_CONFIG_SHA256, ROOT, RATE, file_sha, word_starts

SILENCIO_ENTRE_FRASES = 0.18


class Voz:
    def __init__(self, modelo=None, velocidade=0.92):
        from piper_tts import PiperVoice, SynthesisConfig
        path = Path(modelo or os.environ.get('EI_PIPER_MODEL') or ROOT / 'models/piper/pt_BR-faber-medium.onnx')
        if not (path.is_file() and file_sha(path) == PIPER_MODEL_SHA256):
            raise RuntimeError('modelo Piper ausente ou alterado: rode scripts/baixar_voz.py')
        cfg = Path(str(path) + '.json')
        if not (cfg.is_file() and file_sha(cfg) == PIPER_CONFIG_SHA256):
            raise RuntimeError('config do Piper ausente ou alterada')
        self.voice = PiperVoice.load(path, config_path=cfg, include_alignments=True)
        # length_scale < 1 acelera a fala: ritmo de Short, mais animado que o padrão.
        self.config = SynthesisConfig(length_scale=velocidade)

    def falar(self, texto):
        """Retorna (pcm int16 mono 22050 Hz, [(palavra, t0, t1)], aproximado: bool)."""
        silencio = b'\0\0' * round(SILENCIO_ENTRE_FRASES * RATE)
        pecas, inicios, pos, fim_fala = [], [], 0, 0
        for k, ch in enumerate(self.voice.synthesize(texto, syn_config=self.config, include_alignments=True)):
            if k:
                pecas.append(silencio); pos += len(silencio) // 2
            audio = ch.audio_int16_bytes
            if ch.phoneme_alignments:
                ws, n = word_starts(ch.phoneme_alignments, pos)
                inicios += ws
            pecas.append(audio); pos += len(audio) // 2; fim_fala = pos
        pcm = b''.join(pecas)
        palavras = texto.split()
        return pcm, tempos_palavras(palavras, inicios, fim_fala)


def tempos_palavras(palavras, inicios, fim):
    """Casa as palavras do texto com os inícios medidos. Se a contagem divergir
    (ex.: "raio-x" lido como duas palavras), distribui pelo tamanho das palavras."""
    if len(inicios) == len(palavras) and inicios:
        marcas = inicios + [fim]
        return [(p, marcas[i] / RATE, marcas[i + 1] / RATE) for i, p in enumerate(palavras)], False
    t0 = (inicios[0] if inicios else 0) / RATE
    t1 = fim / RATE
    pesos = [len(p) + 2 for p in palavras]
    total = sum(pesos); out = []; acc = t0
    for p, w in zip(palavras, pesos):
        d = (t1 - t0) * w / total
        out.append((p, acc, acc + d)); acc += d
    return out, True
