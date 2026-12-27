"""Fase 3: compilado longo (3.5) e pacote Facebook/TikTok (3.3).

Os geradores vivem em scripts/ (ato de postagem/montagem, fora do hash de
estoque). Estes testes cobrem a parte pura — capítulos, timestamps, legendas,
hashtags, declaração — sem renderizar nem postar nada. O QA do MP4 compilado
e dos pacotes reais roda nos scripts, com evidência fora do Git.
"""
import importlib.util
import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def carregar_script(nome):
    spec = importlib.util.spec_from_file_location(nome, RAIZ / 'scripts' / f'{nome}.py')
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


compilado = carregar_script('compilado')
pacote = carregar_script('pacote_fb_tiktok')

POSTADOS = ('ei-003-ciclovia-tim-maia', 'ei-014-elefante-ou-salto-fino',
            'ei-001-pum-mundial')


def roteiro(id_):
    return json.loads((RAIZ / 'roteiros' / f'{id_}.json').read_text(encoding='utf-8'))


class TestCompilado(unittest.TestCase):
    def test_timestamp(self):
        self.assertEqual(compilado.timestamp(0), '00:00')
        self.assertEqual(compilado.timestamp(87.5), '01:28')
        self.assertEqual(compilado.timestamp(3661), '1:01:01')

    def test_capitulos_com_cartela(self):
        episodios = [('a', 'Um?', 85.0), ('b', 'Dois?', 82.0), ('c', 'Três?', 86.0)]
        caps = compilado.capitulos(episodios)
        self.assertEqual([t for t, _r in caps], [0.0, 87.5, 172.0])
        self.assertEqual(caps[0][1], '1. Um?')
        self.assertEqual(compilado.duracao_esperada(episodios), 260.5)

    def test_titulo_curto_tira_emoji_final(self):
        self.assertEqual(
            compilado.titulo_curto(roteiro('ei-014-elefante-ou-salto-fino')['titulo']),
            'Elefante ou salto fino: quem aperta mais o chão?')

    def test_metadados_dos_postados(self):
        roteiros = [roteiro(i) for i in POSTADOS]
        episodios = [(r['id'], r['titulo'], 85.0) for r in roteiros]
        caps = compilado.capitulos(episodios)
        titulo = compilado.titulo_compilado(1, episodios)
        self.assertLessEqual(len(titulo), 100)
        self.assertIn('Compilado #01', titulo)
        descricao = compilado.descricao_compilado(1, roteiros, caps)
        self.assertIn('00:00 1.', descricao)  # capítulo 1 no zero (regra do YouTube)
        for r in roteiros:
            self.assertIn(r['descricao'].strip(), descricao)
        self.assertIn('voz sintética', descricao)
        self.assertIn('Declaração de IA', descricao)


class TestPacoteFbTiktok(unittest.TestCase):
    def test_hashtags_teto_e_normalizacao(self):
        for id_ in POSTADOS:
            tags = pacote.hashtags(roteiro(id_))
            self.assertLessEqual(len(tags), 5)
            self.assertEqual(len(tags), len(set(tags)))
            for tag in tags:
                self.assertRegex(tag, r'^#[a-z0-9]+$')
        tags = pacote.hashtags(roteiro('ei-014-elefante-ou-salto-fino'))
        self.assertIn('#pressao', tags)  # acento removido, sem duplicar base

    def test_legendas_com_declaracao(self):
        for id_ in POSTADOS:
            r = roteiro(id_)
            fb = pacote.legenda_facebook(r)
            self.assertIn(r['titulo'], fb)
            self.assertIn(r['descricao'].strip(), fb)
            self.assertIn('voz sintética', fb)
            tt = pacote.legenda_tiktok(r)
            self.assertIn(r['titulo'], tt)
            self.assertIn('voz sintética', tt)
            self.assertLess(len(tt), len(fb))  # TikTok é a versão curta

    def test_declaracao_vem_do_registro(self):
        decl = pacote.declaracao_ia()
        self.assertTrue(decl['facebook']['declarar'])
        self.assertTrue(decl['tiktok']['declarar'])

    def test_pacote_recusa_mp4_ausente(self):
        with self.assertRaises(FileNotFoundError):
            pacote.gerar_pacote(POSTADOS[0], RAIZ / 'nao-existe.mp4', RAIZ / 'saida-teste')


if __name__ == '__main__':
    unittest.main()
