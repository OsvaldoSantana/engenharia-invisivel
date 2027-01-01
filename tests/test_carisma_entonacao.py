"""Carisma item 7: interface de entonação opt-in por cena
(docs/CARISMA_7_ENTONACAO.md).

Confere que cena sem intencao é o legado idêntico (mesmos parâmetros
ao Piper, mesmo PCM com sintetizador falso determinístico, silêncio
na validação de todos os roteiros existentes), o mapa
intenção->parâmetros conservador da pesquisa de prosódia, o schema
(aliases intent/text_tts/pause_before_ms/gain_db/pitch_st, overrides
limitados às faixas, texto_tts sem SSML/algarismo e com a mesma
contagem de palavras da fala), os avisos de segmentação 6–14 (aviso,
não erro), a aplicação real na síntese (length_scale da intenção,
normalize_audio=False, pausa explícita deslocando os tempos, ganho
com teto anti-clip, pitch só interface), o consumo da pausa do humor
(item 5), o demo ei-910 fora da fila e — o ponto crítico — o pino do
EI-006 intacto.
"""
import copy
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import entonacao as EN  # noqa: E402
from ei.producao.roteiro import RoteiroInvalido, carregar  # noqa: E402
from ei.producao.voz import Voz, velocidade  # noqa: E402

VERSAO_EI006_ANTES = '58bb655ce8e82352'   # mesmo pino dos itens 1–6
DEMO = RAIZ / 'roteiros' / 'demo' / 'ei-910-demo-entonacao-sacola.json'
FALA = 'São cinco quilos pendurados numa alça fina só.'


def _chunk(texto, amplitude=1000):
    al = [NS(phoneme='^', num_samples=1000)]
    for i, palavra in enumerate(texto.split()):
        if i:
            al.append(NS(phoneme=' ', num_samples=500))
        al.append(NS(phoneme=palavra[0], num_samples=2205))
    al.append(NS(phoneme='$', num_samples=700))
    n = sum(a.num_samples for a in al)
    return NS(phoneme_alignments=al,
              audio_int16_bytes=amplitude.to_bytes(2, 'little',
                                                   signed=True) * n)


class PiperFalso:
    """Determinístico: registra (texto, cfg) de cada chamada."""
    def __init__(self):
        self.chamadas = []

    def synthesize(self, texto, syn_config=None, include_alignments=False):
        self.chamadas.append((texto, syn_config))
        yield _chunk(texto)


def voz_falsa():
    v = object.__new__(Voz)
    v.voice = PiperFalso()
    v._cfg = lambda **kw: kw
    v.lex = {}
    return v


class TestOptInLegado(unittest.TestCase):
    def test_legado_silencio_em_todo_mundo(self):
        for pasta in ('roteiros', 'roteiros/variantes'):
            for arq in sorted((RAIZ / pasta).glob('*.json')):
                with self.subTest(arq.name):
                    r = carregar(arq)
                    self.assertEqual(EN.validar(r), [])
                    if arq.name < 'ei-048':   # lote 5 tem direção
                        self.assertEqual(EN.plano(r), [None] * len(r['cenas']))
        for arq in sorted((RAIZ / 'roteiros' / 'demo')
                          .glob('ei-90[1-9]-*.json')):
            with self.subTest(arq.name):
                self.assertEqual(EN.validar(carregar(arq)), [])

    def test_cena_sem_intencao_sintetiza_identico_ao_legado(self):
        a, b = voz_falsa(), voz_falsa()
        pcm_a, tempos_a = a.falar(FALA)
        pcm_b, tempos_b = b.falar(FALA, {'fala': FALA,
                                         'visual': {'tipo': 'boneco'}})
        self.assertEqual(pcm_a, pcm_b)
        self.assertEqual(tempos_a, tempos_b)
        self.assertEqual(a.voice.chamadas, b.voice.chamadas)
        # parâmetro legado: só length_scale da heurística atual,
        # normalize_audio nem é tocado (default do Piper)
        self.assertEqual(a.voice.chamadas,
                         [(FALA, {'length_scale': velocidade(FALA, 0, 1)})])


