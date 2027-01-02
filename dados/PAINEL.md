# Painel mínimo — Engenharia Invisível (01/01/2027 21:36 BRT)

Gerado por `python -m ei.producao.metricas` a partir da última observação de cada Reel no
Instagram (`dados/publicacoes.json`). Taxas por 1.000 Views; `–` = métrica indisponível, não zero.
Vídeos têm idades diferentes: comparar taxa, não view bruta.

## Por ordem de publicação

**QUEDA:** mediana de 109 Views nos últimos 5 posts, contra 659.5 nos 22 anteriores. O painel mostra quando caiu, não por quê.

| Publicado (BRT) | Vídeo | Views | Mediana dos 5 até aqui | Skip | Watch |
|---|---|---|---|---|---|
| 26/12 19:53 | ei-003-ciclovia-tim-maia | 1507 | 1507 | 21.6% | 32.7 s |
| 27/12 02:35 | ei-014-elefante-ou-salto-fino | 1353 | 1430 | 25.2% | 24.1 s |
| 27/12 12:53 | ei-001-pum-mundial | 1677 | 1507 | 29.2% | 36.5 s |
| 27/12 14:28 | ei-006-pilar-dentro-do-rio | 148 | 1430 | 35.3% | 18.9 s |
| 27/12 19:34 | ei-025-predios-tortos-de-santos | 1405 | 1405 | 30.9% | 32.7 s |
| 28/12 00:19 | ei-007-tabua-deitada-ou-em-pe | 137 | 1353 | 31.7% | 13.8 s |
| 28/12 03:29 | ei-022-descarga-ao-mesmo-tempo | 1297 | 1297 | 23.2% | 30.8 s |
| 28/12 05:47 | ei-008-tampa-de-bueiro-redonda | 1413 | 1297 | 26.2% | 37.2 s |
| 28/12 09:11 | ei-024-ponte-que-balancava | 639 | 1297 | 22.6% | 29.8 s |
| 28/12 12:30 | ei-002-caixa-dagua-laje | 1448 | 1297 | 20.2% | 36.8 s |
| 28/12 16:28 | ei-009-lago-ou-piscina-na-barragem | 139 | 1297 | 23% | 17.2 s |
| 28/12 20:29 | ei-021-quanto-pesa-uma-nuvem | 982 | 982 | 32% | 22.2 s |
| 29/12 00:29 | ei-027-torre-de-pisa | 1397 | 982 | 30% | 38.6 s |
| 29/12 11:01 | ei-004-pilar-redondo-ou-quadrado | 1261 | 1261 | 25% | 36.1 s |
| 29/12 14:29 | ei-026-guindaste-cresce-sozinho | 680 | 982 | 30.4% | 21.5 s |
| 29/12 18:29 | ei-015-predio-alto-balanca | 201 | 982 | 29.6% | 24.9 s |
| 29/12 20:10 | ei-048-varal-roupa-molhada | 135 | 680 | 37% | 10.7 s |
| 29/12 23:30 | ei-028-todo-mundo-pula | 147 | 201 | 42.9% | – |
| 30/12 03:29 | ei-049-telha-de-barro | 119 | 147 | 39.1% | 9 s |
| 30/12 13:52 | ei-010-macaneta-longe-da-dobradica | 142 | 142 | 28.2% | 15.6 s |
| 30/12 17:29 | ei-050-baldes-piscina-olimpica | 129 | 135 | 50% | 10 s |
| 30/12 21:29 | ei-032-ponte-de-pedra-sem-cola | 104 | 129 | 55.9% | 9.5 s |
| 31/12 01:29 | ei-051-panela-de-pressao | 109 | 119 | 65.7% | 5.3 s |
| 31/12 04:31 | ei-005-fresta-da-ponte | 109 | 109 | 41.6% | 12.2 s |
| 31/12 18:10 | ei-052-ponte-rio-niteroi | 106 | 109 | 62.4% | 4.9 s |
| 31/12 21:29 | ei-029-chuveiro-pouca-agua | 132 | 109 | 42.4% | 12.3 s |
| 01/01 00:30 | ei-053-itaipu-vertedouro | 116 | 109 | 47.7% | 5.2 s |

## Tempo médio assistido

Regra: 20 s ou mais. Associação medida depois do fato; quem foi distribuído também foi visto por outro público.

| Tempo médio | Posts | Views (mediana) | Passaram de 600 Views |
|---|---|---|---|
| 20 s ou mais | 13 | 1353 | 12 de 13 |
| menos de 20 s | 13 | 129 | 0 de 13 |

