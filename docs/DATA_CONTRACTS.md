# Contratos de dados v1

A fonte normativa dos formatos EI-00 são `schemas/*.json`. JSON Schema Draft 2020-12, campos desconhecidos proibidos, timestamp UTC ISO 8601, valores monetários BRL em centavos inteiros, IDs estáveis, versões imutáveis. Validador verifica também invariantes semânticas e relacionais. Fixtures não constituem aprovação.

| Contrato | Chave | Relações e significado |
|---|---|---|
| source | source_id | URL e status de verificação/licença |
| claim | claim_id | sources; condições e modelo |
| topic | topic_id | claims; objeto/fenômeno/pergunta/descoberta |
| script | script_id | topic e segmentos com claims |
| scene_manifest | manifest_id | script, frames contíguos, operações tipadas e ativos |
| job | job_id | episódio, etapa, versão e chave idempotente |
| publication | publication_id | episódio, plataforma, conta e recibo |
| metric_observation | observation_id | publicação, métrica, janela, estado e proveniência |
| cost_event | cost_id | operação, episódio, estado e centavos |
| decision | decision_id | experimento, versões, status, evidência e rollback |
| policy | policy_version | limites e autorizações específicas |

## Modelo relacional de EI-01

topics 1:N scripts; scripts 1:N segments; claims N:M sources e segments; episodes N:1 scripts; episodes 1:N scenes e publications; scenes N:M assets versionados; publications 1:N metric_observations; experiments 1:N assignments, cada assignment referencia episódio; strategies 1:N versions; decisions referenciam protocolo, evidência e versão anterior; jobs, audit_events, cost_events, revenue_events e qa_reports referenciam episódio/execução.

Unicidade: (platform, account_id, external_id) quando presente; (episode_id, platform, account_id, publication_version); (topic_id, script_version); idempotency_key; operação financeira; identidade de observação (publicação, fonte, métrica, janela, período, tentativa/versionamento). Integridade referencial via FKs. Valores ausentes NULL com motivo; não são zero. Correções preservam trilha na medida permitida pela política de retenção/exclusão.

Schemas não comprovam factualidade nem autorização de origem. Portões EI-01+ devem buscar registros persistidos, conferir assinaturas/proveniência e validar a associação entre QA, mídia e identidade do destino. Nunca confiar apenas no campo `approved` fornecido pelo chamador.
