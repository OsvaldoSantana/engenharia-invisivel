"""M1: voz Piper com legendas alinhadas por fonema. Usa um sintetizador falso;
o modelo real é exercitado pelo comando `audio` e pelo workflow de render."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from ei import audiovisual as av, audiovisual_worker as aw
from ei.contracts import ContractError


def _alinhamento(texto, amostras_por_fonema=2205):
    """Uma 'frase' falsa: ^, uma letra por palavra, espaço entre palavras, $."""
    al = [NS(phoneme='^', num_samples=1000)]
    for i, palavra in enumerate(texto.split()):
        if i:
            al.append(NS(phoneme=' ', num_samples=500))
        al.append(NS(phoneme=palavra[0], num_samples=amostras_por_fonema))
    al.append(NS(phoneme='$', num_samples=700))
    n = sum(a.num_samples for a in al)
    return NS(sample_rate=av.RATE, sample_width=2, sample_channels=1, phoneme_alignments=al, audio_int16_bytes=b'\x11\x00' * n)


class VozFalsa:
    """Divide o texto em frases como o Piper (um bloco por frase)."""
    def __init__(self, palavra_extra=False, amostras=2205):
        self.palavra_extra = palavra_extra; self.amostras = amostras

    def synthesize(self, texto, include_alignments=False):
        frases, atual = [], []
        for w in texto.split():
            atual.append(w)
            if w.endswith(('.', '!', '?')):
                frases.append(' '.join(atual)); atual = []
        if atual:
            frases.append(' '.join(atual))
        for k, f in enumerate(frases):
            yield _alinhamento(f + (' extra' if self.palavra_extra and k == 0 else ''), self.amostras)


def motor(voz=None):
    e = object.__new__(av.PiperAligned)
    e.voice = voz or VozFalsa(); e.version = av.VOICES['PIPER-FABER']['engine_version']
    e.silence = b'\0\0' * round(av.VOICES['PIPER-FABER']['sentence_silence_seconds'] * av.RATE)
    return e


class TestVozPiper(unittest.TestCase):
    def test_marcas_no_inicio_da_primeira_palavra_de_cada_legenda(self):
        texts = ['um dois tres', 'quatro cinco.', 'seis sete oito.']
        raw, marks, rows, sha, batches = motor().synth(texts, 'PIPER-FABER')
        # Frase 1: ^1000 + u2205 + ' '500 + d2205 + ' '500 + t2205 + ' '500 -> 'quatro' começa em 9115
        self.assertEqual(marks[0], 0)
        self.assertAlmostEqual(marks[1], 9115, delta=25)
        self.assertEqual(sum(b['samples'] for b in batches) * 2, len(raw))
        self.assertEqual([b['start_cue'] for b in batches], [0, 2])
        j = 0
        for b in batches:
            self.assertEqual(hashlib.sha256(raw[j:j + 2 * b['samples']]).hexdigest(), b['pcm_sha256'])
            j += 2 * b['samples']

    def test_silencio_entre_frases_entra_na_contagem(self):
        raw, marks, *_ = motor().synth(['a b.', 'c d.'], 'PIPER-FABER')
        frase1 = 1000 + 2205 + 500 + 2205 + 700
        self.assertAlmostEqual(marks[1], frase1 + len(motor().silence) // 2 + 1000, delta=25)

    def test_contagem_de_palavras_divergente_e_rejeitada(self):
        with self.assertRaises(ContractError):
            motor(VozFalsa(palavra_extra=True)).synth(['a b.', 'c d.'], 'PIPER-FABER')

    def test_voz_errada_rejeitada(self):
        with self.assertRaises(ContractError):
            motor().synth(['a b.'], 'ESPEAK-BR-A')
        with self.assertRaises(ContractError):
            av.EspeakMarked._synth_block(None, ['a'], 'PIPER-FABER')

    def test_padrao_e_piper_com_licenca_registrada(self):
        v = av.VOICES[av.DEFAULT]
        self.assertEqual(av.DEFAULT, 'PIPER-FABER')
        self.assertTrue(v['available_for_candidate'])
        self.assertRegex(v['model_sha256'], '^[0-9a-f]{64}$')
        self.assertIn('CC0', v['license_review'])

    def test_roteiro_real_com_piper_falso_passa_timing_e_verificacao(self):
        c, r = aw.contexts(); p, m = aw.selection(c, r, 'lever')
        with tempfile.TemporaryDirectory() as tmp:
            # Fonemas longos para cada legenda durar mais de 1 s, como na fala real.
            e = motor(VozFalsa(amostras=9000))
            a = av.prepare_voice(m, p, Path(tmp), e, 'PIPER-FABER')
            self.assertEqual(av.verify_voice(m, p, Path(tmp)), a)
            self.assertEqual(a['engine_version'], av.VOICES['PIPER-FABER']['engine_version'])

    def test_motor_diferente_do_perfil_rejeitado(self):
        c, r = aw.contexts(); p, m = aw.selection(c, r, 'lever')
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ContractError):
            av.prepare_voice(m, p, Path(tmp), NS(version='1.48.15', synth=None), 'PIPER-FABER')


if __name__ == '__main__':
    unittest.main()
