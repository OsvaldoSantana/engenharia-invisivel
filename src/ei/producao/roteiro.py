"""Carrega e valida um roteiro de Short (JSON em roteiros/)."""
import json
import re
import unicodedata
from pathlib import Path

DUR_MIN, DUR_MAX = 60.0, 150.0

# Lista de bloqueio da estratégia de conteúdo (QA item 2). Casa por radical, sem acento.
BLOQUEIO = [
    r'\bcomo (fazer|montar|fabricar|preparar) (uma? )?(bomba|explosivo|arma|veneno|polvora|molotov)',
    r'\breceita (de|da|do) (bomba|explosivo|polvora|veneno)',
    r'\bbomba caseira\b', r'\bexplosivo caseiro\b', r'\bpolvora caseira\b',
    r'\bfaca (isso|voce mesmo) em casa\b', r'\btente em casa\b', r'\bdesafio\b',
    r'\b(super ?homem|superman|goku|homem[- ]aranha|batman|mickey|pikachu|sonic)\b',
]


class RoteiroInvalido(ValueError):
    pass


def _sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')


def bloqueios(texto):
    t = _sem_acento(texto)
    return [p for p in BLOQUEIO if re.search(p, t)]


def carregar(caminho):
    r = json.loads(Path(caminho).read_text(encoding='utf-8'))
    validar(r)
    return r


def validar(r):
    def falha(msg):
        raise RoteiroInvalido(f"{r.get('id', '?')}: {msg}")
    for k in ('id', 'formula', 'titulo', 'descricao', 'cenas', 'calculos'):
        if k not in r:
            falha(f'campo obrigatório ausente: {k}')
    if not re.fullmatch(r'ei-\d{3}-[a-z0-9-]+', r['id']):
        falha('id fora do padrão ei-NNN-slug')
    if r['formula'] not in {'F1', 'F2', 'F3', 'F4', 'F5', 'F6'}:
        falha('fórmula desconhecida')
    if not 2 <= len(r['cenas']) <= 80:
        falha('número de cenas fora de 2..80')
    if not r['calculos'].get('fontes'):
        falha('cálculo sem fonte')
    if r.get('trilha', 'animada') not in {'animada', 'sobria'}:
        falha('trilha desconhecida (use animada ou sobria)')
    if r.get('sensivel') and r.get('trilha') != 'sobria':
        falha('caso real com vítimas usa trilha sobria')
    from .cenas import CENAS  # evita import circular
    textos = [r['titulo'], r['descricao']]
    for i, c in enumerate(r['cenas']):
        fala = c.get('fala', '').strip()
        if not fala or len(fala.split()) > 30:
            falha(f'cena {i}: fala vazia ou com mais de 30 palavras')
        if re.search(r'\d', fala):
            falha(f'cena {i}: número em algarismo na fala (escreva por extenso para a voz)')
        tipo = c.get('visual', {}).get('tipo')
        if tipo not in CENAS:
            falha(f'cena {i}: visual desconhecido {tipo!r}')
        if tipo == 'foto' and not str(c['visual'].get('arquivo', '')).startswith('File:'):
            falha(f'cena {i}: foto real só do Wikimedia Commons (arquivo File:...)')
        if tipo == 'foto' and i == 0:
            falha('cena 0: o gancho é animação própria, não foto')
        textos.append(fala)
        textos.append(str(c['visual'].get('tela', '')))
    achados = [b for t in textos for b in bloqueios(t)]
    if achados:
        falha(f'conteúdo bloqueado pela estratégia: {sorted(set(achados))}')
    from .girias import checar
    problemas = checar(r)
    if problemas:
        falha('gíria fora de contexto: ' + ' | '.join(problemas))
    return r
