# EI-02.4 — Originalidade editorial: benchmark exploratório e triagem

## Contrato e limites

Duplicata, neste estudo, significa mesma descoberta educacional central, mesmo que o objeto ou a pergunta mude. Mesmo fenômeno com descoberta distinta não é automaticamente duplicata. A unidade de decisão é o par; encaminhar ambos os candidatos para revisão, nunca excluir ou aprovar automaticamente. `not_flagged_unreviewed` não significa originalidade comprovada. `QG-RADAR-DEDUP-SCREEN` é um subportão de QG-01, prova cobertura e encaminhamento da triagem, não aprova QG-01 completo nem libera produção. A triagem é offline; não altera SQLite, catálogo, ranking ou orçamento. Preservar deduplicação canônica e registros de duplicatas do intake anterior.

## Benchmark

`research/radar/dedup_pairs.tsv` contém 48 pares autorais: 12 âncoras reais do catálogo, quatro variantes construídas por âncora, duas equivalentes e duas distintas (incluindo negativos difíceis). Seis grupos/24 pares dev e seis grupos/24 pares teste, sem reuso de identidade ou pergunta literal entre splits. Cada rótulo tem justificativa; não são pares coletados de canais nem anotados por avaliadores independentes. Vocabulário e exemplos foram elaborados pelo mesmo implementador, inclusive termos de teste: o split impede ajuste numérico de limiar com rótulos de teste, mas não elimina viés de construção. Não tratar métricas como generalização ou homologação produtiva.

Métodos: igualdade de identidade canônica ou pergunta normalizada; Jaccard de trigramas de caracteres; híbrido conceitual determinístico (35% igualdade de fenômeno, 45% igualdade de descoberta, 5% objeto, 15% lexical, com aliases fixos e igualdade exata como fallback). Não é embedding. Grade pré-especificada de 0,25 a 0,85 em passos 0,10; escolher maior F1 dev, desempate por recall e limiar mais alto; congelar e medir no teste. Reportar TP/FP/FN/TN, precisão, recall, F1 e IDs de erros. Não medir desempenho da união conservadora como se fosse o híbrido isolado.

| Método | Limiar | TP | FP | FN | TN | Precisão | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Exato | 1,00 | 6 | 0 | 6 | 12 | 100% | 50% | 66,7% |
| Lexical | 0,25 | 2 | 3 | 10 | 9 | 40% | 16,7% | 23,5% |
| Híbrido conceitual | 0,75 | 10 | 0 | 2 | 12 | 100% | 83,3% | 90,9% |

Erros do híbrido T18 (sustentação/momento) e T22 (inércia térmica/capacidade de armazenar calor). São falhas reais no corpus construído; não ajustar aliases após observar esses resultados e chamar o mesmo teste de independente. Baseline lexical insuficiente. A precisão de 100% resulta de apenas 10 positivos previstos; não garante ausência de falsos positivos em produção.

## Operação e QA

Executar todas as combinações sem repetição do catálogo retido (38 × 37 / 2 = 703). Sinalizar pares por união dos métodos calibrados exploratoriamente, e por fenômeno igual (mesmo com descoberta distinta). Manter candidatos sinalizados em `review_required`; os demais `not_flagged_unreviewed`. Nenhuma exclusão ou aprovação. Hash do relatório de triagem e do catálogo, critérios de cobertura, quarentena e ausência de aprovação/exclusão automática. Alteração de artefato invalida QA anterior; não autentica revisor. A integração ao orquestrador real será posterior. Custos externos zero.

Executar `python scripts/check.py` e `PYTHONPATH=src python -m ei.dedup --as-of 2026-12-07 --report logs/dedup.json` (PowerShell: `$env:PYTHONPATH = "src"`). Saída deve ser arquivo novo. Resultado local Linux/Python 3.13.5: 129 testes (117 anteriores + 12 novos), 703 pares, 5 sinalizados, 0 aprovações, 0 exclusões, subportão de triagem pass. Windows e revisão independente pendentes. Relatório não autoriza produção, treinamento ou coleta.

## Próximo passo / portões pendentes

EI-02.4b: revisão humana cega de pares reais e variantes, pelo menos dois anotadores, adjudicação de discordâncias, teste prospectivo separado por famílias. Comparar embedding multilíngue local com licença, versão e hash de pesos revisados, offline após aquisição autorizada, medir RAM/latência e comparar erros com método conceitual. Não há pesos/modelo disponíveis no ambiente atual; nenhum benchmark neural executado. Não aprovar originalidade automaticamente. EI-02.5: seleção editorial com QA QG-01 completo e evidência de demanda elegível; EI-03: claims e QG-02 científico. QA independente, compatibilidade Windows/Python 3.12 e coleta de interesse real seguem abertos.
