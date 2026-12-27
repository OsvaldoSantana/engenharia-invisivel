"""Carisma item 4: vulnerabilidade opt-in (docs/CARISMA_4_VULNERABILIDADE.md).

Confere que o campo é opcional de verdade (ausente em legado, variante,
demo do item 3 e roteiro novo = sem erro nem aviso; frequência ~1 em 3 é
meta de pauta), o schema quando presente (padrões aposta_errada/
confissao/duvida, conta sempre vence citada e no terço final, aposta
sobre intuição antes da conta e sem número, confissão ficcional marcada
no campo e na fala, proibido em sensivel, sem garantia/jurídico/região),
os 2 demos fora da fila com contas conferidas, o desenho opt-in nas duas
fases e — o ponto crítico — que nada disso muda a versão de estoque de
quem não usa o módulo (EI-006 homologado, mesmo pino dos itens 1–3).
"""
import copy
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, vulnerabilidade as V  # noqa: E402
from ei.producao.roteiro import RoteiroInvalido, carregar  # noqa: E402

VERSAO_EI006_ANTES = '0f8995ba3fb976fe'   # mesmo pino dos itens 1, 2 e 3
DEMOS = sorted((RAIZ / 'roteiros' / 'demo').glob('ei-90[45]-*.json'))


def demo(n=0):
    return carregar(DEMOS[n])


def muta(r, padrao=None, texto=None, correcao=None, ficcional='manter',
         cena_texto=None, cena_correcao=None):
    """Troca campos mantendo as falas das cenas em sincronia."""
    r = copy.deepcopy(r)
    v = r['vulnerabilidade']
    if padrao is not None:
        v['padrao'] = padrao
    if ficcional != 'manter':
        if ficcional is None:
            v.pop('ficcional', None)
        else:
            v['ficcional'] = ficcional
    for campo, novo in (('texto', texto), ('correcao', correcao)):
        if novo is not None:
            antiga = v[campo]
            v[campo] = novo
            for c in r['cenas']:
                if c['fala'] == antiga:
                    c['fala'] = novo
    for campo, destino in (('texto', cena_texto), ('correcao', cena_correcao)):
        if destino is not None:
            falas = [c['fala'] for c in r['cenas']]
            i = falas.index(v[campo])
            falas[i], falas[destino] = falas[destino], falas[i]
            for c, f in zip(r['cenas'], falas):
                c['fala'] = f
    return r


class TestOptIn(unittest.TestCase):
    def test_ausente_eh_silencio_em_todo_mundo(self):
        # legados, variantes e demos do item 3: sem o campo, sem aviso
        for pasta in ('roteiros', 'roteiros/variantes'):
            for arq in sorted((RAIZ / pasta).glob('*.json')):
                with self.subTest(arq.name):
                    self.assertEqual(V.validar(carregar(arq)), [])
        for arq in sorted((RAIZ / 'roteiros' / 'demo').glob('ei-90[123]-*.json')):
            with self.subTest(arq.name):
                self.assertEqual(V.validar(carregar(arq)), [])
        # roteiro novo sem o campo também passa: é opt-in, não obrigação
        r = demo(); del r['vulnerabilidade']
        self.assertEqual(V.validar(r), [])

    def test_frequencia_meta_de_pauta(self):
        com = demo()
        sem = demo(); del sem['vulnerabilidade']
        self.assertEqual(V.avaliar_frequencia([com, com] + [sem] * 4), [])
        self.assertEqual(len(V.avaliar_frequencia([com] * 6)), 1)   # 100%
        self.assertIn('acima da meta', V.avaliar_frequencia([com] * 6)[0])
        self.assertEqual(len(V.avaliar_frequencia([sem] * 6)), 1)   # 0%
        self.assertIn('abaixo da meta', V.avaliar_frequencia([sem] * 6)[0])
        self.assertEqual(V.avaliar_frequencia([com] * 5), [])       # janela curta
        self.assertAlmostEqual(V.FREQUENCIA_ALVO, 1 / 3)


