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

    def test_contas_da_caixa_dagua_conferem(self):
        r = json.loads((ROOT / 'roteiros' / 'ei-002-caixa-dagua-laje.json').read_text(encoding='utf-8'))
        e, res = r['calculos']['entradas'], r['calculos']['resultados']
        m = e['agua_kg'] + e['caixa_vazia_kg']; a = math.pi * (e['diametro_base_m'] / 2) ** 2
        p = m * e['g_m_s2'] / 1000 / a
        self.assertAlmostEqual(m, res['massa_total_kg'], delta=1)
        self.assertAlmostEqual(a, res['area_base_m2'], delta=.01)
        self.assertAlmostEqual(p, res['pressao_kn_m2'], delta=.1)
        self.assertAlmostEqual(p / e['carga_uso_residencial_kn_m2'], res['razao_sobre_carga_uso'], delta=.15)
        self.assertGreater(p / e['carga_uso_residencial_kn_m2'] * 100, 600)      # "mais de seiscentos por cento"
        self.assertAlmostEqual(m / e['massa_pessoa_kg'], res['pessoas_equivalentes'], delta=1)
        self.assertGreater(2000 + e['caixa_vazia_kg'], 2000)                       # "passa de duas toneladas"

    def test_contas_do_roteiro_conferem(self):
        e, res = self.r['calculos']['entradas'], self.r['calculos']['resultados']
        ml = e['flatus_ml_por_dia_mediana'] / e['flatus_episodios_por_dia']
        m3 = e['pessoas'] * ml / 1e6
        self.assertAlmostEqual(ml, res['ml_por_pum'], delta=2)
        self.assertAlmostEqual(m3 / res['m3_total'], 1, delta=.05)
        self.assertAlmostEqual(m3 ** (1 / 3), res['lado_cubo_m'], delta=1.5)
        self.assertAlmostEqual(m3 / e['piscina_olimpica_m3'], res['piscinas_olimpicas'], delta=5)
        gado = e['metano_enterico_global_tg_ano'] * e['fracao_gado_no_enterico'] * 1e9 / 365 / e['densidade_metano_kg_m3_20c']
        self.assertAlmostEqual(gado / res['metano_gado_m3_dia'], 1, delta=.05)
        self.assertAlmostEqual(gado / m3 / res['razao_gado_sobre_pum'], 1, delta=.12)
        atm = e['massa_atmosfera_kg'] / e['densidade_ar_kg_m3']
        self.assertAlmostEqual(atm / res['volume_atmosfera_m3'], 1, delta=.02)
        # 74 m de cubo contra 20 andares de 3 m: o cubo é mais alto, como a fala diz
        self.assertGreater(res['lado_cubo_m'], 20 * 3)


@unittest.skipUnless(TEM_DESENHO, 'requirements-producao.txt não instalado')
class TestCasoRealEI003(unittest.TestCase):
    """F1 com vítimas: contas do exemplo físico e regras de caso real (sem nome, causa com fonte oficial)."""

    def setUp(self):
        self.r = json.loads((ROOT / 'roteiros' / 'ei-003-ciclovia-tim-maia.json').read_text(encoding='utf-8'))

    def test_contas_jato_contra_peso_da_placa(self):
        e = self.r['calculos']['entradas']; res = self.r['calculos']['resultados']
        p = .5 * e['densidade_agua_mar_kg_m3'] * e['velocidade_jato_exemplo_m_s'] ** 2 / 1000
        self.assertAlmostEqual(p, res['pressao_jato_kpa'], delta=.1)
        self.assertAlmostEqual(p / e['g_m_s2'], res['pressao_jato_t_m2'], delta=.05)
        peso = e['espessura_placa_exemplo_m'] * e['peso_especifico_concreto_kn_m3']
        self.assertAlmostEqual(peso, res['peso_placa_kn_m2'], delta=.01)
        self.assertAlmostEqual(peso / e['g_m_s2'], res['peso_placa_t_m2'], delta=.01)
        self.assertEqual(round(p / peso), res['razao_empuxo_sobre_peso'])
        # a fala arredonda: 10 m/s = 36 km/h; ~5 t/m²; ~meia tonelada
        falas = ' '.join(c['fala'] for c in self.r['cenas'])
        self.assertAlmostEqual(e['velocidade_jato_exemplo_m_s'] * 3.6, 36)
        for trecho in ('trinta e seis quilômetros por hora', 'cinco toneladas', 'meia tonelada', 'vinte centímetros'):
            self.assertIn(trecho, falas)
        self.assertIn('exemplo', falas, 'número ilustrativo tem de ser dito como exemplo')

    def test_regras_de_caso_real(self):
        self.assertTrue(self.r.get('sensivel'))
        self.assertEqual(self.r.get('trilha'), 'sobria')
        falas = ' '.join(c['fala'] for c in self.r['cenas']).lower()
        self.assertIn('perícia', falas)
        self.assertIn('justiça', falas)
        fontes = ' '.join(self.r['calculos']['fontes'])
        for oficial in ('Crea-RJ', 'TJRJ'):
            self.assertIn(oficial, fontes)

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
        for arq in sorted((ROOT / 'roteiros').glob('*.json')):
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
