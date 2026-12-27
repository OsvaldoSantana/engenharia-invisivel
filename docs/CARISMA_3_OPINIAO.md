# Carisma, item 3 de 7 — opinião do personagem, 27/12/2026

Autorizado pelo titular em 27/12/2026 ("monte um plano com muita pesquisa e
implemente item a item individualmente"). Nada publicado, nenhum episódio
existente alterado: os 47 roteiros atuais (ei-001..ei-047) e as 2 variantes
existentes ficam grandfathered, sem tocar arquivo nem hash. A opinião vira campo
**obrigatório para roteiro novo**.

## Decisão

- **Campo `opiniao` no roteiro**, uma frase do personagem depois do payoff:
  ```json
  "opiniao": {"texto": "Eu acho que escada boa é a que some do pensamento e deixa a perna no piloto automático.", "alvo": "projeto"}
  ```
- **A frase é falada no vídeo**, como fala exata de uma cena no terço final,
  antes da cena final de CTA/loop — e o convite a discordar vem no CTA e no
  comentário fixado. Opinião declarada no JSON mas não falada não conta.
- **Selo visual opt-in** (`opiniao.desenhar`): "OPINIÃO DO ZÉ" + frase em
  balão + mascote (item 1) em expressão `ironia`. O selo separa juízo de
  fato na tela, do mesmo jeito que o marcador "Eu acho…" separa na voz.
  Nenhum roteiro existente o usa; render atual não muda.
- **Alvo fechado**: opina-se sobre `intuicao`, `projeto`, `solucao`,
  `material` ou `habito`. Nunca sobre pessoa, empresa, região ou profissão.
  Em roteiro `sensivel` (caso real com vítimas/investigação), só `intuicao`
  ou `habito` genéricos — nada de opinar sobre o projeto/caso em si, e
  veredito jurídico/culpa é recusado por código em qualquer roteiro.

## Regra de transição (o desafio do item)

Obrigatório para novo sem invalidar os 47 nem mudar hash. Três desenhos
foram considerados:

| Desenho | Problema |
|---|---|
| Obrigatório para todos, já | Invalida os 47 roteiros existentes; corrigi-los muda o arquivo de cada um → muda hash de estoque/homologação de todos. Inaceitável. |
| Obrigatório a partir de data/id ≥ 48, por comparação numérica | Um roteiro novo reaproveitando número baixo com slug novo escaparia; e "data" não está no arquivo. |
| **Lista fechada de legados (adotado)** | — |

**Adotado:** `opiniao.LEGADOS` congela os 47 ids de episódio existentes em
27/12/2026 e `LEGADOS_VARIANTES` as 2 variantes da mesma data
(ei-010/ei-027 curtos); variante nova de legado cai na regra nova.

- Id na lista, sem `opiniao` → **aviso** (grandfathered), arquivo intocado,
  hash intacto. Com `opiniao` → valida igual a roteiro novo (se um dia um
  legado for reeditado por outro motivo, a opinião dele já nasce conferida).
- Id fora da lista (ei-048 em diante, demo, slug novo com número velho) →
  `opiniao` **obrigatória**. Não há como se declarar legado: a lista é
  fechada, mora no código e roteiro novo não entra nela.
- `versao_schema` é só registro da geração do roteiro (demos declaram `2`):
  roteiro novo com `versao_schema: 1` **não escapa** da regra, e legado que
  declare `versao_schema: 2` assume a regra nova. Quem manda é o id.

**Onde a obrigatoriedade é imposta:** a validação mora em
`src/ei/producao/opiniao.py`, não em `roteiro.py` — `roteiro.py` entra no
hash de `estoque.versao()` de **todos** os vídeos, e editá-lo mudaria a
versão de estoque dos 47 (inclusive o pino do EI-006 homologado). É o mesmo
motivo pelo qual a validação das variantes mora fora dos módulos com hash
(`scripts/variantes.py`). Os portões que impõem a regra são os que já
barram merge e não entram no hash: `scripts/check.py` (valida
`roteiros/`, `roteiros/variantes/` e `roteiros/demo/`, imprimindo os avisos
de legado) e a suíte de testes. `opiniao.py` entra no hash só de quem o
importa (mesmo tratamento de `mascote.py`/`ritual.py` em `estoque.py`), e
quem o usa também passa a depender de `mascote.py`.

## Pesquisa — fato, hipótese, não verificado

| Afirmação | Estado | Fonte |
|---|---|---|
| Em vídeos educativos do YouTube, relação parassocial com o apresentador correlacionou com **motivação para aprender** (N≈2.500), sem correlação com ganho de aprendizagem medido | Fato reportado (correlação, tese/dissertação e artigo derivado; motivação ≠ aprendizagem) | Beautemps & Bresges, Univ. de Colônia (2024), kups.ub.uni-koeln.de/74585 |
| Audiência forma vínculo quando o criador mostra personalidade/valores de forma consistente; confiança vem de experiência demonstrada no tema | Fato qualitativo (5 entrevistas, lifestyle — transferir p/ engenharia é inferência) | Stahler (2023), Univ. of Akron, etd.ohiolink.edu |
| Palavra moral-emocional a mais aumentou difusão de mensagens: +20% no estudo original (563 mil tweets), +13% na meta-análise de replicação (k=27, N≈4,8 mi) | Fato reportado com efeito menor que o mancheteado; contexto político, não educativo | Brady et al. (2017, PNAS); replicação/meta-análise Brady et al. (2025), via hosdocumentary.com/articles/rage-bait |
| Conteúdo sobre o "outro lado" (out-group) previu compartilhamento melhor que raiva sozinha (~2×; linguagem out-group 4,8× o afeto negativo) | Fato reportado (observacional, contas de notícia/política) | Rathje, Van Bavel & van der Linden (2021), via hosdocumentary.com/articles/rage-bait |
| Discordância civil × incivil: comentário incivil gera mais emoção negativa e polarização de atitude; discordância com justificativa aparece associada a traços deliberativos (réplica recíproca, dar razões) | Fato (experimento N=272 e estudos de comentários no Brasil; temas políticos) | Chen & Lu (2017), doi:10.1080/08838151.2016.1273922; Rossini, Journal of Deliberative Democracy, delibdemjournal.org/article/id/967; Kim & Kim (2019) |
| YouTube (jul/2025) renomeou "repetitious" para "inauthentic content": vídeo massificado/template sem comentário, narrativa ou valor educativo próprio perde monetização; comentário original e formato recorrente com substância própria são permitidos | Fato de política de plataforma (fontes secundárias resumindo o Help; conferir a página oficial antes de decisão de monetização) | via vidmyth.com/guides/youtube-inauthentic-content-policy; youtube.vi.ki/inauthentic-and-reused-content |
| No Brasil, opinião/crítica de interesse público tem proteção reforçada; responsabilidade civil jornalística exige dolo ou culpa grave na apuração, e imputar crime a pessoa identificada é o ponto de risco | Fato jurídico reportado (tese STF ADI 6.792/7.055, 2024; informativo STJ) — não é parecer jurídico para o canal | jurisprudencia.stf.jus.br; processo.stj.jus.br (Informativo 696) |
| "Uma frase de opinião por vídeo aumenta comentários/retorno neste canal" | **Hipótese** — plausível pelo mecanismo parassocial e pelo convite a discordar, sem medição neste canal; testar com dados (Fase 1: medir), comparando episódios com/sem opinião sem tratar correlação como causa | — |
| "Polarizar de propósito (rage-bait) é o caminho do crescimento" | **Não adotado / não verificado p/ este canal** — o efeito existe em contexto político, mas o preditor forte é atacar um "outro lado"; aqui isso viraria atacar pessoa/região/profissão, que destrói justamente a confiança que sustenta canal educativo e expõe a risco jurídico | — |

Leitura honesta: a evidência sustenta **personalidade consistente + posição
própria** como vínculo (motivação/retorno), não como aprendizagem nem como
crescimento garantido. E sustenta que o atalho da indignação funciona
apontando para um grupo — que é exatamente o que este canal não vai fazer.
A opinião aqui é desenhada para gerar **discordância sobre ideia**
("escada boa some ou aparece?"), que a literatura associa a dar razões e
replicar, e não discordância sobre gente.

## Regras de escrita da opinião

1. **Uma frase, depois do payoff.** A conta prova primeiro; a opinião
   interpreta depois. Nunca antes do número, nunca no lugar dele.
2. **Posição do personagem, marcada na voz:** abre com `Eu acho`, `Pra mim`,
   `Minha aposta`, `Eu prefiro`, `Eu desconfio`… Fato não se disfarça de
   opinião e opinião não se disfarça de fato.
3. **Alvo é ideia, não gente:** intuição ("a gente confia no olho"), projeto,
   solução, material ou hábito. Pessoa, empresa, região, sotaque e profissão
   nunca são o alvo — nem como piada.
4. **Sem fato novo:** nada de número (algarismo ou por extenso) na frase da
   opinião. Número mora nas cenas de conta, com fonte, conferido por
   `fatos.py`. A opinião pode *usar* a conclusão da conta, não inventar outra.
5. **Sem garantia:** opinião não promete que aguenta, que é seguro ou que
   nunca cai (mesmo bloqueio de garantia de `fatos.py`, aplicado por código).
6. **Sem veredito jurídico:** nada de culpa, culpado, negligência, crime,
   responsável pela queda. Em caso real com vítima ou investigação em curso
   (`sensivel`), a opinião — se houver — é só sobre intuição/hábito genérico,
   nunca sobre o caso, a obra ou quem fez.
7. **Discordável de propósito, sem rage-bait:** a frase tem de caber um
   "discordo porque…" razoável nos comentários. Se ninguém pode discordar,
   é fato (vai pra conta); se só dá pra discordar ofendendo alguém, é
   rage-bait (não vai).
8. **Tamanho falável:** 6–24 palavras, 30–170 caracteres, uma frase
   declarativa. Pergunta binária continua sendo o `comentario_fixado`.

### Exemplos bons

- ✅ "Eu acho que escada boa é a que some do pensamento e deixa a perna no
  piloto automático." (`projeto` — discordável: há quem prefira escada que
  se anuncia)
