"""Conta e legendas do Instagram, sem rede."""
import contextlib
import copy
import hashlib
import io
import json
import re
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from ei.redes import instagram as I

REDE = {'usuario': 'canal', 'id': None}
BOM = {'me': {'user_id': '178', 'username': 'canal', 'account_type': 'Media_Creator'},
       '178/content_publishing_limit': {'config': {'quota_total': 50, 'quota_duration': 86400}, 'quota_usage': 0}}


def api(**muda):
    r = copy.deepcopy(BOM); r['me'].update(muda)
    return lambda caminho, campos, tk: r[caminho]


class TestConta(unittest.TestCase):
    def test_conta_certa_com_e_sem_id_registrado(self):
        self.assertEqual(I.conferir_conta('t', REDE, api()), ('178', 50))
        self.assertEqual(I.conferir_conta('t', {**REDE, 'id': '178'}, api()), ('178', 50))

    def test_cada_desvio_reprova(self):
        for rede, muda in ((REDE, {'username': 'outra'}), (REDE, {'account_type': 'PERSONAL'}), (REDE, {'account_type': None}),
                           (REDE, {'user_id': None}), (REDE, {'user_id': True}), (REDE, {'user_id': '../me'}), (REDE, {'user_id': '１７８'}), (REDE, {'user_id': ['178']}), (REDE, {'account_type': ['BUSINESS']}), ({**REDE, 'id': '999'}, {})):
            with self.subTest(rede=rede, muda=muda), self.assertRaises(I.Reprovado):
                I.conferir_conta('t', rede, api(**muda))

    def test_sem_token_nao_chama_a_api(self):
        with self.assertRaises(I.Reprovado):
            I.conferir_conta(' ', REDE, mock.Mock(side_effect=AssertionError))

    def test_sem_cota_reprova(self):
        ruins = [{}, {'config': None, 'quota_usage': 0}, {'config': [50], 'quota_usage': 0}, {'config': {'quota_total': 50}}]
        ruins += [{'config': {'quota_total': t, 'quota_duration': 86400}, 'quota_usage': u} for t, u in (('not numeric', -1), ('50', 0), (50, -1), (50, '0'), (True, 0), (50, False), (50, 51), (0, 0), (-1, -1), (50.0, 0), (50, 0.0), (float('nan'), 0), (10 ** 9, 0))]
        ruins += [{'config': {'quota_total': 50, 'quota_duration': j}, 'quota_usage': 0} for j in (None, 0, -1, 3600, '86400', True, 86400.0)]
        for c in ruins:
            with self.subTest(c=c), self.assertRaises(I.Reprovado):
                I.conferir_conta('t', REDE, lambda k, f, t: {**BOM, '178/content_publishing_limit': c}[k])
        for t, u in ((50, 0), (50, 50), (100, 3)):
            r = I.conferir_conta('t', REDE, lambda k, f, t_: {**BOM, '178/content_publishing_limit': {'config': {'quota_total': t, 'quota_duration': 86400}, 'quota_usage': u}}[k])
            self.assertEqual(r, ('178', t - u))      # cota cheia é leitura válida, com zero disponível

    def test_erro_da_api_nao_vaza_token_nem_mensagem(self):
        erro = urllib.error.HTTPError('https://x/?access_token=SEGREDO', 400, 'x', {},
                                      io.BytesIO(json.dumps({'error': {'code': 190, 'message': 'token SEGREDO'}}).encode()))
        saida = io.StringIO()
        with mock.patch('ei.redes.leitura._abrir', side_effect=erro), mock.patch.dict('os.environ', {'IG_TOKEN': 'SEGREDO'}), \
                contextlib.redirect_stdout(saida), self.assertRaises(SystemExit) as e:
            I.main(['conferir'])
        self.assertEqual(e.exception.code, 2)
        self.assertIn('190', saida.getvalue()); self.assertNotIn('SEGREDO', saida.getvalue())


