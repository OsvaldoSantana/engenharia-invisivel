"""Estoque de Shorts prontos, independente do YouTube.

    python -m ei.producao.estoque lista        # roteiros cuja versão atual ainda não tem MP4 aprovado
    python -m ei.producao.estoque registrar --saida saida
    python -m ei.producao.estoque resumo       # estado do estoque; vermelho se não há nada pronto

"Pronto" = a versão atual (roteiro + código que desenha + pronúncia) passou pelo QA na nuvem. O manifesto fica em
dados/estoque.json; o MP4 é artefato de 30 dias e é refeito sozinho antes de vencer.
"""
import argparse
import hashlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import publicacao as P

MANIFESTO = P.RAIZ / 'dados' / 'estoque.json'
VALIDADE = timedelta(days=25)
FORA = {'publicacao.py', 'aprendizado.py', 'estoque.py', 'youtube.py'}


def versao(i):
    h = hashlib.sha256()
    arquivos = [P.RAIZ / 'roteiros' / f'{i}.json', P.RAIZ / 'config/pronuncia.json', P.RAIZ / 'src/ei/audiovisual.py',
                *sorted(p for p in (P.RAIZ / 'src/ei/producao').glob('*.py') if p.name not in FORA)]
    for a in arquivos:
        h.update(a.name.encode() + b'\0' + a.read_bytes())
    return h.hexdigest()[:16]


def situacao(fila, reg, man, metas=None, agora=None):
    metas = metas or {'dias_de_roteiro': 14, 'mp4_prontos': 7}; agora = agora or datetime.now(timezone.utc)
    livres = [i for i in fila if i not in reg['videos']]

    def pronto(i):
        m = man.get(i) or {}
        novo = not m.get('em') or datetime.fromisoformat(m['em'].replace('Z', '+00:00')) > agora - VALIDADE
        return bool(m.get('aprovado')) and m.get('versao') == versao(i) and novo
    prontos = [i for i in livres if pronto(i)]
    return {'prontos': prontos, 'renderizar': [i for i in livres if i not in prontos], 'dias_de_roteiro': len(livres),
            'faltam_roteiros': max(0, metas['dias_de_roteiro'] - len(livres)), 'faltam_mp4': max(0, metas['mp4_prontos'] - len(prontos))}


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument('acao', choices=['lista', 'registrar', 'resumo'])
    p.add_argument('--saida', default='saida'); a = p.parse_args(argv)
    cfg = P.ler(P.CONFIG); man = P.ler(MANIFESTO, {})
    if a.acao == 'registrar':
        for i in cfg['fila']:
            r = P.ler(Path(a.saida) / i / 'relatorio.json')
            if r:
                mp4 = Path(a.saida) / i / f'{i}.mp4'
                man[i] = {'versao': versao(i), 'aprovado': r['aprovado'] and not r['rascunho'], 'em': P.iso(datetime.now(timezone.utc)),
                          'reprovas': [k for k, v in r['qa'].items() if not v], 'medicoes': r['medicoes'], 'duracao_s': r['duracao_s'],
                          'segundos_de_render': r['segundos_de_render'], 'sha256': hashlib.sha256(mp4.read_bytes()).hexdigest()}
        return P.gravar(MANIFESTO, man)
    s = situacao(cfg['fila'], P.ler(P.REGISTRO, {'videos': {}}), man, cfg['estoque'])
    if a.acao == 'lista':
        return print(' '.join(s['renderizar']))
    texto = (f"Prontos: {len(s['prontos'])} de {cfg['estoque']['mp4_prontos']}. Roteiros na fila: {s['dias_de_roteiro']} de "
             f"{cfg['estoque']['dias_de_roteiro']} dias. Faltam {s['faltam_roteiros']} roteiros e {s['faltam_mp4']} MP4.")
    if not s['prontos']:
        print(f'::error title=Estoque vazio::{texto}'); raise SystemExit(1)
    print(f"::{'warning title=Estoque baixo' if s['faltam_roteiros'] or s['faltam_mp4'] else 'notice title=Estoque em dia'}::{texto}")


if __name__ == '__main__':
    main()
