# Fase 2 (Testar) — variantes curtas (E1) e hook/capa (E2), 27/12/2026

Autorizado pelo titular em 27/12/2026. Nada publicado. Nenhum roteiro
existente foi alterado: variantes são arquivos novos, fora da fila e do
estoque, para não quebrar hash de homologado/aprovado nem deslocar o EI-006.

## Convenção

- Roteiro-variante: `roteiros/variantes/<id>-curto.json`, com campo
  `variante.de` apontando o original. O estoque só lê `roteiros/<id>.json`
  dos ids da fila (`estoque.situacao`), e os testes globam `roteiros/*.json`
  sem recursão — a subpasta não entra em estoque, fila nem homologação.
  Ressalva: o workflow de estoque dispara em push na `main` com
  `roteiros/**.json`; ele renderiza só a lista da fila, que não muda.
- MP4 não vai para o repo (`*.mp4` está no `.gitignore`; o estoque guarda
  manifesto + artefato). Os MP4s locais ficam em
  `~/workspace/engenharia-invisivel-post/variantes/<id>/` (MP4, VTT,
  `relatorio.json`, `capa-hook.jpg`), com hashes registrados abaixo.
- QA da variante: `scripts/variantes.py` (fora de `src/ei/producao/` de
  propósito — mexer em `montagem.py` mudaria `estoque.versao()` de todos os
  não homologados). Ele reusa `montagem.medir/sondar/avaliar` sobre o MP4
  pronto e troca só a duração: **45–60 s** em vez de 60–150 s. Pico
  ≤ −1,5 dBTP, LUFS, preto, congelamento, decodificação, 1080×1920, fps,
  legenda e contas continuam os critérios do estoque. O `relatorio.json` do
  render reprova em `duracao_60_150s`/`duracao_do_arquivo` por desenho; quem
  aprova a variante é `scripts/variantes.py qa <pasta>`.
- Antes de postar qualquer variante: decisão do titular de entrar na fila
  (substituindo o longo do mesmo tema, não somando — dois posts do mesmo
  assunto em sequência canibalizam e sujam a leitura do E1) e homologação
  própria sobre o hash do MP4, como manda `docs/M4_PUBLICACAO.md`. Produtor
  destas variantes: Muse; homologador precisa ser outro revisor.

## E1 — cortes curtos criados

Escolha: próximos não homologados da fila, fórmulas distintas, sem cena de
foto, cálculo enxutável sem perder ressalva. EI-027 é a posição 10 (lote 3,
já com CTA novo) e EI-010 a posição 15 (estoque antigo, sem CTA — a variante
ganha o CTA novo sem tocar o original aprovado).

| Variante | De | Cenas/palavras | Duração | LUFS | Pico | QA variante |
|---|---|---|---|---|---|---|
| ei-027-torre-de-pisa-curto (F4) | ei-027 (19 cenas, 252 palavras, 80,72 s no estoque) | 14 / 158 | 58,43 s | −16,2 | −3,7 dBTP | aprovado (16/16 itens) | |
| ei-010-macaneta-curto (F3) | ei-010 (20 cenas, 240 palavras, 82,76 s no estoque) | 14 / 148 | 56,98 s | −16,2 | −3,2 dBTP | aprovado (16/16 itens) |

O que saiu no enxuto, sem perder cálculo/fonte/ressalva (`calculos` idêntico
ao original, conferido por teste): exemplos redundantes (gangorra no EI-010;
"por que não endireitar tudo" e resumo repetido no EI-027) e cenas fundidas.
Ressalvas mantidas na fala: ângulo reto, porta ideal e "sem contar o atrito"
(EI-010); regra do chão duro × chão mole e vara reta na descrição/nota
(EI-027). CTA novo nos dois: follow após o payoff, final em loop ecoando a
abertura e `comentario_fixado` binário com fonte.

Revisão de fatos refeita (contas a partir das entradas, não do texto):

- EI-010: 2 kgf × 75 cm = 150 kgf·cm = 14,71 N·m (2 × 9,80665 × 0,75);
  150 ÷ 15 = 10 kgf; 75 ÷ 15 = 5×. Fonte NASA Glenn mantida; números de
  exemplo declarados na descrição, como no original.
- EI-027: 55 × π × 0,5 ÷ 180 = 0,48 m ("quase meio metro"); 1 grau = 0,96 m
  ("quase um metro"); medido 44 cm (fontes 1 e 5 do roteiro; ICE cita 38 cm,
  divergência já registrada na nota); excentricidade 2,3 m × raio 9,8 m
  (19,6 ÷ 2); 1990 a 5,5°; 1999 − 1990 = 9 anos; obra de 848 dias = 2,32
  anos ("pouco mais de dois anos"). Fontes e nota idênticas às do original.

### Hashes (SHA-256)

| Arquivo | SHA-256 |
|---|---|
| roteiros/variantes/ei-010-macaneta-curto.json | `49a95be8410fc2843c4c3e68431f57f8e2b5c47bc681e4a96744aa044ecae88c` |
| ei-010-macaneta-curto.mp4 (local) | `85dc1cd196fd42107c94db07b8e92564459da33438bb789e41760df650ac16ec` |
| ei-010 capa-hook.jpg ("5× MAIS FORÇA?") | `1078aeef2d60f482d45c18ca5899cee705ee1c2172c0b81e581146f7eeccedfe` |
| roteiros/variantes/ei-027-torre-de-pisa-curto.json | `f05cd11ff3b8d71e2ec5bf3efbe09b09a8645e90951c28baec81be5e2a4a6680` |
| ei-027-torre-de-pisa-curto.mp4 (local) | `d46e39629560dc3247c603f086b88153db2c3bd1f53df10af187fa3825b97e0e` |
| ei-027 capa-hook.jpg ("QUASE CAIU!") | `8aef3cc6fafd8c1cb21845b136c704ca643d71dd76d87c46383d9e44ae67d844` |

