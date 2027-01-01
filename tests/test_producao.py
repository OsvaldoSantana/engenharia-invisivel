"""M2a: esteira de produção leve (roteiro, bloqueios, legenda, tempos, som e cenas)."""
import copy
import json
import math
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROTEIRO = ROOT / 'roteiros' / 'ei-001-pum-mundial.json'

try:
    import cairocffi  # noqa: F401
    import numpy  # noqa: F401
    TEM_DESENHO = True
except Exception:  # pragma: no cover - ambiente sem dependências de produção
    TEM_DESENHO = False


@unittest.skipUnless(TEM_DESENHO, 'requirements-producao.txt não instalado')
class TestRoteiro(unittest.TestCase):
    def setUp(self):
        from ei.producao import roteiro
        self.rt = roteiro
        self.r = json.loads(ROTEIRO.read_text(encoding='utf-8'))

    def test_roteiro_piloto_valido(self):
        self.rt.validar(copy.deepcopy(self.r))

    def test_bloqueia_receita_de_explosivo_e_personagem_protegido(self):
        for fala in ('Hoje: como fazer uma bomba caseira com esterco.', 'E se o Superman girasse a Terra?',
                     'Receita de pólvora pra você.', 'Tente em casa, é fácil.'):
            r = copy.deepcopy(self.r); r['cenas'][1]['fala'] = fala
            with self.assertRaises(self.rt.RoteiroInvalido, msg=fala):
                self.rt.validar(r)

    def test_fenomeno_sem_receita_e_permitido(self):
        r = copy.deepcopy(self.r)
        r['cenas'][1]['fala'] = 'Por que o gás do esterco já explodiu fazendas inteiras?'
        self.rt.validar(r)

    def test_numero_em_algarismo_na_fala_e_rejeitado(self):
        r = copy.deepcopy(self.r); r['cenas'][2]['fala'] = 'Tem 8 bilhões de pessoas.'
        with self.assertRaises(self.rt.RoteiroInvalido):
            self.rt.validar(r)

    def test_visual_desconhecido_e_rejeitado(self):
        r = copy.deepcopy(self.r); r['cenas'][0]['visual']['tipo'] = 'inexistente'
        with self.assertRaises(self.rt.RoteiroInvalido):
            self.rt.validar(r)

    def test_todos_os_roteiros_validos(self):
        for arq in sorted((ROOT / 'roteiros').glob('*.json')):
            self.rt.carregar(arq)


