"""Carisma item 6: reciprocidade opt-in (docs/CARISMA_6_RECIPROCIDADE.md).

Confere que o campo é opcional de verdade (ausente em legado, variante
e demos dos itens 3–5 = sem erro nem aviso; pacote de legado sem os
arquivos novos), o schema quando presente (fechamento é a fala final e
pede pauta sem prometer responder a todos, foto exige aviso de
privacidade, binário com exatamente 2 opções consistente com o
comentario_fixado de texto + fonte, episódio-resposta com origem
existente, marca nas 2 primeiras cenas, crédito/foto só com
consentimento registrado e nenhum dado pessoal), os textos gerados
p/ o pacote de publicação, os 2 demos fora da fila com contas
conferidas, o desenho opt-in e — o ponto crítico — que nada disso
muda a versão de estoque de quem não usa o módulo (EI-006
homologado, mesmo pino dos itens 1–5).
"""
import copy
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import H, W, reciprocidade as RE  # noqa: E402
from ei.producao.roteiro import RoteiroInvalido, carregar  # noqa: E402

VERSAO_EI006_ANTES = '0f8995ba3fb976fe'   # mesmo pino dos itens 1–5
DEMOS = sorted((RAIZ / 'roteiros' / 'demo').glob('ei-90[89]-*.json'))


def demo(n=0):
    return carregar(DEMOS[n])


def pacote_mod():
    spec = importlib.util.spec_from_file_location(
        'pacote_fb_tiktok', RAIZ / 'scripts' / 'pacote_fb_tiktok.py')
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class TestOptIn(unittest.TestCase):
    def test_ausente_eh_silencio_em_todo_mundo(self):
        for pasta in ('roteiros', 'roteiros/variantes'):
            for arq in sorted((RAIZ / pasta).glob('*.json')):
                with self.subTest(arq.name):
                    r = carregar(arq)
                    self.assertEqual(RE.validar(r), [])
                    if arq.name < 'ei-048':   # lote 5 usa reciprocidade
                        self.assertIsNone(RE.textos(r))
        for arq in sorted((RAIZ / 'roteiros' / 'demo').glob('ei-90[1-7]-*.json')):
            with self.subTest(arq.name):
                self.assertEqual(RE.validar(carregar(arq)), [])
        r = demo(); del r['reciprocidade']
        self.assertEqual(RE.validar(r), [])
        self.assertIsNone(RE.textos(r))

    def test_frequencia_meta_de_pauta(self):
        com, sem = demo(0), demo(0); del sem['reciprocidade']
        self.assertEqual(RE.avaliar_frequencia([com] * 6), [])
        self.assertEqual(len(RE.avaliar_frequencia([sem] * 6)), 1)
        self.assertEqual(RE.avaliar_frequencia([sem] * 5), [])  # janela curta
        resp = demo(1)                                           # com resposta
        avisos = RE.avaliar_frequencia([resp] * 3 + [com] * 3)   # resposta 50%
        self.assertTrue(any('episodio_resposta' in a for a in avisos))


