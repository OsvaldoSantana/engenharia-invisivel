# Arquitetura de referência

## Contexto e fronteiras

Titular controla política e autorizações. Orquestrador coordena módulos, sem efeitos externos diretos fora dos adaptadores. Fornecedores recebem apenas dados permitidos; renderizador recebe manifesto declarativo, nunca código livre. Operação local primeiro; uso da máquina Dell depende de autorização e teste.

```mermaid
flowchart TD
  CTRL[Controle e politica] --> ORCH[Orquestrador]
  ORCH --> RADAR[Radar e pesquisa]
  RADAR --> NARR[Narrativa e revisao]
  NARR --> DIR[Diretor e manifesto]
  DIR --> REND[Render e composicao]
  REND --> QA[QA]
  QA --> PUB[Publicadores autorizados]
  PUB --> COL[Coleta e conciliacao]
  COL --> OBS[Base restrita de plataformas]
  ORCH <--> DB[SQLite local e fila]
  REND --> OBJ[Artefatos por hash]
  NARR --> OWN[Dados proprios]
  QA --> OWN
  OWN --> LEARN[Experimentos e aprendizagem]
  OBS -. somente uso expressamente permitido .-> LEARN
  LEARN --> DEC[Decisao versionada]
  DEC --> CTRL
```

## Módulos e limites

| Módulo | Entrada | Saída | Responsabilidade |
|---|---|---|---|
| core | configuração e solicitação | política e auditoria | autorização, reserva, relógio, identificadores |
| orchestrator | tarefa persistida | transição e recibo | lease, retries, retomada |
| radar | acervos e pesquisa permitida | oportunidades | descoberta/deduplicação |
| knowledge | fontes | claims | escopo, unidades, verificação |
| narrative | pauta e claims | versões e segmentos | competição, seleção, revisão |
| director | roteiro, áudio e ativos | manifesto | timeline em frames e ações permitidas |
| render | manifesto e ativos | mídia | execução sem rede por padrão, cache |
| quality | pacote de produção | parecer | ciência, técnica, áudio, originalidade |
| publish | mídia QA e autorização | recibo | idempotência/reconciliação |
| collectors | publicação e janela | observações | proveniência, cobertura, cotas |
| analytics | conjuntos permitidos | relatórios | estatística e diagnóstico |
| learning | protocolo e evidência permitida | decisão | promoção/rollback |
| commerce | evento próprio | receita/custo | conciliação e atribuição |

## Persistência e consistência (EI-01)

SQLite local com foreign_keys=ON, WAL em disco local, transações curtas, backup consistente pela API de backup e restauração testada. Um processo escritor lógico; workers reivindicam tarefas atomicamente. Base externa em armazenamento separado com ACL e expiração, backups submetidos a política. Mídia e cache fora do Git, hashes SHA-256 e escrita temporária seguida de rename; não registrar conclusão antes de confirmar bytes. Migrações incrementais e testadas. Tokens fora de arquivos versionados; logs redigidos. Operações externas fora de transação: reserva e intent persistidos antes da chamada, recibo conciliado depois. Se resposta incerta, bloquear repetição. Não prometer exactly-once sem suporte do fornecedor.

## Execução

Python 3.12; JSON Schema 2020-12 como contrato de fronteira (validador EI-00); SQLite e CLI primeiro; interface HTTP/UI só depois de fatia integrada. VTK é referência já medida; Three.js e Blender devem competir. FFmpeg/ffprobe para composição. CI manual, sem secrets, sem produção. Execução periódica futura exige host autorizado disponível. Monólito modular, adaptadores substituíveis, sem microserviços.
