"""Fotos reais com licença livre, só do Wikimedia Commons.

Regra (ADR de fotos reais): só entram fotos em domínio público, CC0 ou CC BY (qualquer versão).
Ficam de fora CC BY-SA (o compartilhamento pela mesma licença alcançaria o vídeo), NC (o canal é
comercial), ND (vamos recortar e animar) e tudo sem licença clara. A licença é conferida de novo
na hora do render: se mudou ou sumiu, o render falha em vez de publicar foto sem direito.

Uso:
  python scripts/fotos_commons.py sondar "Category:Ciclovia Tim Maia" --saida saida/fotos
  python scripts/fotos_commons.py roteiro roteiros/ei-003-ciclovia-tim-maia.json --saida saida/fotos
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = 'https://commons.wikimedia.org/w/api.php'
UA = 'EngenhariaInvisivel/0.1 (https://github.com/OsvaldoSantana/engenharia-invisivel)'
LARGURA = 1600


class LicencaRecusada(Exception):
    pass


def licenca_livre(codigo: str) -> bool:
    """Aceita pd, cc0 e cc-by-<versão>[-<jurisdição>]; recusa sa, nc, nd e o resto."""
    c = (codigo or '').strip().lower()
    if c in {'pd', 'cc0', 'cc-zero', 'public domain'} or c.startswith('pd-'):
        return True
    if not c.startswith('cc-by'):
        return False
    return not re.search(r'(^|-)(sa|nc|nd)(-|$)', c)


def _limpa_html(s: str) -> str:
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s or '')).strip()


def _get(params: dict) -> dict:
    url = API + '?' + urllib.parse.urlencode({**params, 'format': 'json', 'formatversion': 2})
    for tentativa in range(4):
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            if tentativa == 3:
                raise
            time.sleep(2 * (tentativa + 1))
    return {}


def ficha(info: dict) -> dict:
    m = info.get('extmetadata', {})
    v = lambda k: _limpa_html(m.get(k, {}).get('value', ''))  # noqa: E731
    return {
        'licenca': v('License') or v('LicenseShortName'),
        'licenca_nome': v('LicenseShortName'),
        'autor': v('Artist'),
        'credito': v('Credit'),
        'descricao': v('ImageDescription')[:400],
        'data': v('DateTimeOriginal'),
        'url': info.get('thumburl') or info.get('url'),
        'pagina': info.get('descriptionurl'),
    }


def fichas(titulos: list[str]) -> dict[str, dict]:
    out = {}
    for i in range(0, len(titulos), 20):
        d = _get({'action': 'query', 'titles': '|'.join(titulos[i:i + 20]), 'prop': 'imageinfo',
                  'iiprop': 'url|extmetadata', 'iiurlwidth': LARGURA})
        for p in d.get('query', {}).get('pages', []):
            if p.get('imageinfo'):
                out[p['title']] = ficha(p['imageinfo'][0])
    return out


def membros(categoria: str) -> list[str]:
    d = _get({'action': 'query', 'list': 'categorymembers', 'cmtitle': categoria,
              'cmtype': 'file', 'cmlimit': 200})
    return [m['title'] for m in d.get('query', {}).get('categorymembers', [])]


def baixar(url: str, destino: Path) -> None:
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        destino.write_bytes(r.read())


def nome_local(titulo: str) -> str:
    base = re.sub(r'[^A-Za-z0-9._-]+', '_', titulo.split(':', 1)[-1])
    return base if base.lower().endswith(('.jpg', '.jpeg', '.png')) else base + '.jpg'


def sondar(categoria: str, saida: Path) -> list[dict]:
    saida.mkdir(parents=True, exist_ok=True)
    cat = []
    for titulo, f in fichas(membros(categoria)).items():
        f = {'arquivo': titulo, **f, 'livre': licenca_livre(f['licenca'])}
        if f['livre'] and f['url']:
            baixar(f['url'], saida / nome_local(titulo))
            time.sleep(.5)
        cat.append(f)
    (saida / 'catalogo.json').write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding='utf-8')
    return cat


def para_roteiro(roteiro: Path, saida: Path) -> dict[str, dict]:
    """Baixa as fotos que o roteiro pede, conferindo a licença de novo. Falha fechado."""
    r = json.loads(roteiro.read_text(encoding='utf-8'))
    pedidas = sorted({c['visual']['arquivo'] for c in r['cenas'] if c['visual'].get('tipo') == 'foto'})
    if not pedidas:
        return {}
    saida.mkdir(parents=True, exist_ok=True)
    fs = fichas(pedidas)
    for t in pedidas:
        f = fs.get(t)
        if not f or not licenca_livre(f['licenca']):
            raise LicencaRecusada(f'{t}: licença {f and f["licenca"]!r} fora da lista livre')
        baixar(f['url'], saida / nome_local(t))
        f['local'] = nome_local(t)
        time.sleep(.5)
    (saida / 'creditos.json').write_text(json.dumps(fs, ensure_ascii=False, indent=2), encoding='utf-8')
    return fs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('modo', choices=['sondar', 'roteiro'])
    ap.add_argument('alvo')
    ap.add_argument('--saida', default='saida/fotos')
    a = ap.parse_args(argv)
    if a.modo == 'sondar':
        cat = sondar(a.alvo, Path(a.saida))
        for f in cat:
            print(('LIVRE ' if f['livre'] else 'fora  ') + f"{f['licenca']:<18} {f['arquivo']}")
    else:
        for t, f in para_roteiro(Path(a.alvo), Path(a.saida)).items():
            print(f"ok {f['licenca']:<18} {t}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
