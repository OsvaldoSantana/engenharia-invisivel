"""Monta a lista de trechos de discurso para treinar sotaque (Câmara dos Deputados, CC BY 4.0).

Fonte: API de dados abertos da Câmara (discursos com data/hora e transcrição) + vídeo da sessão
do Plenário (urlRegistro). Equilibra falantes: nenhum deputado passa de TETO do total de fala,
para o modelo aprender o sotaque do grupo e não a voz de uma pessoa.

Uso: python scripts/voz/coleta_camara.py PE --de 2025-02-01 --ate 2026-12-01 > dados/voz/manifesto_pe.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
import urllib.request

API = 'https://dadosabertos.camara.leg.br/api/v2'
PALAVRAS_POR_MIN = 150
FOLGA_S = 90
TETO = 0.12          # fatia máxima de um falante no total de fala
MIN_PALAVRAS = 150   # só falas de 1 minuto ou mais


def _get(caminho: str) -> list:
    for k in range(3):
        try:
            req = urllib.request.Request(API + caminho, headers={'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)['dados']
        except Exception:
            time.sleep(2 * (k + 1))
    return []


def equilibrar(itens: list[dict], teto: float = TETO) -> list[dict]:
    """Corta os falantes que passam do teto, ficando com as falas mais longas de cada um."""
    total = sum(i['fala_s'] for i in itens)
    limite = teto * total
    por = {}
    for i in sorted(itens, key=lambda i: -i['fala_s']):
        acum = por.setdefault(i['deputado'], [])
        if sum(x['fala_s'] for x in acum) + i['fala_s'] <= limite or not acum:
            acum.append(i)
    return sorted((i for v in por.values() for i in v), key=lambda i: (i['video'], i['inicio_s']))


def montar(uf: str, de: str, ate: str) -> list[dict]:
    falas = []
    for d in _get(f'/deputados?siglaUf={uf}&itens=100'):
        pag = 1
        while True:
            ds = _get(f"/deputados/{d['id']}/discursos?dataInicio={de}&dataFim={ate}&itens=100&pagina={pag}")
            for x in ds:
                n = len((x.get('transcricao') or '').split())
                if n >= MIN_PALAVRAS:
                    falas.append((d['nome'], x['dataHoraInicio'], n))
            if len(ds) < 100:
                break
            pag += 1
    eventos = {}
    for dia in sorted({f[1][:10] for f in falas}):
        eventos[dia] = [e for e in _get(f'/eventos?dataInicio={dia}&dataFim={dia}&idOrgao=180&itens=50')
                        if 'youtu' in (e.get('urlRegistro') or '')]
    itens = []
    for nome, inicio, n in falas:
        t = dt.datetime.fromisoformat(inicio)
        cands = [e for e in eventos[inicio[:10]] if dt.datetime.fromisoformat(e['dataHoraInicio']) <= t]
        if not cands:
            continue
        e = max(cands, key=lambda e: e['dataHoraInicio'])
        off = (t - dt.datetime.fromisoformat(e['dataHoraInicio'])).total_seconds()
        dur = n / PALAVRAS_POR_MIN * 60
        itens.append({'deputado': nome, 'uf': uf, 'evento': e['id'], 'video': e['urlRegistro'],
                      'inicio_s': max(0, int(off - FOLGA_S)), 'fim_s': int(off + dur + FOLGA_S), 'fala_s': int(dur)})
    return equilibrar(itens)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('uf'); ap.add_argument('--de', default='2025-02-01'); ap.add_argument('--ate', default='2026-12-01')
    a = ap.parse_args(argv)
    itens = montar(a.uf.upper(), a.de, a.ate)
    json.dump({'fonte': 'Câmara dos Deputados — transmissões do Plenário, licença CC BY 4.0',
               'uf': a.uf.upper(), 'itens': itens}, sys.stdout, ensure_ascii=False, indent=1)
    h = sum(i['fala_s'] for i in itens) / 3600
    print(f"\n{len(itens)} trechos, {len({i['deputado'] for i in itens})} falantes, ~{h:.1f} h de fala", file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