class TestMapaESchema(unittest.TestCase):
    def test_mapa_conservador_da_pesquisa(self):
        self.assertEqual(EN.INTENCOES['gancho']['pausa_antes_ms'], 0)
        self.assertLess(EN.INTENCOES['gancho']['length_scale'], 1)
        for nome in ('suspense', 'payoff'):
            self.assertTrue(350 <= EN.INTENCOES[nome]['pausa_antes_ms']
                            <= 600, nome)
        self.assertTrue(1.05 <= EN.INTENCOES['payoff']['length_scale']
                        <= 1.15)
        for nome, d in EN.INTENCOES.items():
            for chave, (lo, hi) in EN.FAIXAS.items():
                self.assertTrue(lo <= d[chave] <= hi, (nome, chave))
            self.assertNotIn('noise_scale', d)   # ruído não é emoção
            self.assertNotIn('noise_w', d)

    def test_forma_curta_e_aliases(self):
        d = EN.direcao_da_cena({'fala': FALA, 'intencao': 'payoff'})
        self.assertEqual(d['length_scale'], 1.10)
        d = EN.direcao_da_cena({'fala': FALA, 'entonacao': {
            'intent': 'hook', 'pause_before_ms': 0, 'gain_db': 2.0,
            'pitch_st': 1.0, 'text_tts': FALA}})
        self.assertEqual((d['intencao'], d['ganho_db'], d['pitch_st']),
                         ('gancho', 2.0, 1.0))
        self.assertEqual(EN.direcao_da_cena(
            {'fala': FALA, 'intencao': 'virada'})['intencao'], 'suspense')

    def reprova(self, cena, trecho):
        r = {'id': 'ei-999-x', 'cenas': [cena]}
        with self.assertRaises(RoteiroInvalido) as cm:
            EN.validar(r)
        self.assertIn(trecho, str(cm.exception))

    def test_schema_e_faixas(self):
        self.reprova({'fala': FALA, 'intencao': 'grito'}, 'desconhecida')
        self.reprova({'fala': FALA, 'entonacao': {'pausa_antes_ms': 10}},
                     'sem intencao')
        self.reprova({'fala': FALA, 'entonacao': {
            'intencao': 'payoff', 'length_scale': 1.4}}, 'fora da faixa')
        self.reprova({'fala': FALA, 'entonacao': {
            'intencao': 'payoff', 'pausa_antes_ms': 900}}, 'fora da faixa')
        self.reprova({'fala': FALA, 'entonacao': {
            'intencao': 'payoff', 'ganho_db': 6}}, 'fora da faixa')
        self.reprova({'fala': FALA, 'entonacao': {
            'intencao': 'payoff', 'pitch_st': 3}}, 'fora da faixa')
        self.reprova({'fala': FALA, 'entonacao': {
            'intencao': 'payoff', 'noise_scale': 0.9}},
            'chaves desconhecidas')
        self.reprova({'fala': FALA, 'entonacao': {
            'intencao': 'payoff',
            'texto_tts': '<break/> são cinco quilos na alça fina só.'}},
            'SSML')
        self.reprova({'fala': FALA, 'entonacao': {
            'intencao': 'payoff',
            'texto_tts': 'São 5 quilos pendurados numa alça fina só.'}},
            'algarismo')
        self.reprova({'fala': FALA, 'entonacao': {
            'intencao': 'payoff', 'texto_tts': 'Cinco quilos.'}},
            'contagem de palavras')

    def test_segmentacao_eh_aviso_nao_erro(self):
        longa = ' '.join(['palavra'] * 18) + '.'
        r = {'id': 'ei-999-x', 'cenas': [
            {'fala': longa, 'intencao': 'contexto'},
            {'fala': 'Espera... isso aqui — corta mesmo.',
             'intencao': 'suspense'},
            {'fala': 'Isso é MUITO pesado pra alça fina.',
             'intencao': 'tensao'}]}
        avisos = EN.validar(r)      # não levanta
        self.assertTrue(any('18 palavras' in a for a in avisos))
        self.assertTrue(any('reticências' in a for a in avisos))
        self.assertTrue(any('MAIÚSCULAS' in a for a in avisos))
        # a mesma frase longa sem direção (legado): silêncio
        r['cenas'] = [{'fala': longa}]
        self.assertEqual(EN.validar(r), [])


