"""Carisma item 5: humor executado opt-in (docs/CARISMA_5_HUMOR.md).

Confere que o campo é opcional de verdade (ausente em legado, variante e
demos dos itens 3–4 = sem erro nem aviso; frequência ~1 em 2 / callback
~1 em 4 é meta de pauta), o schema quando presente (catálogo fechado de
6 reações, uma por episódio, cena do payoff com setup antes e cena
depois, pausa antes 350–600 ms = marcador do item 7, hold 300–900 ms,
silêncio total ≤ 1200 ms, proibido em sensivel, callback só a id
existente, depois do payoff, sem número/garantia/jurídico/região), a
animação determinística com volume preservado, os 2 demos fora da fila
com contas conferidas, o desenho opt-in e — o ponto crítico — que nada
disso muda a versão de estoque de quem não usa o módulo (EI-006
homologado, mesmo pino dos itens 1–4).
"""
import copy
import json
import math
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, humor as HU  # noqa: E402
from ei.producao.roteiro import RoteiroInvalido, carregar  # noqa: E402

VERSAO_EI006_ANTES = 'adffc652de50bad0'   # mesmo pino dos itens 1–4
DEMOS = sorted((RAIZ / 'roteiros' / 'demo').glob('ei-90[67]-*.json'))


def demo(n=0):
    return carregar(DEMOS[n])


def muta(r, **kw):
    """Troca campos do humor (callback_texto sincroniza a fala da cena)."""
    r = copy.deepcopy(r)
    h = r['humor']
    for campo, novo in kw.items():
        if campo == 'callback_texto':
            antiga = h['callback']['texto']
            h['callback']['texto'] = novo
            for c in r['cenas']:
                if c['fala'] == antiga:
                    c['fala'] = novo
        elif novo is None:
            h.pop(campo, None)
        else:
            h[campo] = novo
    return r


class TestOptIn(unittest.TestCase):
    def test_ausente_eh_silencio_em_todo_mundo(self):
        for pasta in ('roteiros', 'roteiros/variantes'):
            for arq in sorted((RAIZ / pasta).glob('*.json')):
                if arq.name >= 'ei-048':
                    continue   # lote 5 usa humor (validado no check.py)
                with self.subTest(arq.name):
                    self.assertEqual(HU.validar(carregar(arq)), [])
        for arq in sorted((RAIZ / 'roteiros' / 'demo').glob('ei-90[1-5]-*.json')):
            with self.subTest(arq.name):
                self.assertEqual(HU.validar(carregar(arq)), [])
        r = demo(); del r['humor']          # opt-in, não obrigação
        self.assertEqual(HU.validar(r), [])
        self.assertIsNone(HU.pausa_antes_payoff_ms(r))

    def test_frequencia_meta_de_pauta(self):
        com, sem = demo(1), demo(1); del sem['humor']   # sem callback
        self.assertEqual(HU.avaliar_frequencia([com] * 3 + [sem] * 3), [])
        self.assertEqual(len(HU.avaliar_frequencia([com] * 6)), 1)    # 100%
        self.assertEqual(len(HU.avaliar_frequencia([sem] * 6)), 1)    # 0%
        self.assertEqual(HU.avaliar_frequencia([com] * 5), [])        # janela curta
        cb = demo(0)                                                  # com callback
        avisos = HU.avaliar_frequencia([cb] * 3 + [sem] * 3)          # callback 50%
        self.assertTrue(any('callback' in a for a in avisos))


