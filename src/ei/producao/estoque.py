"""Estoque de Shorts prontos, independente do YouTube.

    python -m ei.producao.estoque lista        # roteiros cuja versão atual ainda não tem MP4 aprovado
    python -m ei.producao.estoque registrar --saida saida
    python -m ei.producao.estoque resumo       # estado do estoque; vermelho se não há nada pronto

"Pronto" = a versão atual (roteiro + código que desenha + pronúncia) passou pelo QA técnico na nuvem. Isso não libera o
envio: quem libera é o QA independente, sobre o MP4 exato (homologacao.py). Vídeo homologado fica congelado: mudança no
código não o refaz. O manifesto fica em dados/estoque.json; o MP4 é artefato de 90 dias.
"""
import argparse
import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path

from . import homologacao, publicacao as P, registro

MANIFESTO = P.MANIFESTO
VALIDADE = homologacao.VALIDADE
FORA = {'publicacao.py', 'aprendizado.py', 'estoque.py', 'youtube.py', 'homologacao.py', 'registro.py', 'serie.py', 'planos.py', 'direcao_arte.py', 'roteiro_qa.py', 'abertura.py', 'trama.py', 'capa_cartaz.py', 'metricas.py', 'radar_f1.py'}  # metricas.py mede, radar_f1.py busca pauta; serie.py/capa_cartaz.py são invólucros de postagem (Fase 2/E5, capa-cartaz) e planos.py/direcao_arte.py/roteiro_qa.py/abertura.py/trama.py são portões de QA de roteiro: não desenham o vídeo, não refazem vídeo pronto


def _sem_hook_entonacao(texto, capitao=False, entonacao=False):
    """Remove os hooks opt-in (entonação item 7; Capitão/assinatura)
    de voz.py/montagem.py: bloco entre marcadores sai, linha com
    ``# entonacao-opt-in: <legado>`` volta a ser a linha legada. Sem o
    opt-in o hook é inerte, então ele não entra no hash de quem não
    usa — mesmo princípio dos OPCIONAIS abaixo. Quem usa hasheia o
    arquivo inteiro + o módulo do opt-in."""
    marcadores = ([] if entonacao else ['entonacao-opt-in']) + ([] if capitao else ['capitao-opt-in'])
    out, dentro = [], False
    for linha in texto.splitlines(keepends=True):
        if any(f'{m}:inicio' in linha for m in marcadores):
            dentro = True; continue
        if any(f'{m}:fim' in linha for m in marcadores):
            dentro = False; continue
        if dentro:
            continue
        if not entonacao and '# entonacao-opt-in: ' in linha:
            indent = linha[:len(linha) - len(linha.lstrip())]
            linha = indent + linha.split('# entonacao-opt-in: ', 1)[1]
        out.append(linha)
    return ''.join(out)


def versao(i):
    from .cenas import CENAS
    h = hashlib.sha256(); roteiro = P.ler(P.RAIZ / 'roteiros' / f'{i}.json')
    tipos = {c['visual']['tipo'] for c in roteiro['cenas']}
    usa_entonacao = any(c.get('entonacao') or c.get('intencao')
                        or c.get('intent') for c in roteiro['cenas'])
    usados = {CENAS[k].__module__.split('.')[-1] for k in tipos}      # cena nova não refaz vídeo que não a usa
    # componentes.py (Fase 3), mascote.py (Carisma item 1), ritual.py
    # (Carisma item 2), opiniao.py (Carisma item 3) e
    # vulnerabilidade.py (Carisma item 4), humor.py (Carisma item 5),
    # reciprocidade.py (Carisma item 6) e entonacao.py (Carisma item 7)
    # só entram no hash de quem os importa: biblioteca/personagem/
    # ritual/opinião/vulnerabilidade/humor/reciprocidade/entonação novos
    # não refazem vídeo pronto que não os usa, mas mudar um deles refaz
    # quem usa. Entonação é por cena no roteiro (não por import de cena
    # visual): quem tem cena dirigida depende do módulo e do hook em
    # voz.py/montagem.py; quem não tem, hasheia os dois sem o hook.
    # ritual.py, opiniao.py, vulnerabilidade.py, humor.py e
    # reciprocidade.py importam
    # mascote.py (e vulnerabilidade.py/humor.py/reciprocidade.py
    # importam opiniao.py),
    # então quem usa um deles também depende do mascote (e da opinião).
    OPCIONAIS = {'componentes', 'mascote', 'ritual', 'opiniao', 'vulnerabilidade', 'humor', 'reciprocidade', 'entonacao', 'cetico'} | {p.stem for p in (P.RAIZ / 'src/ei/producao').glob('rigor*.py')}  # todo rigor*.py desenha só os vídeos que o importam. É por nome de arquivo, e não por lista: em 31/12/2026 rigor_005.py e rigor_029.py ficaram fora da lista e invalidaram o estoque inteiro
    fontes_usadas = [(P.RAIZ / 'src/ei/producao' / f'{m}.py').read_text(encoding='utf-8')
                     for m in usados if (P.RAIZ / 'src/ei/producao' / f'{m}.py').exists()]
    usa_opcional = {nome: any(nome in fonte for fonte in fontes_usadas) for nome in OPCIONAIS}
    usa_opcional['entonacao'] = usa_entonacao
    usa_opcional['opiniao'] = (usa_opcional['opiniao'] or usa_opcional['vulnerabilidade']
                               or usa_opcional['humor'] or usa_opcional['reciprocidade'])
    usa_opcional['mascote'] = (usa_opcional['mascote'] or usa_opcional['ritual']
                               or usa_opcional['opiniao'])
    arquivos = [P.RAIZ / 'roteiros' / f'{i}.json', P.RAIZ / 'config/pronuncia.json', P.RAIZ / 'config/procedencia.json', P.RAIZ / 'scripts/baixar_voz.py', *sorted((P.RAIZ / 'docs/licencas').glob('*.md')),
                P.RAIZ / 'src/ei/audiovisual.py',
                *sorted(p for p in (P.RAIZ / 'src/ei/producao').glob('*.py') if p.name not in FORA
                         and (not p.stem.startswith('cenas_') or p.stem in usados)
                         and (p.stem not in OPCIONAIS or usa_opcional[p.stem]))]
    for a in arquivos:
        dados = a.read_bytes()
        if a.name in ('voz.py', 'montagem.py', 'girias.py') and not (usa_entonacao and roteiro.get('capitao')):
            dados = _sem_hook_entonacao(dados.decode('utf-8'),
                                        capitao=bool(roteiro.get('capitao')),
                                        entonacao=usa_entonacao).encode('utf-8')
        h.update(a.name.encode() + b'\0' + dados)
    return h.hexdigest()[:16]


