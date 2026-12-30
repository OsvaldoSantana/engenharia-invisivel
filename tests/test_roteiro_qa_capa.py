"""QA de roteiro PESQ-36/37 + objeto-documento/fonte e capa-cartaz
(docs/PADRAO_PESQ36_37.md): roteiro novo declarado passa; cada regra
reprova item a item; EI-050–057 grandfathered nesta regra; capas
EI-051–057 geram PNG 1080×1920 sem tocar nos roteiros."""
import copy
import json
import struct
import tempfile
import unittest
from pathlib import Path

from ei.producao import capa_cartaz, roteiro_qa
from ei.producao.estoque import FORA
from ei.producao.roteiro import RoteiroInvalido

R = Path(__file__).resolve().parents[1] / 'roteiros'


def carregar(n):
    return json.loads(next(R.glob(f'ei-{n}-*.json'))
                      .read_text(encoding='utf-8'))


def roteiro_novo():
    """EI-058 sintético que cumpre a regra inteira (~65 s estimados)."""
    falas = [
        'Trezentos quilos na tampa da panela fechada agora.',
        'Spoiler, o apito é a válvula trabalhando certo mesmo.',
    ] + [f'Cena de conta número {i} com entrega concreta aqui.'
         for i in range(2, 16)] + [
        'No fim, chiado ritmado é pressão segurada trabalhando.',
        'Ficou dúvida? Manda a sua que vira episódio novo.',
    ]
    return {
        'id': 'ei-058-teste-qa',
        'titulo': 'Teste QA',
        'descricao': 'Conta de exemplo. Fonte: OpenStax, tabela.',
        'comentario_fixado': 'Fonte: OpenStax.',
        'calculos': {'fontes': [
            'OpenStax, College Physics, tabela de densidades. '
            'https://example.org/openstax']},
        'cenas': [{'fala': f, 'visual': {'tipo': 'panela'}}
                  for f in falas],
        'roteiro_qa': {
            'gancho': {'tipo': 'numero',
                       'texto': 'Trezentos quilos', 'em_s': 0},
            'veredito_parcial': {
                'texto': 'o apito é a válvula trabalhando',
                'em_s': 3.0},
            'micro_payoffs': [
                {'cena': c, 'em_s': t,
                 'entrega': f'entrega concreta aos {t} segundos'}
                for c, t in ((4, 14), (7, 24), (10, 34), (13, 44),
                             (16, 54))],
            'sem_meta_conversa_inicial': True,
            'conclusao': 'chiado ritmado é pressão segurada '
                         'trabalhando',
            'fechamento_sem_cauda_eco': True,
            'objeto_documento': {
                'objeto': 'panela de pressão',
                'conta_no_objeto': 'oitenta quilopascais escritos '
                                   'na tampa, com seta da força',
                'cena': 10, 'legivel_ao_pausar': True},
            'fonte': {'bibliografica': 'OpenStax, College Physics',
                      'na_legenda': True},
        },
    }


class TestRoteiroQaPassaEGrandfather(unittest.TestCase):
    def test_roteiro_novo_declarado_passa(self):
        self.assertTrue(roteiro_qa.obrigatorio(roteiro_novo()))
        self.assertEqual(roteiro_qa.validar(roteiro_novo()), [])

    def test_ei050_a_ei057_grandfathered_sem_declaracao(self):
        for n in range(50, 58):
            with self.subTest(n=n):
                r = carregar(f'{n:03d}')
                r.pop('roteiro_qa', None)
                self.assertFalse(roteiro_qa.obrigatorio(r))
                self.assertEqual(roteiro_qa.validar(r), [])

    def test_variantes_legadas_silenciam_nova_obriga(self):
        for id_ in roteiro_qa.VARIANTES_LEGADO:
            r = roteiro_novo()
            r['id'] = id_
            r.pop('roteiro_qa')
            self.assertEqual(roteiro_qa.validar(r, variante=True), [])
        r = roteiro_novo()
        r['id'] = 'ei-001-variante-nova'
        r.pop('roteiro_qa')
        with self.assertRaises(RoteiroInvalido):
            roteiro_qa.validar(r, variante=True)

    def test_portoes_fora_do_hash_de_estoque(self):
        self.assertIn('roteiro_qa.py', FORA)
        self.assertIn('capa_cartaz.py', FORA)