class TestSchema(unittest.TestCase):
    def reprova(self, r, trecho):
        with self.assertRaises(RoteiroInvalido) as cm:
            HU.validar(r)
        self.assertIn(trecho, str(cm.exception))

    def test_aceita_demos_e_todo_o_catalogo(self):
        for arq in DEMOS:
            self.assertEqual(HU.validar(carregar(arq)), [])
        for reacao in HU.REACOES:
            self.assertEqual(HU.validar(muta(demo(1), reacao=reacao)), [])

    def test_tipo_chaves_e_reacao(self):
        r = demo(); r['humor'] = 'capacete gira'
        self.reprova(r, 'deve ser objeto')
        r = demo(); r['humor']['piada'] = 'x'
        self.reprova(r, 'chaves desconhecidas')
        self.reprova(muta(demo(), reacao='tombo'), 'inválida')
        self.reprova(muta(demo(), reacao=None), 'inválida')

    def test_proibido_em_sensivel(self):
        r = demo(); r['sensivel'] = True
        self.reprova(r, 'sensível')

    def test_cena_payoff_posicao(self):
        self.reprova(muta(demo(), cena_payoff=0), 'cedo demais')
        self.reprova(muta(demo(), cena_payoff=1), 'cedo demais')
        n = len(demo()['cenas'])
        self.reprova(muta(demo(), cena_payoff=n - 1), 'cena final')
        self.reprova(muta(demo(), cena_payoff=n), 'inválida')
        self.reprova(muta(demo(), cena_payoff='7'), 'inválida')
        self.reprova(muta(demo(), cena_payoff=True), 'inválida')

    def test_pausas_e_silencio_total(self):
        self.reprova(muta(demo(), pausa_antes_ms=349), 'pausa_antes_ms')
        self.reprova(muta(demo(), pausa_antes_ms=601), 'pausa_antes_ms')
        self.reprova(muta(demo(), pausa_depois_ms=299), 'pausa_depois_ms')
        self.reprova(muta(demo(), pausa_depois_ms=901), 'pausa_depois_ms')
        # cada uma dentro da faixa, soma acima do teto anti-skip
        self.reprova(muta(demo(), pausa_antes_ms=600, pausa_depois_ms=900),
                     'silêncio total')
        # limites exatos passam; omitidas usam o padrão
        self.assertEqual(HU.validar(muta(demo(1), pausa_antes_ms=350,
                                         pausa_depois_ms=300)), [])
        r = muta(demo(1), pausa_antes_ms=None, pausa_depois_ms=None)
        self.assertEqual(HU.validar(r), [])
        self.assertEqual(HU.pausa_antes_payoff_ms(r), HU.PAUSA_ANTES_PADRAO)
        self.assertEqual(HU.pausa_antes_payoff_ms(demo(0)), 450)


class TestCallback(unittest.TestCase):
    def reprova(self, r, trecho):
        with self.assertRaises(RoteiroInvalido) as cm:
            HU.validar(r)
        self.assertIn(trecho, str(cm.exception))

    def test_referencia_existente_e_anterior(self):
        r = demo(); r['humor']['callback']['referencia'] = 'ei-999-nao-existe'
        self.reprova(r, 'inexistente')
        r = demo(); r['humor']['callback']['referencia'] = r['id']
        self.reprova(r, 'próprio episódio')
        r = demo(); r['humor']['callback']['referencia'] = 'garrafa'
        self.reprova(r, 'inválida')
        # ids_conhecidos do check.py amplia o conjunto aceito
        r = demo(); r['humor']['callback']['referencia'] = 'ei-010-macaneta-curto'
        self.reprova(r, 'inexistente')     # fora do padrão legados+demos
        self.assertEqual(HU.validar(r, ids_conhecidos={'ei-010-macaneta-curto'}), [])

    def test_texto_forma_e_bloqueios(self):
        self.reprova(muta(demo(), callback_texto='A água aprontou quietinha sem avisar ninguém.'), 'marcador')
        self.reprova(muta(demo(), callback_texto='Igual à garrafa, foram 10 quilos de novo aqui.'), 'algarismo')
        self.reprova(muta(demo(), callback_texto='Igual à garrafa, foram dez quilos de novo aqui.'), 'extenso')
        self.reprova(muta(demo(), callback_texto='Igual à garrafa, isso aguenta qualquer peso de novo.'), 'garantia')
        self.reprova(muta(demo(), callback_texto='Igual à garrafa, a culpa é do vizinho de novo aqui.'), 'jurídico')
        self.reprova(muta(demo(), callback_texto='De novo.'), 'caracteres')
        self.reprova(muta(demo(), callback_texto='Igual à garrafa do congelador, a água de novo aprontou. E sem avisar ninguém.'), 'UMA frase')

    def test_posicao_e_fala_exata(self):
        r = demo()      # declarado mas não falado
        r['humor']['callback']['texto'] = 'Igual à garrafa do congelador, a água de novo aprontou.'
        self.reprova(r, 'fala exata')
        r = demo()      # repetido
        r['cenas'][8]['fala'] = r['humor']['callback']['texto']
        self.reprova(r, 'repetido')
        r = demo()      # antes do payoff (troca com a cena 3)
        falas = [c['fala'] for c in r['cenas']]
        i = falas.index(r['humor']['callback']['texto'])
        falas[i], falas[3] = falas[3], falas[i]
        for c, f in zip(r['cenas'], falas):
            c['fala'] = f
        self.reprova(r, 'antes/no payoff')
        r = demo()      # cena final
        falas = [c['fala'] for c in r['cenas']]
        i = falas.index(r['humor']['callback']['texto'])
        falas[i], falas[-1] = falas[-1], falas[i]
        for c, f in zip(r['cenas'], falas):
            c['fala'] = f
        self.reprova(r, 'cena final')


