#!/usr/bin/env bash
# Preflight obrigatório antes de qualquer rodada que grave registros
# (postagem horária, coleta diária). Causa raiz do incidente de 28/12/2026:
# rodadas gravaram dados/*.json num clone compartilhado parado numa branch de
# feature com trabalho não commitado; o pull --ff-only falhou e os registros
# ficaram só no disco local.
# Regra: rodada de registro só começa em main limpa e sincronizada com origin,
# e só termina com commit em branch dados/* + PR mergeado (ou impedimento
# declarado). Nunca deixar registro não commitado no clone.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
branch="$(git branch --show-current)"
if [ "$branch" != "main" ]; then
  echo "ERRO: clone na branch '$branch', esperado 'main'." >&2
  echo "Preserve o trabalho (git stash push -u -m preserva-<data>) e volte para main." >&2
  exit 1
fi
if [ -n "$(git status --porcelain)" ]; then
  echo "ERRO: clone com alterações não commitadas:" >&2
  git status --short >&2
  echo "Preserve (stash nomeado) ou commite via branch dados/* antes de registrar." >&2
  exit 1
fi
git fetch -q origin main
if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
  echo "ERRO: main local dessincronizada de origin/main; rode git pull --ff-only." >&2
  exit 1
fi
echo "preflight ok: main limpa e sincronizada ($(git rev-parse --short HEAD))"
