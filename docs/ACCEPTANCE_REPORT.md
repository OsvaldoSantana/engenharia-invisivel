# Relatorio de aceite EI-00

Data: 07/12/2026. Status: fundacao local validada; G0 remoto pendente.

| Requisito | Evidencia | Estado |
|---|---|---|
| Independencia | raiz Git nova, sem vinculo com Tronqueira | aprovado local |
| Premissas e arquitetura | charter, ADRs, fluxos, plano e riscos | aprovado local |
| Contratos | 11 schemas Draft 2020-12; 10 fixtures ligadas e politica | aprovado local |
| Testes | 42 unittest em Linux/Python 3.13.5, jsonschema 4.26.0 | aprovado local |
| Guardas | regras puras de transicao, idempotencia conceitual, autorizacao e uso de dados | aprovado como especificacao, nao enforcement produtivo |
| EI-P0 | relatorios originais e codigo preservados; SHA256 do MP4 conferido: 7aa153842cbe8a6a9b5fc3477adc0b008b4bf88af1ca636696720a7dcf52e15b | evidencia anterior confirmada; benchmark nao reexecutado |
| CI | workflow manual, read-only, sem segredos | configurado, nao executado no GitHub |
| Windows/Python 3.12/GPU Dell | ambiente alvo, nao testado | pendente |
| GitHub privado | conta OsvaldoSantana confirmada; consulta ao nome retornou 404 (ausente ou inacessivel); conector nao permite criar repositorio | bloqueado |
| Orcamento e publicacao | politica efetiva zero, efeitos externos desativados | aprovado para EI-00 |

Nenhuma API paga, chamada de imagem, publicacao, coleta externa, conta nova ou modificacao da Tronqueira foi realizada. Nao foram executados os testes integrados de EI-01+. A fundacao nao implementa persistencia, fila, reserva transacional ou publicadores. IDs de aprovacoes nos testes sao sinteticos, nao autorizacoes. A promocao real precisa verificar identidade, protocolo e evidencias persistidas, nao confiar em campos JSON do chamador.

## Reproducao

`python scripts/check.py` com dependencias de `requirements.txt`. CI remoto deve ser executado sob autorizacao de uso da cota. Apos criar o repositorio privado, conferir `visibility=private`, main, conteudo e hash do commit; somente entao encerrar G0.
