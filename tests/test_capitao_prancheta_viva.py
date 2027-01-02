"""Capitão Prancheta Viva (conceito C, decisão do titular 30/dez).

Cobre: a prancheta-cabeça substituindo o mascote genérico na mesma API
(expressões distintas e vivas, boca falando, olhar, vira, entrada),
assinatura do conceito (papel pautado/tinta, capacete minúsculo torto,
lápis gigante, carimbo), reações próprias (susto amassa o papel,
veredito carimba a testa), bordão falado sem "Oxe" na voz faber com o
lugar da voz nova marcado, assinatura sonora opt-in sem mudar o hash
de quem não usa (pino EI-006) e o ritual de abertura/fechamento
renderizando com o personagem novo.
"""
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, mascote as M, ritual as R  # noqa: E402


def _render(desenha, t=1.0):
    import cairocffi as cairo
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
    ctx = cairo.Context(sup)
    ctx.scale(.5, .5)
    desenha(ctx, t)
    return bytes(sup.get_data())


def _cap(expr='neutro', t=1.0, **kw):
    return _render(lambda c, _t: M.mascote(c, 400, 1500, 680, t,
                                           expressao=expr, entrada=False, **kw))


class TestPranchetaViva(unittest.TestCase):
    def test_expressoes_distintas_e_vivas(self):
        imagens = {}
        for expr in M.EXPRESSOES:
            for t in (0.05, 0.4, 1.0, 2.2):
                self.assertTrue(any(_cap(expr, t)), f'{expr} t={t} vazio')
            imagens[expr] = _cap(expr, 1.0)
        self.assertEqual(len(set(imagens.values())), len(M.EXPRESSOES),
                         'cada expressão precisa ler diferente em miniatura')
        for expr in M.EXPRESSOES:      # movimento contínuo, não congela
            self.assertNotEqual(_cap(expr, 1.0), _cap(expr, 1.37),
                                f'{expr} congelou entre quadros')

    def test_falando_olhar_vira_e_entrada(self):
        base = _cap()
        self.assertNotEqual(base, _cap(falando=True))
        self.assertNotEqual(base, _cap(olhar=(1, -1)))
        self.assertNotEqual(base, _cap(vira=-1))
        entrada = _render(lambda c, t: M.mascote(c, 400, 1500, 680, 0.1))
        self.assertTrue(any(entrada))
        self.assertNotEqual(base, entrada)

    def test_assinatura_do_conceito_c(self):
        # paleta do conceito + chaves legadas que ritual/humor leem
        self.assertEqual(M.CORES['tinta'], '#1D4ED8')
        self.assertEqual(M.CORES['corpo'], '#E63946')
        self.assertEqual(M.CORES['papel'], '#FFF6E0')
        self.assertEqual(M.CORES['capacete'], '#FFB511')
        for chave in ('camisa', 'acento_verde', 'acento_vermelho',
                      'prancheta', 'calca'):
            self.assertIn(chave, M.CORES)
        _, y, s = M.POSICAO_PADRAO
        self.assertGreaterEqual(s, 600)
        self.assertGreaterEqual(y, 1400)

    def test_susto_amassa_papel_e_veredito_carimba_testa(self):
        # susto: antes do pouso (sem amassado) != depois (vincos+squash)
        self.assertNotEqual(_cap('susto', 0.2), _cap('susto', 0.75))
        # veredito: marca do carimbo na testa aparece após a batida
        self.assertNotEqual(_cap('veredito', 0.05), _cap('veredito', 0.8))
        # e difere da vitória (check sem carimbo na testa)
        self.assertNotEqual(_cap('veredito', 1.0), _cap('vitoria', 1.0))

    def test_bordao_falado_sem_oxe_e_assinatura_opt_in(self):
        self.assertEqual(R.BORDAO_FALADO, 'Bora fazer a conta!')
        self.assertNotIn('oxe', R.BORDAO_FALADO.lower())
        self.assertIn('oxe', R.BORDAO_VOZ_NOVA.lower())
        from ei.producao.estoque import versao
        self.assertEqual(versao('ei-006-pilar-dentro-do-rio'),
                         '58bb655ce8e82352',
                         'personagem novo não refaz quem não o usa')

    def test_ritual_com_personagem_novo(self):
        for t in (0.3, 1.0, 1.8):
            img = _render(lambda c, _t, t=t: R.abertura(c, t, 'ISSO AGUENTA?'))
            self.assertTrue(any(img))
        img = _render(lambda c, t: R.fechamento(c, 1.8, '25 kgf'))
        self.assertTrue(any(img))
        # abertura se move (entra pulando, boca falando)
        a = _render(lambda c, t: R.abertura(c, 0.5, 'ISSO AGUENTA?'))
        b = _render(lambda c, t: R.abertura(c, 1.2, 'ISSO AGUENTA?'))
        self.assertNotEqual(a, b)

    def test_reacoes_do_humor_com_conceito_c(self):
        from ei.producao import humor
        for reacao in ('capacete_gira', 'capacete_cai', 'prancheta_voa',
                       'olho_arregalado', 'freeze'):
            img = _render(lambda c, t, r=reacao:
                          humor.desenhar_reacao(c, 0.45, r))
            self.assertTrue(any(img), f'{reacao} vazio')

    def test_bordao_declarado_nao_e_giria_solta(self):
        # EI-049..057: bordão falado na abertura/fechamento + spoiler na
        # cena 1 não reprova distância de gíria (assinatura, não gíria);
        # sem a declaração capitao, o mesmo texto reprova.
        import json
        from ei.producao.girias import checar
        for n in range(49, 58):
            arq = next((RAIZ / 'roteiros').glob(f'ei-{n:03d}-*.json'))
            r = json.loads(arq.read_text(encoding='utf-8'))
            self.assertEqual(r['capitao']['bordao_falado'],
                             'Bora fazer a conta!', arq.name)
            # EI-054 em diante: a pergunta vem primeiro (abertura.py);
            # o bordão ficou só no fechamento.
            self.assertEqual(r['cenas'][0]['fala'].startswith(
                'Bora fazer a conta! '), n < 54, arq.name)
            self.assertTrue(r['cenas'][-1]['fala'].endswith(
                'Bora fazer a conta de novo?'), arq.name)
            self.assertEqual(checar(r), [], arq.name)
        r = json.loads(next((RAIZ / 'roteiros').glob(
            'ei-049-*.json')).read_text(encoding='utf-8'))
        del r['capitao']
        self.assertTrue(checar(r), 'sem declaração, bordão volta a ser gíria')



if __name__ == '__main__':
    unittest.main()
