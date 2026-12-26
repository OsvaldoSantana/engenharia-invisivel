"""Página do Facebook, sem rede."""
import contextlib
import io
import json
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from ei.redes import facebook as F

PAG = {'nome': 'Canal | Raio X', 'id': None}


def api(**muda):
    d = {'id': '55', 'name': 'Canal | Raio X', 'category': 'Education', 'is_published': True, **muda}
    return lambda caminho, campos, tk: d


class TestPagina(unittest.TestCase):
    def test_pagina_certa_com_e_sem_id(self):
        self.assertEqual(F.conferir_pagina('t', PAG, api()), '55')
        self.assertEqual(F.conferir_pagina('t', {**PAG, 'id': '55'}, api(name='Nome novo')), '55')

    def test_cada_desvio_reprova(self):
        for pag, muda in ((PAG, {'name': 'Histórias da Tronqueira'}), (PAG, {'category': None}), (PAG, {'id': None}),
                          (PAG, {'is_published': False}), (PAG, {'is_published': None}), ({**PAG, 'id': '9'}, {})):
            with self.subTest(pag=pag, muda=muda), self.assertRaises(F.Reprovado):
                F.conferir_pagina('t', pag, api(**muda))

    def test_sem_token_nao_chama_a_api(self):
        with self.assertRaises(F.Reprovado):
            F.conferir_pagina('', PAG, mock.Mock(side_effect=AssertionError))

    def test_erro_nao_vaza_token_nem_mensagem(self):
        erro = urllib.error.HTTPError('https://x', 400, 'x', {}, io.BytesIO(json.dumps({'error': {'code': 190, 'message': 'SEGREDO'}}).encode()))
        saida = io.StringIO()
        with mock.patch('urllib.request.urlopen', side_effect=erro) as u, mock.patch.dict('os.environ', {'FB_PAGE_TOKEN': 'SEGREDO'}), \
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


if __name__ == '__main__':
    unittest.main()
