# Painel mínimo — Engenharia Invisível (27/12/2026 13:46 BRT)

Gerado por `python -m ei.producao.metricas` a partir da última observação de cada Reel no
Instagram (`dados/publicacoes.json`). Taxas por 1.000 Views; `–` = métrica indisponível, não zero.
Vídeos têm idades diferentes e Views continuam crescendo: comparar taxa, não view bruta.

| Vídeo | Fórmula | Dur. | Idade | Views | Likes/1k | Comments/1k | Shares/1k | Saves/1k | Follows/1k | Average watch time | Reels skip rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ei-001-pum-mundial | F6 | 85 s | 0.9 h | 193 | 15.5 | 0 | 0 | 0 | 0 | 21 s | 2.2% |
| ei-003-ciclovia-tim-maia | F1 | 85 s | 17.9 h | 1501 | 28.6 | 0.7 | 0.7 | 0.7 | 0.7 | 32 s | 21.4% |
| ei-014-elefante-ou-salto-fino | F3 | 82 s | 11.2 h | 1346 | 26.7 | 0 | 0.7 | 0 | 0 | 24 s | 25.3% |

## Agregado

3 vídeo(s), 3040 Views somadas (idades diferentes; Viewers não se soma entre posts).
Taxas agregadas por 1.000 Views: likes 27, comments 0.3, shares 0.7, saves 0.3, follows 0.3.

## Hooks (primeira fala)

- ei-001-pum-mundial (F6): “E se todo mundo do planeta peidasse ao mesmo tempo?”
- ei-003-ciclovia-tim-maia (F1): “Como uma onda conseguiu arrancar uma ciclovia de concreto?”
- ei-014-elefante-ou-salto-fino (F3): “Quem aperta mais o chão: um elefante ou um salto fino?”

## O que ainda não dá para concluir

- Amostra de 3 vídeo(s): nenhuma fórmula, hook ou duração “venceu”. Comparação por fórmula pede ≥3 posts por fórmula (Fase 2, E4).
- Vídeo com poucas horas no ar tem skip rate e Average watch time imaturos; Insights pode atrasar até ~48 h.
- Follows/1k perto de zero com descoberta forte é o gargalo a testar (CTA de série, E3/E5), não prova de que o conteúdo é ruim.
- D+1/D+7 só fecham quando a coleta diária observa o vídeo depois de 24 h/168 h; até lá ficam `null` no registro.