Originais intactos nesta branch: `git diff` não toca `roteiros/*.json`,
`config/canal.json` nem `dados/`.

### Posição sugerida na fila (E1, sem deslocar o EI-006)

Os 8 homologados longos (posições 1–8) e o EI-021 longo (9) ficam como
estão. A alternância curto/longo começa onde já não há homologação:

| Posição | Post | Formato |
|---|---|---|
| 1–8 | EI-006, 025, 007, 022, 008, 024, 002, 009 (homologados) | longo ~81–89 s |
| 9 | EI-021 nuvem | longo |
| **10** | **EI-027-curto (substitui o EI-027 longo, que vira reserva)** | **curto** |
| 11 | EI-004 pilar | longo |
| 12 | EI-026 guindaste | longo |
| 13 | EI-015 prédio balança | longo |
| 14 | EI-028 todo mundo pula | longo |
| **15** | **EI-010-curto (substitui o EI-010 longo, que vira reserva)** | **curto** |
| 16 | EI-032 ponte de pedra | longo |

Leitura do E1: comparar curto × longo em retenção média/%, share+save/1.000
e follows/1.000, registrando duração, fórmula e CTA de cada post (Fase 1).
Com 2 curtos não há conclusão — é piloto para decidir se vale produzir a
leva curta; fórmula e tema variam junto, limitação declarada. Se o curto
ganhar, o próximo lote já nasce curto; se perder, os longos de reserva
voltam à fila sem custo.

## E2 — hook frame-1 e capa dos próximos não homologados

Regra de custo zero: a tela do frame 1 está dentro do MP4 (mudar = re-render
+ nova homologação), mas a **capa é arquivo separado na postagem** — o hook
da capa pode ser mais específico que a tela atual sem quebrar hash nenhum.
Capa gerada desenhando a cena 0 sem legenda, com o hook variante na tela:
`PYTHONPATH=src python scripts/variantes.py capa <id-variante> '<HOOK>' <saida.jpg>`
(para roteiro da fila, mesmo desenho a partir da cena 0 dele; gerar na
preparação do post). Hook proposto = tensão ou número do payoff, ≤ 4
palavras, sem prometer o que o vídeo não entrega.

| Posição | Vídeo | Tela frame-1 atual | Hook de capa proposto (E2) | Por quê |
|---|---|---|---|---|
| 9 | ei-021 nuvem | QUANTO PESA? | **CEM ELEFANTES?** | número do spoiler (cena 1) |
| 10 | ei-027-curto | E NÃO CAI? | **QUASE CAIU!** | tensão histórica; capa gerada |
| 11 | ei-004 pilar | QUAL AGUENTA MAIS? | **REDONDO OU QUADRADO?** | binário visual, convida chute |
| 12 | ei-026 guindaste | COMO SUBIU? | **LEVANTA A SI MESMO** | afirmação impossível aparente |
| 13 | ei-015 prédio | BALANÇA? | **BALANÇA DE PROPÓSITO** | completa a provocação do título |
| 14 | ei-028 pula | E SE...? | **TODO MUNDO PULANDO?** | "E SE...?" não diz o assunto |
| 15 | ei-010-curto | POR QUE AÍ? | **5× MAIS FORÇA?** | número do payoff; capa gerada |
| 16 | ei-032 ponte pedra | SEM COLA? | **O PESO É A COLA** | resposta como isca, sem entregar a conta |
| 17 | ei-005 fresta | ISSO É DEFEITO? | **RASGO DE PROPÓSITO** | idem EI-015; não repetir se os dois forem vizinhos |

Leitura do E2: registrar hook usado (atual × variante) por post e comparar
CTR de perfil/visitas e retenção dos 3 primeiros segundos quando houver
dado (Fase 1); sem alternar capa no mesmo vídeo já postado — a comparação é
entre posts, limitação declarada.

## CTA novo (E3) — confirmação nos roteiros, 27/12/2026

Lidos os 35 roteiros de `roteiros/*.json` nesta base (main 8f5d757):

- **Com CTA novo completo** (follow "Segue o Engenharia Invisível…" no meio +
  final em loop + campo `comentario_fixado` binário com fonte, sem "Agora me
  conta?"): **EI-005, EI-021 e todo o lote 3, EI-026 a EI-035** — 12 roteiros,
  como a Fase 0 registrou. Confirmado por busca textual em cada arquivo.
- **Sem CTA novo** (terminam em "Agora me conta?", exceto EI-001/EI-003 já
  postados e EI-007, que fecha com pergunta própria): EI-001–EI-004,
  EI-006–EI-020, EI-022–EI-025 — inclui os 8 homologados, por decisão da
  Fase 0 (não quebrar hash/estoque). Para esses, a pergunta binária fixada é
  ato de postagem (tabela na Fase 0), sem re-render.
- As 2 variantes curtas desta fase já nascem com CTA novo (EI-010 curto
  inclusive, cujo original não tem).

## Validação

- `PYTHONPATH=src python scripts/variantes.py validar` — 2 variantes OK
  (roteiro.carregar + fatos.conferir + CTA + orçamento de palavras).
- `tests/test_variantes_fase2.py` — 4 testes: variantes válidas; fora da
  fila e de homologados/postados; `calculos`/fórmula idênticos ao original;
  QA curto só muda a duração (pico e duração longa continuam reprovando).
- Render local com o mesmo motor/voz do estoque (Piper faber, SHA conferido
  pelo código) e QA medido sobre o MP4 pronto. Sem escuta humana: a
  aprovação aqui é técnica + fatos refeitos; homologação é de outro revisor.
