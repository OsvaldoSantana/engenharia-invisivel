"""Carisma item 3: opinião obrigatória em roteiro novo (docs/CARISMA_3_OPINIAO.md).

Confere a regra de transição (47 legados + 2 variantes grandfathered com
aviso, id novo exige o campo, sem burla por versao_schema/slug), o schema
do campo (tipo, alvo, tamanho, marcador, sem número/garantia/jurídico/
região, posição depois do payoff), os 3 demos fora da fila com contas
conferidas, o desenho opt-in e — o ponto crítico — que nada disso muda a
versão de estoque de quem não usa o módulo (EI-006 homologado, mesmo pino
dos itens 1 e 2).
"""
import copy
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, opiniao as O  # noqa: E402
from ei.producao.roteiro import RoteiroInvalido, carregar  # noqa: E402

VERSAO_EI006_ANTES = '58bb655ce8e82352'   # mesmo pino dos itens 1 e 2
# só os demos do item 3 (ei-904/905 são do item 4, teste próprio)
DEMOS = sorted((RAIZ / 'roteiros' / 'demo').glob('ei-90[123]-*.json'))


def demo(n=0):
    return carregar(DEMOS[n])


def muta(r, texto=None, alvo=None, cena=None):
    """Troca a opinião mantendo a fala da cena em sincronia (salvo cena)."""
    r = copy.deepcopy(r)
    antiga = r['opiniao']['texto']
    if texto is not None:
        r['opiniao']['texto'] = texto
        for c in r['cenas']:
            if c['fala'] == antiga:
                c['fala'] = texto
    if alvo is not None:
        r['opiniao']['alvo'] = alvo
    if cena is not None:   # move a fala da opinião para outra cena
        falas = [c['fala'] for c in r['cenas']]
        i = falas.index(r['opiniao']['texto'])
        falas[i], falas[cena] = falas[cena], falas[i]
        for c, f in zip(r['cenas'], falas):
            c['fala'] = f
    return r


class TestTransicao(unittest.TestCase):
    def test_legados_congelados_batem_com_o_disco(self):
        ids = {json.loads(p.read_text(encoding='utf-8'))['id']
               for p in (RAIZ / 'roteiros').glob('*.json')}
        # lote 5 (ei-048+) é o primeiro lote "novo": fora dos legados,
        # com opiniao obrigatória já validada em check.py
        self.assertTrue(set(O.LEGADOS) <= ids)
        self.assertEqual(len(O.LEGADOS), 47)
        self.assertTrue(all(i not in O.LEGADOS for i in ids
                            if i >= 'ei-048'))
        var = {json.loads(p.read_text(encoding='utf-8'))['id']
               for p in (RAIZ / 'roteiros' / 'variantes').glob('*.json')}
        # variante do EI-001 (E9) é nova, com opiniao: fora dos legados
        self.assertEqual(var, set(O.LEGADOS_VARIANTES) | {'ei-001-pum-variante'})

    def test_legado_sem_opiniao_eh_aviso_nao_erro(self):
        for pasta in ('roteiros', 'roteiros/variantes'):
            for arq in sorted((RAIZ / pasta).glob('*.json')):
                r = carregar(arq)
                if r.get('formato') == 'obra':      # segue trama.py (docs/FORMATO_OBRA.md), não o molde com opinião
                    continue
                with self.subTest(arq.name):
                    avisos = O.validar(r)
                    if O.legado(r):
                        self.assertEqual(len(avisos), 1)
                        self.assertIn('grandfathered', avisos[0])
                    else:   # lote 5: opiniao presente e válida, sem aviso
                        self.assertEqual(avisos, [])

    def test_novo_sem_opiniao_reprova(self):
        r = demo(); del r['opiniao']
        with self.assertRaisesRegex(RoteiroInvalido, 'obrigatória em roteiro novo'):
            O.validar(r)

    def test_sem_burla_versao_schema_nem_slug_velho(self):
        r = demo(); del r['opiniao']; r['versao_schema'] = 1
        with self.assertRaises(RoteiroInvalido):
            O.validar(r)   # declarar schema velho não escapa
        r = demo(); del r['opiniao']; r['id'] = 'ei-010-outro-slug-novo'
        with self.assertRaises(RoteiroInvalido):
            O.validar(r)   # número velho com slug novo é roteiro novo
        r = carregar(RAIZ / 'roteiros' / 'ei-006-pilar-dentro-do-rio.json')
        r['versao_schema'] = 2
        with self.assertRaises(RoteiroInvalido):
            O.validar(r)   # legado que assume schema novo assume a regra

    def test_legado_com_opiniao_valida_igual(self):
        r = carregar(RAIZ / 'roteiros' / 'ei-006-pilar-dentro-do-rio.json')
        texto = 'Eu acho que trabalhar no seco com o rio do lado é a parte mais elegante da obra.'
        r['cenas'][-2]['fala'] = texto
        r['opiniao'] = {'texto': texto, 'alvo': 'solucao'}
        self.assertEqual(O.validar(r), [])


