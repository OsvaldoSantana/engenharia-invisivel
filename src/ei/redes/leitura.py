"""Leitura das APIs da Meta: só GET, token só no cabeçalho, sem seguir redirecionamento, resposta conferida.

Nunca imprime token, URL, mensagem nem valor vindo da API: só o status HTTP e o código numérico do erro.
"""
import json
import urllib.error
import urllib.parse
import urllib.request

HOSTS = {'graph.instagram.com', 'graph.facebook.com'}
MAXIMO = 1_000_000      # bytes; resposta maior que isso não é uma leitura de conta


class Reprovado(RuntimeError):
    """A conta, a permissão ou o dado não é o esperado."""


class _SemRedirecionar(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):      # o urllib levaria o Authorization para o outro endereço
        return None


_abrir = urllib.request.build_opener(_SemRedirecionar).open


def inteiro(x):
    """Inteiro de verdade: True, 1.0 e '1' não servem."""
    return type(x) is int


def ler_json(texto):
    """JSON estrito: sem NaN nem Infinity e sem chave repetida."""
    def nao(x):
        raise ValueError('número não finito')

    def objeto(pares):
        d = dict(pares)
        if len(d) != len(pares):
            raise ValueError('chave repetida')
        return d
    return json.loads(texto, parse_constant=nao, object_pairs_hook=objeto)


def _codigo(e):
    try:
        c = ler_json(e.read(MAXIMO))['error']['code']
    except Exception:
        return 'não informado'
    return str(c) if inteiro(c) and 0 <= c < 10 ** 9 else 'não informado'


def get(base, caminho, campos, tk):
    u = urllib.parse.urlsplit(base)
    if u.scheme != 'https' or u.netloc not in HOSTS:
        raise Reprovado('endereço da API fora da lista')
    if not isinstance(tk, str) or not tk.strip() or any(c.isspace() or not c.isprintable() or ord(c) > 126 for c in tk.strip()):
        raise Reprovado('token ausente ou malformado')
    req = urllib.request.Request(f'{base}/{caminho}?' + urllib.parse.urlencode({'fields': campos}), method='GET')
    req.add_unredirected_header('Authorization', f'Bearer {tk.strip()}')
    try:
        with _abrir(req, timeout=30) as r:
            corpo = r.read(MAXIMO + 1)
    except urllib.error.HTTPError as e:
        raise Reprovado('a API tentou redirecionar; nada foi enviado ao outro endereço' if 300 <= e.code < 400
                        else f'a API recusou a leitura: HTTP {e.code}, código {_codigo(e)}') from None
    except (OSError, ValueError) as e:
        raise Reprovado(f'sem resposta da API ({type(e).__name__})') from None
    try:
        d = ler_json(corpo) if len(corpo) <= MAXIMO else None
    except (ValueError, RecursionError):
        d = None
    if isinstance(d, dict) and isinstance(d.get('data'), list):      # algumas leituras vêm embrulhadas em uma lista de um item
        d = d['data'][0] if len(d['data']) == 1 else None
    if not isinstance(d, dict):
        raise Reprovado('a resposta da API não tem o formato esperado')
    return d
