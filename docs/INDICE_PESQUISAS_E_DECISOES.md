# Índice pesquisas ↔ decisões ↔ código

Pesquisa completa vive no Notion (banco Pesquisas, decisão do Osvaldo em
30/dez/2026: "Quero que registre suas pesquisas lá"). Este índice é a ponte:
o que cada pesquisa concluiu, o que foi adotado/descartado e onde isso virou
código, QA ou experimento neste repo. Pesquisa sem aplicação crítica não
entra — regra do Osvaldo em 30/dez/2026.

| Pesquisa (Notion) | Tema | Decisão | Onde está no repo |
|---|---|---|---|
| PESQ-34 | 10 repos GitHub de jogo 3D; animação clay 3D procedural | Repos de jogo NÃO servem; clay 3D não agora (sem GPU, gargalo é direção de arte) | `docs/adr/0003-decisoes-2026-12-30.md` |
| PESQ-35 | Wan 2.2 × Higgsfield; motion 2D placas/palavra gigante | Wan/Higgsfield inviável sem GPU; direção de arte ADOTADA com rigor | `docs/DIRECAO_ARTE_RIGOR.md`, `src/ei/producao/direcao_arte.py`, PR #136 |
| PESQ-36 | Lote 13 Reels IA/Claude Code | Série, capa-cartaz, cético, objeto-documento, variante de vencedor | `docs/PADRAO_PESQ36_37.md`, PR #143–#148, experimentos E9/E10 |
| PESQ-37 | Lote 11 canais produzidos por IA | IP serializado > meme alheio; follow nasce de continuação | idem PESQ-36; `docs/MINI_SERIE_PREDIO.md`, `docs/CETICO_SEU_ACHISMO.md` |
| PESQ-38 | "Claude surdo": Openverse, SFX Kit, Earshot | Adotar SFX Kit (CC0); testar Earshot como QA de áudio | pendente de implementação (ver dívida) |
| PESQ-39 | Top 10 repos edição de vídeo (lista reciclada) | Testar HyperFrames, rea-video, ffmpeg-skill; descartar OpenMontage (AGPL) | pendente de teste |
| PESQ-40 | microsoft/TokenEconomizer | Testar com medição ao voltar ao Claude | pendente de teste |

Ferramentas de cota (Graphify, Ponytail lite, Context Mode, TokenEconomizer):
testar uma por vez, medindo tarefa repetida antes/depois. RTK descartado
(medição independente ~zero). Nada instalado sem medição.

## Decisões de produção de 30/dez/2026

Ver `docs/adr/0003-decisoes-2026-12-30.md`. Resumo: Capitão Prancheta Viva
(conceito C), objeto pela geometria real, QA de planos e de roteiro,
mini-série PARTE n/N, Seu Achismo, capa-cartaz, variante E9, fila intercalada
lote 5/normal (E7), voz pernambucana em avaliação (não adotada).
