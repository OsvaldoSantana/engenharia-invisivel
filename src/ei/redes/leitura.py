"""Leitura das APIs da Meta: só GET, token só no cabeçalho, sem seguir redirecionamento, resposta conferida.

Nunca imprime token, URL, mensagem nem valor vindo da API: só o status HTTP e o código numérico do erro.
"""
import http.client
import json
import math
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


def numero(x, maximo=1e9):
    """int ou float finito e de tamanho razoável. bool, texto, NaN e inteiro gigante não servem."""
    return type(x) in (int, float) and -maximo <= x <= maximo


def ler_json(texto):
    """JSON estrito: UTF-8, sem NaN, sem infinito (nem '1e999'), sem chave repetida e sem meio caractere."""
    def nao(x):
        raise ValueError('número não finito')

    def real(x):
        v = float(x); return v if math.isfinite(v) else nao(x)

    def objeto(pares):
        d = dict(pares)
        if len(d) != len(pares):
            raise ValueError('chave repetida')
        return d
    if isinstance(texto, (bytes, bytearray)):
        texto = bytes(texto).decode('utf-8')
    d = json.loads(texto, parse_constant=nao, parse_float=real, object_pairs_hook=objeto)
    json.dumps(d, ensure_ascii=False).encode('utf-8')      # '\\ud800' solto falha aqui
    return d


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
            corpo = r.read(MAXIMO + 1) if r.status == 200 else None
    except urllib.error.HTTPError as e:
        raise Reprovado('a API tentou redirecionar; nada foi enviado ao outro endereço' if 300 <= e.code < 400
                        else f'a API recusou a leitura: HTTP {e.code}, código {_codigo(e)}') from None
    except (OSError, ValueError, http.client.HTTPException) as e:      # o texto destes erros pode trazer o que o servidor mandou
        raise Reprovado(f'sem resposta da API ({type(e).__name__})') from None
    try:
        d = ler_json(corpo) if corpo is not None and len(corpo) <= MAXIMO else None
    except (ValueError, RecursionError):
        d = None
    if isinstance(d, dict) and isinstance(d.get('data'), list):      # algumas leituras vêm embrulhadas em uma lista de um item
        d = d['data'][0] if len(d['data']) == 1 else None
    if not isinstance(d, dict):
        raise Reprovado('a resposta da API não tem o formato esperado')
    return d
