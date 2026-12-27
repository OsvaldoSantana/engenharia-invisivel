# Painel mínimo — Engenharia Invisível (27/12/2026 14:29 BRT)

Gerado por `python -m ei.producao.metricas` a partir da última observação de cada Reel no
Instagram (`dados/publicacoes.json`). Taxas por 1.000 Views; `–` = métrica indisponível, não zero.
Vídeos têm idades diferentes e Views continuam crescendo: comparar taxa, não view bruta.

| Vídeo | Fórmula | Dur. | Idade | Views | Likes/1k | Comments/1k | Shares/1k | Saves/1k | Follows/1k | Average watch time | Reels skip rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ei-001-pum-mundial | F6 | 85 s | 1.4 h | 686 | 23.3 | 0 | 0 | 0 | 0 | 32 s | 13.3% |
| ei-003-ciclovia-tim-maia | F1 | 85 s | 18.3 h | 1501 | 28.6 | 0.7 | 0.7 | 0.7 | 0.7 | 32 s | 21.4% |
| ei-014-elefante-ou-salto-fino | F3 | 82 s | 11.6 h | 1346 | 26.7 | 0 | 0.7 | 0 | 0 | 24 s | 25.3% |

## Agregado

3 vídeo(s), 3533 Views somadas (idades diferentes; Viewers não se soma entre posts).
Taxas agregadas por 1.000 Views: likes 26.9, comments 0.3, shares 0.6, saves 0.3, follows 0.3.

## Hooks (primeira fala)

- ei-001-pum-mundial (F6): “E se todo mundo do planeta peidasse ao mesmo tempo?”
- ei-003-ciclovia-tim-maia (F1): “Como uma onda conseguiu arrancar uma ciclovia de concreto?”
- ei-014-elefante-ou-salto-fino (F3): “Quem aperta mais o chão: um elefante ou um salto fino?”

## Experimentos

Protocolo e critério pré-escrito em `docs/FASE2_EXPERIMENTOS.md`; registro em `dados/experimentos.json`. Taxas = mediana por post; decisão só com a amostra mínima completa e D+7 do último post. Abaixo disso, nada conclui.

### E1 — Duração 50s vs. 86s (planejado)

aguardando amostra (0/12) · métrica primária: share+save/1.000 Views (mediana por post), com Reels skip rate como trava

### E2 — Hook de 3s (planejado)

aguardando amostra (0/12) · métrica primária: Reels skip rate % (mediana por post)

### E3 — CTA/loop (preparado)

aguardando amostra (0/8) · métrica primária: follows/1.000 Views (mediana por post)

### E4 — Fórmulas intercaladas (em_coleta)

aguardando amostra (0/12) · métrica primária: share+save/1.000 Views e follows/1.000 Views por fórmula (mediana por post)

### E5 — Série nomeada (planejado)

aguardando amostra (0/6) · métrica primária: follows/1.000 Views (mediana por post)

### E6 — "Isso aguenta?" (planejado)

aguardando amostra (0/4) · métrica primária: comments/1.000 Views (mediana por post), com Reels skip rate como trava

## O que ainda não dá para concluir

- Amostra de 3 vídeo(s): nenhuma fórmula, hook ou duração “venceu”. Comparação por fórmula pede ≥3 posts por fórmula (Fase 2, E4).
- Vídeo com poucas horas no ar tem skip rate e Average watch time imaturos; Insights pode atrasar até ~48 h.
- Follows/1k perto de zero com descoberta forte é o gargalo a testar (CTA de série, E3/E5), não prova de que o conteúdo é ruim.
- D+1/D+7 só fecham quando a coleta diária observa o vídeo depois de 24 h/168 h; até lá ficam `null` no registro.
