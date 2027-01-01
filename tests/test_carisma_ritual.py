"""Carisma item 2: ritual opt-in (docs/CARISMA_2_RITUAL.md).

Confere abertura (~2 s e variante curta), fechamento com veredito,
parametrização (título/bordão/veredito/CTA), assinatura sonora procedural
(duração, pico, determinismo, frequências, WAV, mistura sem mutar) e — o
ponto crítico — que o módulo novo não muda a versão de estoque de quem
não o usa (EI-006 homologado, mesmo pino dos itens anteriores) nem é
importado por cena/roteiro existente (opt-in de verdade).
"""
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, ritual as R  # noqa: E402

VERSAO_EI006_ANTES = '58bb655ce8e82352'   # mesmo pino de test_carisma_personagem


def _render(desenhar):
    import cairocffi as cairo
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
    ctx = cairo.Context(sup)
    ctx.scale(.5, .5)
    desenhar(ctx)
    return bytes(sup.get_data())


class TestRitualVisual(unittest.TestCase):
    def test_bordao_provisorio_e_alternativas(self):
        self.assertEqual(R.BORDAO_PROVISORIO, 'Oxe, bora fazer a conta')
        self.assertEqual(R.OPCOES_BORDAO[0], R.BORDAO_PROVISORIO)
        self.assertGreaterEqual(len(R.OPCOES_BORDAO), 3)

    def test_duracoes_nao_atrasam_hook(self):
        self.assertLessEqual(R.DUR_ABERTURA, 2.0)
        self.assertLess(R.DUR_ABERTURA_CURTA, R.DUR_ABERTURA)
        self.assertLessEqual(R.DUR_ASSINATURA, R.DUR_ABERTURA)

    def test_abertura_desenha_em_varios_instantes(self):
        for variante in R.VARIANTES:
            for t in (0.0, 0.01, 0.5, 1.0, 1.9):
                img = _render(lambda c, t=t, v=variante: R.abertura(
                    c, t, titulo='Aguenta 10 toneladas?', variante=v))
                self.assertTrue(any(img), f'{variante} t={t} vazio')

    def test_abertura_normal_e_curta_sao_distintas(self):
        normal = _render(lambda c: R.abertura(c, 1.2, titulo='Teste'))
        curta = _render(lambda c: R.abertura(c, 1.2, titulo='Teste',
                                             variante='curta'))
        self.assertNotEqual(normal, curta)

    def test_abertura_parametrizavel(self):
        base = _render(lambda c: R.abertura(c, 1.2, titulo='Um título'))
        self.assertNotEqual(base, _render(
            lambda c: R.abertura(c, 1.2, titulo='Outro título')))
        self.assertNotEqual(base, _render(
            lambda c: R.abertura(c, 1.2, titulo='Um título',
                                 bordao='Segura essa conta aí')))
        self.assertNotEqual(base, _render(
            lambda c: R.abertura(c, 1.2, titulo='Um título', fundo_cena=False)))

    def test_fechamento_desenha_e_eh_parametrizavel(self):
        for t in (0.0, 0.5, 1.5, 2.5):
            img = _render(lambda c, t=t: R.fechamento(c, t, 'aguenta'))
            self.assertTrue(any(img), f'fechamento t={t} vazio')
        base = _render(lambda c: R.fechamento(c, 2.0, 'aguenta'))
        self.assertNotEqual(base, _render(
            lambda c: R.fechamento(c, 2.0, 'não aguenta')))
        self.assertNotEqual(base, _render(
            lambda c: R.fechamento(c, 2.0, 'aguenta',
                                   frase_padrao='Conta feita: {veredito}')))
        self.assertNotEqual(base, _render(
            lambda c: R.fechamento(c, 2.0, 'aguenta', cta='Comenta aí')))

    def test_variante_invalida_recusada(self):
        with self.assertRaises(ValueError):
            _render(lambda c: R.abertura(c, 0.5, variante='longa'))
        with self.assertRaises(ValueError):
            R.assinatura_sonora('meio')

    def test_faixa_usa_cores_pe(self):
        from ei.producao.mascote import CORES
        self.assertEqual(R.FAIXA_CORES, (CORES['camisa'], CORES['capacete'],
                                         CORES['acento_vermelho'],
                                         CORES['acento_verde']))


