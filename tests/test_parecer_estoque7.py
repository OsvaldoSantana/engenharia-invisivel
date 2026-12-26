"""O que o parecer independente do estoque-7 pediu, preso em teste."""
import json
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

    def test_nenhum_texto_sai_da_mascara(self):
        """Desenha cada cena da fila e mede todo texto: nenhum chega a 2% da borda com o zoom da câmera; o central fica em 5%."""
        import cairocffi as cairo
        from ei.producao import desenho
        z = 1.035; original = desenho.texto; achados = []
        cena = [None]

        def espia(ctx, s, x, y, tam, *a, **k):
            w, t = original(ctx, s, x, y, tam, *a, **k); anc = k.get('ancora', a[1] if len(a) > 1 else 'centro')
            esq = x - w / 2 if anc == 'centro' else x - w if anc == 'direita' else x; cantos = [ctx.user_to_device(xx, y)[0] for xx in (esq, esq + w)]
            for c in cantos:
                if s.strip() and not .02 * W <= W / 2 + (c - W / 2) * z <= .98 * W:
                    achados.append((cena[0], s, round(c)))
            return w, t
        mods = {sys.modules[f.__module__] for f in CENAS.values()}; antes = {m: m.texto for m in mods if hasattr(m, 'texto')}
        try:
            for m in antes:
                m.texto = espia
            sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, 200)
            for i in json.loads((RAIZ / 'config/canal.json').read_text(encoding='utf-8'))['fila']:
                for n, c in enumerate(ler(i[3:6])['cenas']):
                    cena[0] = (i[:6], n); ctx = cairo.Context(sup); CENAS[c['visual']['tipo']](ctx, 2.5, 3.0, c['visual'])
        finally:
            for m, f in antes.items():
                m.texto = f
        self.assertEqual(achados, [])

    def test_legenda_exportada_tem_o_tempo_de_cada_palavra(self):
        cenas = [{'i': 0, 'inicio': 61.5, 'palavras': [('Oi,', 0, .4), ('rio.', .5, 1)], 'grupos': [[('Oi,', 0, .4)], [('rio.', .5, 1)]]}]
        self.assertEqual(montagem.palavras_no_tempo(cenas)[1], {'cena': 0, 'palavra': 'rio.', 'inicio': 62.0, 'fim': 62.5})
        self.assertIn('00:01:02.000 --> 00:01:02.500\nrio.', montagem.vtt(cenas))

    def test_procedencia_presa_a_versao_imutavel(self):
        p = montagem.procedencia(); rev = re.search(r'[0-9a-f]{40}', p['voz']).group()
        self.assertIn(rev, (RAIZ / 'scripts/baixar_voz.py').read_text(encoding='utf-8')); self.assertRegex(p['voz_modelo_sha256'], r'^[0-9a-f]{64}$')
        self.assertIn('CC0', (RAIZ / 'docs/licencas/piper-faber-MODEL_CARD.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
