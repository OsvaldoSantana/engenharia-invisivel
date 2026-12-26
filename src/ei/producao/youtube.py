"""YouTube (Data API v3 e Analytics) com o refresh token do canal. Adaptado da Tronqueira, onde já publica.

Credencial só em GitHub Secrets, num segredo único (YT_OAUTH, JSON com as três partes): entra inteira ou não entra.
Os três segredos separados (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN) só valem se YT_OAUTH não existir.
"""
import hashlib
import json
import os
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TOKEN_URL = 'https://oauth2.googleapis.com/token'
API = 'https://www.googleapis.com/youtube/v3'
UPLOAD = 'https://www.googleapis.com/upload/youtube/v3'
ANALYTICS = 'https://youtubeanalytics.googleapis.com/v2/reports'
CHAVES = ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN')
PEDACO = 8 * 1024 * 1024


class CanalErrado(RuntimeError):
    """A conta autenticada não é a do canal esperado."""


class EnvioRecusado(RuntimeError):
    """O YouTube recusou antes de receber qualquer byte: é certo que não há vídeo no canal."""


def _credencial(env=None):
    """(cliente, segredo, renovação) ou None. YT_OAUTH presente e inválido não cai para os três antigos."""
    env = os.environ if env is None else env
    if (env.get('YT_OAUTH') or '').strip():
        try:
            d = json.loads(env['YT_OAUTH'].strip().lstrip('\ufeff')); partes = [d.get(k) for k in CHAVES]
        except (ValueError, AttributeError):
            return None
    else:
        partes = [env.get(k) for k in CHAVES]
    return [p.strip() for p in partes] if all(isinstance(p, str) and p.strip() for p in partes) else None


def configurado(env=None):
    return _credencial(env) is not None


def token():
    cid, segredo, renovacao = _credencial()
    corpo = urllib.parse.urlencode({'client_id': cid, 'client_secret': segredo, 'refresh_token': renovacao,
                                    'grant_type': 'refresh_token'}).encode()
    with urllib.request.urlopen(urllib.request.Request(TOKEN_URL, data=corpo), timeout=30) as r:
        return json.load(r)['access_token']


def get(url, params, tk):
    req = urllib.request.Request(url + '?' + urllib.parse.urlencode(params), headers={'Authorization': f'Bearer {tk}'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def _norm(s):
    s = unicodedata.normalize('NFD', (s or '').casefold())
    return ' '.join(''.join(c for c in s if unicodedata.category(c) != 'Mn').split())


def conferir_canal(tk, nome, canal_id=None, get=get):
    """Devolve o canal autenticado. Na 1ª vez confere pelo nome; depois, pelo ID guardado no registro."""
    itens = get(f'{API}/channels', {'part': 'id,snippet,contentDetails', 'mine': 'true'}, tk).get('items') or []
    if len(itens) != 1:
        raise CanalErrado(f'esperado 1 canal autenticado, veio {len(itens)}')
    c = itens[0]
    certo = c['id'] == canal_id if canal_id else _norm(c['snippet']['title']) == _norm(nome)
    if not certo:
        raise CanalErrado('o token é de outro canal, não o do registro; nada foi enviado')
    return c


def videos_do_canal(tk, canal, conhecidos=(), get=get):
    """Vídeos do canal, agendados inclusive. A lista de envios às vezes omite vídeo (visto na Tronqueira em
    20/12/2026), então os IDs que já estão no registro são lidos direto."""
    lista = canal['contentDetails']['relatedPlaylists']['uploads']
    ids, pagina = [], None
    while True:
        p = {'part': 'contentDetails', 'playlistId': lista, 'maxResults': 50}
        if pagina:
            p['pageToken'] = pagina
        try:
            r = get(f'{API}/playlistItems', p, tk)
        except urllib.error.HTTPError as e:
            if e.code == 404:          # canal novo: a lista de envios só existe depois do 1º vídeo
                break
            raise
        ids += [i['contentDetails']['videoId'] for i in r.get('items', [])]
        pagina = r.get('nextPageToken')
        if not pagina:
            break
    ids = list(dict.fromkeys(ids + [c for c in conhecidos if c]))
    videos = []
    for k in range(0, len(ids), 50):
        videos += get(f'{API}/videos', {'part': 'snippet,status', 'id': ','.join(ids[k:k + 50])}, tk).get('items', [])
    return videos


def enviar_video(tk, arquivo, corpo, http=None, sha256=None):
    """Envio retomável em pedaços de 8 MB. Devolve o ID do vídeo. Com sha256, os bytes enviados são os conferidos."""
    import requests
    http = http or requests
    conteudo = Path(arquivo).read_bytes(); total = len(conteudo)
    if sha256 and hashlib.sha256(conteudo).hexdigest() != sha256:
        raise EnvioRecusado('o MP4 mudou depois da conferência; nada foi enviado')
    aut = {'Authorization': f'Bearer {tk}'}
    r = http.post(f'{UPLOAD}/videos', params={'uploadType': 'resumable', 'part': 'snippet,status'},
                  headers={**aut, 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4',
                           'X-Upload-Content-Length': str(total)}, data=json.dumps(corpo), timeout=60)
    if r.status_code >= 400:
        raise EnvioRecusado(f'YouTube recusou o envio (HTTP {r.status_code})')
    sessao = r.headers['Location']; inicio = 0
    while True:
        dados = conteudo[inicio:inicio + PEDACO]
        r = http.put(sessao, data=dados, timeout=300,
                     headers={**aut, 'Content-Range': f'bytes {inicio}-{inicio + len(dados) - 1}/{total}'})
        if r.status_code in (200, 201):
            return r.json()['id']
        if r.status_code != 308:
            raise RuntimeError(f'envio interrompido ({r.status_code}): resultado incerto')
        faixa = r.headers.get('Range')
        inicio = int(faixa.split('-')[1]) + 1 if faixa else 0