class TestRoteiroQaReprova(unittest.TestCase):
    def reprova(self, mutacao):
        r = roteiro_novo()
        mutacao(r)
        with self.assertRaises(RoteiroInvalido):
            roteiro_qa.validar(r)

    def test_sem_declaracao_no_roteiro_novo(self):
        self.reprova(lambda r: r.pop('roteiro_qa'))

    def test_declaracao_parcial(self):
        for campo in ('gancho', 'veredito_parcial', 'micro_payoffs',
                      'objeto_documento', 'fonte', 'conclusao'):
            with self.subTest(campo=campo):
                self.reprova(lambda r, c=campo:
                             r['roteiro_qa'].pop(c))

    def test_gancho_fora_da_fala_ou_tarde(self):
        self.reprova(lambda r: r['roteiro_qa']['gancho'].update(
            texto='mil quilos inventados'))
        self.reprova(lambda r: r['roteiro_qa']['gancho'].update(
            em_s=4))
        self.reprova(lambda r: r['cenas'][0].update(
            fala='Antes de tudo deixa eu contar uma história '
                 'longa: trezentos quilos na tampa.'))

    def test_veredito_parcial_tarde(self):
        self.reprova(lambda r: r['roteiro_qa']
                     ['veredito_parcial'].update(em_s=6))
        self.reprova(lambda r: r['cenas'][1].update(
            fala='Mas antes um rodeio bem longo pra enrolar '
                 'quem chegou agora mesmo: o apito é a válvula '
                 'trabalhando.'))

    def test_micro_payoff_cadencia_e_cauda(self):
        def gap_curto(r):
            r['roteiro_qa']['micro_payoffs'][1]['em_s'] = 18
            r['roteiro_qa']['micro_payoffs'][1]['cena'] = 5
        self.reprova(gap_curto)

        def gap_longo(r):
            r['roteiro_qa']['micro_payoffs'] = \
                r['roteiro_qa']['micro_payoffs'][:2]
        self.reprova(gap_longo)  # cauda longa sem entrega

        def fora_da_cena(r):
            r['roteiro_qa']['micro_payoffs'][0]['cena'] = 0
        self.reprova(fora_da_cena)

    def test_meta_conversa_inicial(self):
        self.reprova(lambda r: r['cenas'][1].update(
            fala='Segue o canal e comenta seu chute agora mesmo.'))
        self.reprova(lambda r: r['roteiro_qa'].update(
            sem_meta_conversa_inicial=False))

    def test_cauda_eco(self):
        self.reprova(lambda r: r['cenas'][-1].update(
            fala='Chiado ritmado é pressão segurada trabalhando.'))
        self.reprova(lambda r: r['cenas'][-1].update(
            fala='Pressão segurada trabalhando é chiado ritmado.'))

    def test_objeto_documento_fraco(self):
        self.reprova(lambda r: r['roteiro_qa']['objeto_documento']
                     .update(legivel_ao_pausar=False))
        self.reprova(lambda r: r['roteiro_qa']['objeto_documento']
                     .update(conta_no_objeto='placa ao lado'))
        self.reprova(lambda r: r['roteiro_qa']['objeto_documento']
                     .update(cena=99))

    def test_fonte(self):
        self.reprova(lambda r: r.update(
            descricao='Sem citar nada.', comentario_fixado='Oi.'))
        self.reprova(lambda r: r['calculos'].update(
            fontes=['OpenStax, sem endereço rastreável']))
        self.reprova(lambda r: r['roteiro_qa']['fonte'].update(
            bibliografica='Autor Inventado, Livro Nenhum'))
        self.reprova(lambda r: r['roteiro_qa']['fonte'].update(
            na_legenda=False))

    def test_declaracao_fraca_em_legado_tambem_reprova(self):
        r = carregar('051')
        r['roteiro_qa'] = copy.deepcopy(roteiro_novo()['roteiro_qa'])
        with self.assertRaises(RoteiroInvalido):
            roteiro_qa.validar(r)


class TestCapaCartaz(unittest.TestCase):
    def test_placa_maximo_quatro_palavras(self):
        self.assertEqual(capa_cartaz.validar_placa('ISSO AGUENTA?'),
                         'ISSO AGUENTA?')
        with self.assertRaises(ValueError):
            capa_cartaz.validar_placa('UMA PLACA COM CINCO PALAVRAS')
        with self.assertRaises(ValueError):
            capa_cartaz.validar_placa('  ')

    def test_capas_ei051_a_ei057_png_1080x1920(self):
        with tempfile.TemporaryDirectory() as tmp:
            for n in range(51, 58):
                with self.subTest(n=n):
                    r = carregar(f'{n:03d}')
                    destino = capa_cartaz.gerar_capa(
                        r, Path(tmp) / f"{r['id']}.png")
                    dados = destino.read_bytes()
                    self.assertEqual(dados[:8], b'\x89PNG\r\n\x1a\n')
                    largura, altura = struct.unpack(
                        '>II', dados[16:24])
                    self.assertEqual((largura, altura), (1080, 1920))
                    placa, _ = capa_cartaz.PADRAO[r['id']]
                    self.assertLessEqual(len(placa.split()), 4)

    def test_selo_de_serie_e_placa_explicita(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = carregar('054')
            destino = capa_cartaz.gerar_capa(
                r, Path(tmp) / 'capa.png', placa='AGUENTA MESMO?',
                serie='Isso aguenta? #02')
            self.assertTrue(destino.exists())

    def test_objeto_sem_desenho_reprova(self):
        r = carregar('051')
        r['cenas'][0]['visual']['tipo'] = 'objeto_inventado'
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                capa_cartaz.gerar_capa(r, Path(tmp) / 'capa.png')


if __name__ == '__main__':
    unittest.main()