class TestSchema(unittest.TestCase):
    def reprova(self, r, trecho):
        with self.assertRaises(RoteiroInvalido) as cm:
            RE.validar(r)
        self.assertIn(trecho, str(cm.exception))

    def test_aceita_demos_e_templates(self):
        for arq in DEMOS:
            self.assertEqual(RE.validar(carregar(arq)), [])
        for tipo, texto in RE.TEMPLATES_FECHAMENTO.items():
            r = demo(0)
            r['reciprocidade']['fechamento_pauta'] = {
                'tipo': tipo, 'texto': texto,
                **({'aviso_privacidade': RE.AVISO_FOTO_PADRAO}
                   if 'foto' in tipo else {})}
            r['cenas'][-1]['fala'] = texto
            self.assertEqual(RE.validar(r), [], tipo)

    def test_tipo_chaves_e_vazio(self):
        r = demo(); r['reciprocidade'] = 'manda pauta'
        self.reprova(r, 'deve ser objeto')
        r = demo(); r['reciprocidade']['sorteio'] = {}
        self.reprova(r, 'chaves desconhecidas')
        r = demo(); r['reciprocidade'] = {}
        self.reprova(r, 'vazio')

    def test_fechamento_posicao_convite_e_promessa(self):
        r = demo()
        r['cenas'][-1]['fala'] = 'Segue o canal pra próxima conta.'
        self.reprova(r, 'cena final')
        r = demo()
        txt = ('Tem gambiarra aí? Respondo todos os comentários e ela '
               'pode virar a próxima conta do canal.')
        r['reciprocidade']['fechamento_pauta']['texto'] = txt
        r['cenas'][-1]['fala'] = txt
        self.reprova(r, 'promete responder a todos')
        r = demo()
        txt = ('Tem uma gambiarra aí na sua casa? Manda a foto ou a '
               'pergunta, que ela vira a próxima conta do canal.')
        r['reciprocidade']['fechamento_pauta']['texto'] = txt
        r['cenas'][-1]['fala'] = txt
        self.reprova(r, 'pode virar')
        r = demo(); r['sensivel'] = True
        self.reprova(r, 'sensível')

    def test_foto_exige_aviso_privacidade(self):
        r = demo()
        del r['reciprocidade']['fechamento_pauta']['aviso_privacidade']
        self.reprova(r, 'aviso_privacidade')
        r = demo()
        r['reciprocidade']['fechamento_pauta']['aviso_privacidade'] = (
            'Manda a foto da gambiarra que eu olho com carinho depois.')
        self.reprova(r, 'incompleto')
        # o aviso padrão (com negação) NÃO é promessa
        self.assertEqual(RE.validar(demo(0)), [])

    def test_binario_duas_opcoes_e_consistencia(self):
        r = demo()
        r['reciprocidade']['comentario_fixado']['opcoes'] = ['Num ombro']
        self.reprova(r, 'exatamente 2')
        r = demo()
        r['reciprocidade']['comentario_fixado']['opcoes'] = ['Num ombro'] * 2
        self.reprova(r, 'opções iguais')
        r = demo()
        r['reciprocidade']['comentario_fixado']['pergunta'] = \
            'Você carrega a mochila como?'
        self.reprova(r, 'sem "ou"')
        r = demo(); del r['comentario_fixado']
        self.reprova(r, 'campo de texto comentario_fixado')
        r = demo()
        r['comentario_fixado'] = ('Você carrega a mochila num ombro ou '
                                  'nos dois? Num ombro ou nos dois.')
        self.reprova(r, 'Fonte:')
        r = demo()
        r['reciprocidade']['comentario_fixado']['opcoes'] = ['Num ombro', 'De lado']
        self.reprova(r, 'não contém a opção')

    def test_resposta_origem_marca_e_consentimento(self):
        r = demo(1)
        r['reciprocidade']['episodio_resposta']['origem']['episodio_origem'] = \
            'ei-999-nao-existe'
        with self.assertRaises(RoteiroInvalido) as cm:
            RE.validar(r, ids_conhecidos={'ei-906-demo-humor-balde'})
        self.assertIn('inexistente', str(cm.exception))
        r = demo(1)
        r['cenas'][0]['fala'] = 'Meio balde resolve a subida da escada?'
        self.reprova(r, 'marca de origem')
        # @ sem consentimento: recusado; com consentimento+data: aceito
        r = demo(1)
        r['reciprocidade']['episodio_resposta']['origem']['autor_credito'] = \
            '@seguidor.exemplo'
        self.reprova(r, 'credito_autorizado')
        cons = r['reciprocidade']['episodio_resposta']['consentimento']
        cons['credito_autorizado'] = True
        self.reprova(r, 'registrado_em')
        cons['registrado_em'] = '2026-12-27'
        self.assertEqual(RE.validar(r), [])
        self.assertIn('@seguidor.exemplo', RE.credito_linha(r))
        # foto sem autorização: recusado mesmo com crédito autorizado
        r['reciprocidade']['episodio_resposta']['usa_foto'] = True
        self.reprova(r, 'foto_autorizada')
        cons['foto_autorizada'] = True
        self.assertEqual(RE.validar(r), [])

    def test_dado_pessoal_nunca(self):
        for campo, valor in (
                ('autor_credito', 'fulano@exemplo.com'),
                ('pergunta_resumo', 'Meu telefone é 62 99999-0000, '
                                    'a gambiarra fica na minha casa.')):
            r = demo(1)
            r['reciprocidade']['episodio_resposta']['origem'][campo] = valor
            with self.subTest(campo):
                with self.assertRaises(RoteiroInvalido):
                    RE.validar(r)
        r = demo()
        txt = ('Tem gambiarra aí? Manda a foto e o seu endereço, que ela '
               'pode virar a próxima conta do canal.')
        r['reciprocidade']['fechamento_pauta']['texto'] = txt
        r['cenas'][-1]['fala'] = txt
        self.reprova(r, 'dado pessoal')


