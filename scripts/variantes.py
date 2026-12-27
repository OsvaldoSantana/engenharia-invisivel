"""Variantes da Fase 2 (E1 corte curto 45-60 s): validação e QA técnico.

Uso:
    PYTHONPATH=src python scripts/variantes.py validar
    PYTHONPATH=src python scripts/variantes.py qa <pasta-do-render> [...]

Por que fora de src/ei/producao/: o QA do estoque (montagem.avaliar) exige
60-150 s e continua valendo para a fila. A variante curta é arquivo novo em
roteiros/variantes/, fora da fila e do estoque; mexer em montagem.py mudaria
a versão de estoque (estoque.versao) de todos os vídeos não homologados e
quebraria MP4s aprovados. Aqui só se reavalia a duração (45-60 s); todos os
outros critérios são os mesmos objetos de montagem (medir/sondar/avaliar),
medidos sobre o MP4 pronto, inclusive pico <= -1.5 dBTP.
"""
import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

DUR_MIN_CURTO, DUR_MAX_CURTO = 45.0, 60.0
PASTA = RAIZ / 'roteiros' / 'variantes'


def problemas_do_roteiro(r):
    """Validação da variante além de roteiro.carregar: fatos, CTA novo e orçamento de palavras."""
    from ei.producao import fatos
    problemas = list(fatos.conferir(r, 55))
    falas = [c['fala'] for c in r['cenas']]
    palavras = sum(len(f.split()) for f in falas)
    # ~2,9 palavras/s medidos no estoque: 130-175 palavras ~= 45-60 s (confirmação é a duração do MP4)
    if not 130 <= palavras <= 175:
        problemas.append(f'{palavras} palavras fora do orçamento do corte curto (130-175)')
    if not any('Segue o Engenharia Invisível' in f for f in falas[:-1]):
        problemas.append('sem follow de série no meio (CTA novo)')
    if not r.get('comentario_fixado'):
        problemas.append('sem comentario_fixado (pergunta binária + fonte)')
    if r['cenas'][-1]['visual'].get('tipo') != r['cenas'][0]['visual'].get('tipo'):
        problemas.append('final não ecoa o visual da abertura (loop)')
    if not (r.get('variante') or {}).get('de'):
        problemas.append('sem campo variante.de apontando o roteiro original')
    return problemas


def validar():
    from ei.producao.roteiro import carregar
    falhou = False
    for arq in sorted(PASTA.glob('*.json')):
        r = carregar(arq)
        problemas = problemas_do_roteiro(r)
        palavras = sum(len(c['fala'].split()) for c in r['cenas'])
        print(f"{r['id']}: {len(r['cenas'])} cenas, {palavras} palavras, "
              f"{'OK' if not problemas else 'PROBLEMAS: ' + '; '.join(problemas)}")
        falhou = falhou or bool(problemas)
    return 1 if falhou else 0


def avaliar_curto(medicoes, arquivo, total, cenas):
    """Os critérios de montagem.avaliar/avaliar_arquivo, com a duração do corte curto."""
    from ei.producao import montagem
    itens = {**montagem.avaliar(medicoes, total, cenas),
             **montagem.avaliar_arquivo(arquivo, total)}
    itens.pop('duracao_60_150s')
    itens['duracao_45_60s'] = DUR_MIN_CURTO <= total <= DUR_MAX_CURTO
    itens['duracao_do_arquivo'] = (DUR_MIN_CURTO <= arquivo['duracao_video_s'] <= DUR_MAX_CURTO
                                   and abs(arquivo['duracao_video_s'] - total) <= 1.5 / montagem.FPS)
    return itens


def qa(pasta):
    """Re-mede o MP4 pronto da pasta de render e devolve o relatório da variante."""
    from ei.producao import montagem
    from ei.producao.roteiro import carregar
    pasta = Path(pasta)
    rel = json.loads((pasta / 'relatorio.json').read_text(encoding='utf-8'))
    mp4 = pasta / f"{rel['id']}.mp4"
    roteiro = carregar(PASTA / f"{rel['id']}.json")
    medicoes, arquivo = montagem.medir(mp4), montagem.sondar(mp4)
    total = rel['duracao_s']
    itens = avaliar_curto(medicoes, arquivo, total, roteiro['cenas'])
    itens['contas_e_numeros'] = rel['qa'].get('contas_e_numeros') is True
    itens['legenda_completa_e_em_ordem'] = rel['qa'].get('legenda_completa_e_em_ordem') is True
    return {'id': rel['id'], 'duracao_s': total, 'medicoes': medicoes, 'arquivo': arquivo,
            'qa_variante': itens, 'aprovado': all(itens.values()),
            'nota': 'QA do estoque (60-150 s) reprova a duração por desenho; aqui vale 45-60 s, resto idêntico.'}


def capa(id_variante, hook, saida):
    """Capa E2: cena 0 desenhada sem legenda, com o texto de hook variante na tela.

    Não toca roteiro nem MP4: a capa é arquivo separado na postagem, então o
    hook da capa pode diferir da tela do frame 1 sem quebrar hash nenhum.
    """
    import copy
    import subprocess
    import tempfile

    import cairocffi as cairo

    from ei.producao import H, W
    from ei.producao.cenas import CENAS
    from ei.producao.roteiro import carregar
    roteiro = carregar(PASTA / f'{id_variante}.json')
    visual = copy.deepcopy(roteiro['cenas'][0]['visual'])
    visual['tela'] = hook
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    CENAS[visual['tipo']](cairo.Context(surf), 0.8, 2.5, visual)
    with tempfile.NamedTemporaryFile(suffix='.png') as tmp:
        surf.write_to_png(tmp.name)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp.name, '-q:v', '3', str(saida)],
                       check=True)
    return Path(saida)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('acao', choices=['validar', 'qa', 'capa'])
    p.add_argument('pastas', nargs='*')
    a = p.parse_args(argv)
    if a.acao == 'validar':
        return validar()
    if a.acao == 'capa':  # capa <id> <hook> <saida.jpg>
        print(capa(a.pastas[0], a.pastas[1], a.pastas[2]))
        return 0
    falhou = False
    for pasta in a.pastas:
        rel = qa(pasta)
        print(json.dumps(rel, ensure_ascii=False, indent=2))
        falhou = falhou or not rel['aprovado']
    return 1 if falhou else 0


if __name__ == '__main__':
    raise SystemExit(main())