@unittest.skipUnless(TEM_DESENHO, 'requirements-producao.txt não instalado')
class TestCasoRealEI003(unittest.TestCase):
    """F1 com vítimas: contas do exemplo físico e regras de caso real (sem nome, causa com fonte oficial)."""

    def setUp(self):
        self.r = json.loads((ROOT / 'roteiros' / 'ei-003-ciclovia-tim-maia.json').read_text(encoding='utf-8'))

    def test_contas_jato_contra_peso_da_placa(self):
        from ei.producao import fatos
        G, erros = fatos.grandezas(self.r['calculos']); self.assertEqual(erros, [])
        self.assertAlmostEqual(G['empurra'][0], .5 * 1025 * 10 ** 2 / 9806.65, places=3); self.assertAlmostEqual(G['pesa'][0], .2 * 2.5)
        for i in (10, 11):
            self.assertIn('exemplo', self.r['cenas'][i]['fala'], 'número ilustrativo tem de ser dito como exemplo')

    def test_regras_de_caso_real(self):
        self.assertTrue(self.r.get('sensivel')); self.assertEqual(self.r.get('trilha'), 'sobria'); self.assertIn('memória das vítimas', self.r['descricao'])
        fontes = ' '.join(self.r['calculos']['fontes'])
        for oficial in ('Crea-RJ', 'TJRJ', '0229670-38.2016.8.19.0001'):
            self.assertIn(oficial, fontes)
        self.assertIn('Segundo o conselho de engenharia', self.r['cenas'][5]['fala']); self.assertIn('explicação do conselho de engenharia', self.r['cenas'][13]['fala'])      # opinião técnica tem dono

    def test_nada_de_processo_penal_no_que_o_publico_ve_ou_ouve(self):
        """Erro de 26/12/2026: o vídeo citava a condenação de 2020, revertida em 2023. Vale para fala, tela, metadado e código do desenho."""
        import inspect
        import re
        from ei.producao import cenas
        ruim = re.compile(r'conden|\bprocesso\b|homic[ií]d|culpos|culpad|absolv|\br[ée]us?\b|crimin|\bpen(al|as?)\b|\bjusti[çc]a|respons[aá]ve|negligen|justica', re.I)
        publico = [self.r['titulo'], *self.r['tags']] + [c['fala'] for c in self.r['cenas']] + [json.dumps(c['visual'], ensure_ascii=False) for c in self.r['cenas']]
        for t in publico + [inspect.getsource(cenas.ciclovia).replace('nada de processo ou culpa', '')]:
            self.assertIsNone(ruim.search(t), t[:200])
        self.assertEqual(ruim.findall(self.r['descricao'].replace('não aponta culpados', '')), [])
        for x in ('não considerado', 'fora do projeto'):      # falha de projeto é ponto em disputa: não se afirma
            self.assertNotIn(x, ' '.join(publico).lower() + inspect.getsource(cenas.ciclovia).lower())

    def test_textos_do_ei003_respeitam_5_por_cento_em_todo_o_tempo(self):
        """Mede cada texto a cada décimo de segundo, com o zoom da câmera daquele instante."""
        import cairocffi as cairo
        from ei.producao import H, W, cenas
        from ei.producao.montagem import PUNCH
        original = cenas.texto; achados = []; z = 1.0; ctx = None

        def espia(c, s, x, y, tam, *a, **k):
            w, t = original(c, s, x, y, tam, *a, **k); anc = k.get('ancora', 'centro'); esq = x - w / 2 if anc == 'centro' else x - w if anc == 'direita' else x
            for xx in (esq, esq + w):
                p = c.user_to_device(xx, y)[0]
                if s.strip() and not .05 * W <= p <= .95 * W:
                    achados.append((n, round(q, 1), s, round(p)))
            return w, t
        try:
            cenas.texto = espia; sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, 64)
            for n, c in enumerate(self.r['cenas']):
                dur = max(1.5, len(c['fala'].split()) * .36); v = {**c['visual'], '_credito': 'Foto: Fernando Frazão/Agência Brasil · CC BY 3.0 br'}
                for i in range(int(dur * 10)):
                    q = i / 10; ctx = cairo.Context(sup); z = 1 + .06 * max(0, 1 - q / PUNCH) + .035 * min(1, q / dur)
                    ctx.translate(W / 2, H * .42); ctx.scale(z, z); ctx.translate(-W / 2, -H * .42); cenas.CENAS[v['tipo']](ctx, q, dur, v)
        finally:
            cenas.texto = original
        self.assertEqual(achados, [])

    def test_caso_sensivel_exige_trilha_sobria(self):
        from ei.producao.roteiro import RoteiroInvalido, validar
        r = copy.deepcopy(self.r); r['trilha'] = 'animada'
        with self.assertRaises(RoteiroInvalido):
            validar(r)


