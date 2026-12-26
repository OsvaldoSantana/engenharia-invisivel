"""Regressões do parecer independente de 26/12/2026: os três vídeos reprovados não podem voltar a passar."""
import json
import unittest
from pathlib import Path

try:
    from ei.producao import fatos as F, montagem as M
    from ei.producao.roteiro import carregar
    TEM = True
except ImportError:
    TEM = False
RAIZ = Path(__file__).resolve().parents[1]
FORA = {'ei-003-ciclovia-tim-maia'}      # já agendado pelo Studio; não é renderizado de novo


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestFatos(unittest.TestCase):
    def ler(self, n):
        return carregar(next((RAIZ / 'roteiros').glob(f'ei-{n}-*.json')))

    def test_fila_inteira_passa(self):
        for i in json.loads((RAIZ / 'config/canal.json').read_text(encoding='utf-8'))['fila']:
            if i not in FORA:
                with self.subTest(i):
                    self.assertEqual(F.conferir(carregar(RAIZ / 'roteiros' / f'{i}.json'), 80), [])

    def test_fecho_temporal_depende_da_duracao_do_video(self):
        r = self.ler('001'); self.assertEqual(F.conferir(r, 79.2), [])
        r['afirmacoes'][-1].update(min=1, max=9)      # "elas já fizeram tudo de novo"
        self.assertTrue(F.conferir(r, 79.2)); self.assertEqual(F.conferir(r, 116), [])

    def test_garantia_estrutural_e_porcentagem_sem_calculo(self):
        for fala in ('Ela não desaba na hora, porque tem margem de segurança.', 'De boa mesmo é em cima de parede ou viga.', 'E a laje quase nem sente.'):
            r = self.ler('002'); r['cenas'][8]['fala'] = fala
            self.assertTrue(any('segurança estrutural' in e for e in F.conferir(r)), fala)
        r = self.ler('002'); r['cenas'][8]['visual']['percentual'] = 60
        self.assertTrue(any('porcentagem' in e for e in F.conferir(r)))

    def test_numero_solto_conta_errada_e_resultado_orfao(self):
        r = self.ler('004'); r['cenas'][19]['fala'] = 'Aguenta vinte por cento a mais.'; r['afirmacoes'].pop()
        self.assertTrue(any('cena 19' in e for e in F.conferir(r)))
        r = self.ler('004'); r['calculos']['resultados']['razao_inercia'] = 1.2; self.assertTrue(F.conferir(r))
        r = self.ler('004'); r['calculos']['resultados']['novo'] = 7; self.assertTrue(any('novo' in e for e in F.conferir(r)))
        r = self.ler('004'); r['afirmacoes'][0]['conta'] = '__import__("os").getpid()'; self.assertTrue(any('inválida' in e for e in F.conferir(r)))
        r = self.ler('004'); r['afirmacoes'][6]['fontes'] = [99]; self.assertTrue(any('inexistente' in e for e in F.conferir(r)))

    def test_arquivo_pronto(self):
        s = {'video': 'h264', 'audio': 'aac', 'largura': 1080, 'altura': 1920, 'fps': '30/1', 'fps_nominal': '30/1', 'duracao_video_s': 79.2, 'duracao_audio_s': 79.21}
        self.assertTrue(all(M.avaliar_arquivo(s, 79.2).values()))
        for k, v in {'video': 'hevc', 'largura': 1920, 'fps': '29/1', 'duracao_audio_s': 78}.items():
            self.assertFalse(all(M.avaliar_arquivo({**s, k: v}, 79.2).values()), k)


if __name__ == '__main__':
    unittest.main()