- ✅ "Pra mim, calha se limpa no tempo seco, porque na chuva ela já virou
  rio com pressa." (`habito`)
- ✅ "Eu desconfio de varal que parece firme só com roupa seca, porque a
  prova de verdade vem molhada." (`intuicao`)

### Exemplos ruins (e o que o código faz)

- ❌ "A culpa foi do engenheiro que assinou aquilo." — veredito jurídico +
  alvo pessoa: **recusado por código**.
- ❌ "Eu acho que esse material aguenta qualquer peso, pode confiar." —
  garantia de segurança: **recusado por código**.
- ❌ "Pra mim, gente dessa região constrói tudo torto." — alvo região:
  **recusado por código**.
- ❌ "Eu acho que são três toneladas, confia." — número na opinião, fato sem
  fonte: **recusado por código**.
- ❌ "Engenharia é muito importante para a sociedade moderna." — sem
  marcador de posição e indiscutível: **recusado por código** (marcador) e
  pela regra 7.
- ❌ Opinião na cena 2, antes da conta — **recusado por código** (terço final).

O código barra forma, alvo declarado, garantia, jurídico, região e posição;
ele **não** julga se a opinião é boa, justa ou bem fundamentada — isso é do
autor e do revisor independente, como o resto do roteiro.

## Implementação