**PARE A FILA:** os últimos 3 posts ficaram abaixo de 20 s. Troque o formato antes do próximo.

Seguidores: 0.24 por 1.000 Views. Neste ritmo, 500 seguidores pedem cerca de 2.1 milhão(ões) de Views.

## Por estilo de abertura

Estilos em `src/ei/producao/abertura.py`. Associação, não prova: os estilos saíram em datas diferentes.

| Abertura | Posts | Skip mediano | Skip mín.–máx. | Watch mediano | Passaram de 600 Views |
|---|---|---|---|---|---|
| antiga | 18 | 28.7% | 20.2%–42.9% | 29.8 s | 12 de 18 |
| capitao | 2 | 38% | 37%–39.1% | 9.8 s | 0 de 2 |
| papel | 7 | 50% | 41.6%–65.7% | 9.5 s | 0 de 7 |

**PARE A ABERTURA "papel":** os últimos 3 posts perderam 42.4% ou mais nos 3 primeiros segundos. Reveja a cena 0 antes de postar outro assim.

## Por vídeo

| Vídeo | Fórmula | Dur. | Idade | Views | Likes/1k | Comments/1k | Shares/1k | Saves/1k | Follows/1k | Average watch time | Reels skip rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ei-001-pum-mundial | F6 | 85 s | 128.2 h | 1677 | 25.6 | 0 | 1.8 | 1.2 | 0.6 | 36.5 s | 29.2% |
| ei-002-caixa-dagua-laje | F2 | 88 s | 104.5 h | 1448 | 42.1 | 0.7 | 0.7 | 0 | 0 | 36.8 s | 20.2% |
| ei-003-ciclovia-tim-maia | F1 | 85 s | 145.1 h | 1507 | 28.5 | 0.7 | 0.7 | 0.7 | 0.7 | 32.7 s | 21.6% |
| ei-004-pilar-redondo-ou-quadrado | F2 | 90 s | 82 h | 1261 | 24.6 | 0 | 0.8 | 0 | 0 | 36.1 s | 25% |
| ei-005-fresta-da-ponte | F3 | 91 s | 40.5 h | 109 | 9.2 | 0 | 0 | 0 | – | 12.2 s | 41.6% |
| ei-006-pilar-dentro-do-rio | F5 | 89 s | 126.6 h | 148 | 6.8 | 0 | 0 | 0 | 0 | 18.9 s | 35.3% |
| ei-007-tabua-deitada-ou-em-pe | F2 | 83 s | 116.7 h | 137 | 7.3 | 0 | 0 | 0 | 0 | 13.8 s | 31.7% |
| ei-008-tampa-de-bueiro-redonda | F3 | 81 s | 111.2 h | 1413 | 46 | 0.7 | 0 | 2.1 | 0 | 37.2 s | 26.2% |
| ei-009-lago-ou-piscina-na-barragem | F3 | 87 s | 100.6 h | 139 | 36 | 0 | 0 | 0 | 0 | 17.2 s | 23% |
| ei-010-macaneta-longe-da-dobradica | F3 | 82 s | 55.2 h | 142 | 35.2 | 0 | 0 | 0 | 0 | 15.6 s | 28.2% |
| ei-014-elefante-ou-salto-fino | F3 | 82 s | 138.4 h | 1353 | 26.6 | 0 | 0.7 | 0 | 0 | 24.1 s | 25.2% |
| ei-015-predio-alto-balanca | F3 | 89 s | 74.6 h | 201 | 24.9 | 0 | 0 | 0 | 0 | 24.9 s | 29.6% |
| ei-021-quanto-pesa-uma-nuvem | F6 | 86 s | 96.5 h | 982 | 56 | 0 | 0 | 2 | 1 | 22.2 s | 32% |
| ei-022-descarga-ao-mesmo-tempo | F6 | 83 s | 113.5 h | 1297 | 20.8 | 0 | 0 | 0 | 0 | 30.8 s | 23.2% |
| ei-024-ponte-que-balancava | F4 | 84 s | 107.9 h | 639 | 26.6 | 0 | 0 | 0 | 0 | 29.8 s | 22.6% |
| ei-025-predios-tortos-de-santos | F1 | 86 s | 121.5 h | 1405 | 39.9 | 0 | 1.4 | 0.7 | 0 | 32.7 s | 30.9% |
| ei-026-guindaste-cresce-sozinho | F5 | 80 s | 78.5 h | 680 | 33.8 | 0 | 0 | 0 | 0 | 21.5 s | 30.4% |
| ei-027-torre-de-pisa | F4 | 83 s | 92.5 h | 1397 | 22.9 | 0 | 0 | 0 | 0.7 | 38.6 s | 30% |
| ei-028-todo-mundo-pula | F6 | 81 s | 69.5 h | 147 | 27.2 | 0 | 0 | 0 | 0 | – | 42.9% |
| ei-029-chuveiro-pouca-agua | F3 | 85 s | 23.5 h | 132 | 7.6 | 0 | 0 | 0 | – | 12.3 s | 42.4% |
| ei-032-ponte-de-pedra-sem-cola | F5 | 86 s | 47.6 h | 104 | 0 | 0 | 0 | 0 | 0 | 9.5 s | 55.9% |
| ei-048-varal-roupa-molhada | F2 | 72 s | 72.9 h | 135 | 7.4 | 0 | 0 | 0 | 0 | 10.7 s | 37% |
| ei-049-telha-de-barro | F5 | 77 s | 65.6 h | 119 | 16.8 | 0 | 0 | 0 | 0 | 9 s | 39.1% |
| ei-050-baldes-piscina-olimpica | F6 | 84 s | 51.6 h | 129 | 0 | 0 | 0 | 0 | 0 | 10 s | 50% |
| ei-051-panela-de-pressao | F3 | 86 s | 43.5 h | 109 | 0 | 0 | 0 | 0 | 0 | 5.3 s | 65.7% |
| ei-052-ponte-rio-niteroi | F4 | 82 s | 26.9 h | 106 | 9.4 | 0 | 0 | 9.4 | – | 4.9 s | 62.4% |
| ei-053-itaipu-vertedouro | F1 | 81 s | 20.5 h | 116 | 0 | 0 | 0 | 0 | – | 5.2 s | 47.7% |