class TestCreditos(unittest.TestCase):
    def test_foto_exige_autor_versao_licenca_origem_e_alteracao(self):
        cfg = I.configuracao(); i = 'ei-003-ciclovia-tim-maia'; r = json.loads((I.RAIZ / 'roteiros' / f'{i}.json').read_text(encoding='utf-8'))
        for rede in ('instagram', 'tiktok'):
            t = I.legenda(cfg, i, rede); self.assertEqual(I.creditos_faltando(r, t), [])
            for parte in [x for f in {c['visual']['arquivo'] for c in r['cenas'] if c['visual']['tipo'] == 'foto'} for x in I.CREDITOS[f]] + ['recortadas', 'marcação']:
                with self.subTest(rede=rede, parte=parte):
                    self.assertTrue(I.creditos_faltando(r, t.replace(parte, '')))
        r['cenas'][0]['visual'] = {'tipo': 'foto', 'arquivo': 'File:Nova.jpg'}; self.assertIn('crédito de foto sem registro', I.creditos_faltando(r, t))


class TestLegendas(unittest.TestCase):
    def setUp(self):
        self.cfg = I.configuracao()

    def test_so_le_e_vem_desligado(self):
        fonte = Path(I.__file__).read_text(encoding='utf-8')
        for proibido in ('media_publish', "method='POST'", 'data='):
            self.assertNotIn(proibido, fonte)
        self.assertFalse(self.cfg['instagram']['ligada']); self.assertFalse(self.cfg['tiktok']['ligada'])

    def test_legenda_presa_a_versao_do_roteiro(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'ei-x.json'; p.write_bytes(b'{"cenas":[]}')
            cfg = {'rodape': 'R', 'legendas': {'ei-x': {'roteiro_sha256': hashlib.sha256(b'{"cenas":[]}').hexdigest(),
                                                        'instagram': {'texto': 'T', 'tags': ['a']}}}}
            self.assertEqual(I.legenda(cfg, 'ei-x', 'instagram', d), 'T\n\nR\n\n#a')
            p.write_bytes(b'{ }')
            for i in ('ei-x', 'ei-y'):
                with self.assertRaises(I.Reprovado):
                    I.legenda(cfg, i, 'instagram', d)

    def test_limites_tags_e_perfil(self):
        for i, item in self.cfg['legendas'].items():
            self.assertRegex(item['roteiro_sha256'], r'^[0-9a-f]{64}$')
            for rede in ('instagram', 'tiktok'):
                d = item[rede]
                self.assertLess(len(d['texto']) + len(self.cfg['rodape']) + 100, 2200, i)
                self.assertTrue(1 <= len(d['tags']) <= 5, i)
                self.assertTrue(all(re.fullmatch(r'[a-z0-9]+', t) for t in d['tags']), i)
        self.assertLessEqual(len(self.cfg['perfil']['bio_instagram']), 150)
        self.assertLessEqual(len(self.cfg['perfil']['bio_tiktok']), 80)

    def test_avisos_de_seguranca_e_tom(self):
        t = lambda i, r: self.cfg['legendas'][i][r]['texto']
        for r in ('instagram', 'tiktok'):
            self.assertIn('engenheiro', t('ei-002-caixa-dagua-laje', r))
            self.assertIn('subir em tábua', t('ei-007-tabua-deitada-ou-em-pe', r))
            self.assertRegex(t('ei-008-tampa-de-bueiro-redonda', r), r'[Nn]ão mexa')
            ciclovia = t('ei-003-ciclovia-tim-maia', r)
            self.assertIn('Em memória das vítimas', ciclovia); self.assertIn('CC BY', ciclovia)
            self.assertNotRegex(ciclovia, r'[!?\U0001F000-\U0001FFFF]|conden|homic|absolv|culpa(?!dos)')


if __name__ == '__main__':
    unittest.main()
