"""Coleta de fala por sotaque no Arquivo Sonoro da Câmara dos Deputados (site oficial, sem YouTube).

O Arquivo Sonoro publica o áudio de cada sessão do Plenário com o roteiro de oradores (nome e horário)
e oferece o botão "Copiar áudio", que gera um MP3 do trecho escolhido. Este script usa esse mesmo
recurso público: acha as sessões, pega os trechos dos deputados do estado pedido e baixa cada trecho,
com pausa entre pedidos para não pesar no serviço. Crédito: "Arquivo da Câmara dos Deputados".

Equilíbrio: nenhum falante passa de TETO do total, para aprender o sotaque do grupo e não a voz de alguém.

Uso:
  python scripts/voz/arquivo_sonoro.py listar PE --de 2025-02-01 --ate 2026-12-01 > dados/voz/trechos_pe.json
  python scripts/voz/arquivo_sonoro.py baixar dados/voz/trechos_pe.json --saida saida/voz/pe [--max 10]
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

BASE = 'https://imagem.camara.leg.br/internet/audio/'
API = 'https://dadosabertos.camara.leg.br/api/v2'
UA = 'EngenhariaInvisivel/0.1 (coleta de sotaque; github.com/OsvaldoSantana/engenharia-invisivel)'
TETO = 0.12
MIN_S, MAX_S = 45, 900
PAUSA_S = 3.0


def _abrir(url: str, tentativas: int = 3) -> bytes:
    for k in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception:
            if k == tentativas - 1:
                raise
            time.sleep(3 * (k + 1))
    return b''


def _texto(url: str) -> str:
    return _abrir(url).decode('utf-8', 'ignore')


def norm(nome: str) -> str:
    s = unicodedata.normalize('NFD', nome.lower())
    return re.sub(r'[^a-z ]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn')).strip()


def sessoes_do_dia(dia: dt.date) -> list[int]:
    d = dia.strftime('%d/%m/%Y')
    s = _texto(BASE + 'default.asp?' + urllib.parse.urlencode({'ACAO': '', 'txtDt1': d, 'txtDt2': d, 'Enviar': 'Pesquisa'}))
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' | ', s)))
    return [int(c) for c, desc in re.findall(r'(\d{5,7}) \| \| \d\d/\d\d/\d{4} \| \| \| ([^|]+)\|', t)
            if desc.strip().startswith('Plenário')]


def roteiro(cod: int) -> list[tuple[str, str]]:
    """[(horario 'a,m,d,h,mi,s', texto da linha)] na ordem da sessão."""
    s = _texto(f'{BASE}Resultado.asp?txtCodigo={cod}')
    linhas = []
    for tr in re.findall(r'<tr class="tr\d">(.*?)</tr>', s, re.S):
        h = re.search(r'horario="([\d,]+)"', tr)
        if not h:
            continue
        cels = [html.unescape(re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
        cels = [c for c in cels if c and not re.fullmatch(r'[\d:\s]+', c)]
        linhas.append((h.group(1), ' | '.join(cels)))
    return linhas


def _hora(h: str) -> dt.datetime:
    return dt.datetime(*map(int, h.split(',')))


def trechos_da_sessao(cod: int, nomes: dict[str, str]) -> list[dict]:
    """Trechos em que um deputado da lista fala até a próxima linha do roteiro."""
    lin = roteiro(cod)
    out = []
    for (h, txt), prox in zip(lin, lin[1:]):
        quem = norm(txt.split('|')[0])
        if quem in nomes and 'Deputad' in txt:
            dur = (_hora(prox[0]) - _hora(h)).total_seconds()
            if MIN_S <= dur <= MAX_S:
                out.append({'deputado': nomes[quem], 'cod': cod, 'ini': h, 'fim': prox[0], 'dur_s': int(dur)})
    return out


def equilibrar(itens: list[dict], teto: float = TETO) -> list[dict]:
    total = sum(i['dur_s'] for i in itens)
    por: dict[str, list] = {}
    for i in sorted(itens, key=lambda i: -i['dur_s']):
        acum = por.setdefault(i['deputado'], [])
        if not acum or sum(x['dur_s'] for x in acum) + i['dur_s'] <= teto * total:
            acum.append(i)
    return sorted((i for v in por.values() for i in v), key=lambda i: (i['cod'], i['ini']))


def _api(caminho: str) -> list:
    req = urllib.request.Request(API + caminho, headers={'Accept': 'application/json'})
    return json.loads(_abrir_api(req))['dados']


def _abrir_api(req) -> bytes:
    for k in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except Exception:
            time.sleep(2 * (k + 1))
    return b'{"dados": []}'


def deputados(uf: str) -> list[dict]:
    return _api(f'/deputados?siglaUf={uf}&itens=100')


def dias_com_fala(deps: list[dict], de: dt.date, ate: dt.date) -> list[dt.date]:
    """Dias em que algum deputado do estado discursou no Plenário (API de dados abertos)."""
    dias = set()
    for d in deps:
        pag = 1
        while True:
            ds = _api(f"/deputados/{d['id']}/discursos?dataInicio={de}&dataFim={ate}&itens=100&pagina={pag}")
            dias |= {dt.date.fromisoformat(x['dataHoraInicio'][:10]) for x in ds}
            if len(ds) < 100:
                break
            pag += 1
    return sorted(dias)


def listar(uf: str, de: dt.date, ate: dt.date) -> dict:
    deps = deputados(uf)
    nomes = {norm(d['nome']): d['nome'] for d in deps}
    itens = []
    for dia in dias_com_fala(deps, de, ate):
        for cod in sessoes_do_dia(dia):
            itens += trechos_da_sessao(cod, nomes)
            time.sleep(.5)
    return {'fonte': 'Arquivo da Câmara dos Deputados (Arquivo Sonoro, Plenário)', 'uf': uf, 'itens': equilibrar(itens)}


def baixar(lista: dict, saida: Path, maximo: int | None = None) -> int:
    saida.mkdir(parents=True, exist_ok=True)
    feitos = {json.loads(l)['arquivo'] for l in (saida / 'baixados.jsonl').read_text(encoding='utf-8').splitlines()} \
        if (saida / 'baixados.jsonl').exists() else set()
    n = 0
    for k, t in enumerate(lista['itens'], 1):
        nome = f"{lista['uf']}_{t['cod']}_{t['ini'].replace(',', '')}.mp3"
        if nome in feitos:
            continue
        if maximo is not None and n >= maximo:
            break
        q = urllib.parse.urlencode({'codGravacao': t['cod'], 'hrInicio': t['ini'], 'hrFim': t['fim'], 'descEvento': 'Plenario'})
        pagina = _texto(f'{BASE}copiaaudio.asp?{q}')
        m = re.search(r'href="(mp3/[^"]+\.mp3)"', pagina)
        if not m:
            print(f'sem mp3: {nome}', file=sys.stderr)
            continue
        time.sleep(PAUSA_S)
        (saida / nome).write_bytes(_abrir(BASE + m.group(1)))
        with open(saida / 'baixados.jsonl', 'a', encoding='utf-8') as f:
            f.write(json.dumps({'arquivo': nome, **t}, ensure_ascii=False) + '\n')
        n += 1
        print(f'[{k}/{len(lista["itens"])}] {t["deputado"]} {t["dur_s"]}s', file=sys.stderr)
        time.sleep(PAUSA_S)
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    a1 = sub.add_parser('listar'); a1.add_argument('uf'); a1.add_argument('--de', default='2025-02-01'); a1.add_argument('--ate', default='2026-12-01')
    a2 = sub.add_parser('baixar'); a2.add_argument('lista'); a2.add_argument('--saida', default='saida/voz'); a2.add_argument('--max', type=int)
    a = ap.parse_args(argv)
    if a.cmd == 'listar':
        r = listar(a.uf.upper(), dt.date.fromisoformat(a.de), dt.date.fromisoformat(a.ate))
        json.dump(r, sys.stdout, ensure_ascii=False, indent=1)
        h = sum(i['dur_s'] for i in r['itens']) / 3600
        print(f"\n{len(r['itens'])} trechos, {len({i['deputado'] for i in r['itens']})} falantes, {h:.1f} h", file=sys.stderr)
    else:
        print(baixar(json.loads(Path(a.lista).read_text(encoding='utf-8')), Path(a.saida), a.max), 'baixados', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
