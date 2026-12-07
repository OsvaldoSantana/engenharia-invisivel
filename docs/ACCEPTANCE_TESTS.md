# Protocolo de aceite

## EI-00 — verificações executáveis

Schemas válidos Draft 2020-12; todos os contratos com fixture; rejeição de campos desconhecidos e tipos errados; referências coerentes; timeline contínua; ações não permitidas rejeitadas; status de métrica ausente não aceita zero; uso externo restrito; orçamento padrão zero; publicação/consulta desligadas; transições inválidas e repetição após resposta incerta bloqueadas; decisões sem evidência não promovidas. Testes sem APIs, mídia, despesas ou dados externos. Git bundle restaurável; repositório remoto privado depende de criação e confirmação.

## EI-01+ — testes especificados, ainda não executados

T-001 interrupção render; T-002 falha após cobrança potencial; T-003 reexecução concluída; T-004 token expirado; T-005 cota esgotada; T-006 backup restaurado; T-007 ultrapassar orçamento; T-008 claim sem fonte; T-009 operação gráfica inválida; T-010 narração longa; T-011 resultado de upload incerto; T-012 métrica indisponível; T-013 exportação restrita; T-014 promoção sem evidência; T-015 rollback. Cada teste deve evidenciar efeito real e estado persistido, não só função pura. Não marcar esses testes completos com os testes de contrato do EI-00.