class TestSchemaOpiniao(unittest.TestCase):
    def reprova(self, r, trecho):
        with self.assertRaisesRegex(RoteiroInvalido, trecho):
            O.validar(r)

    def test_demos_aceitos(self):
        self.assertEqual(len(DEMOS), 3)
        for arq in DEMOS:
            with self.subTest(arq.name):
                self.assertEqual(O.validar(carregar(arq)), [])

    def test_tipo_e_chaves(self):
        r = demo(); r['opiniao'] = 'Eu acho que sim, com certeza absoluta aqui.'
        self.reprova(r, 'deve ser objeto')
        r = demo(); r['opiniao']['extra'] = 1
        self.reprova(r, 'chaves desconhecidas')
        r = demo(); r['opiniao']['texto'] = ''
        self.reprova(r, 'texto vazio')

    def test_alvo_fechado_e_sensivel(self):
        self.reprova(muta(demo(), alvo='pessoa'), 'alvo')
        self.reprova(muta(demo(), alvo='regiao'), 'alvo')
        r = muta(demo(), alvo='projeto'); r['sensivel'] = True
        self.reprova(r, 'caso real sensível')
        r = muta(demo(), alvo='habito'); r['sensivel'] = True
        self.assertEqual(O.validar(r), [])

    def test_tamanho_e_uma_frase(self):
        self.reprova(muta(demo(), texto='Eu acho que sim.'), 'caracteres')
        longa = 'Eu acho que ' + 'escada boa some do pensamento e deixa a perna ' * 4 + 'no automático.'
        self.reprova(muta(demo(), texto=longa), 'caracteres|palavras')
        self.reprova(muta(demo(), texto='Eu acho que escada boa some do pensamento. E a perna agradece muito.'),
                     'UMA frase')
        self.reprova(muta(demo(), texto='Eu acho que escada boa some do pensamento, você concorda comigo?'),
                     'UMA frase')

    def test_marcador_de_posicao(self):
        self.reprova(muta(demo(), texto='Escada boa some do pensamento e deixa a perna no piloto automático.'),
                     'marcador de posição')

    def test_sem_numero_garantia_juridico_regiao(self):
        self.reprova(muta(demo(), texto='Eu acho que são três toneladas de esforço nessa escada toda.'),
                     'número por extenso')
        self.reprova(muta(demo(), texto='Eu acho que esse degrau aguenta qualquer pessoa sem problema algum.'),
                     'garantia')
        self.reprova(muta(demo(), texto='Eu acho que a culpa dessa escada ruim foi de quem projetou aquilo.'),
                     'veredito jurídico')
        self.reprova(muta(demo(), texto='Pra mim, gente dessa região constrói escada torta por costume antigo.'),
                     'pessoa/região')

    def test_posicao_depois_do_payoff(self):
        self.reprova(muta(demo(), cena=1), 'cedo demais')
        self.reprova(muta(demo(), cena=len(demo()['cenas']) - 1), 'não é a cena final')
        r = demo(); r['cenas'][-2]['fala'] = 'Outra fala qualquer no lugar da opinião aqui.'
        self.reprova(r, 'não é a fala exata')
        r = demo(); r['cenas'][-3]['fala'] = r['opiniao']['texto']
        self.reprova(r, 'repetido')


class TestDemosEIntegracao(unittest.TestCase):
    def test_demos_contas_e_fora_da_fila(self):
        from ei.producao import fatos
        fila = json.loads((RAIZ / 'config' / 'canal.json').read_text(encoding='utf-8'))['fila']
        for arq in DEMOS:
            r = carregar(arq)
            with self.subTest(r['id']):
                self.assertEqual(fatos.conferir(r, 80), [])
                self.assertNotIn(r['id'], fila)
                self.assertEqual(r['versao_schema'], 2)
                self.assertIn(r['opiniao']['alvo'], O.ALVOS)

    def test_cena_opiniao_renderizavel_e_rotulo(self):
        r = demo()
        cena = O.cena_opiniao(r)
        self.assertEqual(cena['fala'], r['opiniao']['texto'])
        self.assertEqual(cena['visual']['tipo'], 'boneco')
        self.assertIn(r['opiniao']['texto'], O.rotulo(r))

    def test_desenho_opt_in(self):
        import cairocffi as cairo
        for arq in DEMOS:
            r = carregar(arq)
            for t in (0.0, 0.5, 1.5):
                sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
                ctx = cairo.Context(sup); ctx.scale(.5, .5)
                O.desenhar(ctx, t, r)
                self.assertTrue(any(bytes(sup.get_data())), f"{r['id']} t={t} vazio")
        # parametrizável: texto diferente, quadro diferente
        def quadro(r):
            sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
            ctx = cairo.Context(sup); ctx.scale(.5, .5)
            O.desenhar(ctx, 1.5, r)
            return bytes(sup.get_data())
        self.assertNotEqual(quadro(demo(0)), quadro(demo(1)))

    def test_hash_de_estoque_intacto(self):
        from ei.producao import estoque
        self.assertEqual(estoque.versao('ei-006-pilar-dentro-do-rio'),
                         VERSAO_EI006_ANTES)
        # nenhum roteiro legado usa o módulo (opt-in de verdade); o
        # lote 5 (ei-048+) é o primeiro a usar, sem tocar nos legados
        for arq in (RAIZ / 'roteiros').glob('*.json'):
            if json.loads(arq.read_text(encoding='utf-8'))['id'] in O.LEGADOS:
                self.assertNotIn('"opiniao"', arq.read_text(encoding='utf-8'),
                                 arq.name)

    def test_selo_do_capitao_sem_ze(self):
        # nome definitivo (27/12/2026): selo antigo "OPINIÃO DO ZÉ" fora
        for mod in ('opiniao.py', 'vulnerabilidade.py'):
            fonte = (RAIZ / 'src' / 'ei' / 'producao' / mod).read_text(
                encoding='utf-8')
            self.assertNotIn('DO ZÉ', fonte, mod)
            self.assertIn('DO CAPITÃO', fonte, mod)


if __name__ == '__main__':
    unittest.main()
