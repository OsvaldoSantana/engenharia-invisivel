"""Página do canal no Facebook (Graph API). Por enquanto só leitura: confere a Página e o estoque, não publica.

Token da Página só em GitHub Secrets (FB_PAGE_TOKEN), próprio deste canal. Nunca é impresso, nem a mensagem de erro da API.
"""
import argparse
import math
import os
import re
import unicodedata
import urllib.parse
from pathlib import Path

from .leitura import Reprovado, ler_json
from .leitura import get as _get

RAIZ = Path(__file__).resolve().parents[3]
CONFIG = RAIZ / 'config' / 'facebook.json'
MANIFESTO = RAIZ / 'dados' / 'estoque.json'
API = 'https://graph.facebook.com/v26.0'


def ler(p):
    return ler_json(Path(p).read_text(encoding='utf-8'))


def get(caminho, campos, tk):
    return _get(API, caminho, campos, tk)


def _norm(s):
    return ' '.join(unicodedata.normalize('NFC', s or '').casefold().split())


def _endereco(u):
    """'https://www.facebook.com/Nome/' -> 'nome'. None se não for endereço de Página no facebook.com."""
    try:
        x = urllib.parse.urlsplit(u) if isinstance(u, str) else None
    except ValueError:
        x = None
    if x is None or x.scheme != 'https' or x.netloc.lower() not in ('facebook.com', 'www.facebook.com') or x.fragment:
        return None
    if x.path == '/profile.php':
        m = re.fullmatch(r'id=([0-9]+)', x.query); return m[1] if m else None
    m = re.fullmatch(r'/([A-Za-z0-9.]+)/?', x.path)
    return m[1].lower() if m and not x.query else None


def conferir_registro(pagina):
    """Nome de Página se repete. A identidade é o ID e o endereço, lidos na própria Página por quem a administra."""
    c = pagina.get('confirmado')
    if not isinstance(pagina.get('id'), str) or not re.fullmatch(r'[1-9][0-9]{4,24}', pagina['id']) or not _endereco(pagina.get('url')):
        raise Reprovado('falta registrar o ID e o endereço da Página em config/facebook.json; o nome sozinho não identifica')
    if not isinstance(c, dict) or not all(isinstance(c.get(k), str) and c[k].strip() for k in ('por', 'em', 'evidencia')):
        raise Reprovado('falta dizer quem confirmou o ID e o endereço, quando e com qual evidência')


def conferir_pagina(tk, pagina, get=get):
    """Só leitura. Exige ID, endereço e nome registrados. Token pessoal, de outra Página ou de Página fora do ar reprova."""
    if not (tk or '').strip():
        raise Reprovado('falta o segredo FB_PAGE_TOKEN')
    conferir_registro(pagina)
    eu = get('me', 'id,name,category,is_published,link', tk)
    if not isinstance(eu.get('category'), str) or not eu['category'].strip() or not isinstance(eu.get('id'), str):
        raise Reprovado('o token não é de uma Página')
    if eu['id'] != pagina['id']:
        raise Reprovado('o token é de outra Página, não a do canal')
    if _endereco(eu.get('link')) not in (_endereco(pagina['url']), pagina['id']):
        raise Reprovado('o endereço da Página não é o registrado')
    if not isinstance(eu.get('name'), str) or _norm(eu['name']) != _norm(pagina['nome']):
        raise Reprovado('o nome da Página mudou; conferir antes de seguir')
    if eu.get('is_published') is not True:
        raise Reprovado('a Página não está no ar')
    return eu['id']


def _numero(x):
    return type(x) in (int, float) and math.isfinite(x)


def aptos(cfg, manifesto):
    """{id: motivo ou None}. Só o limite de duração do Reel; aprovação e homologação são conferidas em outro lugar."""
    reels = cfg.get('reels') if isinstance(cfg, dict) else None; lim = reels.get('segundos') if isinstance(reels, dict) else None
    if not isinstance(lim, list) or len(lim) != 2 or not all(map(_numero, lim)) or not 3 <= lim[0] < lim[1] <= 90:
        raise Reprovado('limite de duração inválido em config/facebook.json; a API aceita de 3 a 90 s')
    if not isinstance(manifesto, dict):
        raise Reprovado('manifesto do estoque inválido')
    out = {}
    for i, m in sorted(manifesto.items()):
        s = m.get('duracao_s') if isinstance(m, dict) else None
        out[i] = 'duração ausente ou inválida' if not _numero(s) or s <= 0 else None if lim[0] <= s <= lim[1] else f'{s:.2f} s, fora de {lim[0]} a {lim[1]} s'
    return out


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument('acao', choices=['conferir', 'estoque'])
    a = p.parse_args(argv); cfg = ler(CONFIG)
    try:
        if a.acao == 'estoque':
            for i, motivo in aptos(cfg, ler(MANIFESTO)).items():
                print(f"{i}: {motivo or 'cabe na duração do Reel'}")
            return
        pid = conferir_pagina(os.environ.get('FB_PAGE_TOKEN'), cfg['pagina'])
    except Reprovado as e:
        print(f'::error title=Facebook reprovado::{e}. Nada foi publicado.')
        raise SystemExit(2)
    print(f'::notice::Página conferida: ID {pid}, endereço e nome iguais ao registro. Nada foi publicado.')


if __name__ == '__main__':
    main()
