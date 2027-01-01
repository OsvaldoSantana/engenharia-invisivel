"""Fase 2: série nomeada (E5) e quiz "Isso aguenta?" (E6).

O invólucro é ato de postagem: não pode tocar roteiro homologado nem mudar
a versão de estoque de vídeo pronto. O episódio do quiz precisa passar nos
mesmos portões dos outros roteiros (validar + fatos) e ter a mecânica do
formato: pergunta binária, pausa antes da conta, veredito depois.
"""
import json
import unittest
from pathlib import Path

from ei.producao import serie
from ei.producao.estoque import FORA, versao
from ei.producao.fatos import conferir
from ei.producao.roteiro import carregar

RAIZ = Path(__file__).resolve().parents[1]
HOMOLOGADOS = ('ei-006-pilar-dentro-do-rio', 'ei-025-predios-tortos-de-santos',
               'ei-007-tabua-deitada-ou-em-pe', 'ei-022-descarga-ao-mesmo-tempo',
               'ei-008-tampa-de-bueiro-redonda', 'ei-024-ponte-que-balancava',
               'ei-002-caixa-dagua-laje', 'ei-009-lago-ou-piscina-na-barragem')


def roteiro(id_):
    return json.loads((RAIZ / 'roteiros' / f'{id_}.json').read_text(encoding='utf-8'))


class TestSerie(unittest.TestCase):
    def test_candidatos_sao_domesticos_nao_homologados_na_ordem_da_fila(self):
        fila = json.loads((RAIZ / 'config/canal.json').read_text(encoding='utf-8'))['fila']
        ids = [c['id'] for c in serie.CANDIDATOS]
        self.assertEqual(len(ids), 6)
        self.assertTrue(set(ids).isdisjoint(HOMOLOGADOS))
        self.assertEqual([fila.index(i) for i in ids], sorted(fila.index(i) for i in ids))
        self.assertEqual([c['numero'] for c in serie.CANDIDATOS], [1, 2, 3, 4, 5, 6])

    def test_pacote_completo_sem_tocar_no_roteiro(self):
        for c in serie.CANDIDATOS:
            with self.subTest(id=c['id']):
                r = roteiro(c['id'])
                antes = json.dumps(r, sort_keys=True)
                p = serie.pacote(r)
                self.assertEqual(json.dumps(r, sort_keys=True), antes)
                self.assertTrue(p['titulo'].startswith(f"Raio-X da sua casa #{c['numero']:02d}: "))
                self.assertLessEqual(len(p['titulo']), 100)
                self.assertIn(r['descricao'].strip(), p['legenda'])
                self.assertIn('voz sintética', p['legenda'])
                self.assertLessEqual(p['legenda'].count('#'), 6)  # série #NN + até 5 hashtags
                self.assertIn(c['pergunta'], p['comentario_fixado'] + p['legenda'])
                self.assertIn('Fonte:', p['comentario_fixado'])
                self.assertEqual(p['capa']['formato'], '1080x1920')
                self.assertIn(f"#{c['numero']:02d}", p['capa']['faixa_topo'])

    def test_fora_da_serie_sem_numero_recusa(self):
        with self.assertRaises(ValueError):
            serie.pacote(roteiro('ei-027-torre-de-pisa'))
        p = serie.pacote(roteiro('ei-027-torre-de-pisa'), numero=7)
        self.assertEqual(p['numero'], 7)

    def test_serie_fora_do_hash_de_estoque(self):
        # serie.py não desenha: entrar no hash refaria vídeo pronto à toa.
        self.assertIn('serie.py', FORA)
        for id_ in HOMOLOGADOS:  # versão calculável e estável para homologado
            self.assertEqual(len(versao(id_)), 16)


class TestIssoAguenta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = carregar(RAIZ / 'roteiros' / f"{serie.ISSO_AGUENTA['id']}.json")

    def test_portoes_do_roteiro(self):
        self.assertEqual(conferir(self.r), [])
        self.assertEqual(self.r['formula'], 'F2')

    def test_conta_do_veredito(self):
        res = self.r['calculos']['resultados']
        self.assertAlmostEqual(res['tracao30']['valor'], 80.0)          # peso inteiro por gancho
        self.assertAlmostEqual(res['tracao15']['valor'], 154.55, delta=.1)
        self.assertAlmostEqual(res['razao15']['valor'], 1.93, delta=.01)
        self.assertTrue(self.r['calculos']['fontes'])

    def test_mecanica_do_quiz(self):
        falas = [c['fala'] for c in self.r['cenas']]
        modos = [c['visual'].get('modo') for c in self.r['cenas']]
        self.assertIn('Isso aguenta?', falas[0])
        self.assertIn('Metade do peso', falas[1])                        # pergunta binária
        pausa = modos.index('pausa')
        self.assertLess(pausa, modos.index('conta'))                     # pausa antes da conta
        self.assertLess(modos.index('conta'), falas.index(next(f for f in falas if f.startswith('Veredito'))))
        self.assertTrue(any('Segue o Engenharia Invisível' in f for f in falas))  # CTA de série
        self.assertEqual(self.r['cenas'][0]['visual']['tipo'], self.r['cenas'][-1]['visual']['tipo'])  # loop

    def test_pacote_e_enquete(self):
        p = serie.pacote_isso_aguenta(self.r)
        self.assertEqual(len(p['enquete_stories']['opcoes']), 2)
        self.assertIn('80 kg', p['enquete_stories']['pergunta'])
        self.assertIn('Fonte:', p['comentario_fixado'])
        self.assertEqual(p['comentario_fixado'], self.r['comentario_fixado'])
        with self.assertRaises(ValueError):
            serie.pacote_isso_aguenta(roteiro('ei-010-macaneta-longe-da-dobradica'))


if __name__ == '__main__':
    unittest.main()
