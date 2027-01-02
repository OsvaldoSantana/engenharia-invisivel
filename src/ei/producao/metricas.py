"""Fase 1 — Medir: coleta de Insights do Instagram e painel mínimo por taxas.
Fase 2 — Testar: seção "Experimentos" do painel, agrupando por experimento/variante.

    PYTHONPATH=src python -m ei.producao.metricas            # coleta, grava registro e painel
    PYTHONPATH=src python -m ei.producao.metricas --painel   # só regenera dados/PAINEL.md do registro

A coleta roda onde o conector do Instagram existe (máquina do operador/Muse), chamando
/opt/hatch/bin/instagram-cli insights-media por Reel registrado em dados/publicacoes.json
(plataformas.<episódio>.instagram.id). Cada coleta grava uma observação datada em
`observacoes`; métrica ausente ou com `status` no lugar do valor entra como None — nunca zero
inventado. views_d1/views_d7 só são preenchidos pela primeira observação com idade >= 24h/168h
(a coleta diária faz isso cair perto da janela; a idade real fica registrada na observação).
429 do Instagram para a coleta inteira na hora, sem nova tentativa na mesma rodada.

Experimentos (docs/FASE2_EXPERIMENTOS.md): o protocolo vive em dados/experimentos.json e o
painel agrupa os posts etiquetados em plataformas.<episódio>.instagram com
{"experimento": "E4", "variante": "F5"} ou, para dois experimentos ortogonais em paralelo,
{"experimentos": [{"experimento": ..., "variante": ...}, ...]}. Sem post etiquetado, cada
experimento aparece como "aguardando amostra (0/N)"; taxa sem dado é "–", nunca zero.
"""
import json
import re
import subprocess
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from . import abertura, publicacao as P

CONTA_INSTAGRAM = '17841445055045296'   # @engenhariainvisivelraiox
CLI = '/opt/hatch/bin/instagram-cli'
FUSO = ZoneInfo('America/Sao_Paulo')
# id da métrica no Insights -> campo da observação. Só métricas oficiais entram.
CAMPOS = {'views': 'views', 'viewers': 'viewers', 'likes': 'likes', 'comments': 'comments',
          'shares': 'shares', 'saves': 'saves', 'reposts': 'reposts', 'follows': 'follows',
          'total_interactions': 'content_interactions', 'profile_activity': 'profile_activity',
          'avg_watch_time': 'average_watch_time_s', 'skip_rate': 'reels_skip_rate_pct'}


class ColetaParada(RuntimeError):
    """429 ou falha do CLI: a coleta para; o que já foi lido nesta rodada é reportado, não repetido."""


def _numero(v):
    """'32s' -> 32, '21.4%' -> 21.4, 1501 -> 1501, 'No data yet.' -> None."""
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        m = re.fullmatch(r'([\d.,]+)\s*(s|%)?', v.strip())
        if m:
            return float(m.group(1).replace(',', '.'))
    return None


def observacao(resposta, agora):
    """Extrai os fatos de uma resposta de insights-media. Sem inventar: ausente/status vira None."""
    obs = {'em': agora.astimezone(FUSO).isoformat(timespec='seconds'),
           'fonte': 'instagram-cli insights-media', **{c: None for c in CAMPOS.values()}}
    for m in resposta.get('metrics') or []:
        campo = CAMPOS.get(m.get('id'))
        if campo and m.get('official_name', True):
            obs[campo] = _numero(m.get('value')) if 'value' in m else None
    midia = resposta.get('media') or {}
    if midia.get('published_at'):
        obs['publicado_em'] = datetime.fromisoformat(midia['published_at']).astimezone(FUSO).isoformat(timespec='seconds')
    if midia.get('duration'):
        d = re.fullmatch(r'(?:(\d+)m\s*)?(\d+)s', midia['duration'].strip())
        if d:
            obs['duracao_s'] = int(d.group(1) or 0) * 60 + int(d.group(2))
    return obs


