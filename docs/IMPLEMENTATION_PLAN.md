# Plano — v0.2 (marcos até o canal no ar)

Versão 0.2.0 | 12/12/2026. Substitui a EAP EI-00 a EI-17 da v0.1. Dos pacotes antigos ficam EI-00 a EI-08 (fundação, radar, conhecimento, narrativa, render, ativos, compilador e audiovisual), integrados na main. Os pacotes EI-09 a EI-17 foram cancelados e entram nos marcos abaixo. Cada marco é um PR pequeno contra a main. As datas são hipóteses que dependem da cota semanal do Claude.

| Marco | Entrega | Aceite | Depende de |
|---|---|---|---|
| M0 | Gestão: auditoria, termo v0.2, este plano, regras do repositório | PR mesclado, branches antigas apagadas | — |
| M1 | Voz neural local: Piper pt_BR (faber medium) no lugar do eSpeak, sintetizada por frase com tempos medidos no PCM | 3 pautas re-geradas, gate de áudio do termo aprovado, licença do modelo registrada | M0 |
| M2 | Animação a 30 Hz reais (sem o hold 3x), legenda queimada no estilo Shorts, 60 a 150 s, gancho no 1º segundo e visão de raio-x | 3 vídeos aprovados no QA de mídia; quadros-chave conferidos pelo Claude | M1 |
| M3 | Render no GitHub Actions (`.github/workflows/estoque.yml`): instala Piper, cairo, FFmpeg e Inter, gera o vídeo, roda o QA e guarda o artefato | 1 execução verde no Actions, minutos por Short medidos | M2 |
| M4 | Publicação automática no YouTube pela API, com reuso da Tronqueira: agenda, idempotência no store do EI-01 e recibo conciliado | **P1**: primeiro Short publicado sem intervenção | M3 + canal e credenciais criados pelo titular |
| M5 | Pauta e roteiro automáticos: radar → claims → roteiro por API dentro do teto, mais o QA automático completo do termo | estoque de 14 dias gerado sozinho; custo por Short medido | M4 + teto aprovado |
| M6 | Métricas: coleta D+1, D+7 e D+28 pela API do YouTube; relatório semanal; regras de ajuste de tema e gancho | **P2**: 14 dias contínuos | M5 |

## Dependências do titular e contornos (12/12)
| Dependência | Contorno | Parte que resta ao titular |
|---|---|---|
| Revogar a chave exposta (PR #15) | Nenhum da parte do Claude: sem acesso ao Console nem a navegador nesta sessão. A chave foi rejeitada pelo piloto antes de chegar à rede e não será usada no EI | Apagar a chave no Console (30 s) |
| Apagar branches mescladas | Workflow de limpeza bloqueado pelo modo automático (contornaria a restrição do proxy); depende de aprovação | Aprovar o workflow, ou ligar "Automatically delete head branches" uma vez |
| Canal + OAuth do YouTube (M4) | Reusar o projeto do Google Cloud da Tronqueira (API já ativa) e autorizar por código no celular (google.com/device); se o escopo não for aceito nesse fluxo, um link de consentimento único | Criar o canal e autorizar uma vez, ~3 min no celular |
| Teto + chave Anthropic (M5) | Estoque de roteiros escrito pelo Claude nas sessões, sem API e sem custo; a API entra só quando o estoque baixar de 14 dias. GitHub Models não serve: foi descontinuado em jul/2026 | Nenhuma até o estoque acabar |

**Situação em 22/12:** código do M4 e do M6 pronto ([M4_PUBLICACAO.md](M4_PUBLICACAO.md)); falta o canal e a autorização. O M6 foi adiantado para antes do M5: a pauta automática precisa saber o que funcionou. Voz com sotaque pausada (timbre parecido demais com o de pessoas reais).

## Ajuste depois do M1
O caminho crítico é o **roteiro**, não a voz. Os 9 roteiros do EI-04 são acadêmicos e cheios de ressalvas, e isso derruba a retenção num Short. A cadeia EI-03→EI-08 está travada por hashes de evidência histórica, então trocar o texto quebra a verificação. Por isso o M2 passa a ser:
- **M2a**: um caminho de produção leve (`ei.producao`), que recebe roteiro + cenas declarativas e reaproveita os ativos, a cinemática, o Stage VTK, a voz Piper e a mixagem, sem depender dos artefatos congelados;
- **M2b**: 3 roteiros para testar fórmulas da [estratégia de conteúdo](ESTRATEGIA_CONTEUDO.md): "Isso aguenta?" (caixa-d'água na laje), mistério do cotidiano (chuveiro esfria na descarga) e caso real (Citicorp);
- **M2c**: layout de Short (visual grande, sem faixas de rascunho, legenda queimada) a 30 Hz reais.

## Riscos que mudam o plano
- **Minutos do Actions.** Repositório privado divide a franquia gratuita da conta com a Tronqueira. Medir no M3. Se faltar, avaliar tornar este repositório público, já que ele não guarda segredo.
- **Qualidade da voz.** Se o Piper soar artificial demais, testar outro modelo local antes de considerar voz paga.
- **Formato.** O VTK pode parecer "técnico demais" para Shorts. O P3 mede isso; antes dele, não trocar de motor.
- **Conteúdo inautêntico (YPP).** Cada Short tem pauta e descoberta própria (deduplicação) e visual gerado a partir do modelo físico da pauta, não de modelo de slide.
