# Painel mínimo — Engenharia Invisível (29/12/2026 15:00 BRT)

Gerado por `python -m ei.producao.metricas` a partir da última observação de cada Reel no
Instagram (`dados/publicacoes.json`). Taxas por 1.000 Views; `–` = métrica indisponível, não zero.
Vídeos têm idades diferentes e Views continuam crescendo: comparar taxa, não view bruta.

| Vídeo | Fórmula | Dur. | Idade | Views | Likes/1k | Comments/1k | Shares/1k | Saves/1k | Follows/1k | Average watch time | Reels skip rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ei-001-pum-mundial | F6 | 85 s | 50.1 h | 1676 | 25.7 | 0 | 1.8 | 1.2 | 0.6 | 36 s | 29.2% |
| ei-002-caixa-dagua-laje | F2 | 88 s | 26.5 h | 1447 | 42.2 | 0.7 | 0.7 | 0 | 0 | 36 s | 20.2% |
| ei-003-ciclovia-tim-maia | F1 | 85 s | 67.1 h | 1506 | 28.6 | 0.7 | 0.7 | 0.7 | 0.7 | 32 s | 21.5% |
| ei-004-pilar-redondo-ou-quadrado | F2 | 90 s | 4 h | 722 | 23.5 | 0 | 0 | 0 | 0 | 34 s | 26.8% |
| ei-006-pilar-dentro-do-rio | F5 | 89 s | 48.5 h | 148 | 6.8 | 0 | 0 | 0 | 0 | 18 s | 35.3% |
| ei-007-tabua-deitada-ou-em-pe | F2 | 83 s | 38.7 h | 137 | 7.3 | 0 | 0 | 0 | 0 | 13 s | 31.7% |
| ei-008-tampa-de-bueiro-redonda | F3 | 81 s | 33.2 h | 1413 | 46 | 0.7 | 0 | 2.1 | 0 | 37 s | 26.2% |
| ei-009-lago-ou-piscina-na-barragem | F3 | 87 s | 22.5 h | 139 | 36 | 0 | 0 | 0 | 0 | 17 s | 23% |
| ei-014-elefante-ou-salto-fino | F3 | 82 s | 60.4 h | 1353 | 26.6 | 0 | 0.7 | 0 | 0 | 24 s | 25.2% |
| ei-021-quanto-pesa-uma-nuvem | F6 | 86 s | 18.5 h | 954 | 52.4 | 0 | 0 | 2.1 | 0 | 22 s | 31.7% |
| ei-022-descarga-ao-mesmo-tempo | F6 | 83 s | 35.5 h | 1297 | 20.8 | 0 | 0 | 0 | 0 | 30 s | 23.2% |
| ei-024-ponte-que-balancava | F4 | 84 s | 29.8 h | 639 | 26.6 | 0 | 0 | 0 | 0 | 29 s | 22.6% |
| ei-025-predios-tortos-de-santos | F1 | 86 s | 43.4 h | 1405 | 39.9 | 0 | 1.4 | 0.7 | 0 | 32 s | 30.9% |
| ei-026-guindaste-cresce-sozinho | F5 | 80 s | 0.5 h | 49 | 0 | 0 | 0 | 0 | 0 | – | 0% |
| ei-027-torre-de-pisa | F4 | 83 s | 14.5 h | 1393 | 23 | 0 | 0 | 0 | 0.7 | 38 s | 30% |

## Agregado

15 vídeo(s), 14278 Views somadas (idades diferentes; Viewers não se soma entre posts).
Taxas agregadas por 1.000 Views: likes 31.8, comments 0.2, shares 0.6, saves 0.6, follows 0.2.

## Hooks (primeira fala)

