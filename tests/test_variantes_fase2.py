"""Fase 2 (E1): variantes curtas são arquivos novos, fora da fila/estoque, com CTA novo.

Não renderiza: confere roteiro, fatos refeitos pelo código existente e a
regra de QA da variante (45-60 s; o resto igual ao estoque).
"""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))
spec = importlib.util.spec_from_file_location('variantes', RAIZ / 'scripts' / 'variantes.py')
variantes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(variantes)

from ei.producao.roteiro import carregar  # noqa: E402

HOMOLOGADOS = {'ei-006-pilar-dentro-do-rio', 'ei-025-predios-tortos-de-santos',
               'ei-007-tabua-deitada-ou-em-pe', 'ei-022-descarga-ao-mesmo-tempo',
               'ei-008-tampa-de-bueiro-redonda', 'ei-024-ponte-que-balancava',
               'ei-002-caixa-dagua-laje', 'ei-009-lago-ou-piscina-na-barragem'}
POSTADOS = {'ei-001-pum-mundial', 'ei-003-ciclovia-tim-maia', 'ei-014-elefante-ou-salto-fino'}


class TestVariantes(unittest.TestCase):
    def setUp(self):
        self.arquivos = sorted((RAIZ / 'roteiros' / 'variantes').glob('*.json'))
        self.fila = json.loads((RAIZ / 'config' / 'canal.json').read_text(encoding='utf-8'))['fila']

    def test_pelo_menos_duas_variantes_validas(self):
        self.assertGreaterEqual(len(self.arquivos), 2)
        for arq in self.arquivos:
            r = carregar(arq)  # validação do código existente (cenas, gírias, bloqueio)
            self.assertEqual(variantes.problemas_do_roteiro(r), [], r['id'])

    def test_fora_da_fila_e_de_homologados_e_postados(self):
        for arq in self.arquivos:
            r = carregar(arq)
            self.assertNotIn(r['id'], self.fila)          # não entra no estoque nem desloca a fila
            self.assertIn(r['variante']['de'], self.fila)  # original segue na fila, intacto
            self.assertNotIn(r['variante']['de'], HOMOLOGADOS | POSTADOS)

    def test_calculo_fonte_e_ressalvas_do_original(self):
        for arq in self.arquivos:
            r = carregar(arq)
            original = json.loads((RAIZ / 'roteiros' / f"{r['variante']['de']}.json")
                                  .read_text(encoding='utf-8'))
            self.assertEqual(r['calculos'], original['calculos'])  # entradas, fórmulas, fontes, nota
            self.assertEqual(r['formula'], original['formula'])

    def test_qa_curto_so_muda_a_duracao(self):
        medicoes = {'lufs_integrado': -16.0, 'pico_dbtp': -3.0, 'trechos_pretos': 0,
                    'congelamentos': 0, 'decodificou': True}
        arquivo = {'video': 'h264', 'audio': 'aac', 'largura': 1080, 'altura': 1920, 'faixas': 2,
                   'fps': '30/1', 'fps_nominal': '30/1', 'desvio_max_ms': 0.1,
                   'duracao_video_s': 52.0, 'duracao_audio_s': 52.0, 'quadros': 1560}
        cenas = [{'visual': {'tipo': 'porta', 'tela': 'X'}}, {'visual': {'tipo': 'porta'}}]
        itens = variantes.avaliar_curto(medicoes, arquivo, 52.0, cenas)
        self.assertTrue(all(itens.values()), itens)
        # pico acima do teto e duração longa continuam reprovando
        self.assertFalse(variantes.avaliar_curto({**medicoes, 'pico_dbtp': -0.8},
                                                 arquivo, 52.0, cenas)['pico_ate_-1.5dBTP'])
        self.assertFalse(variantes.avaliar_curto(medicoes, {**arquivo, 'duracao_video_s': 80.0,
                                                            'duracao_audio_s': 80.0, 'quadros': 2400},
                                                 80.0, cenas)['duracao_45_60s'])


if __name__ == '__main__':
    unittest.main()
