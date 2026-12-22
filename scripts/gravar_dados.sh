#!/usr/bin/env bash
# Grava dados/ na main a partir do Actions. Sem mudança, não faz nada. Falha se o push não entrar.
set -euo pipefail
[ -d dados ] || exit 0
git add dados
git diff --cached --quiet && exit 0
git -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' commit -q -m "$1"
for _ in 1 2 3; do
  git push -q origin HEAD:main && exit 0
  git pull -q --rebase origin main
done
echo '::error::não consegui gravar dados/ na main'; exit 1