@unittest.skipUnless(TEM_DESENHO, 'requirements-producao.txt não instalado')
class TestFotosReais(unittest.TestCase):
    def _roteiro(self):
        r = json.loads((ROOT / 'roteiros' / 'ei-003-ciclovia-tim-maia.json').read_text(encoding='utf-8'))
        return [c for c in r['cenas'] if c['visual']['tipo'] == 'foto'], r

    def test_foto_so_do_commons_e_nunca_no_gancho(self):
        from ei.producao.roteiro import RoteiroInvalido, validar
        _, r = self._roteiro()
        r2 = copy.deepcopy(r); r2['cenas'][1]['visual']['arquivo'] = 'https://jornal.com/foto.jpg'
        with self.assertRaises(RoteiroInvalido):
            validar(r2)
        r3 = copy.deepcopy(r); r3['cenas'][0]['visual'] = dict(r['cenas'][1]['visual'])
        with self.assertRaises(RoteiroInvalido):
            validar(r3)

    def test_montagem_liga_foto_e_credito_e_falha_sem_eles(self):
        import tempfile
        import cairocffi as cairo
        from ei.producao.montagem import preparar_fotos
        cenas_foto, r = self._roteiro()
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            with self.assertRaises(Exception):
                preparar_fotos(copy.deepcopy(r), d)  # sem creditos.json
            cred = {}
            for i, c in enumerate(cenas_foto):
                nome = f'f{i}.png'
                cairo.ImageSurface(cairo.FORMAT_ARGB32, 64, 40).write_to_png(str(d / nome))
                cred[c['visual']['arquivo']] = {'local': nome, 'autor': 'Fulano/Agência Brasil',
                                                'licenca': 'cc-by-2.0', 'licenca_nome': 'CC BY 2.0'}
            (d / 'creditos.json').write_text(json.dumps(cred), encoding='utf-8')
            r2 = copy.deepcopy(r)
            usados = preparar_fotos(r2, d)
            self.assertEqual(usados, ['Foto: Fulano/Agência Brasil · CC BY 2.0'])
            for c in r2['cenas']:
                if c['visual']['tipo'] == 'foto':
                    self.assertTrue(c['visual']['_png'].endswith('.png'))
            # desenha com a foto de verdade
            from ei.producao import H, W
            from ei.producao.cenas import CENAS
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4); ctx = cairo.Context(s)
            for c in r2['cenas']:
                if c['visual']['tipo'] == 'foto':
                    for t in (0.0, 1.0, 3.0):
                        ctx.save(); ctx.scale(.25, .25); CENAS['foto'](ctx, t, 3.0, c['visual']); ctx.restore()
            del cred[cenas_foto[0]['visual']['arquivo']]['autor']
            (d / 'creditos.json').write_text(json.dumps(cred), encoding='utf-8')
            with self.assertRaises(RuntimeError):
                preparar_fotos(copy.deepcopy(r), d)