class TestAssinaturaSonora(unittest.TestCase):
    def test_duracao_pico_e_determinismo(self):
        for variante in ('abertura', 'fechamento'):
            x = R.assinatura_sonora(variante)
            self.assertAlmostEqual(len(x) / R.SR_PADRAO, R.DUR_ASSINATURA,
                                   places=2)
            self.assertAlmostEqual(float(np.max(np.abs(x))), .55, places=6)
            self.assertTrue(np.array_equal(x, R.assinatura_sonora(variante)))

    def test_abertura_e_fechamento_sao_distintos(self):
        self.assertFalse(np.allclose(R.assinatura_sonora('abertura'),
                                     R.assinatura_sonora('fechamento')))

    def test_notas_presentes_no_espectro(self):
        # cada frequência especificada aparece como pico local no FFT
        x = R.assinatura_sonora('abertura')
        espectro = np.abs(np.fft.rfft(x * np.hanning(len(x))))
        freqs = np.fft.rfftfreq(len(x), 1 / R.SR_PADRAO)
        for freq, _inicio, _dur in R.NOTAS_ABERTURA:
            i = int(np.argmin(np.abs(freqs - freq)))
            janela = espectro[max(0, i - 3):i + 4]
            self.assertGreater(float(np.max(janela)),
                               float(np.median(espectro)) * 20,
                               f'nota {freq} Hz ausente')

    def test_mixar_nao_muta_e_estende(self):
        mix = np.zeros(R.SR_PADRAO // 2)
        copia = mix.copy()
        out = R.mixar_assinatura(mix, .4)
        self.assertTrue(np.array_equal(mix, copia))
        self.assertGreater(len(out), len(mix))
        self.assertGreater(float(np.max(np.abs(out))), 0)

    def test_escrever_wav(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = R.escrever_wav_assinatura(Path(d) / 'assinatura.wav')
            with wave.open(str(caminho), 'rb') as w:
                self.assertEqual(w.getnchannels(), 1)
                self.assertEqual(w.getsampwidth(), 2)
                self.assertEqual(w.getframerate(), R.SR_PADRAO)
                self.assertAlmostEqual(w.getnframes() / R.SR_PADRAO,
                                       R.DUR_ASSINATURA, places=2)


class TestOptIn(unittest.TestCase):
    def test_opt_in_nenhuma_cena_ou_roteiro_existente_usa(self):
        producao = RAIZ / 'src/ei/producao'
        for modulo in producao.glob('cenas*.py'):
            if modulo.name in {'cenas_varal.py','cenas_telha.py','cenas_piscina.py','cenas_panela.py','cenas_ponte_rio.py','cenas_itaipu.py','cenas_cadeira.py','cenas_escada_rolante.py','cenas_peso_brasil.py','cenas_gelo_boia.py'}:
                continue   # lote 5 é o primeiro a usar (opt-in)
            self.assertNotIn('ritual', modulo.read_text(encoding='utf-8'),
                             f'{modulo.name} passou a usar o ritual sem opt-in')
        for roteiro in (RAIZ / 'roteiros').glob('*.json'):
            if roteiro.name >= 'ei-048':
                continue
            self.assertNotIn('ritual', roteiro.read_text(encoding='utf-8'),
                             f'{roteiro.name} cita o ritual sem opt-in')

    def test_nao_muda_versao_de_estoque_de_quem_nao_usa(self):
        from ei.producao.estoque import versao
        self.assertEqual(versao('ei-006-pilar-dentro-do-rio'),
                         VERSAO_EI006_ANTES)


if __name__ == '__main__':
    unittest.main()
