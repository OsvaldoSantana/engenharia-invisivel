# ADRs da fundação

Status: propostas de arquitetura aceitas para a fundação local; revisar com evidências.

| ID | Escolha | Razão e gatilho de revisão |
|---|---|---|
| 001 | Monólito modular | Menos custo operacional; separar somente com gargalo medido. |
| 002 | Manifesto declarativo e allowlist | Segurança e repetibilidade; expandir vocabulário mediante teste. |
| 003 | SQLite local | Simplicidade; migrar se concorrência ou host distribuído exigirem. |
| 004 | Fila persistente e máquina de estados | Retomada sem dependência de sessão; implementar no EI-01. |
| 005 | Adaptadores oficiais | Conformidade; acesso não concedido implica bloqueio, não scraping. |
| 006 | VTK referência, não motor definitivo | EI-P0 medido em Linux; benchmark comparativo obrigatório. |
| 007 | Estatística antes de ML | Evitar sobreajuste; avaliar por coortes temporais. |
| 008 | Estratégias versionadas | Rollback e auditabilidade; sem autoedição de código. |
| 009 | Portões eliminatórios e testes externos | Autoavaliação de IA não prova qualidade. |
| 010 | Local e gratuito primeiro | Hardware e licença de uso pendentes; sem contratação. |
| 011 | Política fail-closed | Orçamento zero, publicação/coleta desligadas até autorização. |
| 012 | Base própria separada de dados de APIs | Permissão por finalidade, não inferida de OAuth. |
| 013 | CI manual | Evitar uso não autorizado de minutos e segredos. |