class TestGuiaDeGirias(unittest.TestCase):
    """Gíria não é barrada; reprova só fora de contexto (config/girias.json)."""

    def _base(self, n=12):
        return {'id': 'ei-999-teste', 'cenas': [{'fala': f'Fala neutra número {k}.'} for k in range(n)]}

    def _com(self, *pares, sensivel=False, n=12):
        r = self._base(n); r['sensivel'] = sensivel
        for i, fala in pares:
            r['cenas'][i]['fala'] = fala
        from ei.producao.girias import checar
        return checar(r)

    def test_roteiros_atuais_passam(self):
        from ei.producao.girias import checar
        for arq in sorted((ROOT / 'roteiros').glob('*.json')):
            self.assertEqual(checar(json.loads(arq.read_text(encoding='utf-8'))), [], arq.name)

    def test_todo_exemplo_bom_passa_e_todo_ruim_e_detectado_na_forma(self):
        from ei.producao.girias import achar, carregar_banco
        banco = carregar_banco()
        for nome, g in banco.items():
            if nome.startswith('_'):
                continue
            self.assertIn(g['funcao'], banco['_regras']['funcoes'], nome)
            for ex in g.get('exemplos_bons', []):
                self.assertTrue(any(n == nome for n, _ in achar(ex, banco)), f'{nome}: padrão não acha {ex!r}')

    def test_forma_artificial_reprova(self):
        p = self._com((10, 'Coloca em cima da parede, de boa.'))
        self.assertTrue(any('início da frase' in x or 'inicio da frase' in x for x in p), p)

    def test_veredito_cedo_reprova(self):
        p = self._com((2, 'De boa mesmo é deixar assim.'))
        self.assertTrue(any('terço final' in x for x in p), p)

    def test_chamada_no_meio_reprova(self):
        p = self._com((5, 'Agora me conta: você já viu isso?'))
        self.assertTrue(any('2 últimas' in x for x in p), p)

    def test_reacao_sem_numero_reprova(self):
        p = self._com((6, 'A atmosfera é grande, né?'))
        self.assertTrue(any('reage a número' in x for x in p), p)
        self.assertEqual(self._com((5, 'Tem uns cinquenta mililitros.'), (6, 'Parece nada, né?')), [])

    def test_girias_coladas_reprovam(self):
        p = self._com((4, 'Bora de raio-x.'), (5, 'Tem dois mil litros. Parece nada, né?'))
        self.assertTrue(any('da anterior' in x for x in p), p)

    def test_candidata_nao_testada_reprova(self):
        p = self._com((5, 'Caraca, são dois bilhões.'))
        self.assertTrue(any('não foi testada' in x for x in p), p)

    def test_giria_leve_perto_de_morte_reprova_mas_bora_passa(self):
        p = self._com((4, 'Duas pessoas morreram.'), (5, 'Tem dois mil litros. Parece nada, né?'))
        self.assertTrue(any('morte' in x for x in p), p)
        self.assertEqual(self._com((4, 'Duas pessoas morreram.'), (6, 'Bora de raio-x.')), [])

    def test_caso_sensivel_so_aceita_giria_sobria(self):
        p = self._com((11, 'Agora me conta: você lembra desse caso?'), sensivel=True)
        self.assertTrue(any('leve demais' in x for x in p), p)

    def test_validar_reprova_roteiro_com_giria_fora_de_contexto(self):
        from ei.producao.roteiro import RoteiroInvalido, validar
        r = json.loads(ROTEIRO.read_text(encoding='utf-8'))
        r['cenas'][3]['fala'] = 'Perde feio: cada pum tem uns cinquenta mililitros.'
        with self.assertRaises(RoteiroInvalido):
            validar(r)


class TestLegendaETempos(unittest.TestCase):
    def test_blocos_ate_tres_palavras_e_quebra_na_pontuacao(self):
        from ei.producao.legenda import blocos
        ws = [(p, i * .3, i * .3 + .3) for i, p in enumerate('Primeiro, a conta. Tem uns oito bilhões de pessoas'.split())]
        g = [[w[0] for w in b] for b in blocos(ws)]
        self.assertEqual(g[0], ['Primeiro,'])
        self.assertTrue(all(len(b) <= 3 for b in g))
        self.assertEqual(sum(len(b) for b in g), len(ws))

    def test_tempos_exatos_quando_a_contagem_bate(self):
        from ei.producao.voz import tempos_palavras
        out, aprox = tempos_palavras(['a', 'b'], [0, 22050], 44100)
        self.assertFalse(aprox)
        self.assertEqual([(p, round(a, 2), round(b, 2)) for p, a, b in out], [('a', 0, 1), ('b', 1, 2)])

    def test_tempos_distribuidos_quando_a_contagem_diverge(self):
        from ei.producao.voz import tempos_palavras
        out, aprox = tempos_palavras(['raio-x', 'agora'], [1000, 9000, 15000], 44100)
        self.assertTrue(aprox)
        self.assertEqual(len(out), 2)
        self.assertAlmostEqual(out[-1][2], 2.0, places=3)
        self.assertTrue(all(a < b for _, a, b in out))


