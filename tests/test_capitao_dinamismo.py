"""Redesenho Capitão + dinamismo (prova EI-048, avaliação do titular).

Cobre: expressões novas atuando (susto/vitoria/duvida distintas das
antigas e entre si, em vários instantes), boca falando e olhar,
câmera/palco/contagem/payoff da biblioteca, bordão FALADO sem "oxe"
(portão de gírias da voz faber) com o lugar da voz nova marcado,
assinatura sonora mixada via hook opt-in sem mudar o hash de quem não
usa (pino EI-006) e a fórmula da cena 9 fechando na tela.
"""
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, componentes as C, mascote as M, ritual as R  # noqa: E402
from ei.producao.cenas_varal import varal  # noqa: E402


def _render(desenha, t=1.0):
    import cairocffi as cairo
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
    ctx = cairo.Context(sup)
    ctx.scale(.5, .5)
    desenha(ctx, t)
    return bytes(sup.get_data())


def _roteiro048():
    return json.loads((RAIZ / 'roteiros/ei-048-varal-roupa-molhada.json')
                      .read_text(encoding='utf-8'))


class TestCapitaoAtuando(unittest.TestCase):
    def test_expressoes_novas_distintas_e_vivas(self):
        imagens = {}
        for expr in M.EXPRESSOES:
            for t in (0.05, 0.4, 1.0, 2.2):
                img = _render(lambda c, t=t, e=expr: M.mascote(
                    c, 400, 1500, 680, t, expressao=e, entrada=False))
                self.assertTrue(any(img), f'{expr} t={t} vazio')
            imagens[expr] = _render(lambda c, t, e=expr: M.mascote(
                c, 400, 1500, 680, 1.0, expressao=e, entrada=False))
        self.assertEqual(len(set(imagens.values())), len(M.EXPRESSOES),
                         'cada expressão precisa ler diferente em miniatura')

    def test_movimento_continuo_nao_congela(self):
        for expr in M.EXPRESSOES:
            a = _render(lambda c, t, e=expr: M.mascote(c, 400, 1500, 680, 1.0,
                                                    expressao=e, entrada=False))
            b = _render(lambda c, t, e=expr: M.mascote(c, 400, 1500, 680, 1.37,
                                                    expressao=e, entrada=False))
            self.assertNotEqual(a, b, f'{expr} congelou entre quadros')

    def test_falando_e_olhar_mudam_o_rosto(self):
        base = _render(lambda c, t: M.mascote(c, 400, 1500, 680, 1.0, entrada=False))
        falando = _render(lambda c, t: M.mascote(c, 400, 1500, 680, 1.0,
                                              entrada=False, falando=True))
        olhando = _render(lambda c, t: M.mascote(c, 400, 1500, 680, 1.0,
                                              entrada=False, olhar=(1, -1)))
        self.assertNotEqual(base, falando)
        self.assertNotEqual(base, olhando)

    def test_posicao_padrao_grande(self):
        _, y, s = M.POSICAO_PADRAO
        self.assertGreaterEqual(s, 600, 'Capitão pequeno foi o problema do EI-048')
        self.assertGreaterEqual(y, 1400)


class TestBibliotecaDinamica(unittest.TestCase):
    def test_camera_modos_distintos_e_em_movimento(self):
        def cena(modo, t):
            def desenha(ctx, _t):
                C.cenario(ctx, t, palco=True)
                with C.camera(ctx, t, 3.6, modo):
                    C.cartao(ctx, 540, 800, 500, 220, 'TESTE', 'ciano', t=t)
            return _render(desenha, t)
        imagens = {cena(m, 2.6) for m in
                   ('push', 'pull', 'pan_dir', 'pan_esq', 'impacto', 'deriva')}
        self.assertEqual(len(imagens), 6)
        self.assertNotEqual(cena('push', 0.4), cena('push', 2.8))

    def test_palco_preenche_o_quadro(self):
        com = _render(lambda c, t: C.cenario(c, t, palco=True))
        sem = _render(lambda c, t: C.cenario(c, t, chao=1180))
        self.assertNotEqual(com, sem)
        self.assertNotEqual(_render(lambda c, t: C.cenario(c, 0.5, palco=True)),
                            _render(lambda c, t: C.cenario(c, 2.5, palco=True)),
                            'parallax do palco precisa se mover')

    def test_numero_conta_e_pousa_no_valor(self):
        fracs = []
        for t in (0.0, 0.4, 0.8, 1.2, 2.0):
            fracs.append(C.numero_contando(_ctx(), t, '25 kgf', 540, 800,
                                           dur=1.1))
        self.assertEqual(fracs[0], 0.0)
        self.assertTrue(all(a <= b for a, b in zip(fracs, fracs[1:])))
        self.assertEqual(fracs[-1], 1.0)
        self.assertEqual(C._parse_rotulo('2,5×'), (2.5, '×', 1))
        self.assertEqual(C._fmt_numero(2.5, 1), '2,5')

    def test_payoff_grande_fracao(self):
        self.assertEqual(C.payoff_grande(_ctx(), 0.0, '25 kgf', atraso=.25), 0.0)
        self.assertEqual(C.payoff_grande(_ctx(), 3.0, '25 kgf', atraso=.25), 1.0)


