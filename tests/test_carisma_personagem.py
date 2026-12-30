"""Carisma item 1: mascote opt-in (docs/CARISMA_1_PERSONAGEM.md).

Confere as 5 expressões desenhando em vários instantes, que cada expressão
é visualmente distinta, posição/escala parametrizáveis, paleta fixada,
expressão inválida recusada, e — o ponto crítico — que o módulo novo não
muda a versão de estoque de quem não o usa (EI-006 homologado, pino da
Fase 3) nem é importado por cena/roteiro existente (opt-in de verdade).
"""
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, mascote as M  # noqa: E402

VERSAO_EI006_ANTES = '0f8995ba3fb976fe'   # mesmo pino de test_biblioteca_fase3


def _render(expr='neutro', x=540, y=1180, s=560, t=1.0, vira=1):
    import cairocffi as cairo
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
    ctx = cairo.Context(sup)
    ctx.scale(.5, .5)
    M.mascote(ctx, x, y, s, t, expressao=expr, vira=vira)
    return bytes(sup.get_data())


class TestMascote(unittest.TestCase):
    def test_expressoes_e_nomes(self):
        # redesenho EI-048: susto/vitoria/duvida somam às cinco originais
        self.assertEqual(M.EXPRESSOES,
                         ('neutro', 'espanto', 'ironia', 'veredito', 'aposta',
                          'susto', 'vitoria', 'duvida'))
        self.assertEqual(M.NOME, 'Capitão Prancheta')
        self.assertEqual(M.OPCOES_NOME,
                         ('Zé Prumo', 'Capitão Prancheta', 'Mestre Arco'))

    def test_paleta_bandeira_pe(self):
        self.assertEqual(M.CORES['camisa'], '#3155A4')
        self.assertEqual(M.CORES['capacete'], '#FFB511')
        self.assertEqual(M.CORES['acento_vermelho'], '#C34342')
        self.assertEqual(M.CORES['acento_verde'], '#00AD4A')

    def test_desenha_todas_as_expressoes_em_varios_instantes(self):
        for expr in M.EXPRESSOES:
            for t in (0.0, 0.01, 0.5, 1.6, 2.9):
                self.assertTrue(any(_render(expr, t=t)), f'{expr} t={t} vazio')

    def test_cada_expressao_eh_visualmente_distinta(self):
        imagens = {_render(expr) for expr in M.EXPRESSOES}
        self.assertEqual(len(imagens), len(M.EXPRESSOES))

    def test_posicao_escala_e_vira_parametrizaveis(self):
        base = _render()
        self.assertNotEqual(base, _render(x=300))
        self.assertNotEqual(base, _render(y=900))
        self.assertNotEqual(base, _render(s=320))
        self.assertNotEqual(base, _render(vira=-1))
        x, y, s = M.POSICAO_PADRAO
        self.assertTrue(any(_render(x=x, y=y, s=s)))

    def test_expressao_invalida_recusada(self):
        with self.assertRaises(ValueError):
            _render('bravo')

    def test_opt_in_nenhuma_cena_ou_roteiro_existente_usa(self):
        producao = RAIZ / 'src/ei/producao'
        for modulo in producao.glob('cenas*.py'):
            if modulo.name in {'cenas_varal.py','cenas_telha.py','cenas_piscina.py','cenas_panela.py','cenas_ponte_rio.py','cenas_itaipu.py','cenas_cadeira.py','cenas_escada_rolante.py','cenas_peso_brasil.py','cenas_gelo_boia.py','cenas_predio.py','cenas_pum.py'}:
                continue   # lote 5 opt-in; mini-série e variante EI-001 também declaram
            self.assertNotIn('mascote', modulo.read_text(encoding='utf-8'),
                             f'{modulo.name} passou a usar o mascote sem opt-in')
        for roteiro in (RAIZ / 'roteiros').glob('*.json'):
            if roteiro.name >= 'ei-048':
                continue
            self.assertNotIn('mascote', roteiro.read_text(encoding='utf-8'),
                             f'{roteiro.name} cita o mascote sem opt-in')

    def test_nao_muda_versao_de_estoque_de_quem_nao_usa(self):
        from ei.producao.estoque import versao
        self.assertEqual(versao('ei-006-pilar-dentro-do-rio'), VERSAO_EI006_ANTES)


if __name__ == '__main__':
    unittest.main()
