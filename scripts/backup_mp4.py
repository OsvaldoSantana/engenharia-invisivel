"""Backup dos MP4 aprovados fora do artefato de 90 dias (Fase 0, item 0.7).

O MP4 do estoque vive como artefato do GitHub Actions, que vence em 90 dias; a homologação
vale 80. Sem cópia de reserva, o arquivo exato que foi homologado (sha256) se perde e o
vídeo precisa ser re-renderizado e re-homologado. Este script copia os MP4 aprovados no QA
técnico (homologados marcados no manifesto) para um destino qualquer — pasta local ou, no
workflow estoque.yml, uma release rolante do GitHub — sempre conferindo o sha256 contra
dados/estoque.json antes de copiar e gravando manifesto-backup.json no destino.

Uso:
    python scripts/backup_mp4.py copiar --saida saida --destino ~/workspace/engenharia-invisivel-backup
    python scripts/backup_mp4.py copiar --saida saida --destino backup --somente-homologados
    python scripts/backup_mp4.py conferir --destino ~/workspace/engenharia-invisivel-backup

Nome no destino: <id>-<sha256[:12]>.mp4 (imutável: mudou um byte, é outro nome; nunca
sobrescreve arquivo com hash diferente). Restauração: conferir o sha256 contra o manifesto
e copiar de volta para saida/<id>/<id>.mp4. Atenção: restaurar o arquivo não estende a
validade da homologação (homologacao.py exige artefato dentro de 80 dias) — usar backup
vencido para publicar exige decisão do titular e ajuste no portão.
"""
import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MANIFESTO = 'manifesto-backup.json'


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def ler(p, padrao=None):
    p = Path(p)
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else padrao


def selecionados(estoque, homologacoes, somente_homologados=False):
    """IDs aprovados no QA técnico; homologado = parecer registrado sobre o mesmo sha256."""
    out = {}
    for i, m in sorted((estoque or {}).items()):
        if not isinstance(m, dict) or m.get('aprovado') is not True or not m.get('sha256'):
            continue
        h = (homologacoes or {}).get(i) or {}
        homologado = h.get('sha256') == m['sha256'] and h.get('revogada', False) is False
        if somente_homologados and not homologado:
            continue
        out[i] = {**m, 'homologado': homologado}
    return out


def copiar(saida, destino, estoque, homologacoes, somente_homologados=False, agora=None):
    saida, destino = Path(saida), Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    manifesto = ler(destino / MANIFESTO, {'versao': 1, 'arquivos': {}})
    agora = agora or datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    copiados, ja_tinha, ausentes, erros = [], [], [], []
    for i, m in selecionados(estoque, homologacoes, somente_homologados).items():
        origem = saida / i / f'{i}.mp4'
        if not origem.exists():
            ausentes.append(i)          # aprovado em execução anterior: já deve estar no destino/release
            continue
        if sha256(origem) != m['sha256']:
            erros.append(f'{i}: sha256 do MP4 difere de dados/estoque.json; não copiado')
            continue
        nome = f"{i}-{m['sha256'][:12]}.mp4"
        alvo = destino / nome
        if alvo.exists():
            if sha256(alvo) != m['sha256']:
                erros.append(f'{i}: destino já tem {nome} com hash diferente; não sobrescrito')
                continue
            ja_tinha.append(i)
        else:
            tmp = destino / (nome + '.parcial')
            shutil.copyfile(origem, tmp)
            if sha256(tmp) != m['sha256']:
                tmp.unlink()
                erros.append(f'{i}: cópia divergiu do original; descartada')
                continue
            tmp.replace(alvo)
            copiados.append(i)
        extras = {}
        for sufixo, rotulo in (('relatorio.json', 'relatorio'), (f'{i}.vtt', 'vtt')):
            extra = saida / i / sufixo
            if extra.exists():
                nome_extra = f"{i}-{m['sha256'][:12]}.{'relatorio.json' if rotulo == 'relatorio' else 'vtt'}"
                shutil.copyfile(extra, destino / nome_extra)
                extras[f'{rotulo}_arquivo'] = nome_extra
                extras[f'{rotulo}_sha256'] = sha256(destino / nome_extra)
        manifesto['arquivos'][i] = {
            'arquivo': nome, 'sha256': m['sha256'], 'bytes': alvo.stat().st_size,
            'aprovado': True, 'homologado': m['homologado'], 'em': m.get('em'),
            'execucao': m.get('execucao'), 'artefato': m.get('artefato'),
            'roteiro_sha256': m.get('roteiro_sha256'), 'copiado_em': agora, **extras}
    manifesto['atualizado_em'] = agora
    (destino / MANIFESTO).write_text(json.dumps(manifesto, ensure_ascii=False, indent=2, sort_keys=True) + '\n',
                                     encoding='utf-8')
    return {'copiados': copiados, 'ja_tinha': ja_tinha, 'ausentes_na_saida': ausentes, 'erros': erros,
            'no_manifesto': sorted(manifesto['arquivos'])}


def conferir(destino, ids=None):
    """Re-hasheia o destino contra o manifesto. Devolve lista de problemas (vazia = íntegro)."""
    destino = Path(destino)
    manifesto = ler(destino / MANIFESTO)
    if not manifesto:
        return [f'sem {MANIFESTO} em {destino}']
    problemas = []
    for i, m in sorted(manifesto.get('arquivos', {}).items()):
        if ids and i not in ids:
            continue
        alvo = destino / m['arquivo']
        if not alvo.exists():
            problemas.append(f"{i}: {m['arquivo']} ausente")
        elif sha256(alvo) != m['sha256']:
            problemas.append(f"{i}: sha256 de {m['arquivo']} difere do manifesto")
        else:
            print(f"ok {i} {m['arquivo']} sha256={m['sha256']}")
    if ids:
        problemas += [f'{i}: fora do manifesto' for i in ids if i not in manifesto.get('arquivos', {})]
    return problemas


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest='acao', required=True)
    c = sub.add_parser('copiar')
    c.add_argument('--saida', default='saida')
    c.add_argument('--destino', required=True)
    c.add_argument('--estoque', default=str(RAIZ / 'dados' / 'estoque.json'))
    c.add_argument('--homologacoes', default=str(RAIZ / 'dados' / 'homologacoes.json'))
    c.add_argument('--somente-homologados', action='store_true')
    v = sub.add_parser('conferir')
    v.add_argument('--destino', required=True)
    v.add_argument('--id', action='append', dest='ids')
    a = p.parse_args(argv)
    if a.acao == 'conferir':
        problemas = conferir(a.destino, a.ids)
        for x in problemas:
            print(f'ERRO {x}', file=sys.stderr)
        return 1 if problemas else 0
    r = copiar(a.saida, a.destino, ler(a.estoque, {}), ler(a.homologacoes, {}), a.somente_homologados)
    print(f"backup: copiados={r['copiados']} ja_tinha={r['ja_tinha']} "
          f"ausentes_na_saida={len(r['ausentes_na_saida'])} manifesto={r['no_manifesto']}")
    for x in r['erros']:
        print(f'ERRO {x}', file=sys.stderr)
    return 1 if r['erros'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