## Agregado

27 vídeo(s), 17032 Views somadas (idades diferentes; Viewers não se soma entre posts).
Taxas agregadas por 1.000 Views: likes 30.3, comments 0.2, shares 0.5, saves 0.6, follows –.

## Hooks (primeira fala)

- ei-001-pum-mundial (F6): “E se todo mundo do planeta peidasse ao mesmo tempo?”
- ei-002-caixa-dagua-laje (F2): “Sabe quanto pesa uma caixa-d'água de mil litros em cima da laje?”
- ei-003-ciclovia-tim-maia (F1): “Como uma onda conseguiu arrancar uma ciclovia de concreto?”
- ei-004-pilar-redondo-ou-quadrado (F2): “Pilar redondo ou quadrado: qual aguenta mais?”
- ei-005-fresta-da-ponte (F3): “Por que a ponte tem um rasgo no asfalto?”
- ei-006-pilar-dentro-do-rio (F5): “Como fazem um pilar de ponte dentro do rio?”
- ei-007-tabua-deitada-ou-em-pe (F2): “Tábua deitada ou em pé: qual dobra menos?”
- ei-008-tampa-de-bueiro-redonda (F3): “Por que a tampa do bueiro é redonda?”
- ei-009-lago-ou-piscina-na-barragem (F3): “O que empurra mais uma barragem: um lago gigante ou uma piscina?”
- ei-010-macaneta-longe-da-dobradica (F3): “Por que a maçaneta fica longe da dobradiça?”
- ei-014-elefante-ou-salto-fino (F3): “Quem aperta mais o chão: um elefante ou um salto fino?”
- ei-015-predio-alto-balanca (F3): “Prédio alto balança de propósito?”
- ei-021-quanto-pesa-uma-nuvem (F6): “Quanto pesa uma nuvem?”
- ei-022-descarga-ao-mesmo-tempo (F6): “E se o Brasil inteiro desse descarga junto?”
- ei-024-ponte-que-balancava (F4): “Por que tem peso pendurado em mola dentro desta ponte?”
- ei-025-predios-tortos-de-santos (F1): “Por que os prédios de Santos são tortos?”
- ei-026-guindaste-cresce-sozinho (F5): “Como o guindaste da obra foi parar lá em cima?”
- ei-027-torre-de-pisa (F4): “Por que a Torre de Pisa não cai?”
- ei-028-todo-mundo-pula (F6): “E se todo mundo pulasse ao mesmo tempo?”
- ei-029-chuveiro-pouca-agua (F3): “Por que menos água deixa o chuveiro mais quente?”
- ei-032-ponte-de-pedra-sem-cola (F5): “Por que essa ponte sem cola não cai?”
- ei-048-varal-roupa-molhada (F2): “Bora fazer a conta! Isso aguenta? Varal cheio de roupa molhada.”
- ei-049-telha-de-barro (F5): “Bora fazer a conta! Como a telha de barro não vaza na chuva?”
- ei-050-baldes-piscina-olimpica (F6): “Bora fazer a conta! Quantos baldes enchem uma piscina olímpica inteira?”
- ei-051-panela-de-pressao (F3): “Bora fazer a conta! Por que a panela de pressão apita sem parar?”
- ei-052-ponte-rio-niteroi (F4): “Bora fazer a conta! A ponte Rio–Niterói cresce no calor?”
- ei-053-itaipu-vertedouro (F1): “Bora fazer a conta! Itaipu despeja quantas piscinas por segundo?”