class TestTextosEPacote(unittest.TestCase):
    def test_textos_dos_demos(self):
        t = RE.textos(demo(0))
        self.assertIn('sem rosto', t['legenda_pauta'])
        self.assertIn('Fonte:', t['comentario_fixado'])
        self.assertEqual(t['stories_enquete']['opcoes'],
                         ['Num ombro', 'Nos dois'])
        self.assertIn('[ Num ombro ]', t['stories_enquete']['texto'])
        self.assertTrue(t['checklist_moderacao'])
        t = RE.textos(demo(1))
        self.assertEqual(t['credito'],
                         'Pauta da comunidade: pergunta de um seguidor.')
        self.assertEqual(t['origem_registro']['episodio_origem'],
                         'ei-906-demo-humor-balde')
        self.assertFalse(t['origem_registro']['usa_foto'])

    def test_pacote_demo_com_reciprocidade_legado_sem(self):
        pacote = pacote_mod()
        with tempfile.TemporaryDirectory() as tmp:
            mp4 = Path(tmp) / 'demo.mp4'
            mp4.write_bytes(b'\x00' * 64)  # capa via ffmpeg é do script real;
            # aqui só os textos: gera com ffmpeg se houver, senão pula capa
            import shutil, subprocess
            if not shutil.which('ffmpeg'):
                self.skipTest('sem ffmpeg')
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi',
                            '-i', 'color=c=black:s=270x480:d=2',
                            '-pix_fmt', 'yuv420p', str(mp4)], check=True)
            p = pacote.gerar_pacote(demo(0)['id'], mp4, Path(tmp) / 'saida')
            pasta = Path(tmp) / 'saida' / demo(0)['id']
            self.assertIn('reciprocidade', p)
            for nome in ('comentario_fixado.txt', 'stories_enquete.txt',
                         'reciprocidade.json'):
                self.assertTrue((pasta / nome).exists(), nome)
            self.assertIn('MANDA', (pasta / 'metadados.md').read_text(
                encoding='utf-8').upper())
            self.assertIn('sem rosto', (pasta / 'legenda_facebook.txt')
                          .read_text(encoding='utf-8'))
            # legado: pacote sem arquivos nem chave de reciprocidade
            p = pacote.gerar_pacote('ei-003-ciclovia-tim-maia', mp4,
                                    Path(tmp) / 'saida')
            pasta = Path(tmp) / 'saida' / 'ei-003-ciclovia-tim-maia'
            self.assertNotIn('reciprocidade', p)
            self.assertFalse((pasta / 'comentario_fixado.txt').exists())


class TestDemosEDesenho(unittest.TestCase):
    def test_demos_fora_da_fila_contas_conferidas(self):
        from ei.producao import fatos, opiniao
        fila = json.loads((RAIZ / 'config' / 'canal.json')
                          .read_text(encoding='utf-8'))['fila']
        for arq in DEMOS:
            r = carregar(arq)
            self.assertNotIn(r['id'], fila)
            self.assertEqual(fatos.conferir(r), [])
            self.assertEqual(opiniao.validar(r), [])
            self.assertEqual(r['versao_schema'], 2)

    def test_desenho_fechamento_quadros_distintos(self):
        import cairocffi as cairo
        quadros = []
        for r in (demo(0), demo(1)):
            for t in (0.1, 1.2):
                surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
                ctx = cairo.Context(surf)
                RE.desenhar_fechamento(ctx, t, r)
                quadros.append(bytes(surf.get_data()))
        self.assertEqual(len(set(quadros)), len(quadros))
        cena = RE.cena_fechamento(demo(0))
        self.assertEqual(cena['fala'], demo(0)['cenas'][-1]['fala'])

    def test_pino_ei006_intacto(self):
        from ei.producao import estoque
        self.assertEqual(estoque.versao('ei-006-pilar-dentro-do-rio'),
                         VERSAO_EI006_ANTES)


if __name__ == '__main__':
    unittest.main()