class TestSchemaVulnerabilidade(unittest.TestCase):
    def reprova(self, r, trecho):
        with self.assertRaisesRegex(RoteiroInvalido, trecho):
            V.validar(r)

    def test_demos_aceitos(self):
        self.assertEqual(len(DEMOS), 2)
        padroes = set()
        for arq in DEMOS:
            r = carregar(arq)
            with self.subTest(r['id']):
                self.assertEqual(V.validar(r), [])
                padroes.add(r['vulnerabilidade']['padrao'])
        self.assertEqual(padroes, {'aposta_errada', 'confissao'})

    def test_duvida_aceita(self):
        r = muta(demo(),
                 padrao='duvida',
                 texto='Será que a sombra da varanda muda tanto assim ao longo do dia?',
                 correcao='A conta respondeu: muda, e o desenho da sombra prova isso rapidinho.')
        self.assertEqual(V.validar(r), [])

    def test_tipo_chaves_padrao(self):
        r = demo(); r['vulnerabilidade'] = 'eu errei, gente, foi mal aí'
        self.reprova(r, 'deve ser objeto')
        r = demo(); r['vulnerabilidade']['extra'] = 1
        self.reprova(r, 'chaves desconhecidas')
        self.reprova(muta(demo(), padrao='vergonha'), 'padrao')
        r = demo(); r['vulnerabilidade']['texto'] = ''
        self.reprova(r, 'texto vazio')

    def test_proibido_em_sensivel(self):
        for n in (0, 1):
            r = demo(n); r['sensivel'] = True
            self.reprova(r, 'proibida em caso real sensível')

    def test_confissao_ficcional_marcada(self):
        conf = demo(1)
        self.reprova(muta(conf, ficcional=None), 'ficcional.*true')
        self.reprova(muta(conf, ficcional=False), 'ficcional.*true')
        # marca no campo mas não na fala: pareceria fato da vida real
        self.reprova(muta(conf, texto='Confesso: eu já achei que era fantasma '
                                      'na cozinha da minha casa.'),
                     'marca ficcional na fala')
        # ficcional fora de confissao não cabe
        self.reprova(muta(demo(0), ficcional=True), 'só cabe em confissao')

    def test_marcadores_por_padrao(self):
        self.reprova(muta(demo(0), texto='Frio encolhia tudo, então a garrafa '
                                         'só ia murchar bem quietinha.'),
                     'marcador')
        self.reprova(muta(demo(1), texto='Nessa história inventada, eu achei '
                                         'que era fantasma na cozinha.'),
                     'marcador')

    def test_sem_numero_garantia_juridico_regiao(self):
        # chute numérico errado é o erro na competência central: recusado
        self.reprova(muta(demo(0), texto='Eu apostei que eram três toneladas '
                                         'de gelo dentro da garrafa toda.'),
                     'número por extenso')
        self.reprova(muta(demo(0), correcao='A conta me corrigiu: são 45 '
                                            'mililitros a mais na garrafa.'),
                     'número em algarismo')
        self.reprova(muta(demo(0), correcao='A conta me corrigiu: esse '
                                            'material aguenta qualquer peso.'),
                     'garantia')
        self.reprova(muta(demo(0), texto='Eu apostei que a culpa da garrafa '
                                         'era de quem encheu aquilo.'),
                     'veredito jurídico')
        self.reprova(muta(demo(0), texto='Eu apostei que gente dessa região '
                                         'congela garrafa torta por costume.'),
                     'pessoa/região')

    def test_conta_sempre_vence_e_citada(self):
        self.reprova(muta(demo(0), correcao='Errei feio, foi mal, gente, '
                                            'a intuição me enganou todinho.'),
                     'citar a conta')
        r = demo(0); r['cenas'][-3]['fala'] = 'Outra fala qualquer no lugar da correção.'
        self.reprova(r, 'correcao não é a fala exata')
        r = demo(0); r['cenas'][1]['fala'] = 'Outra fala qualquer no lugar da aposta.'
        self.reprova(r, 'texto não é a fala exata')

    def test_posicoes_e_ordem(self):
        n = len(demo(0)['cenas'])
        # aposta depois da conta não é aposta
        self.reprova(muta(demo(0), cena_texto=8), 'tarde demais')
        # correção cedo demais / na cena final
        self.reprova(muta(demo(0), cena_correcao=5), 'cedo demais')
        self.reprova(muta(demo(0), cena_correcao=n - 1), 'não é a cena final')
        # ordem invertida
        r = muta(demo(0), cena_texto=11, cena_correcao=1)
        self.reprova(r, 'tarde demais|ordem invertida|cedo demais')
        # repetição
        r = demo(0); r['cenas'][2]['fala'] = r['vulnerabilidade']['texto']
        self.reprova(r, 'repetidos')

    def test_tamanho_e_uma_frase(self):
        self.reprova(muta(demo(0), texto='Eu apostei que sim.'), 'caracteres')
        self.reprova(muta(demo(0), texto='Eu apostei que frio encolhia tudo. '
                                         'E a garrafa ia murchar quietinha.'),
                     'UMA frase')


