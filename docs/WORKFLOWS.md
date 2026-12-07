# Fluxos e máquinas de estados

## Esteira e saída

DISCOVERED → SCREENED → RESEARCHED → TOPIC_APPROVED → SCRIPT_APPROVED → SCENES_READY → PREVIEW_APPROVED → RENDERED → QA_APPROVED. Saídas: oportunidade, candidato deduplicado, knowledge pack, aprovação, roteiro versionado, manifesto, preview, mídia, QA. O produto só avança após validação e persistência do recibo. Aprovação técnica não equivale a autorização de publicar.

Publicações têm máquina independente por plataforma/conta: DRAFT → SCHEDULED → SUBMITTING → PUBLISHED → OBSERVING → EVALUATED; SUBMITTING → RECONCILIATION_REQUIRED → PUBLISHED ou DRAFT (somente após ausência confirmada). Cancelamento antes de efeito externo; rejeição técnica não apaga histórico. Episódio não perde QA porque uma rede está bloqueada.

Bloqueios da tarefa são ortogonais ao estágio: PENDING, RUNNING, RETRY_WAIT, BLOCKED_BUDGET, BLOCKED_ASSET, BLOCKED_AUTH, REVIEW_REQUIRED, RECONCILIATION_REQUIRED, SUCCEEDED, FAILED, CANCELLED. Conservar etapa e hash da entrada; job lease expira após interrupção. Falha transitória: retry com backoff e jitter, no máximo 3 tentativas; falha permanente: revisão. Não repetir efeitos incertos. Reedição exige nova versão, invalidação apenas dos descendentes dependentes e novo QA.

## Comandos futuros (EI-01+)

1. `discover` → triagem → pesquisa → aprovação de pauta.
2. `script` → 3 candidatos → verificação → seleção; máximo de 2 rodadas de revisão.
3. `plan` → áudio e alinhamento → manifesto com frame final exclusivo → preview.
4. `render` → cache, render, composição → QA → artefato imutável.
5. `publish` → autorização por conta e mídia → intent → upload → recibo/reconciliação.
6. `collect` → job por métrica/janela → observação ou motivo de ausência → relatório.
7. `evaluate` → verificar elegibilidade de dados → protocolo → decisão → promoção/rollback.

## Agenda proposta, não ativa

Saúde 06h, coletas vencidas continuamente com cotas, seleção 07h, renderização quando houver capacidade, distribuição 12h/18h somente estoque QA e autorização, backup 22h. Fuso America/Sao_Paulo na agenda, instantes persistidos UTC. Estoque <30 pautas prioriza pesquisa; <10 reduz ritmo; zero suspende. Host desligado implica atraso registrado, não backfill fictício.
