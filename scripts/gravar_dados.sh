#!/usr/bin/env bash
# Grava dados/ na main a partir do Actions. Sem mudança, não faz nada. Falha se o push não entrar.
# --exato: só grava se a main não andou desde o checkout. Se andou, falha e não troca código nem roteiro no disco.
set -euo pipefail
# commit e rebase precisam da identidade; o runner não tem nenhuma
export GIT_AUTHOR_NAME='github-actions[bot]' GIT_COMMITTER_NAME='github-actions[bot]'
export GIT_AUTHOR_EMAIL='41898282+github-actions[bot]@users.noreply.github.com'
export GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
EXATO=; [ "${1:-}" = --exato ] && { EXATO=1; shift; }
[ -d dados ] || exit 0
git add dados
git diff --cached --quiet && exit 0
git commit -q -m "$1"
if [ -n "$EXATO" ]; then
  git push -q origin HEAD:main && exit 0
  git reset -q --hard HEAD~1
  echo '::error::a main mudou durante a execução; reserva não gravada e nada será enviado'; exit 1
fi
for _ in 1 2 3; do
  git push -q origin HEAD:main && exit 0
  git pull -q --rebase origin main
done
echo '::error::não consegui gravar dados/ na main'; exit 1
