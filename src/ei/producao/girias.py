"""Checa se cada gíria do roteiro está no contexto certo (guia em config/girias.json).

A gíria não é barrada. O que reprova é: gíria não testada na voz, gíria fora da sua função
(veredito no começo, chamada no meio, reação sem número), forma que soou artificial
(gíria de início fechando a frase), gíria em cima de outra, e gíria leve perto de morte.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

BANCO = Path(__file__).resolve().parents[3] / 'config' / 'girias.json'

NUMERO = re.compile(
    r'\b(dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|treze|catorze|quatorze|quinze|dezesseis|'
    r'dezessete|dezoito|dezenove|vinte|trinta|quarenta|cinquenta|sessenta|setenta|oitenta|noventa|cem|cento|'
    r'duzent\w*|trezent\w*|quatrocent\w*|quinhent\w*|seiscent\w*|setecent\w*|oitocent\w*|novecent\w*|'
    r'mil|milhao|milhoes|bilhao|bilhoes|metade|meia|dobro|vezes|por cento|tonelad\w*|litros|metros)\b')
CONECTIVOS = {'e', 'agora', 'entao', 'mas', 'so', 'ai', 'olha', 'resumindo'}


def _sem_acento(s: str) -> str:
    return ''.join(ch for ch in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(ch) != 'Mn')


def carregar_banco(caminho: Path = BANCO) -> dict:
    return json.loads(Path(caminho).read_text(encoding='utf-8'))


def _frases(fala: str) -> list[str]:
    return [f for f in re.split(r'(?<=[.?!])\s+', fala.strip()) if f]


def _posicao(frase: str, inicio: int, fim: int) -> str:
    antes = re.sub(r'[^\w\s]', ' ', _sem_acento(frase[:inicio])).split()
    depois = re.sub(r'[^\w\s]', ' ', frase[fim:]).split()
    if not depois:
        return 'fim'
    if all(p in CONECTIVOS for p in antes):
        return 'inicio'
    return 'meio'


def achar(fala: str, banco: dict) -> list[tuple[str, str]]:
    """[(gíria, posição na frase)] para cada ocorrência na fala."""
    out = []
    for frase in _frases(fala):
        baixa = frase.lower()
        for nome, g in banco.items():
            if nome.startswith('_'):
                continue
            for m in re.finditer(g['padrao'], baixa):
                out.append((nome, _posicao(frase, m.start(), m.end())))
    return out


def checar(roteiro: dict, banco: dict | None = None) -> list[str]:
    banco = banco or carregar_banco()
    regras = banco['_regras']
    sens = [_sem_acento(p) for p in regras['palavras_sensiveis']]
    falas = [c['fala'] for c in roteiro['cenas']]
    n = len(falas)
    # capitao-opt-in:inicio (bordão declarado é assinatura, não gíria;
    # fora do hash de quem não declara capitao — ver estoque.py)
    # Bordão do Capitão declarado em capitao.bordao_falado é assinatura
    # do canal (abertura/fechamento), não gíria solta: sai da checagem
    # de distância/forma só nessas duas cenas e só na frase exata.
    bordao = (roteiro.get('capitao') or {}).get('bordao_falado')
    if bordao:
        eco = bordao.rstrip('!') + ' de novo?'
        if falas and falas[0].startswith(bordao):
            falas[0] = falas[0][len(bordao):].strip()
        if n > 1 and falas[-1].endswith(eco):
            falas[-1] = falas[-1][:-len(eco)].strip()
    # capitao-opt-in:fim
    tem_morte = [any(re.search(rf'\b{p}\b', _sem_acento(f)) for p in sens) for f in falas]
    zona = {j for i, m in enumerate(tem_morte) if m
            for j in range(i - regras['zona_sensivel_cenas'], i + regras['zona_sensivel_cenas'] + 1)}
    problemas, ultima = [], None
    for i, fala in enumerate(falas):
        achadas = achar(fala, banco)
        if not achadas:
            continue
        if len(achadas) > regras['max_por_fala']:
            problemas.append(f'cena {i}: {len(achadas)} gírias na mesma fala')
        if ultima is not None and i - ultima < regras['distancia_minima_cenas']:
            problemas.append(f'cena {i}: gíria a {i - ultima} cena(s) da anterior (mínimo {regras["distancia_minima_cenas"]})')
        ultima = i
        for nome, pos in achadas:
            g = banco[nome]
            if g['status'] != 'aprovada':
                problemas.append(f'cena {i}: "{nome}" ainda não foi testada na voz (status {g["status"]})')
                continue
            if g['posicao'] in ('inicio', 'fim') and pos != g['posicao']:
                dica = f'; forma aprovada: {g["forma_aprovada"]}' if g.get('forma_aprovada') else ''
                problemas.append(f'cena {i}: "{nome}" deve ficar no {g["posicao"]} da frase{dica}')
            f = g['funcao']
            numero_aqui = bool(NUMERO.search(_sem_acento(fala)))
            numero_antes = i > 0 and bool(NUMERO.search(_sem_acento(falas[i - 1])))
            if f == 'teaser' and i > 2:
                problemas.append(f'cena {i}: "{nome}" é teaser e só cabe nas 3 primeiras cenas')
            if f == 'veredito' and i < (2 * n) // 3:
                problemas.append(f'cena {i}: "{nome}" é veredito e só cabe no terço final')
            if f == 'chamada' and i < n - 2:
                problemas.append(f'cena {i}: "{nome}" é chamada e só cabe nas 2 últimas cenas')
            if f == 'reacao' and not (numero_aqui or numero_antes):
                problemas.append(f'cena {i}: "{nome}" reage a número, mas não há número nesta fala nem na anterior')
            if f == 'enfase' and not numero_aqui:
                problemas.append(f'cena {i}: "{nome}" reforça um número que não está na fala')
            leve = not g.get('tom_sobrio')
            if leve and roteiro.get('sensivel'):
                problemas.append(f'cena {i}: "{nome}" é leve demais para caso real com vítimas')
            elif leve and i in zona:
                problemas.append(f'cena {i}: "{nome}" perto de fala sobre morte ou vítima')
    return problemas