- `src/ei/producao/opiniao.py` (novo): `LEGADOS`/`LEGADOS_VARIANTES` (47+2 ids congelados),
  `legado(r)`, `obrigatoria(r)`, `validar(r)` (avisos p/ legado sem campo;
  `RoteiroInvalido` com mensagem acionável no resto), `cena_opiniao(r)`
  (cena pronta com visual existente `boneco`, renderiza sem tocar
  `montagem.py`/`cenas.py`), `rotulo(r)` e `desenhar(ctx, t, r)` (selo
  OPINIÃO DO ZÉ + balão + mascote, opt-in).
- `src/ei/producao/estoque.py`: `opiniao` entra em `OPCIONAIS` (hash só de
  quem usa; quem usa também depende de `mascote.py`). `estoque.py` está fora
  do hash, então a edição não muda versão de ninguém — pino do EI-006
  conferido por teste.
- `scripts/check.py`: valida `roteiros/*.json`, `roteiros/variantes/*.json`
  e `roteiros/demo/*.json` com `roteiro.carregar` + `opiniao.validar`,
  imprimindo a contagem de avisos de legado. É o portão de merge impondo a
  obrigatoriedade sem tocar módulo com hash.
- `roteiros/demo/ei-901…903-*.json`: 3 roteiros de demonstração novos
  (degrau, calha, varal), fora da fila e do estoque, com `opiniao` aplicada
  nos alvos `projeto`/`habito`/`intuicao`, contas conferidas por `fatos.py`
  e `versao_schema: 2`. Ids 901+ para não colidir com a numeração real.
- `tests/test_carisma_opiniao.py`: aceita/rejeita (ausente em novo, tipo,
  alvo, sensível, tamanho, marcador, número, garantia, jurídico, região,
  posição, repetição), legado grandfathered com aviso, anti-burla
  (`versao_schema: 1` em novo não escapa; slug novo com número velho é novo),
  os 47 legados + 2 variantes passam, demos passam em
  `carregar`/`opiniao`/`fatos`, fora da fila, desenho opt-in e pino EI-006.
- Prova local (fora do repo, em
  `~/workspace/engenharia-invisivel-post/carisma/item3-opiniao/`):
  `relatorio-validacao.txt` (demos + legados), `opiniao-degrau.png`,
  `opiniao-calha.png`, `opiniao-varal.png` (1080×1920, selo+balão+mascote).

## Pendências do titular

1. Aprovar as regras de escrita e os 3 exemplos bons como padrão de voz da
   opinião (ou pedir outro tom/marcadores).
2. Decidir se algum demo vira episódio real (hoje: fora da fila, nada
   publicado nem agendado) e em qual episódio a opinião estreia.
3. Nome do personagem segue provisório (item 1): o selo diz "OPINIÃO DO ZÉ"
   e troca junto com o nome, sem mudar código de validação.
