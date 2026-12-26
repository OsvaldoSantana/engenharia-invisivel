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
       '178/content_publishing_limit': {'config': {'quota_total': 50}, 'quota_usage': 0}}


def api(**muda):
    r = copy.deepcopy(BOM); r['me'].update(muda)
    return lambda caminho, campos, tk: r[caminho]


class TestConta(unittest.TestCase):
    def test_conta_certa_com_e_sem_id_registrado(self):
        self.assertEqual(I.conferir_conta('t', REDE, api()), '178')
        self.assertEqual(I.conferir_conta('t', {**REDE, 'id': '178'}, api()), '178')

    def test_cada_desvio_reprova(self):
        for rede, muda in ((REDE, {'username': 'outra'}), (REDE, {'account_type': 'PERSONAL'}), (REDE, {'account_type': None}),
                           (REDE, {'user_id': None}), ({**REDE, 'id': '999'}, {})):
            with self.subTest(rede=rede, muda=muda), self.assertRaises(I.Reprovado):
                I.conferir_conta('t', rede, api(**muda))

    def test_sem_token_nao_chama_a_api(self):
        with self.assertRaises(I.Reprovado):
            I.conferir_conta(' ', REDE, mock.Mock(side_effect=AssertionError))

    def test_sem_cota_reprova(self):
        r = {**BOM, '178/content_publishing_limit': {}}
        with self.assertRaises(I.Reprovado):
            I.conferir_conta('t', REDE, lambda c, f, t: r[c])

    def test_erro_da_api_nao_vaza_token_nem_mensagem(self):
        erro = urllib.error.HTTPError('https://x/?access_token=SEGREDO', 400, 'x', {},
                                      io.BytesIO(json.dumps({'error': {'code': 190, 'message': 'token SEGREDO'}}).encode()))
        saida = io.StringIO()
        with mock.patch('urllib.request.urlopen', side_effect=erro), mock.patch.dict('os.environ', {'IG_TOKEN': 'SEGREDO'}), \
                contextlib.redirect_stdout(saida), self.assertRaises(SystemExit) as e:
            I.main(['conferir'])
        self.assertEqual(e.exception.code, 2)
        self.assertIn('190', saida.getvalue()); self.assertNotIn('SEGREDO', saida.getvalue())

    def test_resposta_dentro_de_data(self):
        r = mock.MagicMock(); r.__enter__.return_value = io.BytesIO(b'{"data":[{"username":"canal"}]}')
        with mock.patch('urllib.request.urlopen', return_value=r):
            self.assertEqual(I.get('me', 'username', 't'), {'username': 'canal'})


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
            p = Path(d) / 'ei-x.json'; p.write_bytes(b'{}')
            cfg = {'rodape': 'R', 'legendas': {'ei-x': {'roteiro_sha256': hashlib.sha256(b'{}').hexdigest(),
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
