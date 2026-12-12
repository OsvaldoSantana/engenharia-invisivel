# Engenharia Invisível — regras do repositório

Gerente e implementador: Claude. Titular: Osvaldo Santana. Desde 12/12/2026, quando Claude assumiu a gestão, valem estas regras.

## Objetivo
Canal de Shorts sobre engenharia do dia a dia, com animação procedural em código e sem gerar imagens. Do roteiro à publicação, roda sozinho no GitHub Actions: sem aprovação manual, sem PC ligado e sem sessão do Claude. Termo de abertura: `docs/PROJECT_CHARTER.md`. Plano: `docs/IMPLEMENTATION_PLAN.md`.

## Como trabalhar
- No início de cada sessão, auditar os PRs abertos e fechados, as branches e as execuções do Actions.
- Um implementador só: Claude. O ChatGPT está pausado e não faz push nem abre PR. Se voltar, cada PR dele passa pela revisão do Claude antes do merge.
- Fazer PRs pequenos contra `main`, sem empilhar. Um PR, um marco ou submarco. Merge só com `python scripts/check.py` verde.
- Apagar a branch depois do merge. O Osvaldo roda o comando no PowerShell, porque o proxy da sessão bloqueia a exclusão.
- Não criar portão, documento ou pacote que dependa de revisor humano, painel ou especialista: a verificação é por QA automático. Ressalva técnica vai uma vez, no documento do marco, e não se repete em todo arquivo.
- Pode reaproveitar código da Tronqueira (publicação, rotinas no Actions). Contas, chaves, orçamento e dados ficam separados.
- Nenhum segredo no Git: chaves só em GitHub Secrets.
- Gasto pago só dentro do teto em `config/policy.json`. Se algo cobrado der resultado incerto, ele não é repetido sem conciliar antes.
- Passos que dependem do Osvaldo (contas, chaves, cliques) vão clique a clique, um passo por vez; os de Git vão como comandos de PowerShell.
