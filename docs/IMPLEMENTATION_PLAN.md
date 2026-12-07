# Planejamento — EAP, precedências, portões

Esforço preliminar em pessoa-dia (PD, 6 h de trabalho efetivo), sem compromisso de calendário; revisar após EI-01 e benchmark. Dependências externas não inclusas no esforço. Pacotes podem ser paralelos apenas quando contratos e capacidade permitirem. Não confundir esforço de desenvolvimento com janela de observação de 30 dias.

| ID | Predecessor | Entrega | PD hipótese | Aceite |
|---|---|---|---:|---|
| EI-00 | — | fundação, contratos, Git | 1–2 | G0; remoto privado pendente |
| EI-01 | EI-00 | SQLite, fila, estados, livro-caixa | 3–5 | crash/retry/reserva/restore/sem duplicidade |
| EI-02 | EI-01 | radar e taxonomia | 3–5 | prospecção rastreável, duplicatas bloqueadas |
| EI-03 | EI-02 | claims e fontes | 2–4 | alegação sem fonte rejeitada |
| EI-04 | EI-03 | competição de roteiros | 4–7 | 10 temas × 3 abordagens, avaliação cega |
| EI-05 | EI-00 | benchmark | 3–5 | 3 cenas × 3 repetições por motor elegível |
| EI-06 | EI-05 | ativos hidráulicos/mecânicos | 4–8 | licença, geometria e operações testadas |
| EI-07 | EI-04, EI-06 | compilador | 3–5 | manifesto sem código arbitrário |
| EI-08 | EI-07 | áudio, composição | 3–5 | mídia FFprobe e sincronismo |
| EI-09 | EI-08 | QA integrado | 2–4 | portões obrigatórios e regressões |
| EI-10 | EI-01 | Data Hub/coletores | 3–6 | permissões, janelas, cobertura, testes |
| EI-11 | EI-04, EI-10 | motor experimental | 3–5 | semente, protocolo, tratamento de ausências |
| EI-12 | EI-09, EI-11 | três PoCs | 3–6 | G3: vídeos completos e custos medidos |
| EI-13 | EI-12 | publicação | 2–4 | G4: autorização e recibo reconciliado |
| EI-14 | EI-13 | piloto 30 episódios | a dimensionar | G5: D30 consolidado, sem conclusão indevida |
| EI-15 | EI-14 | aprendizagem | a dimensionar | decisão/rollback e evidência |
| EI-16 | EI-14 | teste comercial | a dimensionar | receitas e despesas conciliadas |
| EI-17 | EI-15, EI-16 | escala | a dimensionar | G6: 14 dias observados, aceite do titular |

Sequência de risco: primeiro fatia vertical de um tema com fixtures, depois geração real sob orçamento autorizado; benchmark em paralelo quando hardware permitido. Antes de ampliar acervo a 300 pautas, verificar taxa de aprovação e custo de pesquisa com lote pequeno. M0–M6 são capacidades, não progresso percentual. Critérios de aceite são normativos, estimativas revisáveis. Não contratar, publicar ou coletar dados antes de aprovar respectivas políticas.