def _ctx():
    import cairocffi as cairo
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return cairo.Context(sup)


class TestBordaoEAssinatura(unittest.TestCase):
    def test_bordao_falado_sem_oxe_e_lugar_da_voz_nova(self):
        # "oxe" é candidata em girias.json: não cabe na voz faber atual
        self.assertNotIn('oxe', R.BORDAO_FALADO.lower())
        self.assertIn('oxe', R.BORDAO_VOZ_NOVA.lower())
        r = _roteiro048()
        self.assertTrue(r['cenas'][0]['fala'].startswith(R.BORDAO_FALADO))
        self.assertIn('de novo', r['cenas'][-1]['fala'])
        self.assertEqual(r['capitao']['bordao_voz_nova'], R.BORDAO_VOZ_NOVA)
        from ei.producao.roteiro import carregar
        carregar(RAIZ / 'roteiros/ei-048-varal-roupa-molhada.json')  # portões

    def test_hook_capitao_nao_muda_hash_de_quem_nao_usa(self):
        from ei.producao.estoque import versao
        self.assertEqual(versao('ei-006-pilar-dentro-do-rio'),
                         '58bb655ce8e82352')

    def test_planejar_atrasa_voz_da_abertura(self):
        from ei.producao import montagem
        from ei.audiovisual import RATE

        class VozFake:
            def falar(self, texto, cena=None):
                n = RATE  # 1 s de "voz"
                return b'\x01\x00' * n, ([(texto.split()[0], 0.0, 1.0)], False)
        r = {'capitao': {'assinatura': True},
             'cenas': [{'fala': 'Bora fazer a conta!', 'visual': {'tipo': 'varal'},
                        'som': []},
                       {'fala': 'Outra cena.', 'visual': {'tipo': 'varal'},
                        'som': []}]}
        cenas, _ = montagem.planejar(r, VozFake())
        self.assertAlmostEqual(cenas[0]['palavras'][0][1], 0.55, places=2)
        self.assertAlmostEqual(cenas[1]['palavras'][0][1], 0.0, places=2)
        r2 = {'cenas': r['cenas']}
        cenas2, _ = montagem.planejar(r2, VozFake())
        self.assertAlmostEqual(cenas2[0]['palavras'][0][1], 0.0, places=2)


class TestCenaVaral(unittest.TestCase):
    def test_todas_as_cenas_renderizam_e_se_movem(self):
        r = _roteiro048()
        for i, cena in enumerate(r['cenas']):
            a = _render(lambda c, t, v=cena['visual']: varal(c, t, 3.6, v), 0.7)
            b = _render(lambda c, t, v=cena['visual']: varal(c, t, 3.6, v), 2.1)
            self.assertTrue(any(a), f'cena {i} vazia')
            self.assertNotEqual(a, b, f'cena {i} ({cena["visual"]["modo"]}) congelou')

    def test_formula_da_cena9_fecha(self):
        v = _roteiro048()['cenas'][9]['visual']
        self.assertEqual(v['valores'], ['25', '16 m²', '1,6'])
        self.assertEqual(v['operador'], ['×', '÷'])
        self.assertAlmostEqual(25 * 16 / 1.6, float(v['resultado']))


if __name__ == '__main__':
    unittest.main()
