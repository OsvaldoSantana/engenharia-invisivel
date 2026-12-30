# Capitão Prancheta + dinamismo — redesenho provado no EI-048

Motivo: avaliação do titular na estreia do lote 5 (EI-048): personagem
de baixíssimo carisma (pequeno, estático no canto, balão sem bordão
falado), arte visual pior e vídeo menos dinâmico que os lotes 1–3.
Prova fora da fila: EI-048 re-renderizado corrigido em
`~/workspace/engenharia-invisivel-post/ei-048-corrigido/`, sem publicar
nem mexer em `config/canal.json`/fila. Branch local
`capitao-dinamismo-prova`, sem merge.

## Personagem (`mascote.py`)

- Corpo inteiro GRANDE em cena (600–720 px; `POSICAO_PADRAO` 680 px,
  pés no palco y=1500) — abaixo de ~450 px a expressão não lê.
- Cada expressão tem pose própria (braços articulados, base das
  pernas, inclinação, conteúdo da prancheta): neutro, espanto, ironia,
  veredito, aposta + novas **susto** (pula, capacete descola, suor),
  **vitoria** (pulinhos, olhos felizes, estrelas), **duvida** (coça a
  cabeça, "?" flutuando).
- Vida contínua: respiração, piscar, pupila que mira o objeto
  (`olhar`), boca que fala (`falando`), squash & stretch, capacete com
  follow-through, sombra que responde ao pulo.

## Ritual, bordão e assinatura (`ritual.py`, `montagem.py`)

- Abertura: hook grande na tela desde t=0 (gancho não atrasa); o
  Capitão entra **pulando** da esquerda, pousa apontando para o hook e
  **fala o bordão** — balão e voz sincronizados.
- Bordão falado na voz faber atual: **"Bora fazer a conta!"** (e eco
  "…de novo?" no fechamento, costurando o loop). O "Oxe," fica
  marcado para a voz nova em `ritual.BORDAO_VOZ_NOVA` e em
  `capitao.bordao_voz_nova` do roteiro: "oxe" é gíria candidata em
  `config/girias.json` ("só com voz de sotaque nordestino") e o portão
  de gírias reprova a fala com ela na voz atual. Quando a voz
  pernambucana for aprovada: trocar as falas da cena 0/final e aprovar
  a gíria — nenhuma cena muda.
- Assinatura sonora (batida de prancheta + arpejo) agora **entra no
  vídeo**: hook opt-in em `montagem.py` (`capitao-opt-in`, mesmo
  mecanismo do `entonacao-opt-in`) mistura abertura em t=0 e
  fechamento na última cena, e atrasa a voz da cena 0 em 0,55 s para a
  assinatura tocar antes do bordão. Quem não declara `capitao` no
  roteiro não muda de hash (pino do EI-006 conferido em teste).

## Biblioteca de cenas (`componentes.py`)

- `cenario(palco=True)`: quadro inteiro — lua/estrelas e telhados em
  parallax, piso em perspectiva, faixa atrás da legenda. Acaba a
  metade inferior vazia.
- `camera(ctx, t, dur, modo)`: push/pull/pan/impacto/deriva contínuos,
  com deriva orgânica; fundo fora da câmera = parallax.
- `numero_contando`: o número conta até o valor do roteiro e pousa
  com pulso; `payoff_grande`: raios + contagem + anéis de choque +
  `confete` — o payoff ocupa a tela.
- Componentes existentes ganharam movimento contínuo: cartão com
  brilho viajando, pausa binária disputando, barra com listras
  andando/tremendo acima da marca e número contando, comparador com
  quique e contagem, conta com termos deslizando e resultado contando
  (aceita vários operadores), gráfico com curva suave e ponto viajante
  com rastro, cota que se estica, carimbo com anéis de impacto.

## Cena do varal (`cenas_varal.py`) e roteiro EI-048

- Física visível: flecha com mola cedendo a cada roupa que cai,
  roupas com forma (camiseta/calça/toalha/vestido) balançando e
  esticando molhadas, gotas com gravidade e respingo na poça, fio
  vibrando sob tensão, poste fletindo e rachando, setas de tração.
- Capitão atuando em todas as 20 cenas (aposta → dúvida → susto no
  payoff → vitória), câmera própria por cena.
- **Correção de conta na tela**: a cena da fórmula mostrava
  "25 ÷ 16 = 250" (não fecha); agora mostra **25 × 16 ÷ 1,6 = 250**.

## Impacto se mergear (decisão do titular)

`mascote.py`/`ritual.py`/`componentes.py` entram no hash de quem os
usa: os renders do lote 5 (EI-048–057) e demais cenas com componentes
ficam desatualizados e precisariam de re-render + nova homologação
sobre o MP4 exato. Nada disso foi feito aqui: fila, canal e
publicações intactos; a prova é só o EI-048 corrigido fora da fila.
