"""Regressões dos pareceres independentes de 26/12/2026."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

try:
    from ei.producao import fatos as F, montagem as M
    from ei.producao.roteiro import carregar
    TEM = True
except ImportError:
    TEM = False
RAIZ = Path(__file__).resolve().parents[1]
FORA = {'ei-003-ciclovia-tim-maia'}      # já agendado pelo Studio; não é renderizado de novo


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestFatos(unittest.TestCase):
    def ler(self, n):
        return carregar(next((RAIZ / 'roteiros').glob(f'ei-{n}-*.json')))

    def reprova(self, r, trecho='', dur=80):
        e = F.conferir(r, dur); self.assertTrue(any(trecho in x for x in e), e)

    def test_fila_inteira_passa(self):
        for i in json.loads((RAIZ / 'config/canal.json').read_text(encoding='utf-8'))['fila']:
            if i not in FORA:
                with self.subTest(i):
                    self.assertEqual(F.conferir(carregar(RAIZ / 'roteiros' / f'{i}.json'), 80), [])

    def test_as_sete_contraprovas_do_qa_reprovam(self):
        def m1(r): r['cenas'][3]['fala'] = 'Mil litros pesam cem quilos.'
        def m2(r): r['cenas'][12]['fala'] = 'A parede sustenta a caixa cheia com toda certeza.'
        def m3(r): r['cenas'][8]['visual']['percentual'] = 13
        def m4(r): r['cenas'][8]['fala'] = 'Essa instalação é sempre segura e nunca apresenta risco.'
        def m5(r): r['calculos']['resultados']['massa']['formula'] = 'massa'
        def m6(r):
            r['calculos']['resultados']['massa'].update(valor=999999, formula='massa'); r['calculos']['resultados']['pessoas']['formula'] = 'pessoas'
        def m7(r):
            r['calculos']['resultados']['massa']['formula'] = '1.0'; r['afirmacoes'][0]['tolerancia'] = 10 ** 7
        for m, trecho in ((m1, '100 kg não bate'), (m2, 'soa como garantia'), (m3, '13 % não bate'), (m4, 'soa como garantia'), (m5, 'depende de si mesmo'),
                          (m6, 'depende de si mesmo'), (m7, 'não usa nenhuma entrada')):
            with self.subTest(m.__name__):
                r = self.ler('002'); m(r); self.reprova(r, trecho)

    def test_unidade_ciclo_tolerancia_e_cena(self):
        for n, muda, trecho in (
                ('002', lambda r: r['cenas'][2].update(fala='Só que cada litro de água pesa uma tonelada.'), '1 t não bate'),
                ('006', lambda r: r['cenas'][13].update(fala='Com cinco metros de água parada, lá no fundo são cinco toneladas em cada metro quadrado.'), '5 t não bate'),
                ('006', lambda r: r['cenas'][13].update(fala='Com cinco metros de água parada, lá no fundo são cinco toneladas de força.', visual={'tipo': 'rio', 'modo': 'pressao'}), '5 tf não bate'),
                ('004', lambda r: r['calculos']['resultados'].update(a={'valor': 1, 'unidade': 'x', 'formula': 'b'}, b={'valor': 1, 'unidade': 'x', 'formula': 'a'}), 'depende de si'),
                ('004', lambda r: r['calculos']['resultados']['vantagem'].update(valor=5), 'a conta dá'),
                ('004', lambda r: r['calculos']['resultados']['vantagem'].update(formula='__import__("os").getpid() + lado'), 'nome inexistente'),
                ('004', lambda r: r['afirmacoes'][0].update(tolerancia=9), 'chave desconhecida'), ('004', lambda r: r['afirmacoes'][0].update(cenas=[99]), 'cena inexistente'),
                ('004', lambda r: r['afirmacoes'][0].update(fontes=[99]), 'fonte inexistente'), ('004', lambda r: r['cenas'][8]['visual'].update(vantagem='+15%'), '15 % não bate'),
                ('004', lambda r: r['calculos']['entradas']['lado'].pop('hipotese'), 'sem fonte nem hipótese'), ('004', lambda r: r['cenas'][20].update(fala='Aguenta vinte por cento a mais.'), '20 % não bate'),
                ('001', lambda r: r['afirmacoes'][-1].update(compara='0.7'), 'comparação inválida')):
            with self.subTest(trecho=trecho, n=n):
                r = self.ler(n); muda(r); self.reprova(r, trecho)

    def test_contraprovas_r02(self):
        for fala, trecho in (('Mil litros pesam meia tonelada.', '0.5 t não bate'), ('Mil litros pesam mil newtons.', '1000 ?newtons não bate'), ('Mil litros pesam mil watts.', '?watts não bate'),
                             ('Mil litros pesam mil pascals.', '?pascals não bate'), ('Mil litros pesam uma tonelada e meia.', 'não bate')):
            with self.subTest(fala):
                r = self.ler('002'); r['cenas'][3]['fala'] = fala; self.reprova(r, trecho)
        for tela in ('Passo 1: 999 kg', 'ROUND 1: 999 kg', '1. 999 kg', '1.000 N'):
            with self.subTest(tela):
                r = self.ler('002'); r['cenas'][3]['visual']['tela'] = tela; self.reprova(r, 'não bate')
        self.assertEqual(F.numeros_na_tela({'tela': 'ROUND 1: PESO', 'rotulo': '3. CAVAR'}), [])
        self.assertEqual(F.numeros_falados('duas toneladas e meia'), [(2.5, 't')]); self.assertEqual(F.numeros_falados('no meio da tábua'), [])

    def test_formula_que_nao_fecha_em_dimensao(self):
        for n, k, novo in (('002', 'massa', {'formula': 'agua'}), ('002', 'massa', {'unidade': 'kgf'}), ('006', 'pressao', {'unidade': 'tf'}), ('002', 'cheia', {'formula': 'massa + agua'}), ('006', 'pressao', {'unidade': 'libras'})):
            with self.subTest(n=n, novo=novo):
                r = self.ler(n); r['calculos']['resultados'][k].update(novo); e = ' '.join(F.conferir(r, 80))
                self.assertRegex(e, 'não dá|grandezas diferentes|unidade desconhecida')

    def test_contraprovas_r03(self):
        for u in ('meia libra', 'uma libra', 'duas libras', 'uma arroba', 'dois newtons', 'meio quilômetro', 'uma hora'):
            with self.subTest(u):
                r = self.ler('002'); r['cenas'][3]['fala'] = f'Mil litros pesam {u}.'; self.reprova(r, 'não bate')
        self.assertEqual(F.numeros_falados('Um cubo, uma pessoa, dois bonecos, meia volta e um minutinho.'), [])

    def test_escala_e_conferida(self):
        for n, k, novo in (('002', 'toneladas', {'valor': 1000}), ('002', 'toneladas', {'formula': 'massa / 1000'}), ('005', 'alonga', {'valor': .03}), ('005', 'tensao', {'valor': 7.5}),
                           ('006', 'pressao', {'unidade': 'kgf/m2'}), ('004', 'vantagem', {'valor': .0472}), ('001', 'litros', {'unidade': 'mL'}), ('001', 'metano', {'unidade': 'm3/ano'})):
            with self.subTest(n=n, k=k, novo=novo):
                r = self.ler(n); r['calculos']['resultados'][k].update(novo); self.reprova(r, 'a conta dá')
        for x, u, y, w in ((1000, 'kg', 1, 't'), (7.5, 'MPa', 76.479, 'kgf/cm2'), (1, 'm3', 1000, 'L'), (5, 'tf/m2', 49.03325, 'kPa'), (1, 'm3/dia', 365, 'm3/ano'), (150, 'kgf.cm', 1.5, 'kgf.m')):
            a, b = F._si((x, u)), F._si((y, w)); self.assertEqual(a[1], b[1]); self.assertAlmostEqual(a[0] / b[0], 1, places=4)

    def test_torque_na_tela_tem_unidade(self):
        for k, ruim in (('igual', '100 kgf·cm'), ('igual', '150 N·m'), ('igual', '150 kgf'), ('si', '147 N·m'), ('si', '14,7 kgf·cm')):
            with self.subTest(ruim):
                r = self.ler('010'); r['cenas'][10]['visual'][k] = ruim; self.reprova(r, 'não bate')
        for n, i, ruim in (('009', 8, 'cem'), ('009', 15, 'cem'), ('010', 7, 'cinco')):
            with self.subTest(ruim):
                r = self.ler(n); r['cenas'][i]['fala'] = r['cenas'][i]['fala'].replace({8: 'cinquenta', 15: 'duzentas', 7: 'dez'}[i], ruim); self.reprova(r, 'não bate')

    def test_comparacao_entre_tipos_diferentes_reprova(self):
        r = self.ler('002'); r['afirmacoes'].append({'id': 'X', 'cenas': [3], 'compara': 'massa', 'maior_que': 'agua'}); self.reprova(r, 'tipos diferentes')
        r = self.ler('002'); r['afirmacoes'].append({'id': 'X', 'cenas': [3], 'compara': 'massa * 2', 'maior_que': 1}); self.reprova(r, 'tipos diferentes')

    def test_caixa_cheia_soma_agua_e_reservatorio(self):
        r = self.ler('002'); self.assertAlmostEqual(r['calculos']['resultados']['cheia']['valor'], 1016.7); self.assertIn('Só a água', r['cenas'][3]['fala'])

    def test_fecho_temporal_depende_da_duracao(self):
        r = self.ler('001'); self.assertEqual(F.conferir(r, 79.2), []); self.reprova(r, 'fora do que o vídeo diz', 130)
        r['afirmacoes'][-1].update(maior_que=1, menor_que=9); self.reprova(r, 'fora do que o vídeo diz', 79.2)      # "elas já fizeram tudo de novo"

    def test_frase_sensivel_fica_presa_ao_texto(self):
        r = self.ler('002'); f = r['cenas'][11]['fala']; self.assertIn(f, r['frases_sensiveis'])
        r['cenas'][11]['fala'] = 'Cada peça desse caminho aguenta a parte dela.'; self.reprova(r, 'soa como garantia'); self.reprova(r, 'não está no vídeo')
        for fala in ('Ela não desaba na hora, porque tem margem de segurança.', 'De boa mesmo é em cima de parede ou viga.', 'E a laje quase nem sente.', 'Dá pra tirar quase todo o meio.'):
            r = self.ler('002'); r['cenas'][8]['fala'] = fala; self.reprova(r, 'soa como garantia')

    def test_numeros_por_extenso_e_na_tela(self):
        for s, v in {'quatro bilhões de bilhões de metros cúbicos': (4e18, 'm3'), 'um metro e dezesseis de largura': (1.16, 'm'), 'cento e cinquenta mil litros': (150000, 'L'),
                     'dois mil e onze': (2011, None), 'cinco por cento a mais': (5, '%'), 'setenta quilos de força': (70, 'kgf'), 'mais da metade': (.5, None)}.items():
            self.assertEqual(F.numeros_falados(s), [v], s)
        self.assertEqual(F.numeros_falados('Os dois vão gastar. É como um adulto. Primeiro round.'), [])
        self.assertEqual(F.numeros_na_tela({'tela': 'ROUND 1: PESO', 'rotulos': ['900 cm²', '≈ 4,3 BILHÕES DE BILHÕES m³'], 'valor': 8000000000}), [(900, 'cm2'), (4.3e18, 'm3'), (8e9, None)])
        self.assertTrue(F.arredonda_para(5, 4.72)); self.assertFalse(F.arredonda_para(2, 1.5)); self.assertFalse(F.arredonda_para(750, 640))


@unittest.skipUnless(TEM and shutil.which('ffmpeg'), 'sem ffmpeg')
class TestMidia(unittest.TestCase):
    def video(self, d, vf, seg=4, extra=()):
        p = Path(d) / 'v.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'testsrc2=s=1080x1920:r=30:d={seg}', '-f', 'lavfi', '-i', f'sine=f=440:r=48000:d={seg}', '-vf', vf,
                        '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', *extra, str(p)], check=True)
        return p

    def test_congelamento_acima_de_um_segundo_e_visto(self):
        with tempfile.TemporaryDirectory() as d:
            p = self.video(d, "loop=loop=36:size=1:start=30,setpts=N/30/TB"); self.assertEqual(M.medir(p)['congelamentos'], 1)      # 1,23 s parado
            p = self.video(d, "loop=loop=15:size=1:start=30,setpts=N/30/TB"); self.assertEqual(M.medir(p)['congelamentos'], 0)      # meio segundo

    def test_arquivo_cortado_e_quadro_irregular_reprovam(self):
        with tempfile.TemporaryDirectory() as d:
            p = self.video(d, 'null'); s = M.sondar(p); self.assertEqual((s['quadros'], s['faixas']), (120, 2)); self.assertLess(s['desvio_max_ms'], 1); self.assertTrue(M.medir(p)['decodificou'])
            b = p.read_bytes(); p.write_bytes(b[:len(b) // 2]); self.assertFalse(M.medir(p)['decodificou'])
            p = self.video(d, r"select='not(between(n\,40\,49))'", extra=('-fps_mode', 'vfr')); self.assertFalse(M.avaliar_arquivo(M.sondar(p), 4)['fps_30_constante'])

    def test_criterios_do_arquivo(self):
        s = {'video': 'h264', 'audio': 'aac', 'largura': 1080, 'altura': 1920, 'fps': '30/1', 'fps_nominal': '30/1', 'duracao_video_s': 79.2, 'duracao_audio_s': 79.21, 'faixas': 2, 'quadros': 2376, 'desvio_max_ms': .4}
        self.assertTrue(all(M.avaliar_arquivo(s, 79.2).values()))
        for k, v in {'video': 'hevc', 'largura': 1920, 'fps': '29/1', 'duracao_audio_s': 79.1, 'faixas': 3, 'quadros': 2300, 'desvio_max_ms': 33, 'duracao_video_s': 50}.items():
            self.assertFalse(all(M.avaliar_arquivo({**s, k: v}, 79.2).values()), k)


if __name__ == '__main__':
    unittest.main()