class TestSinteseDirigida(unittest.TestCase):
    def test_payoff_aplica_pausa_length_ganho_e_texto_tts(self):
        v = voz_falsa()
        cena = {'fala': FALA, 'entonacao': {
            'intencao': 'payoff',
            'texto_tts': 'São cinco quilos, pendurados numa alça fina só.',
            'pausa_antes_ms': 450}}
        pcm, (palavras, aprox) = v.falar(FALA, cena)
        texto, cfg = v.voice.chamadas[0]
        self.assertEqual(texto, cena['entonacao']['texto_tts'])
        self.assertEqual(cfg, {'length_scale': 1.10,
                               'normalize_audio': False})
        pausa_amostras = round(450 / 1000 * 22050)
        self.assertEqual(pcm[:pausa_amostras * 2],
                         b'\0\0' * pausa_amostras)
        # primeira palavra depois da pausa; legenda é a fala exibida
        self.assertGreaterEqual(palavras[0][1], 0.45)
        self.assertEqual([p for p, _, _ in palavras], FALA.split())
        # compensação de pico p/ −2 dBFS + ganho +1,5 dB da intenção:
        # pico final em −0,5 dBFS, sem clip (legado normaliza a 0 dBFS)
        import numpy as np
        pico = np.max(np.abs(np.frombuffer(pcm, dtype='<i2')))
        self.assertAlmostEqual(pico, 32768 * 10 ** (-0.5 / 20), delta=2)
        self.assertGreater(v.ultima_direcao['ganho_compensacao_db'], 0)
        self.assertAlmostEqual(
            v.ultima_direcao['ganho_efetivo_db'],
            v.ultima_direcao['ganho_compensacao_db'] + 1.5, places=2)
        self.assertFalse(v.ultima_direcao['pitch_aplicado'])
        self.assertAlmostEqual(v.ultima_direcao['fator_pitch'],
                               2 ** (0.5 / 12), places=4)

    def test_ganho_com_teto_anti_clip(self):
        import numpy as np
        pcm = np.array([30000, -30000], dtype='<i2').tobytes()
        out, efetivo = EN.aplicar_ganho(pcm, 3.0)
        pico = np.max(np.abs(np.frombuffer(out, dtype='<i2')))
        self.assertLessEqual(pico, 0.98 * 32768)
        self.assertLess(efetivo, 3.0)
        self.assertEqual(EN.aplicar_ganho(pcm, 0.0), (pcm, 0.0))
        self.assertAlmostEqual(EN.fator_pitch(12), 2.0)
        self.assertAlmostEqual(EN.fator_pitch(0), 1.0)

    def test_planejar_monta_cena_dirigida_e_legada(self):
        from ei.producao import montagem
        roteiro = {'cenas': [
            {'fala': FALA, 'intencao': 'gancho',
             'visual': {'tipo': 'boneco'}},
            {'fala': FALA, 'visual': {'tipo': 'boneco'}}]}
        cenas, total = montagem.planejar(roteiro, voz_falsa())
        self.assertEqual(len(cenas), 2)
        self.assertGreater(total, cenas[0]['dur'])
        for c in cenas:
            self.assertEqual([p for p, _, _ in c['palavras']],
                             FALA.split())

    def test_pausa_do_humor_consumida_no_payoff(self):
        r = {'id': 'ei-999-x',
             'humor': {'reacao': 'freeze', 'cena_payoff': 1,
                       'pausa_antes_ms': 500, 'pausa_depois_ms': 600},
             'cenas': [{'fala': FALA, 'intencao': 'gancho'},
                       {'fala': FALA, 'intencao': 'payoff'}]}
        plano = EN.plano(r)
        self.assertEqual(plano[1]['pausa_antes_ms'], 500)
        # override explícito divergente: aviso, síntese usa o override
        r2 = copy.deepcopy(r)
        r2['cenas'][1] = {'fala': FALA, 'entonacao': {
            'intencao': 'payoff', 'pausa_antes_ms': 400}}
        self.assertEqual(EN.plano(r2)[1]['pausa_antes_ms'], 400)
        self.assertTrue(any('pausa do humor' in a
                            for a in EN.validar(r2)))


class TestDemoEPino(unittest.TestCase):
    def test_demo_fora_da_fila_contas_e_intencoes(self):
        from ei.producao import fatos, opiniao
        fila = json.loads((RAIZ / 'config' / 'canal.json')
                          .read_text(encoding='utf-8'))['fila']
        r = carregar(DEMO)
        self.assertNotIn(r['id'], fila)
        self.assertEqual(fatos.conferir(r), [])
        self.assertEqual(opiniao.validar(r), [])
        self.assertEqual(EN.validar(r), [])
        intencoes = [d['intencao'] for d in EN.plano(r)]
        self.assertTrue({'gancho', 'pergunta', 'conta', 'ironia',
                         'suspense', 'payoff', 'veredito', 'cta'}
                        <= set(intencoes))
        self.assertEqual(r['versao_schema'], 2)

    def test_pino_ei006_intacto(self):
        from ei.producao import estoque
        self.assertEqual(estoque.versao('ei-006-pilar-dentro-do-rio'),
                         VERSAO_EI006_ANTES)
        # strip do hook reproduz a linha legada
        fonte = ('    def falar(self, texto, cena=None):'
                 '  # entonacao-opt-in: def falar(self, texto):\n'
                 '        # entonacao-opt-in:inicio\n'
                 '        if cena: pass\n'
                 '        # entonacao-opt-in:fim\n'
                 '        lista = []\n')
        self.assertEqual(estoque._sem_hook_entonacao(fonte),
                         '    def falar(self, texto):\n'
                         '        lista = []\n')


if __name__ == '__main__':
    unittest.main()
