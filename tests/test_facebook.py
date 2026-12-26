"""Página do Facebook, sem rede."""
import contextlib
import io
import json
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from ei.redes import facebook as F

PAG = {'nome': 'Canal | Raio X', 'id': '55001', 'url': 'https://www.facebook.com/CanalRaioX', 'confirmado': {'por': 'titular', 'em': '2026-12-26', 'evidencia': 'captura'}}


def api(**muda):
    d = {'id': '55001', 'name': 'Canal | Raio X', 'link': 'https://www.facebook.com/canalraiox/', 'category': 'Education', 'is_published': True, **muda}
    return lambda caminho, campos, tk: d


class TestPagina(unittest.TestCase):
    def test_pagina_certa(self):
        self.assertEqual(F.conferir_pagina('t', PAG, api()), '55001')
        for link in ('https://facebook.com/55001', 'https://www.facebook.com/profile.php?id=55001'):
            self.assertEqual(F.conferir_pagina('t', PAG, api(link=link)), '55001')

    def test_mesmo_nome_nao_basta(self):
        for muda in ({'id': '99999'}, {'link': 'https://www.facebook.com/outra'}, {'id': '99999', 'link': 'https://www.facebook.com/outra'}):
            with self.subTest(muda=muda), self.assertRaises(F.Reprovado):
                F.conferir_pagina('t', PAG, api(**muda))

    def test_sem_registro_confirmado_nao_chama_a_api(self):
        for muda in ({'id': None}, {'id': 55001}, {'id': '../me'}, {'url': None}, {'url': 'http://www.facebook.com/x'}, {'url': 'https://facebook.com.mal.com/x'}, {'url': 'https://www.facebook.com/a/b'},
                     {'url': 'https://www.facebook.com/'}, {'confirmado': None}, {'confirmado': {'por': 'x', 'em': '', 'evidencia': 'y'}}):
            with self.subTest(muda=muda), self.assertRaises(F.Reprovado):
                F.conferir_pagina('t', {**PAG, **muda}, mock.Mock(side_effect=AssertionError))

    def test_pagina_real_registrada(self):
        real = F.ler(F.CONFIG)['pagina']; self.assertIsNotNone(F._endereco(real['url']))      # o ID do endereço não é o ID da Página na API
        p = {**real, 'confirmado': PAG['confirmado']}; r = {'id': real['id'], 'name': real['nome'], 'link': real['url']}
        self.assertEqual(F.conferir_pagina('t', p, api(**r)), real['id'])
        for muda in ({'id': F._endereco(real['url'])}, {'name': 'Histórias da Tronqueira'}, {'link': 'https://www.facebook.com/outra'}):
            with self.assertRaises(F.Reprovado):
                F.conferir_pagina('t', p, api(**{**r, **muda}))

    def test_cada_desvio_reprova(self):
        for muda in ({'name': 'Histórias da Tronqueira'}, {'name': None}, {'category': None}, {'category': ['x']}, {'id': None}, {'id': 55001}, {'link': None},
                     {'link': 'https://www.facebook.com@mal.com/canalraiox'}, {'is_published': False}, {'is_published': None}, {'is_published': 'true'}, {'is_published': 1}):
            with self.subTest(muda=muda), self.assertRaises(F.Reprovado):
                F.conferir_pagina('t', PAG, api(**muda))

    def test_sem_token_nao_chama_a_api(self):
        with self.assertRaises(F.Reprovado):
            F.conferir_pagina('', PAG, mock.Mock(side_effect=AssertionError))

    def test_erro_nao_vaza_token_nem_mensagem(self):
        erro = urllib.error.HTTPError('https://x', 400, 'x', {}, io.BytesIO(json.dumps({'error': {'code': 190, 'message': 'SEGREDO'}}).encode()))
        saida = io.StringIO()
        with mock.patch('ei.redes.leitura._abrir', side_effect=erro) as u, mock.patch.object(F, 'conferir_registro'), mock.patch.dict('os.environ', {'FB_PAGE_TOKEN': 'SEGREDO'}), \
                contextlib.redirect_stdout(saida), self.assertRaises(SystemExit) as e:
            F.main(['conferir'])
        self.assertEqual(e.exception.code, 2); self.assertIn('190', saida.getvalue()); self.assertNotIn('SEGREDO', saida.getvalue())
        self.assertNotIn('SEGREDO', u.call_args[0][0].full_url)

    def test_so_le_e_vem_desligado(self):
        fonte = Path(F.__file__).read_text(encoding='utf-8')
        for proibido in ('video_reels', 'rupload', "method='POST'", 'data='):
            self.assertNotIn(proibido, fonte)
        cfg = F.ler(F.CONFIG)
        self.assertIs(cfg['ligada'], False); self.assertLessEqual(len(cfg['pagina']['bio']), 101)

    def test_duracao_do_reel(self):
        cfg = {'reels': {'segundos': [3, 90]}}
        r = F.aptos(cfg, {i: {'duracao_s': s} for i, s in (('a', 90), ('b', 90.1), ('c', 2.9), ('d', 81.5))})
        self.assertEqual([i for i, m in r.items() if m is None], ['a', 'd'])
        for ruim in (float('nan'), float('inf'), '81', True, None, 0, -5, 10 ** 400, -10 ** 400, [81]):
            self.assertIn('inválida', F.aptos(cfg, {'x': {'duracao_s': ruim}})['x'])
        self.assertIn('inválida', F.aptos(cfg, {'x': None})['x'])

    def test_limite_nao_pode_ser_afrouxado(self):
        for lim in ([3, 120], [0, 90], [90, 3], [3], '3-90', None, [3, float('inf')], [True, 90], [3, 10 ** 400]):
            with self.subTest(lim=lim), self.assertRaises(F.Reprovado):
                F.aptos({'reels': {'segundos': lim}}, {})


if __name__ == '__main__':
    unittest.main()
