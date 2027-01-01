"""Instagram do canal (API do Instagram com Login do Instagram). Por enquanto só leitura: confere a conta, não publica.

Token só em GitHub Secrets (IG_TOKEN), próprio deste canal. Nunca é impresso, nem a mensagem de erro da API.
O perfil, o ID e as legendas ficam em config/redes.json.
"""
import argparse
import hashlib
import os
import re
from pathlib import Path

from .leitura import Reprovado, inteiro, ler_json
from .leitura import get as _get

RAIZ = Path(__file__).resolve().parents[3]
CONFIG = RAIZ / 'config' / 'redes.json'
API = 'https://graph.instagram.com/v26.0'
PROFISSIONAL = {'BUSINESS', 'MEDIA_CREATOR'}
JANELA = 86400      # segundos; a referência da Meta fixa a cota em 24 h. O total muda (50 ou 100, conforme a página): vale o que a API diz
# arquivo no Commons -> o que a legenda precisa trazer: autor, licença com versão, endereço da licença e origem
CREDITOS = {
    'File:Ciclistas desfrutam da nova Ciclovia Tim Maia (17 January 2016).jpg': ('Tomaz Silva/Agência Brasil', 'CC BY 3.0 BR', 'https://creativecommons.org/licenses/by/3.0/br/', 'https://commons.wikimedia.org/wiki/File:CicloviaTimMaia.jpg'),
    'File:Desabamento-ciclovia-tim-maia-2016-04-21.jpg': ('Fernando Frazão/Agência Brasil', 'CC BY 2.0', 'https://creativecommons.org/licenses/by/2.0/', 'https://commons.wikimedia.org/wiki/File:Desabamento-ciclovia-tim-maia-2016-04-21.jpg')}
LIMITE = {'instagram': (2200, 30)}   # caracteres e hashtags, da referência IG User Media


def configuracao(p=CONFIG):
    return ler_json(Path(p).read_text(encoding='utf-8'))


def get(caminho, campos, tk):
    return _get(API, caminho, campos, tk)


def conferir_conta(tk, rede, get=get):
    """Só leitura. Exige o @ do canal, conta profissional, cota visível e, depois de registrado, o mesmo ID."""
    if not (tk or '').strip():
        raise Reprovado('falta o segredo IG_TOKEN')
    eu = get('me', 'user_id,username,account_type', tk)
    uid = eu.get('user_id'); uid = str(uid) if inteiro(uid) else uid
    if eu.get('username') != rede['usuario']:
        raise Reprovado('o token é de outra conta, não a do canal')
    if not isinstance(uid, str) or not re.fullmatch(r'[1-9][0-9]{0,24}', uid):
        raise Reprovado('a API não devolveu o ID da conta')
    if rede.get('id') and uid != str(rede['id']):
        raise Reprovado('o ID da conta não é o registrado')
    if not isinstance(eu.get('account_type'), str) or eu['account_type'].upper() not in PROFISSIONAL:
        raise Reprovado('a conta não é profissional')
    cota = get(f'{uid}/content_publishing_limit', 'config,quota_usage', tk)
    c = cota.get('config') if isinstance(cota.get('config'), dict) else {}; total, janela, uso = c.get('quota_total'), c.get('quota_duration'), cota.get('quota_usage')
    if not (inteiro(total) and inteiro(janela) and inteiro(uso) and 0 < total <= 1000 and janela == JANELA and 0 <= uso <= total):
        raise Reprovado('a cota não veio ou não faz sentido; conferir a permissão de publicar')
    return uid, total - uso      # leitura válida; restante 0 quer dizer "certo, mas hoje não cabe mais"


def creditos_faltando(r, texto):
    """CC BY pede autor, origem, licença com versão e aviso de alteração. Confere na legenda cada foto usada no roteiro."""
    fotos = {c['visual']['arquivo'] for c in r['cenas'] if c['visual'].get('tipo') == 'foto'}
    if not fotos:
        return []
    faltas = [t for t, ok in (('aviso de recorte', re.search(r'recortad', texto, re.I)), ('aviso de marcação', not any(c['visual'].get('marca') for c in r['cenas']) or re.search(r'marcaç', texto, re.I))) if not ok]
    for f in sorted(fotos):
        k = CREDITOS.get(f)
        if not k or not all(x in texto for x in k):
            faltas.append('crédito de ' + (k[0] if k else 'foto sem registro'))
    return faltas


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
    faltas = creditos_faltando(ler_json(p.read_text(encoding='utf-8')), texto)
    if faltas:
        raise Reprovado('falta na legenda: ' + ', '.join(faltas))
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
        uid, resta = conferir_conta(os.environ.get('IG_TOKEN'), cfg['instagram'])
    except Reprovado as e:
        print(f'::error title=Instagram reprovado::{e}. Nada foi publicado.')
        raise SystemExit(2)
    print(f"::notice::Conta conferida: @{cfg['instagram']['usuario']}, ID {uid}, profissional, cota lida. Nada foi publicado."
          + ('' if resta else ' A cota de hoje acabou: a leitura vale, o envio não caberia.')
          + ('' if cfg['instagram'].get('id') else ' Registrar o ID em config/redes.json.'))


if __name__ == '__main__':
    main()
