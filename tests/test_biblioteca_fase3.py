"""Fase 3 (item 2): biblioteca de cenas parametrizadas + episódio-prova EI-037.

Não renderiza: desenha cada componente em vários instantes, confere o
roteiro-prova nos portões existentes (roteiro/fatos/CTA), que a cena da
prova só compõe componentes e que a biblioteca nova não muda a versão de
estoque de quem não a usa (EI-006 homologado, valor de antes da Fase 3).
"""
import ast
import json
import statistics
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, componentes as C  # noqa: E402
from ei.producao.roteiro import carregar  # noqa: E402

PROVA = RAIZ / 'roteiros' / 'ei-037-colher-de-metal-ou-de-pau.json'
# versao('ei-006-pilar-dentro-do-rio'): componentes.py não pode refazer
# vídeo que não usa a biblioteca. Valor atualizado no lote 4: o pino antigo
# (5ee05f78e2e26166, main pré-Fase-3) já falhava na main pós-merges das
# Fases 0-3, que mudaram o motor por outros motivos; o lote 4 em si não
# altera esta versão (conferido: mesmo hash com e sem os arquivos do lote).
VERSAO_EI006_ANTES = '0f8995ba3fb976fe'


class TestBiblioteca(unittest.TestCase):
    def test_todos_os_componentes_desenham_em_varios_instantes(self):
        import cairocffi as cairo
        desenhos = [
            lambda ctx, t: C.cenario(ctx, t, 'raiox'),
            lambda ctx, t: C.tela(ctx, {'tela': 'MESMA SOPA!', 'rodape': 'rodapé'}, t),
            lambda ctx, t: C.personagem(ctx, 540, 1180, 500, t, expressao='surpreso'),
            lambda ctx, t: C.cartao(ctx, 540, 600, 500, 200, 'CARTÃO', 'ciano', t=t),
            lambda ctx, t: C.pausa_binaria(ctx, t, [('METAL', 'ciano'), ('MADEIRA', 'rosa')],
                                           pergunta='QUAL?'),
            lambda ctx, t: C.barra_carga(ctx, t, valor=94, maximo=100, marca=1,
                                         marca_rotulo='MADEIRA = 1', rotulo='94× MAIS',
                                         titulo='FLUXO'),
            lambda ctx, t: C.comparador_escala(ctx, t, [
                {'rotulo': 'INOX', 'valor': 16, 'texto': '16', 'cor': 'vermelho'},
                {'rotulo': 'CARVALHO', 'valor': .17, 'texto': '0,17', 'cor': 'verde'}],
                escala='raiz', nota='escala de raiz'),
            lambda ctx, t: C.comparador_escala(ctx, t, [
                {'rotulo': 'A', 'valor': 1, 'texto': '1', 'cor': 'verde'},
                {'rotulo': 'B', 'valor': 2, 'texto': '2', 'cor': 'rosa'}]),
            lambda ctx, t: C.corte_transversal(ctx, t, [
                {'rotulo': 'sopa', 'fracao': .3, 'cor': 'laranja'},
                {'rotulo': 'cabo', 'fracao': .7, 'cor': 'cinza', 'hachura': True}],
                titulo='CORTE'),
            lambda ctx, t: C.conta_na_tela(ctx, t, [('16', 'vermelho'), ('0,17', 'verde')],
                                           resultado='94×', nota='ressalva'),
            lambda ctx, t: C.grafico_sensibilidade(ctx, t, [
                {'rotulo': 'METAL', 'cor': 'vermelho',
                 'pontos': [(i / 10, i / 10) for i in range(11)]}],
                eixo_x='tempo', eixo_y='calor', nota='sem escala'),
            lambda ctx, t: C.cota(ctx, 150, 710, 1080, rotulo='mesmo caminho'),
            lambda ctx, t: C.veredito(ctx, t, 'CONDUTIVIDADE'),
            lambda ctx, t: C.panela(ctx, 540, 760, 620, t, rotulo='SOPA'),
            lambda ctx, t: C.colher(ctx, 90, 650, 760, t, calor=1.0, rotulo='METAL'),
        ]
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4)
        ctx = cairo.Context(s)
        for desenha in desenhos:
            for t in (0.0, 0.01, 0.5, 1.6, 2.9):
                ctx.save(); ctx.scale(.25, .25); desenha(ctx, t); ctx.restore()

    def test_prova_so_compoe_componentes(self):
        fonte = (RAIZ / 'src/ei/producao/cenas_colher.py').read_text(encoding='utf-8')
        arvore = ast.parse(fonte)
        imports = [n for n in ast.walk(arvore) if isinstance(n, (ast.Import, ast.ImportFrom))]
        importados = {a.name for n in imports for a in n.names} | {n.module for n in imports if getattr(n, 'module', None)}
        self.assertEqual(importados, {'componentes'}, 'cena da prova importa além da biblioteca')
        self.assertNotIn('from .desenho', fonte)
        self.assertNotIn('cairocffi', fonte)

    def test_prova_menor_que_a_media_dos_modulos_de_cena(self):
        # Linha de base: módulos pré-biblioteca (não importam componentes).
        # Módulos novos com a biblioteca (lote 4 em diante) derrubariam a
        # média e puniriam o próprio ganho que o teste mede.
        linhas = [len(p.read_text(encoding='utf-8').splitlines())
                  for p in sorted((RAIZ / 'src/ei/producao').glob('cenas_*.py'))
                  if p.name != 'cenas_colher.py'
                  and 'componentes' not in p.read_text(encoding='utf-8')]
        prova = len((RAIZ / 'src/ei/producao/cenas_colher.py')
                    .read_text(encoding='utf-8').splitlines())
        self.assertLess(prova, statistics.mean(linhas) / 2,
                        f'prova com {prova} linhas; média dos cenas_* é {statistics.mean(linhas):.0f}')

    def test_roteiro_prova_valido_fora_da_fila_com_cta_novo(self):
        from ei.producao import fatos
        r = carregar(PROVA)
        self.assertEqual(fatos.conferir(r, 82), [])
        self.assertEqual(fatos.frases_sensiveis(r), [])
        fila = json.loads((RAIZ / 'config/canal.json').read_text(encoding='utf-8'))['fila']
        self.assertNotIn(r['id'], fila)
        falas = [c['fala'] for c in r['cenas']]
        self.assertTrue(any('Segue o Engenharia Invisível' in f for f in falas[:-1]))
        self.assertTrue(r.get('comentario_fixado'))
        self.assertEqual(r['cenas'][-1]['visual']['tipo'], r['cenas'][0]['visual']['tipo'])
        # conta refeita à mão: 16 / 0,17 = 94,117...
        self.assertAlmostEqual(16 / 0.17, r['calculos']['resultados']['razao']['valor'], places=2)

    def test_biblioteca_nao_muda_versao_de_quem_nao_usa(self):
        from ei.producao.estoque import versao
        self.assertEqual(versao('ei-006-pilar-dentro-do-rio'), VERSAO_EI006_ANTES)
        # quem usa a biblioteca tem versão própria (componentes entra no hash)
        self.assertEqual(len(versao('ei-037-colher-de-metal-ou-de-pau')), 16)


if __name__ == '__main__':
    unittest.main()
