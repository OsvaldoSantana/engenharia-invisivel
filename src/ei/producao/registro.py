"""Transação no registro, direto na main do GitHub.

Lê os arquivos num commit fixo, monta o commit novo por cima dele e faz push sem força. Se outro processo gravou antes,
o push é recusado, tudo é relido e as condições são conferidas de novo. É o que garante um só vencedor.
O diretório de trabalho não é tocado, então código e roteiro em uso não mudam no meio do caminho.
"""
import json
import os
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
ROBO = {f'GIT_{q}_{k}': v for q in ('AUTHOR', 'COMMITTER')
        for k, v in (('NAME', 'github-actions[bot]'), ('EMAIL', '41898282+github-actions[bot]@users.noreply.github.com'))}


PAUSA = .5      # segundos entre tentativas de leitura


class SemGravacao(RuntimeError):
    """A main não aceitou a gravação depois das tentativas."""


def texto(d):
    return json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + '\n'


def _git(*a, entrada=None, ok=True, **amb):
    return subprocess.run(['git', *a], cwd=RAIZ, input=entrada, capture_output=True, check=ok, timeout=90,
                          env={**os.environ, **ROBO, **amb})


class Main:
    """Fotografia da main (ou de outra branch) num commit. Cada uma usa referência própria, para processos simultâneos não se atrapalharem."""

    def __init__(self, ramo='main'):
        ref = f'refs/ei/{uuid.uuid4().hex}'
        for n in range(4):
            try:      # --refmap= vazio: sem ele o Git também atualiza refs/remotes/origin/main, e dois processos brigam pela trava
                _git('fetch', '-q', '--refmap=', '--no-write-fetch-head', 'origin', f'+refs/heads/{ramo}:{ref}'); break
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                if n == 3:
                    raise
                time.sleep(PAUSA * (n + 1))
        self.sha = _git('rev-parse', ref).stdout.decode().strip(); _git('update-ref', '-d', ref, ok=False)      # limpeza; sobra não atrapalha

    def bytes(self, caminho):
        r = _git('show', f'{self.sha}:{caminho}', ok=False)
        return r.stdout if r.returncode == 0 else None

    def json(self, caminho):
        b = self.bytes(caminho)
        return json.loads(b) if b else {}


def ramos(prefixo):
    """Branches do GitHub que começam por `prefixo`, lidas agora."""
    linhas = _git('ls-remote', '--heads', 'origin', f'refs/heads/{prefixo}*').stdout.decode().splitlines()
    return [x.split('\trefs/heads/', 1)[1] for x in linhas if '\trefs/heads/' in x]


def _commit(base, arquivos, mensagem):
    with tempfile.TemporaryDirectory() as d:
        amb = {'GIT_INDEX_FILE': str(Path(d) / 'indice')}; _git('read-tree', base, **amb)
        for caminho, conteudo in arquivos.items():
            blob = _git('hash-object', '-w', '--stdin', entrada=conteudo.encode()).stdout.decode().strip()
            _git('update-index', '--add', '--cacheinfo', f'100644,{blob},{caminho}', **amb)
        arvore = _git('write-tree', **amb).stdout.decode().strip()
    return _git('commit-tree', arvore, '-p', base, '-m', mensagem).stdout.decode().strip()


def transacao(mensagem, muda, tentativas=5):
    """`muda(main)` confere as condições e devolve {caminho: texto}; vazio = nada a gravar. Exceção dela cancela tudo.

    Se o push falhar, confere se o commit entrou mesmo assim (resposta perdida) antes de tentar de novo."""
    for _ in range(tentativas):
        m = Main(); arquivos = {k: v for k, v in (muda(m) or {}).items() if m.bytes(k) != v.encode()}
        if not arquivos:
            return m.sha
        novo = _commit(m.sha, arquivos, mensagem)
        if _git('push', '-q', 'origin', f'{novo}:refs/heads/main', ok=False).returncode == 0:
            return novo
        if _git('merge-base', '--is-ancestor', novo, Main().sha, ok=False).returncode == 0:
            return novo
    raise SemGravacao(f'{mensagem}: a main não aceitou a gravação')