class TestDemosEIntegracao(unittest.TestCase):
    def test_demos_contas_opiniao_e_fora_da_fila(self):
        from ei.producao import fatos, opiniao
        fila = json.loads((RAIZ / 'config' / 'canal.json').read_text(encoding='utf-8'))['fila']
        for arq in DEMOS:
            r = carregar(arq)
            with self.subTest(r['id']):
                self.assertEqual(fatos.conferir(r, 80), [])
                self.assertEqual(opiniao.validar(r), [])   # item 3 segue valendo
                self.assertNotIn(r['id'], fila)
                self.assertEqual(r['versao_schema'], 2)

    def test_cenas_e_rotulo(self):
        r = demo(0)
        aposta = V.cena_vulnerabilidade(r, 'texto')
        correcao = V.cena_vulnerabilidade(r, 'correcao')
        self.assertEqual(aposta['fala'], r['vulnerabilidade']['texto'])
        self.assertEqual(aposta['visual']['tela'], 'MINHA APOSTA:')
        self.assertEqual(correcao['fala'], r['vulnerabilidade']['correcao'])
        self.assertEqual(correcao['visual']['tela'], 'APOSTEI ERRADO')
        self.assertIn(r['vulnerabilidade']['correcao'], V.rotulo(r))

    def test_desenho_opt_in_duas_fases(self):
        import cairocffi as cairo
        for arq in DEMOS:
            r = carregar(arq)
            for fase in ('texto', 'correcao'):
                for t in (0.0, 0.5, 1.5):
                    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
                    ctx = cairo.Context(sup); ctx.scale(.5, .5)
                    V.desenhar(ctx, t, r, fase=fase)
                    self.assertTrue(any(bytes(sup.get_data())),
                                    f"{r['id']} {fase} t={t} vazio")
        # parametrizável: fase e demo diferentes, quadros diferentes
        def quadro(r, fase):
            sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
            ctx = cairo.Context(sup); ctx.scale(.5, .5)
            V.desenhar(ctx, 1.5, r, fase=fase)
            return bytes(sup.get_data())
        self.assertNotEqual(quadro(demo(0), 'texto'), quadro(demo(0), 'correcao'))
        self.assertNotEqual(quadro(demo(0), 'correcao'), quadro(demo(1), 'correcao'))

    def test_hash_de_estoque_intacto(self):
        from ei.producao import estoque
        self.assertEqual(estoque.versao('ei-006-pilar-dentro-do-rio'),
                         VERSAO_EI006_ANTES)
        # nenhum roteiro/cena existente importa o módulo (opt-in de verdade)
        for arq in (RAIZ / 'roteiros').glob('*.json'):
            if arq.name >= 'ei-048':
                continue   # lote 5 usa vulnerabilidade (048/051/054/057)
            self.assertNotIn('vulnerabilidade', arq.read_text(encoding='utf-8'),
                             arq.name)
        for arq in (RAIZ / 'src' / 'ei' / 'producao').glob('cenas*.py'):
            if arq.name in {'cenas_varal.py','cenas_telha.py','cenas_piscina.py','cenas_panela.py','cenas_ponte_rio.py','cenas_itaipu.py','cenas_cadeira.py','cenas_escada_rolante.py','cenas_peso_brasil.py','cenas_gelo_boia.py'}:
                continue
            self.assertNotIn('vulnerabilidade', arq.read_text(encoding='utf-8'),
                             arq.name)


if __name__ == '__main__':
    unittest.main()
