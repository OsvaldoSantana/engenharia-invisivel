# Carisma, item 7 de 7 — interface de entoação, 27/12/2026

Autorizado pelo titular em 27/12/2026 ("monte um plano com muita pesquisa e
implemente item a item individualmente de forma bem embasada"). Nada
publicado, nenhum roteiro existente alterado: os 47 roteiros atuais
(ei-001..ei-047), as variantes e os demos dos itens 3–6 ficam como estão,
sem tocar arquivo nem hash (pino do EI-006 `58bb655ce8e82352` intacto). A
entoação é campo **opt-in por cena**: cena sem `intencao`, síntese legada
idêntica; cena com `intencao`, direção aplicada no Piper.

Base: pesquisa de prosódia de 27/12/2026 (relatório completo fora do repo,
`research_notes/prosodia-piper-entoacao-20261227-1910/report.md`; fontes
principais citadas abaixo). A voz pernambucana em treino não foi tocada;
produção segue Piper faber.

## Decisão

Cada cena pode declarar **uma intenção**; o mapa determinístico traduz a
intenção em parâmetros conservadores do Piper + pós leve:

| intenção | length_scale | pausa antes (ms) | ganho (dB) | pitch (st)* |
|---|---|---|---|---|
| `gancho` | 0,94 | 0 | +1,0 | +0,5 |
| `pergunta` | 0,96 | 150 | +0,5 | +0,5 |
| `contexto` | 0,98 | 200 | 0 | 0 |
| `tensao` | 0,94 | 200 | +0,5 | 0 |
| `conta` | 1,00 | 250 | 0 | 0 |
| `suspense` | 1,08 | 450 | +0,5 | −0,5 |
| `payoff` | 1,10 | 400 | +1,5 | +0,5 |
| `veredito` | 1,06 | 300 | +1,0 | 0 |
| `ironia` | 1,04 | 300 | 0 | −0,5 |
| `cta` | 1,00 | 300 | +0,5 | 0 |
| `neutro` | 0,98 | 200 | 0 | 0 |

\* pitch é **interface** na v1 (validado e registrado, não aplicado — ver
Pitch). Aliases aceitos: `hook/curiosidade/setup/escalada/virada/revelacao/
fecho/loop`.

Schema por cena (forma curta ou objeto com overrides):

```json
{"fala": "São cinco quilos pendurados numa alça fina só.",
 "entonacao": {"intencao": "payoff",
               "texto_tts": "São cinco quilos, pendurados numa alça fina só.",
               "pausa_antes_ms": 450}}
```

- `fala` = texto de exibição (legenda); `texto_tts` = texto que vai ao
  Piper (pontuação de direção, número por extenso), **mesma contagem de
  palavras** — a legenda casa palavra a palavra com o alinhamento.
- Aliases do schema da pesquisa: `intent`, `text_tts`, `pause_before_ms`,
  `gain_db`, `pitch_st`, `length_scale`.
- Overrides limitados às faixas conservadoras (fora = erro, não clamp):
  `length_scale` 0,88–1,18 · `pausa_antes_ms` 0–700 · `ganho_db` −3..+3 ·
  `pitch_st` −1..+1.
- **Pausa do humor (item 5):** na cena de payoff com `humor`, sem override
  de pausa, a síntese consome `humor.pausa_antes_payoff_ms` (350–600 ms);
  override divergente gera aviso no `check.py`.
- Cena dirigida sintetiza com `normalize_audio=False` (a normalização por
  cena achataria o contraste gancho/payoff) **+ compensação própria de
  pico para −2 dBFS**: sem ela, a cena dirigida sai ~6 dB abaixo da
  legada normalizada a 0 dBFS (medido na prova); o headroom de 2 dB é
  onde o ganho da intenção mora, com teto anti-clip de 0,98 FS e ganhos
  (compensação + efetivo) registrados em `voz.ultima_direcao`.
- O silêncio inicial do Piper (~0,22 s medidos na prova) é cortado na
  cena dirigida (restam 40 ms de respiro): `pausa_antes_ms` é a pausa
  percebida, não pausa + silêncio do modelo.
- Master de loudness não muda: segue o `filtro_audio` da montagem
  (−15 LUFS / −3 dBTP alvo interno, QA ≤ −1,5 dBTP). A pesquisa cita
  −14 LUFS/−1 dBTP como referência de plataforma; apertar o alvo é
  decisão separada, não deste item.

## Pesquisa — fato, hipótese, não verificado

**Fato [F]**

- Piper não tem controle de emoção, pitch, ênfase nem SSML. Expõe
  `length_scale`, `noise_scale`, `noise_w_scale`, `speaker_id`, `volume`,
  `normalize_audio` (Python) e `--sentence-silence` (CLI); fonemas crus
  `[[...]]` corrigem pronúncia, não criam ênfase frasal. Tag SSML/markdown
  enviada ao Piper vira fonema lixo. (CLI oficial
  github.com/ohf-voice/piper1-gpl/docs/CLI.md; API Python.)
- `length_scale` multiplica durações de fonema (pitch preservado);
  faixa prática de narração 0,90–1,15, payoff até ~1,15; extremos degradam.
- Pontuação (`, . ? ! ; :`) é token treinado: remover achata a fala.
  Vírgula = respiro/continuação; ponto = fronteira de sentença.
- `noise_scale`/`noise_w` são ruído estocástico (timbre/ritmo entre takes),
  **não** slider de expressividade — por isso ficam no default da voz e
  nem são aceitos no schema.
- Chatterbox Multilingual V3 + pack pt-BR: MIT, `exaggeration`+`cfg`,
  finetune pt-BR dedicado, watermark; GPU recomendada.
  (huggingface.co/ResembleAI/chatterbox.) Kokoro pt-BR é grade D;
  XTTS-v2/F5-TTS (pesos)/Fish são não-comerciais ou condicionais;
  CosyVoice 3 não tem português; StyleTTS2 oficial é inglês.

**Hipótese fundamentada [H] (a validar em A/B cego na nossa voz)**

- Alavanca mais forte e segura é temporal: frases de 6–14 palavras, pausa
  explícita de 350–600 ms antes do payoff, `length_scale` 0,93–0,98 no
  gancho e 1,05–1,15 no payoff, ganho +1–2 dB e pitch +0,5–1 semitom só
  no segmento-chave. O mapa acima é essa hipótese com valores únicos
  conservadores (determinístico, testável).
- Termo-chave no fim da frase ou isolado em frase curta = ênfase natural
  no Piper; pergunta retórica no gancho, resposta só no payoff.
- `length_scale` absoluto do mapa vs. legado (base 0,92 + ajustes em
  `voz.py`): cena dirigida soa um pouco mais pausada que o legado. É o
  contraste da pesquisa; se o A/B disser que arrasta, o mapa inteiro
  desce ~0,04 num commit só.
- Ironia seca com pitch −0,5 st e pausa de 300 ms: leitura de gravidade;
  é o item mais especulativo do mapa.

**Não verificado [NV]**

- Reticências, travessão e MAIÚSCULAS no Piper pt-BR: sem evidência de
  efeito de ênfase (caixa alta ainda arrisca soletração). Regra: marca
  fica na legenda/tela; direção é segmentação + pausa própria. O
  `check.py` avisa quando aparecem no texto dirigido.
- Determinismo/seed do `piper-tts`: fontes divergiam; **medido na prova
  do item: duas sínteses legadas da mesma frase NÃO são byte-idênticas**
  nesta versão (VITS estocástico). "Legado idêntico" neste item = mesmo
  caminho e mesmos parâmetros; o take varia como sempre variou. Gerar N
  takes e escolher por QA é alavanca futura registrada na pesquisa.
- Qualidade real do Chatterbox pt-BR na nossa identidade vocal (não ouvido).
- Números de retenção de Shorts: observacionais, com viés de
  sobrevivência; direção, não lei.

## Regras de escrita para cena dirigida

- **Uma intenção por cena/frase.** Duas intenções = quebre a cena.
- **Segmentação 6–14 palavras por frase: aviso, não erro** (e só em cena
  dirigida; legado sem direção nunca avisa). Frase curta de ênfase
  (1–3 palavras) é legítima em `payoff/veredito/suspense/gancho`.
- Número por extenso no `texto_tts`; algarismo, SSML e markdown são erro.
- Gancho começa no frame 1: `pausa_antes_ms=0` na cena 0 (aviso se >0).
- Ênfase não se escreve, se dirige: frase curta + pausa antes +
  `length_scale` maior + ganho. Caixa alta só na tela.

### Exemplos bons

- `{"fala": "Por que a sacola corta a mão?", "intencao": "gancho"}` —
  pergunta curta, sem pausa, um pouco rápida e +1 dB.
- Payoff do demo ei-910: pausa de 450 ms, `length_scale` 1,10, +1,5 dB,
  vírgula no `texto_tts` isolando o número no começo da frase.

### Exemplos ruins (e o que o código faz)

- `"intencao": "grito"`, `length_scale: 1.4`, `pausa_antes_ms: 900` —
  erro de validação (catálogo/faixas fechados).
- `"texto_tts": "São 5 quilos..."` ou `"<break/> cinco quilos"` — erro
  (algarismo/SSML viram fonema).
- `"texto_tts"` com contagem de palavras diferente da `fala` — erro
  (legenda desalinharia).
- Frase de 18 palavras dirigida, reticências, `MUITO` em caixa alta —
  aviso no `check.py`, não bloqueia (legado nunca é cobrado).

## Pitch

`pitch_st` existe no schema, no mapa e no registro da direção aplicada
(`fator_pitch = 2^(st/12)`, `pitch_aplicado: false`), mas **não é aplicado
na síntese v1**: pitch shift sem preservação de formantes arrisca artefato
(chipmunk/gravidade falsa) e mexer na duração desalinharia legenda e
corte. A pesquisa trata pitch como o recurso mais arriscado dos três
(tempo > ganho > pitch). Entra quando houver implementação com formante
preservado (rubberband/PSOLA) aprovada em A/B cego — pendência registrada,
não promessa escondida no código.

## Chatterbox — opção avaliada, sem troca de produção

Chatterbox Multilingual V3 + pack pt-BR (MIT, controle real de
intensidade via `exaggeration`) é a alternativa registrada se o A/B da
direção no Piper não bastar. Custos: GPU, latência, watermark, risco de
alucinação de modelo autoregressivo (QA por ASR vira obrigatória) e
identidade vocal a revalidar. **Nenhuma troca de produção sem decisão do
titular**; o schema `intencao` foi desenhado para sobreviver à troca
(intenção → parâmetros de cada motor).

## Implementação

- `src/ei/producao/entonacao.py` — mapa, schema/validação, avisos de
  segmentação, `plano(r)`, `cena_efetiva` (pausa do humor), ganho com
  teto, `sintetizar(voz, cena)` no mesmo contrato de `Voz.falar`.
- Hook mínimo e marcado em `voz.py` (`falar(texto, cena=None)`: sem
  direção, caminho legado byte a byte) e `montagem.py` (`planejar` passa
  a cena efetiva). `estoque.versao()`: `entonacao.py` é módulo opcional
  por roteiro (só entra no hash de quem tem cena dirigida) e o hook
  marcado fica fora do hash de quem não usa — strip reproduz os arquivos
  legados exatamente, pino do EI-006 intacto. Quem usa entonação hasheia
  módulo + hook: mudar o mapa refaz só quem usa.
- `scripts/check.py` valida entonação em todos os roteiros e imprime
  cenas dirigidas + avisos (aviso não falha o portão).
- Demo fora da fila: `roteiros/demo/ei-910-demo-entonacao-sacola.json`
  (13 cenas, 10 intenções, um `texto_tts`, um override de pausa; contas
  e opinião conferidas; `planejar` com a Voz real: 46,1 s, legenda
  completa e em ordem — curto para a fila de 60 s, como demo basta).
- Testes: `tests/test_carisma_entonacao.py` — legado idêntico (PCM e
  parâmetros ao Piper com sintetizador falso determinístico), silêncio
  em todos os roteiros existentes, mapa/faixas/schema, segmentação como
  aviso, síntese dirigida (pausa deslocando tempos, ganho, teto),
  pausa do humor, demo e pino.
- Prova de áudio (fora do repo):
  `~/workspace/engenharia-invisivel-post/carisma/item7-entonacao/` —
  WAVs da mesma frase em legado vs. dirigido (Piper faber local) com
  parâmetros e durações/RMS/picos medidos.

## Pendências do titular

- Ouvir a prova (legado vs. dirigido) e dizer se o contraste está no
  ponto ou arrastado; ajuste do mapa é um commit.
- A/B cego pareado (preferência/CMOS) antes de dirigir roteiro de fila:
  desenho mínimo na pesquisa (12 roteiros, mesmo loudness final).
- Decidir se pitch entra (formante preservado + A/B) e se Chatterbox
  merece um piloto fora de produção.
- Roteiro novo dirigido entra na fila só com homologação própria, como
  qualquer episódio.
