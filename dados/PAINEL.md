# Painel mínimo — Engenharia Invisível (28/12/2026 14:18 BRT)

Gerado por `python -m ei.producao.metricas` a partir da última observação de cada Reel no
Instagram (`dados/publicacoes.json`). Taxas por 1.000 Views; `–` = métrica indisponível, não zero.
Vídeos têm idades diferentes e Views continuam crescendo: comparar taxa, não view bruta.

| Vídeo | Fórmula | Dur. | Idade | Views | Likes/1k | Comments/1k | Shares/1k | Saves/1k | Follows/1k | Average watch time | Reels skip rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ei-001-pum-mundial | F6 | 85 s | 25.4 h | 1670 | 25.7 | 0 | 1.8 | 1.2 | 0.6 | 36 s | 29.2% |
| ei-002-caixa-dagua-laje | F2 | 88 s | 1.8 h | 152 | 32.9 | 0 | 0 | 0 | 0 | 29 s | 18.8% |
| ei-003-ciclovia-tim-maia | F1 | 85 s | 42.4 h | 1503 | 28.6 | 0.7 | 0.7 | 0.7 | 0.7 | 32 s | 21.4% |
| ei-006-pilar-dentro-do-rio | F5 | 89 s | 23.8 h | 147 | 6.8 | 0 | 0 | 0 | 0 | 19 s | 34.8% |
| ei-007-tabua-deitada-ou-em-pe | F2 | 83 s | 14 h | 136 | 7.4 | 0 | 0 | 0 | 0 | 13 s | 31.1% |
| ei-008-tampa-de-bueiro-redonda | F3 | 81 s | 8.5 h | 1408 | 46.2 | 0.7 | 0 | 2.1 | 0 | 37 s | 26.1% |
| ei-014-elefante-ou-salto-fino | F3 | 82 s | 35.7 h | 1351 | 26.6 | 0 | 0.7 | 0 | 0 | 24 s | 25.2% |
| ei-022-descarga-ao-mesmo-tempo | F6 | 83 s | 10.8 h | 1292 | 20.9 | 0 | 0 | 0 | 0 | 30 s | 23.1% |
| ei-024-ponte-que-balancava | F4 | 84 s | 5.1 h | 419 | 19.1 | 0 | 0 | 0 | 0 | 20 s | 20.9% |
| ei-025-predios-tortos-de-santos | F1 | 86 s | 18.7 h | 1402 | 39.9 | 0 | 1.4 | 0.7 | 0 | 32 s | 30.8% |

## Agregado

10 vídeo(s), 9480 Views somadas (idades diferentes; Viewers não se soma entre posts).
Taxas agregadas por 1.000 Views: likes 30.1, comments 0.2, shares 0.7, saves 0.7, follows 0.2.

## Hooks (primeira fala)

- ei-001-pum-mundial (F6): “E se todo mundo do planeta peidasse ao mesmo tempo?”
- ei-002-caixa-dagua-laje (F2): “Sabe quanto pesa uma caixa-d'água de mil litros em cima da laje?”
- ei-003-ciclovia-tim-maia (F1): “Como uma onda conseguiu arrancar uma ciclovia de concreto?”
- ei-006-pilar-dentro-do-rio (F5): “Como fazem um pilar de ponte dentro do rio?”
- ei-007-tabua-deitada-ou-em-pe (F2): “Tábua deitada ou em pé: qual dobra menos?”
- ei-008-tampa-de-bueiro-redonda (F3): “Por que a tampa do bueiro é redonda?”
- ei-014-elefante-ou-salto-fino (F3): “Quem aperta mais o chão: um elefante ou um salto fino?”
- ei-022-descarga-ao-mesmo-tempo (F6): “E se o Brasil inteiro desse descarga junto?”
- ei-024-ponte-que-balancava (F4): “Por que tem peso pendurado em mola dentro desta ponte?”
- ei-025-predios-tortos-de-santos (F1): “Por que os prédios de Santos são tortos?”

## Experimentos

Protocolo e critério pré-escrito em `docs/FASE2_EXPERIMENTOS.md`; registro em `dados/experimentos.json`. Taxas = mediana por post; decisão só com a amostra mínima completa e D+7 do último post. Abaixo disso, nada conclui.

### E1 — Duração 50s vs. 86s (planejado)

aguardando amostra (0/12) · métrica primária: share+save/1.000 Views (mediana por post), com Reels skip rate como trava

### E2 — Hook de 3s (planejado)

aguardando amostra (0/12) · métrica primária: Reels skip rate % (mediana por post)

### E3 — CTA/loop (preparado)

aguardando amostra (0/8) · métrica primária: follows/1.000 Views (mediana por post)

### E4 — Fórmulas intercaladas (em_coleta)

amostra parcial (5/12) — não concluir · métrica primária: share+save/1.000 Views e follows/1.000 Views por fórmula (mediana por post)

| Variante | Posts | Views (soma) | Share+Save/1k | Follows/1k | Comments/1k | Skip mediano | Watch mediano |
|---|---|---|---|---|---|---|---|
| F1 | 1/3 | 1402 | 2.1 | 0 | 0 | 30.8% | 32 s |
| F2 | 2/3 | 288 | 0 | 0 | 0 | 25% | 21 s |
| F5 | 1/3 | 147 | 0 | 0 | 0 | 34.8% | 19 s |
| F6 | 1/3 | 1292 | 0 | 0 | 0 | 23.1% | 30 s |
| F3 | 1/– | 1408 | 2.1 | 0 | 0.7 | 26.1% | 37 s |
| F4 | 1/– | 419 | 0 | 0 | 0 | 20.9% | 20 s |

### E5 — Série nomeada (planejado)

aguardando amostra (0/6) · métrica primária: follows/1.000 Views (mediana por post)

### E6 — "Isso aguenta?" (planejado)

aguardando amostra (0/4) · métrica primária: comments/1.000 Views (mediana por post), com Reels skip rate como trava

## O que ainda não dá para concluir

- Amostra de 10 vídeo(s): nenhuma fórmula, hook ou duração “venceu”. Comparação por fórmula pede ≥3 posts por fórmula (Fase 2, E4).
- Vídeo com poucas horas no ar tem skip rate e Average watch time imaturos; Insights pode atrasar até ~48 h.
- Follows/1k perto de zero com descoberta forte é o gargalo a testar (CTA de série, E3/E5), não prova de que o conteúdo é ruim.
- D+1/D+7 só fecham quando a coleta diária observa o vídeo depois de 24 h/168 h; até lá ficam `null` no registro.
