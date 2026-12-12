# Plano — v0.2 (marcos até o canal no ar)

Versão 0.2.0 | 12/12/2026. Substitui a EAP EI-00 a EI-17 da v0.1. Dos pacotes antigos ficam EI-00 a EI-08 (fundação, radar, conhecimento, narrativa, render, ativos, compilador e audiovisual), integrados na main. Os pacotes EI-09 a EI-17 foram cancelados e entram nos marcos abaixo. Cada marco é um PR pequeno contra a main. As datas são hipóteses que dependem da cota semanal do Claude.

| Marco | Entrega | Aceite | Depende de |
|---|---|---|---|
| M0 | Gestão: auditoria, termo v0.2, este plano, regras do repositório | PR mesclado, branches antigas apagadas | — |
| M1 | Voz neural local: Piper pt_BR (faber medium) no lugar do eSpeak, sintetizada por frase com tempos medidos no PCM | 3 pautas re-geradas, gate de áudio do termo aprovado, licença do modelo registrada | M0 |
| M2 | Animação a 30 Hz reais (sem o hold 3x), legenda queimada no estilo Shorts, corte de 45 a 60 s, gancho nos 2 primeiros segundos | 3 vídeos aprovados no QA de mídia; quadros-chave conferidos pelo Claude | M1 |
| M3 | Render no GitHub Actions: workflow que instala VTK, Piper e FFmpeg, gera o vídeo e guarda o artefato | 1 execução verde no Actions, minutos por Short medidos | M2 |
| M4 | Publicação automática no YouTube pela API, com reuso da Tronqueira: agenda, idempotência no store do EI-01 e recibo conciliado | **P1**: primeiro Short publicado sem intervenção | M3 + canal e credenciais criados pelo titular |
| M5 | Pauta e roteiro automáticos: radar → claims → roteiro por API dentro do teto, mais o QA automático completo do termo | estoque de 14 dias gerado sozinho; custo por Short medido | M4 + teto aprovado |
| M6 | Métricas: coleta D+1, D+7 e D+28 pela API do YouTube; relatório semanal; regras de ajuste de tema e gancho | **P2**: 14 dias contínuos | M5 |

## Ações do titular (cada uma terá passo a passo clique a clique quando chegar a hora)
1. Revogar a chave da Anthropic que apareceu no terminal ou no chat (PR #15). Urgente, independente dos marcos.
2. Apagar as branches mescladas (comandos no PR do M0).
3. Antes do M4: criar o canal no YouTube e o projeto OAuth no Google Cloud. Os segredos ficam no GitHub Secrets.
4. Antes do M5: aprovar o teto mensal e criar uma chave da Anthropic separada para o EI.

## Riscos que mudam o plano
- **Minutos do Actions.** Repositório privado divide a franquia gratuita da conta com a Tronqueira. Medir no M3. Se faltar, avaliar tornar este repositório público, já que ele não guarda segredo.
- **Qualidade da voz.** Se o Piper soar artificial demais, testar outro modelo local antes de considerar voz paga.
- **Formato.** O VTK pode parecer "técnico demais" para Shorts. O P3 mede isso; antes dele, não trocar de motor.
- **Conteúdo inautêntico (YPP).** Cada Short tem pauta e descoberta própria (deduplicação) e visual gerado a partir do modelo físico da pauta, não de modelo de slide.