class TestAnimacao(unittest.TestCase):
    def test_deterministica_e_volume_preservado(self):
        for reacao, spec in HU.REACOES.items():
            dur = spec['duracao_ms'] / 1000
            for t in (0.0, .1 * dur, .25 * dur, .5 * dur, .9 * dur, dur, 2 * dur):
                a, b = HU.estado_reacao(reacao, t), HU.estado_reacao(reacao, t)
                self.assertEqual(a, b, f'{reacao} t={t}')
                self.assertAlmostEqual(a['escala_x'] * a['escala_y'], 1.0, places=9)
            # antecipação achata, impacto estica, fim volta ao neutro
            self.assertLess(HU.estado_reacao(reacao, .14 * dur)['escala_y'], 1)
            fim = HU.estado_reacao(reacao, dur)
            self.assertAlmostEqual(fim['escala_y'], 1.0, places=9)

    def test_gags_especificas(self):
        gira = HU.estado_reacao('capacete_gira', .8)
        self.assertGreater(gira['giro_capacete'], 2 * math.pi)   # volta + torto
        cai = HU.estado_reacao('capacete_cai', .9)
        self.assertGreater(cai['desloc_capacete_y'], 0)          # pousa nos olhos
        voa = HU.estado_reacao('prancheta_voa', .45)
        self.assertGreater(voa['desloc_prancheta_x'], .3)
        self.assertLess(voa['desloc_prancheta_y'], -.3)
        self.assertGreater(HU.estado_reacao('olho_arregalado', .3)['olho'], 1.5)
        cong = HU.estado_reacao('freeze', .4)
        self.assertTrue(cong['congelado'])
        self.assertFalse(HU.estado_reacao('freeze', .79)['congelado'])
        with self.assertRaises(ValueError):
            HU.estado_reacao('tombo', 0)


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

    def test_plano_cenas_e_rotulo(self):
        r = demo(0)
        plano = HU.plano_timing(r)
        self.assertEqual(plano['silencio_total_ms'], 1050)
        self.assertEqual(plano['callback'], 'ei-904-demo-vulnerabilidade-garrafa')
        self.assertEqual(HU.cena_reacao(r)['fala'], r['cenas'][7]['fala'])
        self.assertEqual(HU.cena_callback(r)['fala'],
                         r['humor']['callback']['texto'])
        self.assertIsNone(HU.cena_callback(demo(1)))
        self.assertIn('capacete_gira', HU.rotulo(r))

    def test_desenho_opt_in(self):
        import cairocffi as cairo
        for arq in DEMOS:
            r = carregar(arq)
            for desenhar in (HU.desenhar, HU.desenhar_pausa):
                for t in (0.0, .3, .6):
                    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
                    ctx = cairo.Context(sup); ctx.scale(.5, .5)
                    desenhar(ctx, t, r)
                    self.assertTrue(any(bytes(sup.get_data())),
                                    f"{r['id']} t={t} vazio")
        sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
        ctx = cairo.Context(sup); ctx.scale(.5, .5)
        HU.desenhar_callback(ctx, .6, demo(0))
        self.assertTrue(any(bytes(sup.get_data())))
        # cada reação desenha quadro próprio no impacto
        quadros = set()
        for reacao in HU.REACOES:
            sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
            ctx = cairo.Context(sup); ctx.scale(.5, .5)
            HU.desenhar_reacao(ctx, .3, reacao)
            quadros.add(bytes(sup.get_data()))
        self.assertEqual(len(quadros), len(HU.REACOES))

    def test_hash_de_estoque_intacto(self):
        from ei.producao import estoque
        self.assertEqual(estoque.versao('ei-006-pilar-dentro-do-rio'),
                         VERSAO_EI006_ANTES)
        for arq in (RAIZ / 'roteiros').glob('*.json'):
            if arq.name >= 'ei-048':
                continue   # lote 5 é o primeiro a usar humor
            self.assertNotIn('"humor"', arq.read_text(encoding='utf-8'),
                             arq.name)
        for arq in (RAIZ / 'src' / 'ei' / 'producao').glob('cenas*.py'):
            if arq.name in {'cenas_varal.py','cenas_telha.py','cenas_piscina.py','cenas_panela.py','cenas_ponte_rio.py','cenas_itaipu.py','cenas_cadeira.py','cenas_escada_rolante.py','cenas_peso_brasil.py','cenas_gelo_boia.py'}:
                continue
            self.assertNotIn('humor', arq.read_text(encoding='utf-8'),
                             arq.name)


if __name__ == '__main__':
    unittest.main()
