#!/usr/bin/env bash
# Grava dados/ na main a partir do Actions. Sem mudança, não faz nada. Falha se o push não entrar.
set -euo pipefail
# commit e rebase precisam da identidade; o runner não tem nenhuma
export GIT_AUTHOR_NAME='github-actions[bot]' GIT_COMMITTER_NAME='github-actions[bot]'
export GIT_AUTHOR_EMAIL='41898282+github-actions[bot]@users.noreply.github.com'
export GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
[ -d dados ] || exit 0
git add dados
git diff --cached --quiet && exit 0
git commit -q -m "$1"
for _ in 1 2 3; do
  git push -q origin HEAD:main && exit 0
  git pull -q --rebase origin main
done
echo '::error::não consegui gravar dados/ na main'; exit 1
