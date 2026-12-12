# Auditoria de passagem de gestão — 12/12/2026

Auditor: Claude. Base: main `847dc9c` antes dos merges de hoje.

## Estado encontrado
- Repositório privado criado em 07/12. 22 PRs em 3,5 dias, todos implementados pelo ChatGPT. 17 já estavam mesclados, a maioria minutos depois de abertos e sem revisão.
- Main verde com 282 testes (1 pulado) e cerca de 5,7 mil linhas de Python.
- Abertos: #18 a #22 empilhados, cada um contendo o anterior, e o #15 independente. Com o #22 a suíte tem 360 testes, todos verdes; conferi rodando aqui.
- Nenhum segredo encontrado no Git (busca por padrões de chave na main e nos heads abertos). 0 issues. A CI nunca rodou.
- Uma branch sem PR: `ei072/alternativa-graficos-cientificos` (`2dd8701`), candidata alternativa do EI-07.2 superada pela direção visual integrada. Será apagada.
- Gasto real: zero. O canary do piloto Claude (US$ 0,30 aprovados) não rodou. A chave pessoal foi rejeitada pelo formato e apareceu no terminal ou no chat; tem de ser revogada.

## Produto
38 pautas candidatas, 3 com knowledge pack (pressão na caixa-d'água, torque na maçaneta, macaco hidráulico), 9 ganchos escritos sem IA e 3 rascunhos Full HD de 60 a 78 s. Esses rascunhos têm voz formântica eSpeak e animação a 10 Hz repetida até 30 fps, e ficaram fora do Git. Nenhum estava publicável e não havia canal.

## Diagnóstico
Engenharia sólida: hashes, testes e proteção de custo. As prioridades, porém, estavam invertidas. O termo v0.1 excluía criar o canal e publicar, a política estava em R$ 0, faltavam 9 pacotes até a publicação e vários portões exigiam revisores humanos que uma operação de uma pessoa não tem. Do jeito que estava, o projeto não chegaria ao ar. É o mesmo padrão do NEXUS na Tronqueira.

## Ações de hoje
- #22 mesclado (merge commit `b935e85`). Com isso #18 a #21 ficaram marcados como mesclados. Depois, #15 (`e7f9a56`). Main com 362 testes verdes.
- Decisões do titular: canal real 100% automatizado, reuso da Tronqueira permitido, gestão e escolha do implementador delegadas ao Claude. O ChatGPT foi pausado.
- Termo v0.2, plano v0.2 (marcos M0 a M6), ADRs 014 a 020 e `CLAUDE.md`.
- Pendente: o titular apagar as branches (o proxy bloqueia a exclusão) e revogar a chave exposta.
