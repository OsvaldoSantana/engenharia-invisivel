"""O que os vídeos publicados ensinam: liga a curva de retenção à cena que estava na tela.

    python -m ei.producao.aprendizado        # mede, grava dados/metricas.json e dados/APRENDIZADO.md

Com poucos vídeos o relatório mostra os números e diz que é cedo: nenhuma regra muda por causa de um vídeo só.
"""
import statistics
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from zoneinfo import ZoneInfo

from . import publicacao as P, youtube

MIN_VIDEOS = 5        # vídeos em cada lado de uma comparação antes de virar regra
MIN_VIEWS = 100       # abaixo disso a retenção é ruído
METRICAS = 'views,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained'
PACIFICO = ZoneInfo('America/Los_Angeles')      # o Analytics conta o dia no fuso da Califórnia


def _instante(s):
    return datetime.fromisoformat(s.replace('Z', '+00:00'))


def linha(r):
    nomes = [c['name'] for c in r.get('columnHeaders', [])]; rows = r.get('rows') or []
    return dict(zip(nomes, rows[0])) if rows else {}


def medir(tk, ficha, publicado, agora, get=youtube.get):
    """Totais nos primeiros 7 dias (ou até agora) e a curva de retenção."""
    ini = publicado.astimezone(PACIFICO).date(); fim = min(ini + timedelta(days=7), agora.astimezone(PACIFICO).date())
    base = {'ids': 'channel==MINE', 'startDate': str(ini), 'endDate': str(fim), 'filters': f"video=={ficha['video_id']}"}
    m = linha(get(youtube.ANALYTICS, {**base, 'metrics': METRICAS}, tk))
    m['completo'] = agora >= publicado + timedelta(days=10)       # D+7 mais o atraso do Analytics
    try:
        r = get(youtube.ANALYTICS, {**base, 'metrics': 'audienceWatchRatio', 'dimensions': 'elapsedVideoTimeRatio'}, tk)
        m['curva'] = sorted([float(a), float(b)] for a, b in (r.get('rows') or []))
    except HTTPError as e:
        m['curva'] = []; m['curva_erro'] = e.code
    return m


def na_curva(curva, x):
    """Interpola a fração do público no ponto x (0 a 1) do vídeo."""
    if x <= curva[0][0]:
        return curva[0][1]
    for (a, ya), (b, yb) in zip(curva, curva[1:]):
        if a <= x <= b:
            return ya + (yb - ya) * (x - a) / (b - a) if b > a else yb
    return curva[-1][1]


def perdas(ficha, curva):
    """Perda de público por segundo em cada cena, em pontos percentuais."""
    if len(curva) < 2:
        return []
    d = ficha['duracao_s']; out = []
    for i, c in enumerate(ficha['linha_do_tempo']):
        antes, depois = na_curva(curva, c['inicio'] / d), na_curva(curva, min(1, (c['inicio'] + c['dur']) / d))
        out.append({**c, 'cena': i, 'perda_pp_s': round(100 * (antes - depois) / c['dur'], 2)})
    return out


def comparar(videos):
    """Média da perda por vídeo para cada característica de cena, sem o gancho (cena 0 perde gente sempre)."""
    grupos = defaultdict(lambda: defaultdict(list))
    for v in videos:
        for c in v['perdas'][1:]:
            ritmo = 'cena de até 3 s' if c['dur'] <= 3 else 'cena de 3 a 5 s' if c['dur'] <= 5 else 'cena de mais de 5 s'
            for g in (f"visual: {c['tipo']}", 'com gíria' if c['giria'] else 'sem gíria', ritmo):
                grupos[g][v['id']].append(c['perda_pp_s'])
    return sorted(({'grupo': g, 'videos': len(p), 'perda_pp_s': round(statistics.mean(statistics.mean(x) for x in p.values()), 2)}
                   for g, p in grupos.items()), key=lambda x: x['perda_pp_s'])


