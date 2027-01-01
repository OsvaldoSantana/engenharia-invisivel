# Carisma, item 6 de 7 — reciprocidade, 27/12/2026

Autorizado pelo titular em 27/12/2026 ("monte um plano com muita pesquisa e
implemente item a item individualmente de forma bem embasada"). Nada
publicado, nenhum comentário postado/fixado, nenhum episódio existente
alterado: os 47 roteiros atuais (ei-001..ei-047), as variantes e os demos
dos itens 3–5 ficam como estão, sem tocar arquivo nem hash. A reciprocidade
é campo **opt-in**: ausente, nada muda (inclusive o pacote FB/TikTok);
presente, é validada por inteiro.

## Decisão

O canal deixa de só entregar a conta e passa a **pedir pauta de volta** —
com seleção editorial declarada, nunca promessa de responder a todos:

- **Fechamento pedindo pauta** (`fechamento_pauta`): a **última fala** do
  episódio convida foto da gambiarra e/ou pergunta, sempre com **"pode
  virar"** (seleção editorial). Templates padrão:
  - `foto_gambiarra`: "Tem uma gambiarra aí na sua casa? Manda a foto nos
    comentários, que ela pode virar a próxima conta."
  - `pergunta`: "Ficou alguma dúvida dessa conta? Deixa a pergunta nos
    comentários, que ela pode virar o próximo episódio."
  - `foto_ou_pergunta`: "Tem uma gambiarra aí na sua casa? Manda a foto ou
    a pergunta, que ela pode virar a próxima conta."
  Pedir **foto exige aviso de privacidade** no pacote/legenda (não precisa
  ser falado): *"Se mandar foto: sem rosto, sem placa e sem endereço na
  imagem. Só uso a foto com a sua autorização, e posso não conseguir
  responder a todo mundo."*
- **Comentário fixado binário** (`comentario_fixado` estruturado:
  `pergunta` + `opcoes` com **exatamente 2** lados): consistente por código
  com o campo de texto `comentario_fixado` que o canal já usa (pergunta
  binária + "Fonte: …") — a pergunta e os dois lados têm de estar no texto
  que se fixa no app. A mesma pergunta vira **enquete de Stories** (adesivo
  de enquete, 2 opções, um toque) no pacote de publicação.
- **Episódio-resposta** (`episodio_resposta`): episódio que nasce de
  pergunta de seguidor, com **origem registrada** (plataforma, episódio de
  origem existente, resumo da pergunta, crédito) e **consentimento
  registrado** (`credito_autorizado`, `foto_autorizada`, `registrado_em`).
  Crédito com `@` só com consentimento; foto do seguidor só com
  autorização; sem consentimento, crédito genérico ("pergunta de um
  seguidor") e nenhuma foto — descreve-se a gambiarra sem mostrar autor.
  A origem é declarada nas **2 primeiras cenas** ("Vocês perguntaram…").
- **Frequência**: fechamento/binário é **padrão da maioria** dos episódios
  novos (aviso no `check.py` se menos da metade); episódio-resposta
  **~1 em 4 no máximo**, porque depende de pauta boa + consentimento e
  prometer mais cria fila que o canal não cumpre.
- **Registro no pacote de publicação**: `scripts/pacote_fb_tiktok.py`
  (script, fora do hash de estoque) passa a gerar, só para quem tem o
  campo, `comentario_fixado.txt`, `stories_enquete.txt`,
  `reciprocidade.json` (textos + origem/consentimento + checklist de
  moderação), linha de pauta/crédito nas legendas e seção no
  `metadados.md`. **Nada é postado nem fixado automaticamente** — fixar,
  enquete e moderação são manuais no app, com checklist no pacote.
- **Visual opt-in** (`reciprocidade.desenhar_fechamento`): selo "MANDA A
  PAUTA" + pedido em balão + opções binárias como pílulas A/B + aviso de
  foto. Nenhum roteiro existente o usa; render atual não muda.

## Pesquisa — fato, hipótese, não verificado

| Afirmação | Estado | Fonte |
|---|---|---|
| TikTok e Instagram Reels têm **responder comentário com vídeo**: o comentário vira figurinha no vídeo novo, que aparece nos comentários e como post no perfil | Fato reportado (recurso descrito no tutorial oficial do TikTok de 2020 e guias atuais; desenho dos botões muda por versão — conferir no app antes de usar) | TikTok Newsroom, "Product tutorial: Reply to comments with video" (18/06/2020), via https://octtus.com/blog/responder-comentario-com-video |
| Instagram permite **fixar até 3 comentários** por post/Reel, inclusive o próprio (desde set/2025 segundo guias atuais); o fixado fica no topo da conversa | Fato reportado por guias atuais (não conferido no app da conta; disponibilidade pode variar por conta/versão) | https://metricool.com/pinned-comments-instagram/ |
| O **adesivo de enquete** dos Stories nasceu como pergunta de **duas opções** com voto em um toque e resultado em tempo real; some em 24 h com o Story | Fato (anúncio oficial do Instagram, 2017; hoje há guias relatando até 4 opções — aqui mantemos 2 de propósito) | https://about.instagram.com/blog/announcements/introducing-polls-in-instagram-stories |
| Escolha entre **poucas opções** facilita decidir (estudo clássico das geleias: 6 opções converteram muito mais que 24), mas meta-análises mostram efeito médio perto de zero e dependente de contexto | Fato reportado **com ressalva**: o binário aqui não se apoia em "lei" da sobrecarga de escolha, e sim em custo de resposta (um toque vs. digitar) e leitura dos dois lados | Iyengar & Lepper (2000); Scheibehenne et al. (2010), via https://quirklabscience.com/behavior-paradoxes/choice-overload-paradox |
| Foto/nome de pessoa identificável é **dado pessoal** (LGPD, Lei 13.709/2018): uso em perfil com fim econômico pede base legal, na prática **consentimento** livre, informado e revogável; direito de imagem (CF art. 5º, X; CC art. 20) protege o uso sem autorização, sobretudo comercial | Fato reportado (resumo jurídico de fontes secundárias; não é parecer — em caso concreto, vale orientação de advogado) | https://soltapost.com/blog/lgpd-e-redes-sociais ; https://preambulomarketing.com.br/blog/autorizacao-de-uso-de-imagem |
| "Fechamento pedindo pauta + binário fixado + episódio-resposta ~1 em 4 aumenta comentários/retorno **neste canal**" | **Hipótese** — plausível pelo mecanismo (custo baixo de responder, pauta já validada por quem perguntou, reconhecimento de quem participa), sem medição neste canal; testar com dados (Fase 1: medir), comparando episódios com/sem reciprocidade sem tratar correlação como causa | — |
| "Fixar comentário aumenta alcance/algoritmo" | **Não verificado / não adotado como justificativa** — guias divergem e não há confirmação oficial de sinal de ranking; o fixado aqui serve à conversa humana (primeira coisa que quem abre os comentários lê), não a promessa de alcance | https://www.lilachbullock.com/how-to-pin-a-comment-on-instagram/ (relato de teste próprio, sem efeito mensurável) |
| "Responder a todos / transformar toda foto em episódio" | **Recusado por desenho** — promessa que o canal não cumpre vira frustração e fila; o código barra a promessa e exige o "pode virar" | Regra do canal (este documento) |

Leitura honesta: a evidência sustenta **pedido de pauta de baixo custo,
pergunta de dois lados e resposta em vídeo a quem perguntou** como formato
de comunidade — não sustenta promessa de alcance nem de resposta universal.
Por isso o desenho põe os limites em código (binário de 2, "pode virar",
consentimento registrado, dado pessoal barrado, frequência com teto para
resposta) e deixa o que é gosto — qual pauta escolher — para o autor.

## Regras de reciprocidade, moderação e privacidade

1. **Fechamento é a última fala.** Pedido de pauta declarado no JSON mas
   não falado no fechamento não conta (validado por código).
2. **"Pode virar", nunca promessa.** "Respondo todos", "todas as perguntas
   viram episódio" e equivalentes: recusados por código. Seleção é
   editorial: pergunta repetida e conta conferível têm prioridade.
3. **Foto só com aviso e autorização.** Pedido de foto exige
   `aviso_privacidade` (sem rosto, sem placa/endereço, uso só com
   autorização). Foto de seguidor em episódio exige
   `foto_autorizada: true` + `registrado_em`; sem isso, descrever sem
   mostrar. Consentimento pode ser revogado: revogou, sai do ar/da pauta.
4. **Crédito com `@` só com consentimento.** Sem `credito_autorizado`,
   crédito genérico. Nome, e-mail, telefone, CPF, endereço e link em
   qualquer texto do campo: recusados por código.
5. **Binário de verdade.** Exatamente 2 opções qualitativas (sem número),
   pergunta com os dois lados ("ou") ou sim/não, consistente com o
   `comentario_fixado` de texto + "Fonte:".
6. **Episódio-resposta declara a origem.** Marca nas 2 primeiras cenas,
   episódio de origem existente e anterior, plataforma e resumo
   registrados no roteiro e no pacote.
7. **Proibido em `sensivel`.** Caso real com vítimas/investigação não pede
   foto/pauta nem vira episódio-resposta.
8. **Moderação manual com checklist** (vai no pacote): fixar o binário
   logo após postar; ler comentários nas primeiras horas sem prometer
   episódio; spam/ofensa/dado pessoal de terceiro ocultar/denunciar pelas
   ferramentas da plataforma, sem republicar; nada de engajamento
   artificial, compra de seguidores ou mensagem em massa.
9. **Frequência**: padrão na maioria (fechamento/binário), resposta
   ~1 em 4 no máximo — metas de pauta com aviso no `check.py`
   (janela ≥ 6 roteiros novos); legados grandfathered e demos fora da conta.

### Exemplos bons

- ✅ Fechamento `foto_ou_pergunta` + aviso padrão + binário "Num ombro ou
  nos dois?" (demo ei-908, mochila).
- ✅ Episódio-resposta a pauta com crédito genérico, sem foto, origem
  registrada (demo ei-909, meio balde — pauta fictícia de demonstração,
  declarada como tal; nenhum seguidor real citado).
- ✅ Crédito `@seguidor` com `credito_autorizado: true` e
  `registrado_em` em data ISO.

### Exemplos ruins (e o que o código faz)

- ❌ "Respondo todos os comentários!" — **recusado por código** (promessa).
- ❌ Pedir foto sem aviso de privacidade — **recusado por código**.
- ❌ `usa_foto: true` sem `foto_autorizada` — **recusado por código**.
- ❌ Crédito `@fulano` sem consentimento registrado — **recusado**.
- ❌ Binário com 3 opções ou opções iguais — **recusado por código**.
- ❌ Resumo da pergunta com telefone/e-mail do seguidor — **recusado**.
- ❌ Episódio-resposta sem "vocês perguntaram" na abertura — **recusado**.
- ❌ Reciprocidade em menos da metade dos episódios novos, ou resposta
  em metade deles — **aviso de pauta** no `check.py`.

O código barra forma, promessa, privacidade, consentimento, dado pessoal
e consistência; ele **não** escolhe a pauta nem julga se a foto pode ir ao
ar — isso é do autor, com o consentimento registrado na mão.

## Implementação

- `src/ei/producao/reciprocidade.py` (novo): `TIPOS_FECHAMENTO`,
  `TEMPLATES_FECHAMENTO`, `AVISO_FOTO_PADRAO`, `CHECKLIST_MODERACAO`,
  `validar(r, ids_conhecidos=None)` (ausente = `[]` sem aviso),
  `avaliar_frequencia(roteiros)`, `textos(r)` (legenda/comentário
  fixado/Stories enquete/crédito/origem/checklist; sem campo = `None`),
  `credito_linha(r)`, `cena_fechamento(r)`, `rotulo(r)` e
  `desenhar_fechamento` opt-in. Reusa `JURIDICO`/`REGIAO` de
  `opiniao.py` e `GARANTIA` de `fatos.py` — um bloqueio só.
- A validação mora fora de `roteiro.py` pelo mesmo motivo dos itens 3–5:
  `roteiro.py` entra no hash de `estoque.versao()` de todos os vídeos.
  `reciprocidade.py` entra no hash só de quem o importa
  (`estoque.OPCIONAIS`; quem usa também depende de `mascote.py` e
  `opiniao.py`). `estoque.py` está fora do hash — pino do EI-006
  conferido por teste.
- `scripts/pacote_fb_tiktok.py`: integração do gerador de textos
  (legendas com pauta/crédito, `comentario_fixado.txt`,
  `stories_enquete.txt`, `reciprocidade.json`, seção no `metadados.md`)
  e leitura de roteiro também em `roteiros/demo/` e
  `roteiros/variantes/`. Script fora do hash: pacote de legado sem o
  campo sai idêntico ao de antes (testado).
- `scripts/check.py`: valida `reciprocidade` em `roteiros/`,
  `roteiros/variantes/` e `roteiros/demo/` (origem conferida contra
  todos os ids) e imprime a frequência entre episódios novos.
- `roteiros/demo/ei-908-*.json` e `ei-909-*.json`: 2 demos novos
  (mochila com fechamento foto/pergunta + binário; meio balde como
  episódio-resposta anônimo sem foto), fora da fila e do estoque, com
  `opiniao` do item 3, contas conferidas por `fatos.py` e
  `versao_schema: 2`. Ids 908–909 na sequência dos demos 901–907.
- `tests/test_carisma_reciprocidade.py`: opt-in de verdade, aceita/
  rejeita (tipo, chaves, posição do fechamento, promessa, aviso de
  foto, binário/consistência/fonte, origem/marca/consentimento/foto,
  dado pessoal, sensível), frequência, textos e pacote gerado
  (demo com arquivos novos, legado sem), demos fora da fila com contas
  conferidas, desenho opt-in e pino EI-006.
- Prova local (fora do repo, em
  `~/workspace/engenharia-invisivel-post/carisma/item6-reciprocidade/`):
  pacotes gerados dos demos (textos), frame do fechamento 1080×1920 e
  relatório de validação.

## Pendências do titular

1. Aprovar templates de fechamento, aviso de privacidade e metas
   (padrão na maioria; resposta ~1 em 4) como voz da reciprocidade.
2. Decidir em qual episódio real a reciprocidade estreia e quem faz o
   passo manual (fixar comentário, postar enquete, moderar) no dia —
   hoje nada é postado/fixado automaticamente.
3. Confirmar no app (conta real) a disponibilidade de fixar o próprio
   comentário e de responder comentário com vídeo antes da estreia.
