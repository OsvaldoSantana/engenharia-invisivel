# Fase 2 — Testar formato: protocolo dos experimentos E1–E6

Autorizada pelo titular em 27/12/2026. Este documento é o protocolo pré-escrito;
o registro estruturado é `dados/experimentos.json` e a leitura sai na seção
"Experimentos" de `dados/PAINEL.md` (gerada por `src/ei/producao/metricas.py`,
Fase 1). Nada aqui publica em rede social, e o EI-006 (próximo da fila,
homologado) não é alterado por nenhum experimento: ele só recebe etiqueta de
registro quando for postado, como qualquer post.

**Cadência vigente** (titular, 27/12/2026): **1 vídeo a cada 1.000 Views ou a
cada 24 horas do vídeo anterior, o que vier primeiro, sem limite diário**.
Isso substitui o piso/teto do planejamento antigo (72h/1 por dia): a amostra
de um experimento pode fechar em dias se os vídeos baterem 1.000 Views rápido,
mas a decisão continua esperando o D+7 do último post da amostra.

**Base atual** (painel de 27/12/2026, 3 Reels): EI-003 F1 1.501 Views,
skip 21,4%, follows 0,7/1.000, comments 0,7/1.000; EI-014 F3 1.346 Views,
skip 25,3%, follows 0; EI-001 F6 193 Views com 0,9h de idade (imaturo).
Agregado: follows 0,3/1.000, comments 0,3/1.000, shares 0,7/1.000.
É amostra de 3: serve de base de comparação, não de conclusão.

## Regras que valem para os seis

1. **Taxas, não views brutas.** Comparar skip rate, share+save/1.000 Views,
   follows/1.000 Views, comments/1.000 Views e watch time (s e %). Views
   brutas entram só como contexto de tamanho — vídeo mais velho e vídeo que
   estourou não são comparáveis por view.
2. **Mediana por post**, não média: um post que estoura não decide sozinho.
   O painel mostra a mediana das taxas dos posts de cada variante.
