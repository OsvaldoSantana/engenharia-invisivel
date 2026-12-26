"""O que o parecer independente do estoque-7 pediu, preso em teste."""
import importlib.util
import json
import math
import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))
from ei.producao import W, montagem
from ei.producao.cenas import CENAS


def ler(n):
    return json.loads(next((RAIZ / 'roteiros').glob(f'ei-{n}-*.json')).read_text(encoding='utf-8'))


class TestParecer(unittest.TestCase):
    def texto(self, n):
        r = ler(n); return r['descricao'] + ' ' + ' '.join(c['fala'] + ' ' + ' '.join(str(x) for x in c['visual'].values()) for c in r['cenas'])

    def test_afirmacoes_vetadas_nao_voltam(self):
        for n, ruins in {'004': ('só segura firme', 'DEFORMA ANTES DE QUEBRAR'), '005': ('NÃO É DEFEITO', 'não é defeito', 'se machucar sozinha'),
                         '006': ('você entraria', 'VOCÊ ENTRAVA', 'Aí sim ligam')}.items():
            for x in ruins:
                self.assertNotIn(x, self.texto(n), n)

    def test_condicoes_estao_no_video(self):
        for n, bons in {'004': ('Neste exemplo', 'PLACAR DESTE EXEMPLO'), '005': ('MODELO IDEAL', 'sem junta nenhuma', 'caso de inspeção'),
                        '006': ('resistência do projeto', 'a equipe libera', 'calculadas no projeto'), '002': ('pessoas de 75 kg',), '007': ('simulação',)}.items():
            for x in bons:
                self.assertIn(x, self.texto(n), n)

    def test_nenhum_texto_sai_da_margem_em_nenhum_instante(self):
        """Mede o traço desenhado de verdade (letra + contorno), com câmera, quique e giro, da entrada ao fim da cena, e a legenda."""
        import cairocffi as cairo
        from ei.producao import H, desenho, legenda
        achados, onde, feitos, vazios = [], [None], [0], [0]

        class Espiao(cairo.Context):
            def text_path(self, s):
                self.s = s; return super().text_path(s)

            def _mede(self, traco):
                """Caixa do caminho em pixels da tela, mais a metade do contorno na escala do momento."""
                if getattr(self, 's', '').strip():
                    k = math.hypot(*self.user_to_device_distance(1, 0)) * self.get_line_width() / 2 if traco else 0
                    self.save(); self.identity_matrix(); a, y0, b, y1 = self.path_extents(); self.restore(); vazios[0] += a == b == y0 == y1; a -= k; b += k
                    m = .05 if abs((a + b) / 2 - W / 2) < W * .008 else .02; feitos[0] += 1
                    if (a < m * W - 1 or b > W - m * W + 1):
                        achados.append((*onde[0], self.s, round(a), round(b)))
                self.s = ''

            def stroke_preserve(self):
                self._mede(True); return super().stroke_preserve()

            def fill(self):
                self._mede(False); return super().fill()
        sup = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)      # sem limite: numa tela pequena o Cairo descarta a letra que cai fora e nada seria medido
        for i in json.loads((RAIZ / 'config/canal.json').read_text(encoding='utf-8'))['fila']:
            for n, c in enumerate(ler(i[3:6])['cenas']):
                dur = max(1.4, len(c['fala'].split()) / 2.8)
                for t in [k / 30 for k in range(13)] + [.5, .6, .75, 1, dur / 2, dur * .8, dur - .03]:
                    onde[0] = (i[:6], n, round(t, 2)); ctx = Espiao(sup); z = 1 + .06 * max(0, 1 - t / montagem.PUNCH) + .035 * min(1, t / dur)
                    ctx.save(); ctx.translate(W / 2, H * .42); ctx.scale(z, z); ctx.translate(-W / 2, -H * .42); CENAS[c['visual']['tipo']](ctx, t, dur, c['visual']); ctx.restore()
                pal = c['fala'].split(); passo = dur / len(pal); g = legenda.blocos([(p, k * passo, (k + 1) * passo) for k, p in enumerate(pal)])
                for k in range(len(pal)):
                    onde[0] = (i[:6], n, 'legenda'); legenda.desenhar(Espiao(sup), g, (k + .5) * passo, W)
        self.assertGreater(feitos[0], 9000); self.assertEqual(vazios, [0], 'texto não medido'); self.assertEqual(achados, [])

    def test_texto_largo_ou_na_borda_e_trazido_para_dentro(self):
        import cairocffi as cairo
        from ei.producao import desenho
        for x, anc, tam, z in ((W / 2, 'centro', 300, 1), (W / 2, 'centro', 120, 1.3), (5, 'esquerda', 60, 1), (W - 5, 'direita', 60, 1.06), (W - 20, 'centro', 60, 1)):
            for lado in (1, .5):      # vídeo final e rascunho
                ctx = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, int(W * lado), 60)); ctx.scale(lado, lado); ctx.translate(W / 2, 0); ctx.scale(z, z); ctx.translate(-W / 2, 0)
                vistos = []; original = ctx.stroke_preserve; ctx.stroke_preserve = lambda: (vistos.append(ctx.stroke_extents()), original())
                desenho.texto(ctx, 'ESQUEMA SEM ESCALA', x, 40, tam, 'amarelo', ancora=anc); a, _, b, _ = vistos[0]
                e, d = ctx.user_to_device(a, 0)[0] / lado, ctx.user_to_device(b, 0)[0] / lado; m = .05 if x == W / 2 else .02
                self.assertGreaterEqual(e, m * W - 1); self.assertLessEqual(d, W - m * W + 1)

    def test_legenda_exportada_tem_o_tempo_de_cada_palavra(self):
        cenas = [{'i': 0, 'inicio': 61.5, 'palavras': [('Oi,', 0, .4), ('rio.', .5, 1)], 'grupos': [[('Oi,', 0, .4)], [('rio.', .5, 1)]]}]
        self.assertEqual(montagem.palavras_no_tempo(cenas)[1], {'cena': 0, 'palavra': 'rio.', 'inicio': 62.0, 'fim': 62.5})
        self.assertIn('00:01:02.000 --> 00:01:02.500\nrio.', montagem.vtt(cenas))

    def test_legenda_com_falha_reprova(self):
        r = {'cenas': [{'fala': 'Oi, rio.'}]}; ok = [{'palavra': 'Oi,', 'inicio': 0, 'fim': .4}, {'palavra': 'rio.', 'inicio': .5, 'fim': 1}]
        self.assertEqual(montagem.conferir_tempos(ok, r, 1), [])
        for ruim in (ok[:1], ok[::-1], ok + ok[1:], [ok[0], {**ok[1], 'fim': .5}], [ok[0], {**ok[1], 'fim': 9}], []):
            self.assertTrue(montagem.conferir_tempos(ruim, r, 1), ruim)

    @unittest.skipUnless(importlib.util.find_spec('num2words'), 'num2words não instalado')
    def test_escuta_junta_numero_e_unidade_partidos(self):
        import importlib.util
        s = importlib.util.spec_from_file_location('ouvir', RAIZ / 'scripts/ouvir.py'); o = importlib.util.module_from_spec(s); s.loader.exec_module(o)
        c = lambda a, b: o.comparar([(w, 0) for w in a.split()], [(w, 0) for w in b.split()])['trocas']
        for a, b in (('cinco quilos', '5 kg'), ('sete mil e oitocentos', '7 .800'), ('dez metros por segundo', '10 m/s.'), ('cinco toneladas por metro quadrado', '5 tf/m²'),
                     ('menos cinco quilos', '-5 kg'), ('menos cinco quilos', '- 5 kg'), ('um vírgula cinco quilos', '1 ,5 kg')):
            self.assertEqual(c(a, b), [], (a, b))
        for a, b in (('cinco quilos', '-5 kg'), ('cinco quilos', '5 t'), ('dez metros', '10 m/s'), ('cinco toneladas', '5 tf/m²'), ('cinco quilos', '6 kg')):
            self.assertTrue(any(t['numero_ou_unidade'] for t in c(a, b)), (a, b))

    def test_escuta_entende_numero_brasileiro(self):
        s = importlib.util.spec_from_file_location('ouvir', RAIZ / 'scripts/ouvir.py'); o = importlib.util.module_from_spec(s); s.loader.exec_module(o); n = lambda x: ' '.join(o.normal(x))
        for a, b in (('1.000.000', 'um milhao'), ('4,3 bilhões', 'quatro virgula tres bilhoes'), ('1,5 kg', 'um virgula cinco quilos'), ('1000 kg', 'mil quilos'), ('7.800 litros', 'sete mil e oitocentos litros'), ('5%', 'cinco por cento'), ('2016.', 'dois mil e dezesseis')):
            self.assertEqual(n(a), b)
        for a, b in (('1.000.000', '1000'), ('1,5', '15'), ('5 kg', '5 t')):
            self.assertNotEqual(n(a), n(b))

    def test_procedencia_presa_a_versao_imutavel(self):
        p = montagem.procedencia(); rev = re.search(r'[0-9a-f]{40}', p['voz']).group()
        self.assertIn(rev, (RAIZ / 'scripts/baixar_voz.py').read_text(encoding='utf-8')); self.assertRegex(p['voz_modelo_sha256'], r'^[0-9a-f]{64}$')
        self.assertIn('CC0', (RAIZ / 'docs/licencas/piper-faber-MODEL_CARD.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