def relatorio(videos, agora):
    L = [f'# O que os vídeos ensinam ({agora:%d/%m/%Y})', '', 'Gerado pelo workflow Aprender. Totais dos primeiros 7 dias.', '',
         '| Vídeo | Fórmula | Duração | Views | % assistida | Curtidas | Compart. | Inscritos |', '|---|---|---|---|---|---|---|---|']
    f = lambda v, k: '–' if v['metricas'].get(k) is None else f"{v['metricas'][k]:g}"
    for v in sorted(videos, key=lambda v: -(v['metricas'].get('views') or 0)):
        L.append(f"| {v['titulo']}{'' if v['metricas']['completo'] else ' (parcial)'} | {v['formula']} | {v['duracao_s']:.0f} s | {f(v, 'views')} | "
                 f"{f(v, 'averageViewPercentage')} | {f(v, 'likes')} | {f(v, 'shares')} | {f(v, 'subscribersGained')} |")
    uteis = [v for v in videos if v['perdas'] and (v['metricas'].get('views') or 0) >= MIN_VIEWS]
    L += ['', '## Onde o público saiu', '']
    if not uteis:
        L.append(f'Ainda sem curva utilizável (é preciso pelo menos {MIN_VIEWS} views num vídeo).')
    for v in uteis:
        L.append(f"**{v['titulo']}**"); L.append('')
        for c in sorted(v['perdas'], key=lambda c: -c['perda_pp_s'])[:3]:
            L.append(f"- cena {c['cena']} ({c['inicio']:.0f} s, {c['modo'] or c['tipo']}): −{c['perda_pp_s']} pontos por segundo. \"{c['fala']}\"")
        L.append('')
    L += ['', '## Comparações', '']
    firmes = [g for g in comparar(uteis) if g['videos'] >= MIN_VIDEOS]
    if not firmes:
        L.append(f'Cedo demais: {len(uteis)} vídeo(s) com curva; cada comparação precisa de {MIN_VIDEOS}. Nenhuma regra muda ainda.')
    else:
        L += ['Quanto menor a perda, melhor a cena segura o público. É correlação: confirme no próximo vídeo antes de fixar.', '',
              '| Característica | Vídeos | Perda (pontos/s) |', '|---|---|---|']
        L += [f"| {g['grupo']} | {g['videos']} | {g['perda_pp_s']} |" for g in firmes]
    return '\n'.join(L) + '\n'


def publico(video_id, abrir=None):
    """Conferência pública sem credencial, via oEmbed oficial: o vídeo existe e é do canal?

    Não traz Views nem retenção (isso é Analytics, com OAuth do titular) e não raspa página.
    Devolve {'titulo', 'autor', 'canal_url'} ou None se o YouTube não reconhecer o vídeo como público.
    """
    import json as _json
    import urllib.parse
    import urllib.request
    abrir = abrir or urllib.request.urlopen
    u = 'https://www.youtube.com/oembed?' + urllib.parse.urlencode(
        {'url': f'https://www.youtube.com/shorts/{video_id}', 'format': 'json'})
    try:
        with abrir(u, timeout=20) as r:
            d = _json.load(r)
    except Exception:
        return None
    return {'titulo': d.get('title'), 'autor': d.get('author_name'), 'canal_url': d.get('author_url')}


def estado(cfg=None, env=None):
    """Estado real do aprendizado, sem expor segredo: o que está ligado e o que falta do titular."""
    cfg = P.ler(P.CONFIG) if cfg is None else cfg
    return {'metricas_publicas': bool(cfg.get('metricas_publicas')),
            'credencial_yt_configurada': youtube.configurado(env),
            'publicacao_ligada': bool((cfg.get('publicacao') or {}).get('ligada'))}


def main():
    if not P.ler(P.CONFIG).get('metricas_publicas'):
        print('::notice::Métricas privadas: o repositório é público e o titular ainda não liberou a divulgação.'); return
    if not youtube.configurado():
        print('::notice::Aprendizado parado: faltam os segredos YT_*.'); return
    reg = P.ler(P.REGISTRO, {'canal_id': None, 'videos': {}}); agora = datetime.now(timezone.utc)
    no_ar = {i: e for i, e in reg['videos'].items() if e['estado'] == 'enviado' and _instante(e['publicar_em']) < agora - timedelta(days=1)}
    if not no_ar:
        print('::notice::Nenhum vídeo no ar há mais de um dia.'); return
    tk = youtube.token(); youtube.conferir_canal(tk, P.ler(P.CONFIG)['nome'], reg['canal_id'])
    destino = P.RAIZ / 'dados' / 'metricas.json'; antigas = P.ler(destino, {}); videos = []
    for i, e in sorted(no_ar.items()):
        ficha = P.ler(P.FICHAS / f'{i}.json')
        if not ficha:
            print(f'::warning::{i}: sem ficha de cenas; fora da análise.'); continue
        m = antigas.get(i)
        if not (m and m.get('completo')):
            m = antigas[i] = medir(tk, ficha, _instante(e['publicar_em']), agora)
        videos.append({**ficha, 'metricas': m, 'perdas': perdas(ficha, m['curva'])})
    P.gravar(destino, antigas)
    (P.RAIZ / 'dados' / 'APRENDIZADO.md').write_text(relatorio(videos, agora), encoding='utf-8')
    print(f'::notice::{len(videos)} vídeo(s) medidos.')


if __name__ == '__main__':
    main()
