"""Leitura das APIs da Meta contra um servidor local de mentira."""
import http.client
import http.server
import io
import json
import threading
import unittest
import urllib.error
from unittest import mock

from ei.redes import leitura as L

BASE = 'https://graph.facebook.com/v26.0'


def erro(codigo, corpo):
    return urllib.error.HTTPError('https://x/?t=SEGREDO', codigo, 'SEGREDO', {}, io.BytesIO(corpo if isinstance(corpo, bytes) else json.dumps(corpo).encode()))


class TestLeitura(unittest.TestCase):
    def falha(self, base=BASE, tk='SEGREDO', **k):
        with mock.patch.object(L, '_abrir', **k) as a, self.assertRaises(L.Reprovado) as e:
            L.get(base, 'me', 'id', tk)
        self.assertNotIn('SEGREDO', str(e.exception)); return str(e.exception), a

    def test_codigo_so_se_for_inteiro(self):
        self.assertIn('190', self.falha(side_effect=erro(400, {'error': {'code': 190, 'message': 'SEGREDO'}}))[0])
        for c in ('SEGREDO', '190', True, 1.5, -1, None, {'a': 'SEGREDO'}, ['SEGREDO'], 10 ** 30):
            with self.subTest(c=c):
                self.assertIn('código não informado', self.falha(side_effect=erro(400, {'error': {'code': c}}))[0])
        for corpo in (b'SEGREDO', b'[]', b'{"error":"SEGREDO"}', b''):
            self.assertIn('código não informado', self.falha(side_effect=erro(500, corpo))[0])

    def test_formato_da_resposta(self):
        def resp(b, status=200):
            x = io.BytesIO(b); x.status = status; r = mock.MagicMock(); r.__enter__.return_value = x; return r
        for st in (201, 204, 206):
            self.falha(return_value=resp(b'{"id":"1"}', st))
        for b in (b'[]', b'null', b'"SEGREDO"', b'{"data":[]}', b'{"data":[{},{}]}', b'{"data":["SEGREDO"]}', b'{"a":NaN}', b'{"a":Infinity}', b'{"a":1e999}', b'{"a":-1e999}', '{"a":1}'.encode('utf-16'), b'{"a":"\xff"}', b'{"a":"\\ud800"}', b'\xef\xbb\xbf{"a":1}', b'{"a":' + b'9' * 5000 + b'}', b'{"id":"1","id":"2"}', b'{', b'[' * 100000, b' ' * (L.MAXIMO + 1)):
            with self.subTest(b=b[:20]):
                self.falha(return_value=resp(b))
        with mock.patch.object(L, '_abrir', return_value=resp(b'{"data":[{"id":"1"}]}')) as a:
            self.assertEqual(L.get(BASE, 'me', 'id', 'SEGREDO'), {'id': '1'})
        req = a.call_args[0][0]
        self.assertEqual(req.get_method(), 'GET'); self.assertIsNone(req.data); self.assertNotIn('SEGREDO', req.full_url)
        self.assertEqual(req.unredirected_hdrs['Authorization'], 'Bearer SEGREDO')

    def test_erro_de_protocolo_nao_mostra_o_que_o_servidor_mandou(self):
        for e in (http.client.BadStatusLine('SEGREDO'), http.client.IncompleteRead(b'SEGREDO'), http.client.LineTooLong('SEGREDO'), http.client.InvalidURL('SEGREDO'), http.client.RemoteDisconnected('SEGREDO'),
                  urllib.error.URLError('SEGREDO'), TimeoutError('SEGREDO'), UnicodeError('SEGREDO')):
            with self.subTest(e=type(e).__name__):
                self.assertIn('sem resposta', self.falha(side_effect=e)[0])

    def test_numero(self):
        for x in (True, '1', None, float('nan'), float('inf'), 10 ** 400, -10 ** 400, [1]):
            self.assertFalse(L.numero(x))
        self.assertTrue(L.numero(0) and L.numero(81.5))

    def test_so_enderecos_da_meta_e_token_limpo(self):
        for b in ('http://graph.facebook.com/v26.0', 'https://graph.facebook.com.mal.com/v1', 'https://graph.facebook.com@mal.com/v1', 'https://graph.facebook.com:8443/v1'):
            self.falha(base=b)[1].assert_not_called()
        for t in ('', ' ', None, 'SEGREDO\r\nX: 1', 'SEGR EDO', 'SEGREDOé'):
            self.falha(tk=t)[1].assert_not_called()

    def test_redirecionamento_de_verdade_nao_leva_o_token(self):
        vistos = []

        class S(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                vistos.append((self.path.split('?')[0], self.headers.get('Authorization')))
                if self.path.startswith('/v/'):
                    self.send_response(302); self.send_header('Location', '/outro'); self.end_headers()
                else:
                    self.send_response(200); self.end_headers(); self.wfile.write(b'{"id":"1"}')

            def log_message(self, *a):
                pass
        s = http.server.HTTPServer(('127.0.0.1', 0), S); threading.Thread(target=s.serve_forever, daemon=True).start()
        self.addCleanup(s.server_close); self.addCleanup(s.shutdown)
        import urllib.request as u
        abrir = u.build_opener(u.ProxyHandler({}), L._SemRedirecionar).open
        certo = u.Request

        def local(url, **k):
            return certo(url.replace(BASE, f'http://127.0.0.1:{s.server_port}/v'), **k)
        with mock.patch.object(L, '_abrir', abrir), mock.patch.object(L.urllib.request, 'Request', local), self.assertRaises(L.Reprovado) as e:
            L.get(BASE, 'me', 'id', 'SEGREDO')
        self.assertIn('redirecionar', str(e.exception)); self.assertEqual(vistos, [('/v/me', 'Bearer SEGREDO')])


if __name__ == '__main__':
    unittest.main()