def aplicar(reg, episodio, obs):
    """Grava a observação no registro (em memória) e fecha D+1/D+7 quando a janela já passou."""
    entrada = reg['plataformas'][episodio]['instagram']
    if obs.get('publicado_em') and 'T' not in str(entrada.get('publicado_em', '')):
        entrada['publicado_em'] = obs['publicado_em']     # hora exata substitui a data solta do backfill
    publicado = datetime.fromisoformat(entrada['publicado_em']) if 'T' in str(entrada.get('publicado_em', '')) else None
    idade_h = None
    if publicado:
        idade_h = round((datetime.fromisoformat(obs['em']) - publicado).total_seconds() / 3600, 1)
        obs['idade_h'] = idade_h
    entrada.setdefault('observacoes', []).append(obs)
    if idade_h is not None and obs.get('views') is not None:
        for campo, horas in (('views_d1', 24), ('views_d7', 168)):
            if entrada.get(campo) is None and idade_h >= horas:
                entrada[campo] = obs['views']
                entrada[f'{campo}_em'] = obs['em']
    return entrada


def ler_insights(media_id, executar=subprocess.run):
    r = executar([CLI, 'insights-media', '--account-id', CONTA_INSTAGRAM, '--media-id', str(media_id)],
                 capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or '429' in (r.stderr or '') or 'Too Many Requests' in (r.stdout or ''):
        raise ColetaParada(f'insights-media {media_id}: código {r.returncode}; coleta parada sem repetir')
    return json.loads(r.stdout)


def coletar(reg, agora=None, ler=ler_insights):
    """Uma observação por Reel registrado. Devolve {episódio: observação}; para no primeiro erro."""
    agora = agora or datetime.now(timezone.utc)
    feitas = {}
    for episodio, plataformas in sorted((reg.get('plataformas') or {}).items()):
        ig = (plataformas or {}).get('instagram') or {}
        if not ig.get('id'):
            continue
        obs = observacao(ler(ig['id']), agora)
        aplicar(reg, episodio, obs)
        feitas[episodio] = obs
    return feitas


def _taxa(obs, campo):
    v, views = obs.get(campo), obs.get('views')
    return None if v is None or not views else round(1000 * v / views, 1)


def _fmt(v, sufixo=''):
    return '–' if v is None else f'{v:g}{sufixo}' if isinstance(v, (int, float)) else str(v)


def ler_experimentos():
    """Registro da Fase 2 (dados/experimentos.json); arquivo ausente = nenhum experimento."""
    d = P.ler(P.RAIZ / 'dados' / 'experimentos.json', {'experimentos': []})
    return d.get('experimentos') or []


def _etiquetas(ig):
    """[(experimento, variante)] de um post registrado; aceita etiqueta única ou lista."""
    brutas = ig.get('experimentos') or []
    if ig.get('experimento'):
        brutas = [{'experimento': ig.get('experimento'), 'variante': ig.get('variante')}, *brutas]
    return [(str(e['experimento']), str(e.get('variante') or '–'))
            for e in brutas if isinstance(e, dict) and e.get('experimento')]


def _mediana(valores):
    v = sorted(x for x in valores if x is not None)
    if not v:
        return None
    meio = len(v) // 2
    return v[meio] if len(v) % 2 else round((v[meio - 1] + v[meio]) / 2, 1)


def _taxa_soma(obs, campos):
    """(shares+saves)/1.000 Views de um post; qualquer parcela ausente = None, não zero."""
    if not obs or not obs.get('views') or any(obs.get(c) is None for c in campos):
        return None
    return round(1000 * sum(obs[c] for c in campos) / obs['views'], 1)


def secao_experimentos(reg, experimentos):
    """Agrupa os posts etiquetados por experimento/variante; sem amostra, diz quanto falta.

    Taxas são a mediana por post (um post que estoura não decide sozinho) e Views somadas
    são só contexto de tamanho. Variante com amostra_minima null (base/controle/observação)
    aparece na tabela, mas não conta para fechar a amostra do experimento.
    """
    por_exp = {}
    for episodio, plataformas in sorted((reg.get('plataformas') or {}).items()):
        ig = (plataformas or {}).get('instagram') or {}
        obs = (ig.get('observacoes') or [None])[-1]
        for exp_id, variante in _etiquetas(ig):
            por_exp.setdefault(exp_id, {}).setdefault(variante, []).append((episodio, obs))
    L = ['## Experimentos', '',
         'Protocolo e critério pré-escrito em `docs/FASE2_EXPERIMENTOS.md`; registro em '
         '`dados/experimentos.json`. Taxas = mediana por post; decisão só com a amostra mínima '
         'completa e D+7 do último post. Abaixo disso, nada conclui.', '']
    conhecidos = set()
    for exp in experimentos or []:
        exp_id, meta = exp.get('id'), exp.get('amostra_minima')
        conhecidos.add(exp_id)
        variantes = {v.get('id'): v for v in exp.get('variantes') or []}
        grupos = por_exp.get(exp_id) or {}
        contam = sum(len(posts) for var, posts in grupos.items()
                     if (variantes.get(var) or {}).get('amostra_minima') is not None)
        cabeca = f"### {exp_id} — {exp.get('nome', '')} ({exp.get('status', '–')})"
        if not grupos:
            L += [cabeca, '',
                  f"aguardando amostra (0/{_fmt(meta)}) · métrica primária: {exp.get('metrica_primaria', '–')}", '']
            continue
        if meta is not None and contam >= meta:
            estado = (f'amostra mínima atingida ({contam}/{meta}) — decisão só após o D+7 do último '
                      'post, pelo critério pré-escrito')
        else:
            estado = f'amostra parcial ({contam}/{_fmt(meta)}) — não concluir'
        L += [cabeca, '', f"{estado} · métrica primária: {exp.get('metrica_primaria', '–')}", '',
              '| Variante | Posts | Views (soma) | Share+Save/1k | Follows/1k | Comments/1k | Skip mediano | Watch mediano |',
              '|---|---|---|---|---|---|---|---|']
        ordem = [v for v in variantes if v in grupos] + sorted(v for v in grupos if v not in variantes)
        for var in ordem:
            posts = grupos[var]
            meta_var = (variantes.get(var) or {}).get('amostra_minima')
            views = [o.get('views') for _, o in posts if o and o.get('views') is not None]
            L.append(f"| {var} | {len(posts)}/{_fmt(meta_var)} | "
                     f"{_fmt(sum(views) if views else None)} | "
                     f"{_fmt(_mediana([_taxa_soma(o, ('shares', 'saves')) for _, o in posts]))} | "
                     f"{_fmt(_mediana([_taxa(o, 'follows') if o else None for _, o in posts]))} | "
                     f"{_fmt(_mediana([_taxa(o, 'comments') if o else None for _, o in posts]))} | "
                     f"{_fmt(_mediana([o.get('reels_skip_rate_pct') if o else None for _, o in posts]), '%')} | "
                     f"{_fmt(_mediana([o.get('average_watch_time_s') if o else None for _, o in posts]), ' s')} |")
        L.append('')
    for exp_id in sorted(set(por_exp) - conhecidos):
        posts = [ep for grupo in por_exp[exp_id].values() for ep, _ in grupo]
        L += [f'### {exp_id} — (sem registro em dados/experimentos.json)', '',
              f"Posts etiquetados: {', '.join(posts)}. Conferir a etiqueta; sem protocolo "
              'pré-escrito, não entra em decisão.', '']
    return L


def etiquetas_erradas(reg, experimentos):
    """Posts cuja variante não existe no protocolo do experimento: não entram na amostra e a conta fica errada calada."""
    validas = {e.get('id'): {v.get('id') for v in e.get('variantes') or []} for e in experimentos or []}
    return sorted((ep, exp, var) for ep, pl in (reg.get('plataformas') or {}).items()
                  for exp, var in _etiquetas((pl or {}).get('instagram') or {}) if exp in validas and var not in validas[exp])


SAIDA_ALTA, SEGUIDOS = 40, 3      # 3 posts seguidos do mesmo estilo perdendo 40% ou mais nos 3 primeiros segundos
JANELA, IDADE_MINIMA_H = 5, 12      # últimos 5 posts contra os anteriores; post com menos de 12 h ainda está subindo


def secao_ordem(linhas):
    """Views na ordem em que os posts saíram. Por episódio, uma queda geral fica invisível."""
    xs = _maduros(linhas)
    views = [x['obs']['views'] for x in xs]; L = ['## Por ordem de publicação', '']
    if len(views) >= 3 * JANELA:
        agora, antes = _mediana(views[-JANELA:]), _mediana(views[:-JANELA])
        L += [f'**QUEDA:** mediana de {_fmt(agora)} Views nos últimos {JANELA} posts, contra {_fmt(antes)} nos {len(views) - JANELA} '
              'anteriores. O painel mostra quando caiu, não por quê.' if antes and agora < antes / 2 else
              f'Mediana dos últimos {JANELA} posts: {_fmt(agora)} Views; dos {len(views) - JANELA} anteriores: {_fmt(antes)}.', '']
    L += ['| Publicado (BRT) | Vídeo | Views | Mediana dos 5 até aqui | Skip | Watch |', '|---|---|---|---|---|---|']
    for k, x in enumerate(xs):
        o = x['obs']; quando = datetime.fromisoformat(x['ig']['publicado_em']).astimezone(FUSO)
        L.append(f"| {quando:%d/%m %H:%M} | {x['episodio']} | {_fmt(o['views'])} | {_fmt(_mediana(views[max(0, k - JANELA + 1):k + 1]))} | "
                 f"{_fmt(o.get('reels_skip_rate_pct'), '%')} | {_fmt(o.get('average_watch_time_s'), ' s')} |")
    return L + ['']


def _maduros(linhas):
    """Posts com leitura de 12 h ou mais, na ordem em que saíram."""
    return sorted((x for x in linhas if x['obs'].get('views') is not None and (x['obs'].get('idade_h') or 0) >= IDADE_MINIMA_H
                   and 'T' in str(x['ig'].get('publicado_em'))), key=lambda x: datetime.fromisoformat(x['ig']['publicado_em']))


def secao_aberturas(linhas):
    """Saída nos 3 primeiros segundos por estilo de abertura, e o aviso para parar de repetir um estilo que perde."""
    grupos = {}
    for x in _maduros(linhas):
        if x['obs'].get('reels_skip_rate_pct') is not None:
            grupos.setdefault(x.get('estilo') or '–', []).append(x['obs'])
    if not grupos:
        return []
    L = ['## Por estilo de abertura', '',
         'Estilos em `src/ei/producao/abertura.py`. Associação, não prova: os estilos saíram em datas diferentes.', '',
         '| Abertura | Posts | Skip mediano | Skip mín.–máx. | Watch mediano | Passaram de 600 Views |', '|---|---|---|---|---|---|']
    for nome, obs in grupos.items():
        s = [o['reels_skip_rate_pct'] for o in obs]
        L.append(f"| {nome} | {len(obs)} | {_fmt(_mediana(s), '%')} | {_fmt(min(s), '%')}–{_fmt(max(s), '%')} | "
                 f"{_fmt(_mediana([o.get('average_watch_time_s') for o in obs]), ' s')} | {sum(o['views'] >= 600 for o in obs)} de {len(obs)} |")
    for nome, obs in grupos.items():
        ultimos = [o['reels_skip_rate_pct'] for o in obs[-SEGUIDOS:]]
        if nome != '–' and len(ultimos) == SEGUIDOS and min(ultimos) >= SAIDA_ALTA:
            L += ['', f'**PARE A ABERTURA "{nome}":** os últimos {SEGUIDOS} posts perderam {_fmt(min(ultimos))}% ou mais nos 3 primeiros '
                  'segundos. Reveja a cena 0 antes de postar outro assim.']
    return L + ['']


TEMPO_MINIMO_S = 20      # docs/DESEMPENHO_2027-01-01.md: o tempo médio assistido separou 25 de 26 posts
META_SEGUIDORES = 500    # primeiro degrau: YPP antecipado no YouTube e presentes no Instagram


def secao_tempo(linhas):
    """Tempo médio assistido, o sinal que melhor separou quem foi distribuído, e quanto falta para o primeiro degrau."""
    xs = [x for x in _maduros(linhas) if x['obs'].get('average_watch_time_s') is not None]
    if not xs:
        return []
    alto = lambda x: x['obs']['average_watch_time_s'] >= TEMPO_MINIMO_S
    grupos = [[x['obs']['views'] for x in xs if alto(x)], [x['obs']['views'] for x in xs if not alto(x)]]
    L = ['## Tempo médio assistido', '',
         f'Regra: {TEMPO_MINIMO_S} s ou mais. Associação medida depois do fato; quem foi distribuído também foi visto por outro público.', '',
         '| Tempo médio | Posts | Views (mediana) | Passaram de 600 Views |', '|---|---|---|---|']
    for nome, vs in zip((f'{TEMPO_MINIMO_S} s ou mais', f'menos de {TEMPO_MINIMO_S} s'), grupos):
        L.append(f'| {nome} | {len(vs)} | {_fmt(_mediana(vs))} | {sum(v >= 600 for v in vs)} de {len(vs)} |')
    if len(xs) >= SEGUIDOS and not any(alto(x) for x in xs[-SEGUIDOS:]):
        L += ['', f'**PARE A FILA:** os últimos {SEGUIDOS} posts ficaram abaixo de {TEMPO_MINIMO_S} s. Troque o formato antes do próximo.']
    com = [x['obs'] for x in _maduros(linhas) if x['obs'].get('follows') is not None]
    views, novos = sum(o['views'] for o in com), sum(o['follows'] for o in com)
    if views and novos:
        L += ['', f'Seguidores: {_fmt(round(1000 * novos / views, 2))} por 1.000 Views. Neste ritmo, {META_SEGUIDORES} seguidores pedem '
              f'cerca de {round(META_SEGUIDORES * views / novos / 1e5) / 10:g} milhão(ões) de Views.']
    return L + ['']


def painel(reg, roteiros, agora, experimentos=None):
    """1 página: por vídeo e agregado, taxas por 1.000 Views. Amostra pequena dita em voz alta."""
    linhas = []
    for episodio, plataformas in sorted((reg.get('plataformas') or {}).items()):
        ig = (plataformas or {}).get('instagram') or {}
        obs = (ig.get('observacoes') or [None])[-1]
        if not obs:
            continue
        r = roteiros.get(episodio) or {}
        hook = ((r.get('cenas') or [{}])[0].get('fala') or '–')
        linhas.append({'episodio': episodio, 'formula': r.get('formula', '–'), 'hook': hook,
                       'duracao_s': obs.get('duracao_s'), 'obs': obs, 'ig': ig, 'estilo': abertura.estilo({'id': episodio, **r}) if r else None})
    L = [f'# Painel mínimo — Engenharia Invisível ({agora.astimezone(FUSO):%d/%m/%Y %H:%M} BRT)', '',
         'Gerado por `python -m ei.producao.metricas` a partir da última observação de cada Reel no',
         'Instagram (`dados/publicacoes.json`). Taxas por 1.000 Views; `–` = métrica indisponível, não zero.',
         'Vídeos têm idades diferentes: comparar taxa, não view bruta.', '', *secao_ordem(linhas), *secao_tempo(linhas), *secao_aberturas(linhas), '## Por vídeo', '',
         '| Vídeo | Fórmula | Dur. | Idade | Views | Likes/1k | Comments/1k | Shares/1k | Saves/1k | Follows/1k | Average watch time | Reels skip rate |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for x in linhas:
        o = x['obs']
        L.append(f"| {x['episodio']} | {x['formula']} | {_fmt(x['duracao_s'], ' s')} | {_fmt(o.get('idade_h'), ' h')} | "
                 f"{_fmt(o.get('views'))} | {_fmt(_taxa(o, 'likes'))} | {_fmt(_taxa(o, 'comments'))} | "
                 f"{_fmt(_taxa(o, 'shares'))} | {_fmt(_taxa(o, 'saves'))} | {_fmt(_taxa(o, 'follows'))} | "
                 f"{_fmt(o.get('average_watch_time_s'), ' s')} | {_fmt(o.get('reels_skip_rate_pct'), '%')} |")
    tot_views = sum(x['obs'].get('views') or 0 for x in linhas)
    agg = {c: (sum(x['obs'].get(c) or 0 for x in linhas) if linhas and all(x['obs'].get(c) is not None for x in linhas) else None)
           for c in ('likes', 'comments', 'shares', 'saves', 'follows')}
    L += ['', '## Agregado', '',
          f"{len(linhas)} vídeo(s), {_fmt(tot_views)} Views somadas (idades diferentes; Viewers não se soma entre posts).",
          'Taxas agregadas por 1.000 Views: ' + ', '.join(
              f"{c} {_fmt(None if agg[c] is None or not tot_views else round(1000 * agg[c] / tot_views, 1))}"
              for c in agg) + '.', '',
          '## Hooks (primeira fala)', '']
    L += [f"- {x['episodio']} ({x['formula']}): “{x['hook']}”" for x in linhas]
    exps = ler_experimentos() if experimentos is None else experimentos; erradas = etiquetas_erradas(reg, exps)
    L += [''] + secao_experimentos(reg, exps)
    if erradas:
        L += ['**Etiquetas fora do protocolo, não contadas:** ' + '; '.join(f'{ep} ({exp}: {var})' for ep, exp, var in erradas) + '.', '']
    L += ['## O que ainda não dá para concluir', '',
          f'- Amostra de {len(linhas)} vídeo(s): nenhuma fórmula, hook ou duração “venceu”. Comparação por fórmula pede ≥3 posts por fórmula (Fase 2, E4).',
          '- Vídeo com poucas horas no ar tem skip rate e Average watch time imaturos; Insights pode atrasar até ~48 h.',
          '- Follows/1k perto de zero com descoberta forte é o gargalo a testar (CTA de série, E3/E5), não prova de que o conteúdo é ruim.',
          '- D+1/D+7 só fecham quando a coleta diária observa o vídeo depois de 24 h/168 h; até lá ficam `null` no registro.', '']
    return '\n'.join(L)


def roteiros_do_disco():
    out = {}
    for p in sorted((P.RAIZ / 'roteiros').glob('ei-*.json')):
        d = P.ler(p)
        if d and d.get('id'):
            out[d['id']] = d
    return out


def main(argv=None):
    import sys
    argv = sys.argv[1:] if argv is None else argv
    reg = P.ler(P.REGISTRO, {'plataformas': {}})
    agora = datetime.now(timezone.utc)
    if '--painel' not in argv:
        try:
            feitas = coletar(reg, agora)
        finally:
            P.gravar(P.REGISTRO, reg)      # a leitura que caiu no meio não joga fora o que já foi lido
        for ep, o in feitas.items():
            print(f"{ep}: Views {_fmt(o.get('views'))}, Likes {_fmt(o.get('likes'))}, "
                  f"Follows {_fmt(o.get('follows'))}, skip {_fmt(o.get('reels_skip_rate_pct'), '%')}, "
                  f"Average watch time {_fmt(o.get('average_watch_time_s'), ' s')} (idade {_fmt(o.get('idade_h'), ' h')})")
    destino = P.RAIZ / 'dados' / 'PAINEL.md'
    destino.write_text(painel(reg, roteiros_do_disco(), agora, ler_experimentos()), encoding='utf-8')
    print(f'painel: {destino}')


if __name__ == '__main__':
    main()
