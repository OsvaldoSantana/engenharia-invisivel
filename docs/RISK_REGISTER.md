# Registro de riscos

Escala qualitativa inicial, sem dados de frequência. Responsável de decisão: titular; responsáveis de implementação a definir.

| ID | Risco | Prob./impacto | Controle / gatilho |
|---|---|---|---|
| R01 | Roteiros pouco atrativos | alta/crítico | avaliação cega antes de escala |
| R02 | Aparência insuficiente | alta/alto | benchmark comparativo e teste humano |
| R03 | Explosão do catálogo | alta/alto | medir reutilização e esforço por ativo |
| R04 | Receita inexistente | alta/crítico | teste comercial, não assumir RPM |
| R05 | Dados enviesados ou amostra pequena | alta/alto | protocolo, blocos, coortes, incerteza |
| R06 | APIs e políticas restritivas | alta/alto | segregação e default-deny |
| R07 | Dell/GPU/uso corporativo | média/alto | autorização, GPU e desempenho reais |
| R08 | Complexidade prematura | média/alto | monólito e fatia vertical |
| R09 | Conteúdo repetitivo | média/crítico | deduplicação por descoberta e revisão |
| R10 | Dependência de IA/quotas | média/alto | adaptadores, limite, estoque |
| R11 | Duplicidade/cobrança após crash | média/crítico | intent/reserva/recibo e reconciliação |
| R12 | Credenciais ou dados no Git | média/crítico | .gitignore, scanner, CI read-only |
| R13 | Perda de banco | média/crítico | backup consistente e restauração |
| R14 | Criação remota indisponível | observado/alto | bundle local, criação privada pelo titular |