def situacao(fila, reg, man, metas=None, agora=None, homs=None, revisores=(), ler_parecer=P.do_disco):
    metas = metas or {'dias_de_roteiro': 14, 'mp4_prontos': 7}; agora = agora or datetime.now(timezone.utc)
    livres = [i for i in fila if P.livre(reg, i)]

    def pronto(i):
        m = man.get(i) or {}
        novo = bool(m.get('em')) and datetime.fromisoformat(m['em'].replace('Z', '+00:00')) > agora - VALIDADE
        return m.get('aprovado') is True and novo and (m.get('versao') == versao(i) or homologado(i))

    def homologado(i):
        rot = P.RAIZ / 'roteiros' / f'{i}.json'; m = man.get(i) or {}
        return not homologacao.motivos((homs or {}).get(i), m, revisores, ler_parecer, agora) and P.sha(rot) == m.get('roteiro_sha256')
    prontos = [i for i in livres if pronto(i)]
    return {'prontos': prontos, 'homologados': [i for i in prontos if homologado(i)], 'renderizar': [i for i in livres if i not in prontos], 'dias_de_roteiro': len(livres),
            'faltam_roteiros': max(0, metas['dias_de_roteiro'] - len(livres)), 'faltam_mp4': max(0, metas['mp4_prontos'] - len(prontos))}


def gravar_na_main(novas):
    """Soma estas entradas ao manifesto da main, qualquer que seja o commit em que ela esteja agora.

    Duas execuções seguidas mexem nos mesmos vídeos, e o rebase de um JSON que os dois lados mudaram dá conflito: em
    31/12/2026 isso jogou fora 46 renders. Aqui a main é relida e só as entradas desta execução são trocadas. Vídeo
    homologado na main fica como está."""
    def muda(m):
        man = m.json('dados/estoque.json'); homs = m.json('dados/homologacoes.json')
        rev = ((m.json('config/canal.json').get('publicacao') or {}).get('revisores_independentes')) or []
        man.update({i: e for i, e in novas.items() if homologacao.motivos(homs.get(i), man.get(i), rev, m.bytes)})
        return {'dados/estoque.json': registro.texto(man)}
    return registro.transacao('Estoque de Shorts', muda) if novas else None


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument('acao', choices=['lista', 'registrar', 'resumo'])
    p.add_argument('--saida', default='saida'); p.add_argument('--na-main', action='store_true', help='grava direto na main (Actions)')
    a = p.parse_args(argv); cfg = P.ler(P.CONFIG); man = P.ler(MANIFESTO, {}); homs = P.ler(P.HOMOLOGACOES, {})
    if a.acao == 'registrar':
        novas = {}
        for i in cfg['fila']:
            rel = Path(a.saida) / i / 'relatorio.json'; r = P.ler(rel)
            if r:
                mp4 = Path(a.saida) / i / f'{i}.mp4'
                novas[i] = {'versao': versao(i), 'aprovado': r['aprovado'] and not r['rascunho'], 'em': P.iso(datetime.now(timezone.utc)),
                            'reprovas': [k for k, v in r['qa'].items() if not v], 'medicoes': r['medicoes'], 'duracao_s': r['duracao_s'],
                            'segundos_de_render': r['segundos_de_render'], 'sha256': P.sha(mp4), 'relatorio_sha256': P.sha(rel), 'vtt_sha256': r.get('vtt_sha256'),
                            'roteiro_sha256': P.sha(P.RAIZ / 'roteiros' / f'{i}.json'), 'execucao': os.environ.get('GITHUB_RUN_ID', ''),
                            'artefato': f"estoque-{os.environ.get('GITHUB_RUN_NUMBER', '')}"}
        P.gravar(MANIFESTO, {**man, **novas})
        return gravar_na_main(novas) if a.na_main else None
    s = situacao(cfg['fila'], P.ler(P.REGISTRO, {'videos': {}}), man, cfg['estoque'],
                 homs=homs, revisores=cfg['publicacao']['revisores_independentes'])
    if a.acao == 'lista':
        return print(' '.join(s['renderizar']))
    texto = (f"QA técnico: {len(s['prontos'])} de {cfg['estoque']['mp4_prontos']}. Homologados: {len(s['homologados'])}. Roteiros na fila: {s['dias_de_roteiro']} de "
             f"{cfg['estoque']['dias_de_roteiro']} dias. Faltam {s['faltam_roteiros']} roteiros e {s['faltam_mp4']} MP4.")
    if not s['prontos']:
        print(f'::error title=Estoque vazio::{texto}'); raise SystemExit(1)
    print(f"::{'warning title=Estoque baixo' if s['faltam_roteiros'] or s['faltam_mp4'] else 'notice title=Estoque em dia'}::{texto}")


if __name__ == '__main__':
    main()
