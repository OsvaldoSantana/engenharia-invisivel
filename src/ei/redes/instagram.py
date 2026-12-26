"""Instagram do canal (API do Instagram com Login do Instagram). Por enquanto só leitura: confere a conta, não publica.

Token só em GitHub Secrets (IG_TOKEN), próprio deste canal. Nunca é impresso, nem a mensagem de erro da API.
O perfil, o ID e as legendas ficam em config/redes.json.
"""
import argparse
import hashlib
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
CONFIG = RAIZ / 'config' / 'redes.json'
API = 'https://graph.instagram.com/v26.0'
PROFISSIONAL = {'BUSINESS', 'MEDIA_CREATOR'}
LIMITE = {'instagram': (2200, 30)}   # caracteres e hashtags, da referência IG User Media


class Reprovado(RuntimeError):
    """A conta, a permissão ou a legenda não é a esperada."""


def configuracao(p=CONFIG):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def get(caminho, campos, tk):
    url = f'{API}/{caminho}?' + urllib.parse.urlencode({'fields': campos, 'access_token': tk})
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        try:
            codigo = (json.load(e).get('error') or {}).get('code')
        except Exception:
            codigo = None
        raise Reprovado(f'a API recusou {caminho.split("/")[-1]}: HTTP {e.code}, código {codigo}') from None
    except (OSError, ValueError) as e:
        raise Reprovado(f'sem resposta válida da API ({type(e).__name__})') from None
    lista = d.get('data')
    return (lista[0] if lista else {}) if isinstance(lista, list) else d


def conferir_conta(tk, rede, get=get):
    """Só leitura. Exige o @ do canal, conta profissional, cota visível e, depois de registrado, o mesmo ID."""
    if not (tk or '').strip():
        raise Reprovado('falta o segredo IG_TOKEN')
    eu = get('me', 'user_id,username,account_type', tk)
    uid = str(eu.get('user_id') or '')
    if eu.get('username') != rede['usuario']:
        raise Reprovado('o token é de outra conta, não a do canal')
    if not uid.isdigit():
        raise Reprovado('a API não devolveu o ID da conta')
    if rede.get('id') and uid != str(rede['id']):
        raise Reprovado('o ID da conta não é o registrado')
    if str(eu.get('account_type') or '').upper() not in PROFISSIONAL:
        raise Reprovado('a conta não é profissional')
    cota = get(f'{uid}/content_publishing_limit', 'config,quota_usage', tk)
    if not (cota.get('config') or {}).get('quota_total') or cota.get('quota_usage') is None:
        raise Reprovado('a cota não veio; conferir a permissão de publicar')
    return uid


def legenda(cfg, i, rede, roteiros=RAIZ / 'roteiros'):
    """Legenda pronta, só se o roteiro ainda for a versão para a qual ela foi escrita."""
    if i not in cfg['legendas']:
        raise Reprovado('sem legenda')
    item = cfg['legendas'][i]
    p = Path(roteiros) / f'{i}.json'
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != item['roteiro_sha256']:
        raise Reprovado('o roteiro não é a versão revisada; conferir o texto e o hash em config/redes.json')
    d = item[rede]
    texto = f"{d['texto']}\n\n{cfg['rodape']}\n\n" + ' '.join('#' + t for t in d['tags'])
    car, tags = LIMITE.get(rede, (2200, 30))
    if len(texto) > car or len(d['tags']) > tags:
        raise Reprovado('legenda acima do limite')
    return texto


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument('acao', choices=['conferir', 'legendas'])
    a = p.parse_args(argv); cfg = configuracao()
    if a.acao == 'legendas':
        for i in cfg['legendas']:
            for rede in ('instagram', 'tiktok'):
                try:
                    legenda(cfg, i, rede); print(f'{i} {rede}: pronta')
                except Reprovado as e:
                    print(f'{i} {rede}: {e}')
        return
    try:
        uid = conferir_conta(os.environ.get('IG_TOKEN'), cfg['instagram'])
    except Reprovado as e:
        print(f'::error title=Instagram reprovado::{e}. Nada foi publicado.')
        raise SystemExit(2)
    print(f"::notice::Conta conferida: @{cfg['instagram']['usuario']}, ID {uid}, profissional, com cota. Nada foi publicado."
          + ('' if cfg['instagram'].get('id') else ' Registrar o ID em config/redes.json.'))


if __name__ == '__main__':
    main()
