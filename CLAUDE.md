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

## Atualização de governança — 27/12/2026 (Fase 0)

O histórico acima fica como registro; onde esta seção conflitar com ele, vale esta seção.

- **Claude sem cota desde 27/12/2026.** A dependência de um único fornecedor/modelo se materializou (risco R10/R15). **Muse assumiu a operação, as postagens e a revisão** do canal a partir dessa data, até decisão contrária do titular. Se a cota do Claude voltar, papéis são redistribuídos por decisão do titular, não por retorno automático ao desenho anterior.
- **Produtor × revisor, sem auto-homologação.** Quem produz um vídeo (roteiro, cena, render, legenda) não homologa o próprio trabalho. A homologação continua exigindo revisor diferente do produtor, parecer citando o hash do MP4 (`docs/M4_PUBLICACAO.md`). Nomear o revisor independente viável é decisão do titular (Fase 0, item 0.4) e segue pendente.
- **Limitação da revisão por IA.** Revisão feita por outro modelo de IA não é auditoria humana independente. Se produtor e revisor forem do mesmo fornecedor ou da mesma família de modelo, a limitação é maior (erros e vieses correlacionados) e deve ser declarada explicitamente no parecer. O código confere existência e hash do parecer, não a autoria nem a independência real de quem revisou.
- **Abertura e fila (01/01/2027, `docs/DESEMPENHO_2027-01-01.md`):** pergunta ou número no quadro zero; bordão nunca antes. Roteiro novo de direção rigor usa `abertura: limpa` na cena 0. Os 16 próximos da fila são de abertura antiga: não refazer em papel antes do resultado do E11. Cada um ainda precisa de homologação.
- **Cadência (titular, 29/12/2026, mantida em 01/01/2027: "Manter a cada 3 horas"):** postar o próximo vídeo a cada 1.000 Views do vídeo anterior **ou** 3h após ele, com piso de 3h, **sem limite diário**. Registrado em `config/canal.json` (`cadencia`, `publicacao.por_dia: null`). Substitui qualquer regra de no máximo 1 post/dia.
- **Registro multiplataforma e declaração de IA:** ver `docs/M4_PUBLICACAO.md` e `dados/publicacoes.json` (`plataformas`, `declaracao_ia`). Antes de postar, conferir `ja_publicado()` na plataforma de destino.
- **Claude de volta (01/01/2027, 21h, pedido do titular):** analisar o período do Muse, corrigir, otimizar e inovar com foco em monetização. Claude volta a implementar; o parecer de cada vídeo continua sendo de quem não o produziu.
- **Formato obra (`docs/FORMATO_OBRA.md`):** roteiro novo declara `"formato": "obra"` (falha, conserto, nova falha, surpresa no fim) e passa por `trama.py`, sem bordão, confissão, opinião ou veredito em 5 s. Cada vídeo com desenho próprio.
- **Parar antes de gastar estoque:** três posts seguidos abaixo de 20 s de tempo médio assistido param a fila (`dados/PAINEL.md`).
