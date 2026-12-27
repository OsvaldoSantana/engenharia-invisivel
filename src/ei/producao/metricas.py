"""Fase 1 — Medir: coleta de Insights do Instagram e painel mínimo por taxas.

    PYTHONPATH=src python -m ei.producao.metricas            # coleta, grava registro e painel
    PYTHONPATH=src python -m ei.producao.metricas --painel   # só regenera dados/PAINEL.md do registro

A coleta roda onde o conector do Instagram existe (máquina do operador/Muse), chamando
/opt/hatch/bin/instagram-cli insights-media por Reel registrado em dados/publicacoes.json
(plataformas.<episódio>.instagram.id). Cada coleta grava uma observação datada em
`observacoes`; métrica ausente ou com `status` no lugar do valor entra como None — nunca zero
inventado. views_d1/views_d7 só são preenchidos pela primeira observação com idade >= 24h/168h
(a coleta diária faz isso cair perto da janela; a idade real fica registrada na observação).
429 do Instagram para a coleta inteira na hora, sem nova tentativa na mesma rodada.
"""
import json
import re
import subprocess
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from . import publicacao as P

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


def painel(reg, roteiros, agora):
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
                       'duracao_s': obs.get('duracao_s'), 'obs': obs, 'ig': ig})
    L = [f'# Painel mínimo — Engenharia Invisível ({agora.astimezone(FUSO):%d/%m/%Y %H:%M} BRT)', '',
         'Gerado por `python -m ei.producao.metricas` a partir da última observação de cada Reel no',
         'Instagram (`dados/publicacoes.json`). Taxas por 1.000 Views; `–` = métrica indisponível, não zero.',
         'Vídeos têm idades diferentes e Views continuam crescendo: comparar taxa, não view bruta.', '',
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
    L += ['', '## O que ainda não dá para concluir', '',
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
        feitas = coletar(reg, agora)
        P.gravar(P.REGISTRO, reg)
        for ep, o in feitas.items():
            print(f"{ep}: Views {_fmt(o.get('views'))}, Likes {_fmt(o.get('likes'))}, "
                  f"Follows {_fmt(o.get('follows'))}, skip {_fmt(o.get('reels_skip_rate_pct'), '%')}, "
                  f"Average watch time {_fmt(o.get('average_watch_time_s'), ' s')} (idade {_fmt(o.get('idade_h'), ' h')})")
    destino = P.RAIZ / 'dados' / 'PAINEL.md'
    destino.write_text(painel(reg, roteiros_do_disco(), agora), encoding='utf-8')
    print(f'painel: {destino}')


if __name__ == '__main__':
    main()
