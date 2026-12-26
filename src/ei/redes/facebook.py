"""Página do canal no Facebook (Graph API). Por enquanto só leitura: confere a Página e o estoque, não publica.

Token da Página só em GitHub Secrets (FB_PAGE_TOKEN), próprio deste canal. Nunca é impresso, nem a mensagem de erro da API.
"""
import argparse
import json
import os
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
CONFIG = RAIZ / 'config' / 'facebook.json'
MANIFESTO = RAIZ / 'dados' / 'estoque.json'
API = 'https://graph.facebook.com/v26.0'


class Reprovado(RuntimeError):
    """A Página não é a do canal ou não está pronta."""


def ler(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def get(caminho, campos, tk):
    req = urllib.request.Request(f'{API}/{caminho}?' + urllib.parse.urlencode({'fields': campos}),
                                 headers={'Authorization': f'Bearer {tk}'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            codigo = (json.load(e).get('error') or {}).get('code')
        except Exception:
            codigo = None
        raise Reprovado(f'a API recusou a leitura: HTTP {e.code}, código {codigo}') from None
    except (OSError, ValueError) as e:
        raise Reprovado(f'sem resposta válida da API ({type(e).__name__})') from None


def _norm(s):
    return ' '.join(unicodedata.normalize('NFC', s or '').casefold().split())


def conferir_pagina(tk, pagina, get=get):
    """Só leitura. Na 1ª vez confere pelo nome; depois, pelo ID registrado. Token pessoal ou de outra Página reprova."""
    if not (tk or '').strip():
        raise Reprovado('falta o segredo FB_PAGE_TOKEN')
    eu = get('me', 'id,name,category,is_published', tk)
    pid = str(eu.get('id') or '')
    if not pid.isdigit() or not eu.get('category'):
        raise Reprovado('o token não é de uma Página')
    certo = pid == str(pagina['id']) if pagina.get('id') else _norm(eu.get('name')) == _norm(pagina['nome'])
    if not certo:
        raise Reprovado('o token é de outra Página, não a do canal')
    if eu.get('is_published') is not True:
        raise Reprovado('a Página não está no ar')
    return pid


def aptos(cfg, manifesto):
    """{id: motivo ou None}. Só o limite de duração do Reel; aprovação e homologação são conferidas em outro lugar."""
    lo, hi = cfg['reels']['segundos']
    return {i: None if lo <= m['duracao_s'] <= hi else f"{m['duracao_s']:.1f} s, fora de {lo} a {hi} s"
            for i, m in sorted(manifesto.items())}


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument('acao', choices=['conferir', 'estoque'])
    a = p.parse_args(argv); cfg = ler(CONFIG)
    if a.acao == 'estoque':
        for i, motivo in aptos(cfg, ler(MANIFESTO)).items():
            print(f"{i}: {motivo or 'cabe na duração do Reel'}")
        return
    try:
        pid = conferir_pagina(os.environ.get('FB_PAGE_TOKEN'), cfg['pagina'])
    except Reprovado as e:
        print(f'::error title=Facebook reprovado::{e}. Nada foi publicado.')
        raise SystemExit(2)
    print(f'::notice::Página conferida: ID {pid}. Nada foi publicado.'
          + ('' if cfg['pagina'].get('id') else ' Registrar o ID em config/facebook.json.'))


if __name__ == '__main__':
    main()