- ei-001-pum-mundial (F6): “E se todo mundo do planeta peidasse ao mesmo tempo?”
- ei-002-caixa-dagua-laje (F2): “Sabe quanto pesa uma caixa-d'água de mil litros em cima da laje?”
- ei-003-ciclovia-tim-maia (F1): “Como uma onda conseguiu arrancar uma ciclovia de concreto?”
- ei-004-pilar-redondo-ou-quadrado (F2): “Pilar redondo ou quadrado: qual aguenta mais?”
- ei-006-pilar-dentro-do-rio (F5): “Como fazem um pilar de ponte dentro do rio?”
- ei-007-tabua-deitada-ou-em-pe (F2): “Tábua deitada ou em pé: qual dobra menos?”
- ei-008-tampa-de-bueiro-redonda (F3): “Por que a tampa do bueiro é redonda?”
- ei-009-lago-ou-piscina-na-barragem (F3): “O que empurra mais uma barragem: um lago gigante ou uma piscina?”
- ei-014-elefante-ou-salto-fino (F3): “Quem aperta mais o chão: um elefante ou um salto fino?”
- ei-021-quanto-pesa-uma-nuvem (F6): “Quanto pesa uma nuvem?”
- ei-022-descarga-ao-mesmo-tempo (F6): “E se o Brasil inteiro desse descarga junto?”
- ei-024-ponte-que-balancava (F4): “Por que tem peso pendurado em mola dentro desta ponte?”
- ei-025-predios-tortos-de-santos (F1): “Por que os prédios de Santos são tortos?”
- ei-026-guindaste-cresce-sozinho (F5): “Como o guindaste da obra foi parar lá em cima?”
- ei-027-torre-de-pisa (F4): “Por que a Torre de Pisa não cai?”

## Experimentos

Protocolo e critério pré-escrito em `docs/FASE2_EXPERIMENTOS.md`; registro em `dados/experimentos.json`. Taxas = mediana por post; decisão só com a amostra mínima completa e D+7 do último post. Abaixo disso, nada conclui.

### E1 — Duração 50s vs. 86s (planejado)

aguardando amostra (0/12) · métrica primária: share+save/1.000 Views (mediana por post), com Reels skip rate como trava

### E2 — Hook de 3s (planejado)

aguardando amostra (0/12) · métrica primária: Reels skip rate % (mediana por post)

### E3 — CTA/loop (preparado)

aguardando amostra (0/8) · métrica primária: follows/1.000 Views (mediana por post)

### E4 — Fórmulas intercaladas (em_coleta)

amostra parcial (8/12) — não concluir · métrica primária: share+save/1.000 Views e follows/1.000 Views por fórmula (mediana por post)

| Variante | Posts | Views (soma) | Share+Save/1k | Follows/1k | Comments/1k | Skip mediano | Watch mediano |
|---|---|---|---|---|---|---|---|
| F1 | 1/3 | 1405 | 2.1 | 0 | 0 | 30.9% | 32 s |
| F2 | 3/3 | 2306 | 0 | 0 | 0 | 26.8% | 34 s |
| F5 | 2/3 | 197 | 0 | 0 | 0 | 17.6% | 18 s |
| F6 | 2/3 | 2251 | 1.1 | 0 | 0 | 27.4% | 26 s |
| F3 | 2/– | 1552 | 1.1 | 0 | 0.3 | 24.6% | 27 s |
| F4 | 2/– | 2032 | 0 | 0.3 | 0 | 26.3% | 33.5 s |

### E5 — Série nomeada (planejado)

aguardando amostra (0/6) · métrica primária: follows/1.000 Views (mediana por post)

### E6 — "Isso aguenta?" (planejado)

aguardando amostra (0/4) · métrica primária: comments/1.000 Views (mediana por post), com Reels skip rate como trava

## O que ainda não dá para concluir

- Amostra de 15 vídeo(s): nenhuma fórmula, hook ou duração “venceu”. Comparação por fórmula pede ≥3 posts por fórmula (Fase 2, E4).
- Vídeo com poucas horas no ar tem skip rate e Average watch time imaturos; Insights pode atrasar até ~48 h.
- Follows/1k perto de zero com descoberta forte é o gargalo a testar (CTA de série, E3/E5), não prova de que o conteúdo é ruim.
- D+1/D+7 só fecham quando a coleta diária observa o vídeo depois de 24 h/168 h; até lá ficam `null` no registro.