@unittest.skipUnless(TEM_DESENHO, 'requirements-producao.txt não instalado')
class TestRitmoEPronuncia(unittest.TestCase):
    def test_pronuncia_troca_so_a_fala_e_mantem_uma_palavra(self):
        from ei.producao.voz import aplicar_pronuncia, carregar_pronuncia
        lex = carregar_pronuncia()
        self.assertEqual(aplicar_pronuncia('Spoiler: deu ruim.', lex), 'spóiler: deu ruim.')
        self.assertTrue(all(len(v.split()) == 1 for v in lex.values()))
        self.assertEqual(aplicar_pronuncia('numa rodinha.', lex), 'numa [[xɔdʒˈiɲɐ]].')

    def test_frases_e_velocidade_por_papel(self):
        from ei.producao.voz import VELOCIDADE_BASE, frases, velocidade
        fs = frases('Primeiro, a conta. Tem uns oito bilhões de pessoas na Terra. Parece nada, né?')
        self.assertEqual(len(fs), 3)
        v = [velocidade(f, i, len(fs)) for i, f in enumerate(fs)]
        self.assertGreater(v[1], VELOCIDADE_BASE)   # número grande, mais devagar
        self.assertGreater(v[2], VELOCIDADE_BASE)   # pergunta curta, mais pausada


@unittest.skipUnless(TEM_DESENHO, 'requirements-producao.txt não instalado')
class TestSomECenas(unittest.TestCase):
    def test_efeitos_finitos_e_dentro_da_escala(self):
        import numpy as np
        from ei.producao import som
        for nome, f in som.EFEITOS.items():
            x = f()
            self.assertTrue(np.all(np.isfinite(x)), nome)
            self.assertLessEqual(np.max(np.abs(x)), 1.0, nome)
            self.assertGreater(len(x), 1000, nome)

    def test_mixagem_sem_clipe_e_com_trilha_abaixo_da_voz(self):
        import numpy as np
        from ei.producao import som
        voz = np.sin(np.arange(som.SR) / som.SR * 2 * np.pi * 200) * .9
        mix = som.mixar(3.0, [(1.0, voz)], [(0.1, 'pop'), (2.0, 'boom')])
        self.assertLessEqual(np.max(np.abs(mix)), .951)
        trecho_voz = mix[int(1.2 * som.SR):int(1.8 * som.SR)]
        self.assertGreater(np.sqrt(np.mean(trecho_voz ** 2)), .3)

    def test_trilha_sobria_sem_clipe_e_mais_calma(self):
        import numpy as np
        from ei.producao import som
        x = som.trilha_sobria(9.3)
        self.assertEqual(len(x), int(9.3 * som.SR))
        self.assertTrue(np.all(np.isfinite(x)))
        self.assertLessEqual(np.max(np.abs(x)), 1.0)
        mix = som.mixar(5.0, [], [], estilo='sobria')
        self.assertLessEqual(np.max(np.abs(mix)), .951)

    def test_mixagem_com_duracao_quebrada_nao_desalinha(self):
        from ei.producao import som
        for dur in (76.47353741, 3.0000001, 59.99999):
            self.assertGreater(len(som.mixar(dur, [], [])), 0)

    def test_todas_as_cenas_desenham_em_varios_instantes(self):
        import cairocffi as cairo
        from ei.producao import H, W
        from ei.producao.cenas import CENAS
        exemplos = {}
        for arq in [*sorted((ROOT / 'roteiros').glob('*.json')), *sorted((ROOT / 'roteiros/variantes').glob('*.json'))]:
            for c in json.loads(arq.read_text(encoding='utf-8'))['cenas']:
                exemplos.setdefault(c['visual']['tipo'], []).append(c['visual'])
        self.assertEqual(set(exemplos), set(CENAS), 'os roteiros devem exercitar toda cena da biblioteca')
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4); ctx = cairo.Context(s)
        for tipo, vs in exemplos.items():
            for v in vs:
                for t in (0.0, 0.01, 0.5, 2.9):
                    ctx.save(); ctx.scale(.25, .25); CENAS[tipo](ctx, t, 3.0, v); ctx.restore()


if __name__ == '__main__':
    unittest.main()
