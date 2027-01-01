# Operação de registros — postagem e coleta (incidente 28/12/2026)

## Causa raiz

Em 27–28/12/2026 as rodadas horárias de postagem gravaram
`dados/publicacoes.json` e `dados/experimentos.json` no clone compartilhado
`~/workspace/engenharia-invisivel`, que estava parado na branch
`carisma/nome-capitao-prancheta` com trabalho de carisma/lote 5 não commitado.
Nenhuma rodada tinha passo de commit/PR, então os registros de 7 posts
(EI-006, EI-025, EI-007, EI-022, EI-008, EI-024, EI-002) existiam só no disco
local, e a coleta diária falhou no `git pull --ff-only`.

## Correção (fluxo obrigatório de toda rodada que grava registro)

1. **Preflight**: `scripts/preflight_registro.sh` — exige branch `main`,
   árvore limpa e `HEAD == origin/main`. Se falhar: preservar o trabalho com
   `git stash push -u -m preserva-<data>-<motivo>` (nunca descartar), voltar
   para `main`, `git pull --ff-only`, reaplicar só os registros.
2. **Conferir antes de postar**: `PYTHONPATH=src python3 -m
   ei.producao.publicacao pode-postar ID --plataforma instagram --arquivo
   X.mp4`. Se sair NÃO POSTAR, parar.
3. **Registrar** (postagem ou `PYTHONPATH=src python3 -m ei.producao.metricas`).
4. **Gravar**: branch `dados/<motivo>-<AAAA-MM-DD>`, commit só dos arquivos de
   registro/painel, PR e merge na mesma rodada. Registro não commitado ao fim
   da rodada = rodada incompleta; declarar o impedimento exato.
5. **Provar**: `git status` limpo em `main` sincronizada após o merge.

Trabalho de feature (carisma, lote novo) não usa o clone de operação: branch
própria via PR, sem deixar o clone parado nela entre rodadas.
