# Carisma, item 4 de 7 — vulnerabilidade do personagem, 27/12/2026

Autorizado pelo titular em 27/12/2026 ("monte um plano com muita pesquisa e
implemente item a item individualmente de forma bem embasada"). Nada
publicado, nenhum episódio existente alterado: os 47 roteiros atuais
(ei-001..ei-047), as variantes e os demos do item 3 ficam como estão, sem
tocar arquivo nem hash. A vulnerabilidade é campo **opt-in**: ausente, nada
muda; presente, é validado por inteiro.

## Decisão

- **Campo `vulnerabilidade` no roteiro**, opcional, com três padrões
  fechados — o personagem erra, confessa ou duvida, e a **conta sempre
  vence no mesmo vídeo**:
  ```json
  "vulnerabilidade": {
    "padrao": "aposta_errada",
    "texto": "Eu apostei que frio encolhia tudo, então a garrafa só ia murchar quietinha.",
    "correcao": "A conta me corrigiu: frio encolhe quase tudo, menos a água virando gelo."
  }
  ```
- **`aposta_errada`** — aposta sobre a **intuição**, declarada cedo
  (primeiro terço, antes da conta) e **qualitativa, sem número**: o
  personagem aposta no senso comum ("frio encolhe tudo") e a conta o
  corrige depois do payoff. Chute numérico errado falado em voz alta é
  desinformação repetível, não carisma — recusado por código.
- **`confissao`** — mancada do personagem, **ficcional e marcada duas
  vezes**: `"ficcional": true` no campo e marca na fala ("nessa história
  inventada…"). Nunca apresentada como fato da vida do titular; o canal é
  faceless e o personagem é uma construção declarada (item 1).
- **`duvida`** — pergunta genuína ou admissão de não saber ("será que…?",
  "eu não sabia…"), **resolvida pela conta no mesmo vídeo**. Dúvida sem
  resolução não entra: quem assiste sai com a resposta, não com a pulga.
- **Frequência ~1 em 3 episódios novos** (meta de pauta, aviso no
  `check.py` via `avaliar_frequencia`, não obrigação por roteiro). É a
  leitura direta da pesquisa: o deslize ajuda quem já demonstrou
  competência; em todo vídeo vira maneirismo e corrói justamente a
  competência que o efeito pressupõe.
- **Visual opt-in** (`vulnerabilidade.desenhar`): fase `texto` com mascote
  em expressão `aposta` sob o selo "MINHA APOSTA" (ou "CONFISSÃO DO ZÉ" /
  "EU NÃO SABIA"); fase `correcao` com mascote em `espanto` sob o selo
  **"APOSTEI ERRADO"** (ou "A CONTA VENCEU" / "A CONTA RESPONDEU") + frase
  em balão. O espanto é com a própria intuição, nunca com pessoa. Nenhum
  roteiro existente o usa; render atual não muda.

## Pesquisa — fato, hipótese, não verificado

| Afirmação | Estado | Fonte |
|---|---|---|
| **Pratfall effect**: um deslize (derrubar café) aumentou a atratividade de uma pessoa **competente** (30,2 vs 20,8 na escala de atratividade) e **diminuiu** a de uma pessoa mediana | Fato reportado (experimento clássico, contexto de entrevista/julgamento social — transferir p/ vídeo curto de engenharia é inferência) | Aronson, Willerman & Floyd (1966), "The effect of a pratfall on increasing interpersonal attractiveness" |
| Autodepreciação/humor autodepreciativo aumenta simpatia percebida de quem fala | Fato reportado (estudos recentes de percepção social; contexto de humor/apresentação, não de canal educativo) | PMC12070663 (2025); Austin et al. (2022) |
| O efeito depende da competência prévia demonstrada: sem ela, o deslize confirma incompetência em vez de humanizar | Fato reportado (é o contraste central do desenho de Aronson et al.: competente sobe, mediano desce) | Aronson, Willerman & Floyd (1966) |
| "Aposta errada do Zé em ~1 de 3 episódios aumenta simpatia/retorno **neste canal**" | **Hipótese** — plausível pelo mecanismo (competência da conta + deslize na intuição), sem medição neste canal; testar com dados (Fase 1: medir), comparando episódios com/sem vulnerabilidade sem tratar correlação como causa | — |
| "Errar a conta de propósito (número errado) também humaniza" | **Não adotado / recusado por desenho** — erro na competência central é exatamente o caso em que o pratfall derruba a simpatia (o "mediano" de Aronson) e, num canal educativo, ainda desinformaria: número errado em voz alta pode ser citado fora de contexto sem a correção | Aronson, Willerman & Floyd (1966), leitura aplicada |

Leitura honesta: a evidência sustenta **deslize periférico de quem já
provou competência**, não incompetência encenada. Por isso o desenho
separa as duas coisas com código: o personagem pode errar a **intuição**
(o senso comum que o público também tem — é aí que ele vira "gente como a
gente"), mas a **conta** — a competência central do canal — nunca erra,
nunca é chute e sempre corrige em voz alta no mesmo vídeo. A frequência
de ~1 em 3 protege o outro lado do efeito: competência demonstrada na
maioria dos episódios é o pré-requisito, não o pano de fundo.

## Regras de escrita da vulnerabilidade

1. **A conta sempre vence, no mesmo vídeo.** `texto` e `correcao` são
   falas exatas de cenas distintas, nessa ordem; a correção vem no terço
   final (depois do payoff), nunca na cena final (depois vem CTA/loop), e
   **cita a conta** ("a conta me corrigiu…") — quem corrige o personagem é
   o número conferido por `fatos.py`, não um truque de roteiro.
2. **Aposta é sobre intuição, antes da conta.** Primeiro terço do vídeo,
   marcador de aposta ("eu apostei…", "eu jurava…"), qualitativa: sem
   algarismo e sem número por extenso no `texto` nem na `correcao`.
   Depois do número não é aposta, é encenação — recusado por código.
3. **Confissão é ficcional e marcada.** `"ficcional": true` + marca na
   fala ("nessa história inventada…"). O personagem confessa; o titular
   não é exposto nem inventado.
4. **Dúvida se resolve.** Pergunta genuína ou "eu não sabia", com a
   resposta da conta no mesmo vídeo.
5. **Proibido em `sensivel`.** Caso real com vítimas ou investigação em
   curso não tem aposta, confissão nem dúvida encenada — só a conta e o
   respeito. Recusado por código, sem exceção de padrão.
6. **Sem garantia, sem veredito jurídico, sem alvo gente/região.** Mesmo
   bloqueio de `fatos.py`/`opiniao.py`, aplicado por código aos dois
   textos: errar a intuição não autoriza prometer que aguenta, que é
   seguro, nem apontar culpado.
7. **Frequência ~1 em 3 episódios novos.** Meta de pauta com aviso no
   `check.py` (janela ≥ 6 roteiros novos); legados grandfathered e demos
   fora da conta. Deslize forçado em todo vídeo é maneirismo.
8. **Tamanho falável:** cada texto com 6–24 palavras, 30–170 caracteres,
   uma frase (a dúvida pode terminar em "?").

### Exemplos bons

- ✅ `aposta_errada` — "Eu apostei que frio encolhia tudo, então a garrafa
  só ia murchar quietinha." → "A conta me corrigiu: frio encolhe quase
  tudo, menos a água virando gelo." (demo ei-904)
- ✅ `confissao` — "Confesso: nessa história inventada, eu já achei que
  era fantasma na cozinha." → "A conta me corrigiu: o fantasma era só
  pressão do vento na porta leve." (demo ei-905)
- ✅ `duvida` — "Será que a sombra da varanda muda tanto assim ao longo do
  dia?" → "A conta respondeu: muda, e o desenho da sombra prova isso
  rapidinho." (exemplo de escrita; padrão coberto por teste)

### Exemplos ruins (e o que o código faz)

- ❌ "Eu apostei que eram três toneladas, confia." — chute numérico
  errado: **recusado por código** (número no texto).
- ❌ Aposta declarada na cena 10, depois da conta — **recusado por
  código** (primeiro terço).
- ❌ Confissão sem `"ficcional": true` ou sem marca na fala — **recusado
  por código** (pareceria fato da vida real).
- ❌ Qualquer padrão em roteiro `sensivel` — **recusado por código**.
- ❌ "A conta me corrigiu: esse material aguenta qualquer peso." —
  garantia de segurança na correção: **recusado por código**.
- ❌ Correção que não cita a conta ("Errei, foi mal, gente.") —
  **recusado por código**: autodepreciação sem payoff não é o desenho.
- ❌ Vulnerabilidade em 6 de 6 episódios novos — **aviso de pauta** no
  `check.py` (acima da meta de ~1 em 3).

O código barra forma, padrão, posição, número, garantia, jurídico,
região, sensível e marca ficcional; ele **não** julga se a aposta é
engraçada, se a confissão é simpática ou se a dúvida é genuína — isso é
do autor e do revisor independente, como o resto do roteiro.

## Implementação

- `src/ei/producao/vulnerabilidade.py` (novo): `PADROES`,
  `FREQUENCIA_ALVO` (~1/3), `validar(r)` (ausente = `[]` sem aviso;
  presente = schema completo, `RoteiroInvalido` acionável),
  `avaliar_frequencia(roteiros)` (avisos de pauta), 
  `cena_vulnerabilidade(r, fase)` (cena pronta com visual existente
  `boneco`, renderiza sem tocar `montagem.py`/`cenas.py`), `rotulo(r)` e
  `desenhar(ctx, t, r, fase)` (selo + balão + mascote `aposta`/`espanto`,
  opt-in). Reusa `JURIDICO`/`REGIAO` de `opiniao.py` e `GARANTIA` de
  `fatos.py` — um bloqueio só, sem cópia divergente.
- A validação mora fora de `roteiro.py` pelo mesmo motivo do item 3:
  `roteiro.py` entra no hash de `estoque.versao()` de todos os vídeos e
  editá-lo mudaria a versão dos existentes (inclusive o pino do EI-006).
  `vulnerabilidade.py` entra no hash só de quem o importa
  (`estoque.OPCIONAIS`; quem usa também depende de `mascote.py` e
  `opiniao.py`). `estoque.py` está fora do hash, então a edição não muda
  versão de ninguém — pino do EI-006 conferido por teste.
- `scripts/check.py`: valida `vulnerabilidade` em `roteiros/`,
  `roteiros/variantes/` e `roteiros/demo/` (quando presente) e imprime a
  frequência entre episódios novos com avisos de pauta. Portão de merge
  sem tocar módulo com hash.
- `roteiros/demo/ei-904-*.json` e `ei-905-*.json`: 2 roteiros de
  demonstração novos (garrafa no congelador, `aposta_errada`; porta do
  armário, `confissao` ficcional), fora da fila e do estoque, com
  `opiniao` do item 3 aplicada, contas conferidas por `fatos.py` e
  `versao_schema: 2`. Ids 904+ para não colidir com a numeração real nem
  com os demos do item 3 (901–903, cujo teste passou a mirar só os seus).
- `tests/test_carisma_vulnerabilidade.py`: opt-in de verdade (ausente em
  legado/novo = sem erro nem aviso; os 47 + variantes + demos do item 3
  passam), aceita/rejeita (tipo, chaves, padrão, sensível, ficcional,
  marca na fala, marcador, número, garantia, jurídico, região, correção
  sem conta, ordem, posição da aposta/correção, repetição, dúvida),
  frequência (janela curta, acima/abaixo da meta), demos fora da fila com
  contas conferidas, desenho opt-in nas duas fases e pino EI-006.
- Prova local (fora do repo, em
  `~/workspace/engenharia-invisivel-post/carisma/item4-vulnerabilidade/`):
  `relatorio-validacao.txt` (demos + legados + frequência),
  `vulnerabilidade-garrafa-aposta.png`,
  `vulnerabilidade-garrafa-correcao.png`,
  `vulnerabilidade-porta-confissao.png`,
  `vulnerabilidade-porta-correcao.png` (1080×1920, selo+balão+mascote).

## Pendências do titular

1. Aprovar os três padrões e os exemplos bons como padrão de voz da
   vulnerabilidade (ou pedir outro tom/marcadores), e a meta de ~1 em 3.
2. Decidir se algum demo vira episódio real (hoje: fora da fila, nada
   publicado nem agendado) e em qual episódio a vulnerabilidade estreia.
3. Nome do personagem segue provisório (item 1): os selos dizem
   "CONFISSÃO DO ZÉ" e trocam junto com o nome, sem mudar a validação.