## Experimentos

Protocolo e critério pré-escrito em `docs/FASE2_EXPERIMENTOS.md`; registro em `dados/experimentos.json`. Taxas = mediana por post; decisão só com a amostra mínima completa e D+7 do último post. Abaixo disso, nada conclui.

### E1 — Duração 50s vs. 86s (planejado)

aguardando amostra (0/12) · métrica primária: share+save/1.000 Views (mediana por post), com Reels skip rate como trava

### E2 — Hook de 3s (preparado)

aguardando amostra (0/12) · métrica primária: Reels skip rate % (mediana por post)

### E3 — CTA/loop (preparado)

aguardando amostra (0/8) · métrica primária: follows/1.000 Views (mediana por post)

### E4 — Fórmulas intercaladas (em_coleta)

amostra parcial (8/12) — não concluir · métrica primária: share+save/1.000 Views e follows/1.000 Views por fórmula (mediana por post)

| Variante | Posts | Views (soma) | Share+Save/1k | Follows/1k | Comments/1k | Skip mediano | Watch mediano |
|---|---|---|---|---|---|---|---|
| F1 | 1/3 | 1405 | 2.1 | 0 | 0 | 30.9% | 32.7 s |
| F2 | 3/3 | 2846 | 0.7 | 0 | 0 | 25% | 36.1 s |
| F5 | 2/3 | 828 | 0 | 0 | 0 | 32.8% | 20.2 s |
| F6 | 2/3 | 2279 | 1 | 0.5 | 0 | 27.6% | 26.5 s |
| F3 | 3/– | 1753 | 0 | 0 | 0 | 26.2% | 24.9 s |
| F4 | 2/– | 2036 | 0 | 0.3 | 0 | 26.3% | 34.2 s |

### E5 — Série nomeada (planejado)

aguardando amostra (0/6) · métrica primária: follows/1.000 Views (mediana por post)

### E6 — "Isso aguenta?" (planejado)

aguardando amostra (0/4) · métrica primária: comments/1.000 Views (mediana por post), com Reels skip rate como trava

### E7 — Intercalação lote 5 / Capitão Prancheta (pausado)

amostra parcial (11/12) — não concluir · métrica primária: follows/1.000 Views por post (mediana lote 5 × mediana fila normal no mesmo período)

| Variante | Posts | Views (soma) | Share+Save/1k | Follows/1k | Comments/1k | Skip mediano | Watch mediano |
|---|---|---|---|---|---|---|---|
| lote5 | 6/6 | 714 | 0 | 0 | 0 | 48.9% | 7.2 s |
| normal | 5/6 | 634 | 0 | 0 | 0 | 42.4% | 12.2 s |

### E9 — Variante de vencedor (EI-001, gancho novo) (preparado)

aguardando amostra (0/1) · métrica primária: share+save/1.000 Views e follows/1.000 Views da variante vs. EI-001 original

### E10 — Mini-serie PARTE n/4 + cetico recorrente (EI-058-061) (preparado)

aguardando amostra (0/4) · métrica primária: follows/1.000 Views agregado das 4 partes vs base 0,25

### E11 — Volta à abertura antiga (preparado)

aguardando amostra (0/8) · métrica primária: posts com mais de 600 Views em 24 h

### E12 — Formato obra que dá errado (preparado)

aguardando amostra (0/8) · métrica primária: Average watch time (s) por post no Instagram e % médio assistido no YouTube (medianas)

## O que ainda não dá para concluir

- Amostra de 27 vídeo(s): nenhuma fórmula, hook ou duração “venceu”. Comparação por fórmula pede ≥3 posts por fórmula (Fase 2, E4).
- Vídeo com poucas horas no ar tem skip rate e Average watch time imaturos; Insights pode atrasar até ~48 h.
- Follows/1k perto de zero com descoberta forte é o gargalo a testar (CTA de série, E3/E5), não prova de que o conteúdo é ruim.
- D+1/D+7 só fecham quando a coleta diária observa o vídeo depois de 24 h/168 h; até lá ficam `null` no registro.
