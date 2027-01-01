# Carisma, item 5 de 7 — humor executado, 27/12/2026

Autorizado pelo titular em 27/12/2026 ("monte um plano com muita pesquisa e
implemente item a item individualmente de forma bem embasada"). Nada
publicado, nenhum episódio existente alterado: os 47 roteiros atuais
(ei-001..ei-047), as variantes e os demos dos itens 3–4 ficam como estão,
sem tocar arquivo nem hash. O humor é campo **opt-in**: ausente, nada muda;
presente, é validado por inteiro.

## Decisão

- **Humor executado, não piada falada.** O personagem **reage ao número do
  payoff**: pausa cômica antes, reação visual exagerada depois e,
  raramente, callback a episódio anterior. A vítima da gag é sempre o
  personagem e a própria intuição dele — nunca pessoa, região ou caso
  real. Campo `humor` no roteiro, opcional:
  ```json
  "humor": {
    "reacao": "capacete_gira",
    "cena_payoff": 7,
    "pausa_antes_ms": 450,
    "pausa_depois_ms": 600,
    "callback": {
      "referencia": "ei-904-demo-vulnerabilidade-garrafa",
      "texto": "Igual à garrafa do congelador, a água de novo aprontou quietinha sem avisar."
    }
  }
  ```
- **Catálogo fechado de 6 reações, uma por episódio** — `espanto_exagerado`,
  `capacete_gira`, `capacete_cai`, `prancheta_voa`, `olho_arregalado`,
  `freeze`. Gag repetida no mesmo vídeo vira maneirismo e atrasa o payoff.
  Cada reação é função determinística do tempo (`estado_reacao`):
  antecipação (squash) → impacto (stretch) → hold → recuperação, com
  **volume preservado** (`escala_x · escala_y ≈ 1`), janela animada de
  600–900 ms. Testável sem render.
- **Pausa cômica parametrizável no roteiro, não escondida no render.**
  `pausa_antes_ms` 350–600 é o marcador de timing que o **item 7
  (entoação/prosódia)** consome via `pausa_antes_payoff_ms(r)` — a pausa
  mora no roteiro e a prosódia lê o marcador em vez de inventar pausa.
  `pausa_depois_ms` 300–900 é o hold para a reação ler antes da próxima
  fala. **Silêncio total ≤ 1200 ms**: em vídeo curto, pausa longa demais
  lê como travamento, não como tensão cômica, e convida o skip.
- **Callback raro (~1 em 4) e conferido.** Referencia id **existente**
  (validado contra os ids do repo no `check.py`; nunca o próprio
  episódio), o `texto` é fala exata de cena **depois** do payoff e antes
  da final, com marcador de retorno ("igual", "de novo", "lembra"…), sem
  número, garantia, veredito jurídico ou alvo gente/região. Callback é
  memória do canal, não fato novo — quem não viu o episódio anterior
  entende que é lembrança, não conta nova.
- **Frequência de pauta: reação ~1 em 2 episódios novos, callback ~1 em
  4** (meta com aviso no `check.py` via `avaliar_frequencia`, não
  obrigação por roteiro). Alternar com episódio "seco" mantém o contraste
  que faz a gag ler; callback frequente exige memória que o público novo
  não tem.
- **Visual opt-in** (`humor.desenhar` / `desenhar_pausa` /
  `desenhar_callback` / `desenhar_reacao`): selo da reação ("CAPACETE
  GIROU", "PRANCHETA VOOU", "CONGELOU"…) + fala do payoff em balão +
  mascote reagindo com squash/stretch em volta dos pés, capacete que
  gira/cai torto sobre os olhos, prancheta que voa com folhas, olho
  arregalado, freeze com gelo nos pés. A pausa tem quadro próprio
  (mascote em `aposta`, reticências acendendo, duração do marcador).
  Nenhum roteiro existente o usa; render atual não muda.

## Pesquisa — fato, hipótese, não verificado

| Afirmação | Estado | Fonte |
|---|---|---|
| **Squash & stretch com volume preservado, antecipação, timing e exagero** são princípios clássicos de animação: achatar antes do movimento prepara o olho, esticar no impacto exagera a força, e preservar o volume mantém o personagem "sólido" em vez de derretido | Fato reportado (prática consolidada de animação, descrita pelos animadores da Disney; transferir a amplitude exata p/ mascote 2D procedural é escolha de desenho, não medição) | Thomas & Johnston (1981), *The Illusion of Life* |
| **Benign-violation**: humor nasce de violação percebida como benigna — algo errado/inesperado, mas seguro. O número que quebra a intuição é a violação; o personagem (fictício, sem vítima) absorvendo a gag é o que a torna benigna | Fato reportado (teoria com testes experimentais em humor verbal/situações; aplicar à reação visual de mascote é inferência) | McGraw & Warren (2010), "Benign violations: Making immoral behavior funny" |
| **Regra de três / setup–reforço–quebra**: estabelecer, reforçar e só então quebrar o padrão maximiza a leitura da gag; callback recompensa quem acompanha e cria memória compartilhada | Fato reportado como convenção de escrita cômica (não é lei experimental; é prática de roteiro) | Convenção de comédia (stand-up/roteiro); aplicada aqui como posição mínima da cena do payoff (setup antes, reação no payoff, callback depois) |
| Pausa antes do payoff em stand-up mede, em média, **~157 ms a mais** que pausas comuns; o efeito perceptual (pausa maior = mais riso) **nem sempre se confirma** nos estudos | Fato reportado com ressalva (medição acústica de stand-up ao vivo; transferência p/ TTS/vídeo curto e o ganho de retenção são inferência) | Estudo de timing de stand-up citado na pesquisa do plano |
| "Pausa de 350–600 ms + reação exagerada em ~1 de 2 episódios aumenta retenção/simpatia **neste canal**" | **Hipótese** — plausível pelo mecanismo (expectativa + violação benigna + contraste), sem medição neste canal; testar com dados (Fase 1: medir), comparando episódios com/sem humor sem tratar correlação como causa. A faixa 350–600 ms é escolha de desenho (acima do acréscimo médio medido, abaixo do que lê como travamento), não valor ótimo medido | — |
| "Humor em todo vídeo, ou gag sobre o caso/pessoa real, também funciona" | **Não adotado / recusado por desenho** — sem contraste a gag vira maneirismo, e violação com vítima real deixa de ser benigna: em `sensivel` o campo é proibido por código, sem exceção | McGraw & Warren (2010), leitura aplicada; regra do canal p/ caso real |

Leitura honesta: a evidência sustenta **reação do personagem ao próprio
erro de intuição, com timing marcado e frequência moderada** — não piada
sobre o tema, não gag em todo vídeo e não pausa longa "para dar graça".
Por isso o desenho põe os limites em código (catálogo fechado, uma reação
por episódio, teto de silêncio, proibido em `sensivel`, callback conferido
e sem número) e deixa o que é gosto — qual reação, em qual episódio — para
o autor e o revisor independente.

## Regras de escrita do humor

1. **Uma reação por episódio, do catálogo.** Reação fora do catálogo ou
   segunda gag no mesmo vídeo: recusado (campo único, catálogo fechado).
2. **Payoff com setup antes e cena depois.** `cena_payoff` ≥ 2 (regra de
   três: estabelece, reforça, quebra) e nunca a cena final — depois da
   reação vem veredito/CTA/loop, não o fim seco.
3. **Pausa é marcador do roteiro.** Antes 350–600 ms (interface do item
   7), hold depois 300–900 ms, silêncio total ≤ 1200 ms. Fora da faixa:
   recusado por código.
4. **Callback é memória, não fato.** Id existente e anterior, fala exata
   depois do payoff, marcador de retorno, 6–24 palavras / 30–170
   caracteres, uma frase, sem algarismo nem número por extenso.
5. **Proibido em `sensivel`.** Caso real com vítimas ou investigação em
   curso não tem gag, pausa cômica nem callback — só a conta e o respeito.
   Recusado por código.
6. **Sem garantia, sem veredito jurídico, sem alvo gente/região.** Mesmo
   bloqueio de `fatos.py`/`opiniao.py`, aplicado por código ao callback:
   lembrar episódio não autoriza prometer que aguenta, que é seguro, nem
   apontar culpado.
7. **Frequência ~1 em 2 (callback ~1 em 4).** Meta de pauta com aviso no
   `check.py` (janela ≥ 6 roteiros novos); legados grandfathered e demos
   fora da conta.

### Exemplos bons

- ✅ `capacete_gira` + pausa 450/600 ms + callback ao ei-904 — "Igual à
  garrafa do congelador, a água de novo aprontou quietinha sem avisar."
  (demo ei-906, balde de água)
- ✅ `prancheta_voa` + pausa 500/700 ms, sem callback (demo ei-907,
  bicicleta parada) — silêncio total no teto de 1200 ms.
- ✅ `freeze` em episódio de conta que "congela" a intuição — a gag é do
  personagem travado, não do tema.

### Exemplos ruins (e o que o código faz)

- ❌ `"reacao": "tombo"` — fora do catálogo: **recusado por código**.
- ❌ `cena_payoff: 0` — gag no gancho, sem setup: **recusado por código**.
- ❌ Pausa antes de 900 ms "para criar suspense" — **recusado por
  código** (faixa e teto de silêncio).
- ❌ Callback a `ei-999-nao-existe` ou ao próprio episódio — **recusado
  por código** (id conferido, não inventado).
- ❌ Callback recitando a conta ("foram dez quilos de novo") —
  **recusado por código** (número no texto).
- ❌ Qualquer reação em roteiro `sensivel` — **recusado por código**.
- ❌ Humor em 6 de 6 episódios novos — **aviso de pauta** no `check.py`
  (acima da meta de ~1 em 2); callback em metade deles, idem (~1 em 4).

O código barra forma, catálogo, posição, pausa, callback, número,
garantia, jurídico, região e sensível; ele **não** julga se a reação é
engraçada naquele episódio — isso é do autor e do revisor independente,
como o resto do roteiro.

## Implementação

- `src/ei/producao/humor.py` (novo): `REACOES` (catálogo com duração,
  expressão e amplitude), faixas de pausa e teto de silêncio,
  `FREQUENCIA_ALVO` (~1/2) e `CALLBACK_ALVO` (~1/4), `validar(r,
  ids_conhecidos=None)` (ausente = `[]` sem aviso; presente = schema
  completo, `RoteiroInvalido` acionável), `avaliar_frequencia(roteiros)`,
  `pausa_antes_payoff_ms(r)` (**interface do item 7**), `plano_timing(r)`
  (pausa → payoff → reação → hold, determinístico),
  `cena_reacao(r)`/`cena_callback(r)` (cenas prontas com visual existente
  `boneco`, renderizam sem tocar `montagem.py`/`cenas.py`), `rotulo(r)`,
  `estado_reacao(reacao, t)` (animação determinística, volume preservado)
  e `desenhar*` (selo + balão + mascote reagindo, opt-in). Reusa
  `JURIDICO`/`REGIAO` de `opiniao.py` e `GARANTIA` de `fatos.py` — um
  bloqueio só, sem cópia divergente.
- A validação mora fora de `roteiro.py` pelo mesmo motivo dos itens 3–4:
  `roteiro.py` entra no hash de `estoque.versao()` de todos os vídeos e
  editá-lo mudaria a versão dos existentes (inclusive o pino do EI-006).
  `humor.py` entra no hash só de quem o importa (`estoque.OPCIONAIS`;
  quem usa também depende de `mascote.py` e `opiniao.py`). `estoque.py`
  está fora do hash, então a edição não muda versão de ninguém — pino do
  EI-006 conferido por teste.
- `scripts/check.py`: valida `humor` em `roteiros/`,
  `roteiros/variantes/` e `roteiros/demo/` (quando presente, com o
  conjunto completo de ids do repo para o callback) e imprime a
  frequência entre episódios novos com avisos de pauta. Portão de merge
  sem tocar módulo com hash.
- `roteiros/demo/ei-906-*.json` e `ei-907-*.json`: 2 roteiros de
  demonstração novos (balde de água, `capacete_gira` + callback ao demo
  ei-904; bicicleta parada, `prancheta_voa`), fora da fila e do estoque,
  com `opiniao` do item 3 aplicada, contas conferidas por `fatos.py` e
  `versao_schema: 2`. Ids 906+ para não colidir com a numeração real nem
  com os demos dos itens 3–4 (901–905).
- `tests/test_carisma_humor.py`: opt-in de verdade (ausente em
  legado/variante/demos dos itens 3–4 = sem erro nem aviso), aceita/
  rejeita (tipo, chaves, catálogo, sensível, posição do payoff, faixas de
  pausa, teto de silêncio, callback inexistente/autorreferente/forma/
  bloqueios/posição), frequência (janela curta, acima/abaixo da meta,
  callback), animação determinística com volume preservado e gags
  específicas, demos fora da fila com contas conferidas, desenho opt-in
  (pausa, reação, callback, 6 quadros distintos) e pino EI-006.
- Prova local (fora do repo, em
  `~/workspace/engenharia-invisivel-post/carisma/item5-humor/`):
  `relatorio-validacao.txt` (demos + legados + frequência + timing),
  frames 1080×1920 da pausa, das reações dos demos, do callback e das 6
  reações do catálogo, e MP4 curto da sequência pausa → payoff → reação
  (demo ei-906) se o ffmpeg local permitir.

## Pendências do titular

1. Aprovar o catálogo de 6 reações, as faixas de pausa (350–600 /
   300–900 ms, teto 1200 ms) e as metas ~1 em 2 / callback ~1 em 4 como
   padrão de voz do humor (ou pedir outro tom/amplitude).
2. Decidir se algum demo vira episódio real (hoje: fora da fila, nada
   publicado nem agendado) e em qual episódio o humor estreia — o
   callback só faz sentido depois que o episódio referenciado existir
   publicado.
3. Item 7 (entoação) consome `pausa_antes_payoff_ms`: confirmar se a
   pausa cômica entra na voz sintetizada já na estreia ou só no visual.