3. **No máximo 2 experimentos em paralelo, em fatores ortogonais**
   (ex.: E4 fórmula × E3 CTA). E1 (duração) e E2 (hook) não rodam juntos:
   os dois mexem no skip e a leitura suja. Um post pode pertencer a 2
   experimentos ortogonais ao mesmo tempo — etiquetar os dois (ver "Como
   etiquetar").
4. **Nada conclui com amostra curta.** Abaixo da amostra mínima o painel diz
   "aguardando amostra (n/N)" ou "amostra parcial" e não há vencedor, nem
   "tendência". Leitura intermediária serve para conferir coleta, não para
   mudar formato.
5. **Janela D+1/D+7.** D+1 é leitura operacional (o post entrou? skip
   absurdo? coleta ok?). A decisão de cada experimento só sai com a amostra
   mínima completa **e** o D+7 do último post dela observado. Insights pode
   atrasar até ~48h; métrica ausente fica `null`/`–`, nunca zero inventado.
6. **Critério escrito antes** (abaixo e em `dados/experimentos.json`). Se o
   resultado cair fora do critério, registra-se o que aconteceu e escreve-se
   um critério novo para a próxima rodada — não se move a trave depois.
7. **Confundimento declarado.** CTA novo (E3) está concentrado em roteiros
   mais novos (EI-005/EI-021/lote 3) e a fila do E4 muda a fórmula junto com
   o tema; com esta amostra, efeito de experimento e efeito de tema/período
   não se separam por completo. A decisão é prática ("manter/trocar"), não
   prova estatística.
8. **Homologado não se recorta.** Nenhum experimento edita roteiro/MP4 já
   homologado para virar variante — isso quebra hash e homologação. Variante
   nova nasce em roteiro novo ou em vídeo que já ia ser refeito.

## Como etiquetar um post

Ao registrar o post em `dados/publicacoes.json`, dentro de
`plataformas.<episódio>.instagram`, acrescentar a etiqueta do experimento:

```json
"experimento": "E4",
"variante": "F5"
```

Se o post pertence a dois experimentos ortogonais em paralelo, usar a lista:

```json
"experimentos": [
  {"experimento": "E4", "variante": "F5"},
  {"experimento": "E3", "variante": "cta-serie-meio"}
]
```

O painel agrupa por essas etiquetas usando a última observação de cada Reel.
Post etiquetado ainda sem observação conta na amostra com taxas `–`.
Etiqueta com experimento fora de `dados/experimentos.json` aparece no painel
como "(sem registro)" para o erro de digitação não sumir em silêncio.
`posts[]` em `dados/experimentos.json` é espelho de conferência (episódio +
variante), atualizado pelo operador; quem manda na leitura é a etiqueta em
`publicacoes.json`.

## Os seis experimentos

### E1 — Duração 50s vs. 86s · status: planejado

- **Hipótese:** corte de ~50s mantém os segundos assistidos e dobra o %
  assistido em relação ao corte atual de ~86s, sem piorar skip nem
  share+save.
- **Desenho:** alternar roteiros equivalentes nos dois cortes (menos cenas de
  contexto, mesma revelação), 6 posts por corte. Os cortes de 50s nascem em
  roteiro novo; não recortar homologado. Atenção: <60s perde a recompensa do
  TikTok Creator Rewards (secundário) e >90s sai do limite documentado de
  Reel no Facebook — a decisão é pela leitura do Instagram, com esse custo
  declarado.
- **Métrica primária:** share+save/1.000 Views (mediana), skip como trava.
  Secundárias: Average watch time (s e %), follows/1.000.
- **Amostra mínima:** 12 posts (6+6). **Janela:** D+1 leitura, D+7 decisão.
- **Critério pré-escrito:** adotar o corte com maior mediana de
  share+save/1.000 sem piorar a mediana de skip; empate de share+save →
  50s (mais barato de produzir).

### E2 — Hook de 3s · status: planejado

- **Hipótese:** pergunta/contradição visual + texto na tela no frame 1 reduz
  o Reels skip rate em relação à abertura atual.
- **Desenho:** mesmo formato e duração aproximada, abertura nova vs. abertura
  atual (título repetido), 6+6 alternando na fila. Não rodar junto com o E1.
- **Métrica primária:** Reels skip rate % (mediana). Secundárias: Average
  watch time, share+save/1.000.
- **Amostra mínima:** 12 posts (6+6). **Janela:** D+1 leitura, D+7 decisão.
- **Critério pré-escrito:** adotar o hook novo se a mediana de skip dele
  ficar abaixo da do controle **e** pelo menos 4 dos 6 posts novos ficarem
  abaixo da mediana do controle. Sem isso, manter a abertura atual.

### E3 — CTA/loop · status: preparado

- **Hipótese:** follow de série no meio, após o primeiro payoff, converte
  mais que o "Agora me conta?" no fim; pergunta binária vai no comentário
  fixado, junto da fonte.
- **Desenho:** 8 posts com CTA novo etiquetados, contra a base atual
  (EI-001/EI-003/EI-014; follows/1.000 agregado de 0,3). O CTA novo já está
  nos roteiros EI-005, EI-021 e EI-026..EI-035 (Fase 0) e entra quando eles
  postarem — sem re-render dos homologados e sem tocar no EI-006. Final em
  loop ecoando a abertura quando couber. A pergunta binária fixada já vale
  para todos os posts (ato de postagem), então ela não é a variante: a
  variante é o follow no meio + loop.
- **Métrica primária:** follows/1.000 Views (mediana). Comments/1.000 é
  secundária e **não decide** (é o sinal menos importante e o mais raro).
- **Amostra mínima:** 8 posts com CTA novo (a base não conta).
  **Janela:** D+1 leitura, D+7 decisão.
- **Critério pré-escrito:** manter o CTA novo se a mediana de follows/1.000
  dos 8 sair do ~zero da base (mediana > 0 e acima do agregado atual de
  0,3/1.000).

### E4 — Fórmulas intercaladas · status: em_coleta

- **Hipótese:** a fila concentrada em F3 não ensina nada; intercalar fórmulas
  revela quais geram share+save e follows por 1.000 Views.
- **Desenho:** fila já intercalada na Fase 0 (`config/canal.json`), EI-006
  primeiro e intocado. Etiquetar cada post com a fórmula como variante.
  Comparação primária entre **F1/F2/F5/F6**, pelo menos 3 posts de cada uma;
  F3/F4 entram como observação e não fecham a amostra. Na fila atual isso
  leva mais que 12 posts (nos 12 primeiros: F2 3, F3/F4/F5/F6 2 cada, F1 1)
  — a amostra fecha quando a quarta fórmula-alvo bater 3, não no 12º post.
- **Métrica primária:** share+save/1.000 e follows/1.000 por fórmula
  (mediana). Secundárias: skip, Average watch time.
- **Amostra mínima:** 12 posts nas fórmulas-alvo (3 por fórmula).
  **Janela:** D+1 leitura, D+7 decisão.
- **Critério pré-escrito:** priorizar as 2 melhores fórmulas no lote
  seguinte. Nenhuma conclusão de fórmula com menos de 3 posts.

### E5 — Série nomeada · status: planejado

- **Hipótese:** série numerada e reconhecível ("Raio-X da sua casa #01…")
  cria motivo para seguir: o seguidor sabe o que ganha ao seguir.
- **Desenho:** invólucro visual/capa/título padronizado em 6 posts de temas
  domésticos ainda não preparados, comparados aos posts fora de série do
  mesmo período. Não renomear/recapar homologado para forçar a série.
- **Métrica primária:** follows/1.000 Views (mediana). Secundárias: profile
  activity, share+save/1.000.
- **Amostra mínima:** 6 posts de série (o controle é o período).
  **Janela:** D+1 leitura, D+7 decisão.
- **Critério pré-escrito:** manter o invólucro se a mediana de follows/1.000
  dos 6 ficar acima da dos posts fora de série do mesmo período.

### E6 — "Isso aguenta?" · status: planejado

- **Hipótese:** quiz com pausa antes do cálculo gera comentário de posição e
  send: o espectador aposta antes do veredito.
- **Desenho:** formato F2 com barra de carga até o veredito + pergunta
  binária fixada, em 4 posts produzidos para o formato. F2 comum da fila
  (EI-007/EI-002) **não** conta automaticamente: só entra quem tiver a pausa
  e a barra do quiz. Base de comentários: 0,3/1.000 agregado, 0,7/1.000 no
  melhor post (EI-003).
- **Métrica primária:** comments/1.000 Views (mediana), skip como trava.
  Secundárias: shares/1.000, follows/1.000.
- **Amostra mínima:** 4 posts. **Janela:** D+1 leitura, D+7 decisão.
- **Critério pré-escrito:** virar formato recorrente se a mediana de
  comments/1.000 superar 0,7/1.000 (maior taxa atual) sem piorar a mediana
  de skip em relação aos F2 comuns do período.

## Sequência sugerida (máx. 2 em paralelo)

| Rodada | Em paralelo | Por quê |
|---|---|---|
| Agora | E4 (fila intercalada) + E3 (CTA nos roteiros novos) | Já estão no material; fórmula × CTA são ortogonais. Etiquetar os dois quando coincidirem. |
| Depois | E2 (hook) ou E1 (duração), um de cada vez, + E5 se houver tema doméstico | E1×E2 sujam o skip um do outro. |
| Por último | E6 (quiz) | Exige produção do formato (pausa + barra); entra quando houver roteiro próprio. |

Com a cadência vigente (1.000 Views ou 24h, sem limite diário), o piso é
1 post/dia e a amostra de 8–12 posts fecha em até ~2 semanas no piso — mas a
decisão espera o D+7 do último post, e post que estoura acelera a fila sem
acelerar a leitura. Queimar estoque em rajada não antecipa conclusão.

## Schema de `dados/experimentos.json`

```json
{
  "versao": 1,
  "atualizado_em": "2026-12-27",
  "nota": "…",
  "experimentos": [
    {
      "id": "E1",
      "nome": "Duração 50s vs. 86s",
      "hipotese": "…",
      "desenho": "…",
      "metrica_primaria": "…",
      "metricas_secundarias": ["…"],
      "amostra_minima": 12,
      "criterio_decisao": "…",
      "janela": "D+1 leitura operacional; D+7 decisão",
      "status": "planejado",
      "variantes": [
        {"id": "50s", "nome": "corte de ~50s", "amostra_minima": 6}
      ],
      "posts": []
    }
  ]
}
```

- `amostra_minima`: total de posts etiquetados para poder decidir; é a soma
  das `amostra_minima` das variantes que contam.
- Variante com `amostra_minima: null` é base/controle/observação: aparece no
  painel se etiquetada, mas não conta para fechar a amostra.
- `status`: `planejado` (desenho pronto, material ainda não), `preparado`
  (material pronto, nenhum post), `em_coleta` (posts etiquetados entrando),
  `concluido` (critério aplicado e decisão registrada aqui), `pausado`.
- `posts[]`: espelho de conferência `{"episodio": "ei-…", "variante": "…"}`;
  a leitura do painel vem das etiquetas em `dados/publicacoes.json`.
- Ao concluir um experimento, registrar a decisão e os números que a
  sustentam neste documento, e mudar o `status` no JSON. Experimento novo
  entra com critério pré-escrito antes do primeiro post etiquetado.
