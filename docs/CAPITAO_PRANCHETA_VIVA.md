# Capitão Prancheta Viva (conceito C) + QA de planos

Decisão do titular em 30/dez/2026 (00h48): conceito **C** entre os três
propostos. Integra a prova de dinamismo (`docs/CAPITAO_DINAMISMO.md`,
branch `capitao-dinamismo-prova`) substituindo o mascote genérico pelo
personagem novo, sem tocar fila/cadência/publicações.

## Personagem (`src/ei/producao/mascote.py`)

A prancheta **é** a cabeça: rosto de tinta azul (`#1D4ED8`) desenhado
no papel pautado, presilha vermelha como "cabelo", **capacete
minúsculo torto** no canto da prancheta, **lápis gigante** atrás da
"orelha", corpinhos de macacão vermelho, luvas brancas, botas amarelas
gigantes e **carimbo** na mão esquerda.

Mesma API e comportamento da prova de dinamismo:

- `mascote(ctx, x, y, s, t, expressao, vira, entrada, falando, olhar)`,
  `EXPRESSOES` (neutro/espanto/ironia/veredito/aposta + susto/vitoria/
  duvida), `POSICAO_PADRAO`, `CORES` (chaves legadas mantidas p/
  ritual/humor/opinião + `tinta`/`corpo`/`luva`/`bota`).
- Corpo inteiro atuando: pose dos dois braços, base das pernas,
  inclinação da prancheta-cabeça e conteúdo no papel por expressão
  (check, `?`, `!`, `≠`, conta anotada desenhando).
- Reações próprias do conceito: **susto amassa o papel** (vincos +
  squash da cabeça no pouso, capacete descola), **veredito carimba a
  testa** (marca com check + anéis de impacto, carimbo batendo na mão),
  vitória em pulinhos com estrelas, dúvida coçando o topo da
  prancheta, aposta apontando p/ quem vê, ironia com pálpebra de papel.
- Vida contínua: respiração, piscar, pupila que mira (`olhar`), boca
  de tinta falando (`falando`), follow-through do capacete/lápis,
  sombra que responde ao pulo. Envelope ≈1,20×s acima dos pés, igual
  ao mascote anterior — nenhuma cena reposiciona.
- `humor.py` adaptado: gags de capacete usam o capacete minúsculo do
  canto (recorte só dele); `prancheta_voa` vira a **folha pautada
  voando** (a cabeça-prancheta fica); olho arregalado nas posições do
  rosto de tinta.

## Bordão e assinatura (inalterados da prova)

- Bordão **falado** na voz faber atual: **"Bora fazer a conta!"** —
  sem "Oxe" até a voz nova (gíria candidata em `config/girias.json`);
  lugar marcado em `ritual.BORDAO_VOZ_NOVA` e `capitao.bordao_voz_nova`
  do roteiro.
- Assinatura sonora mixada via hook opt-in `capitao-opt-in` em
  `montagem.py` (abertura t=0, fechamento na última cena, voz da cena
  0 atrasada 0,55 s). Quem não declara `capitao` não muda de hash
  (pino EI-006 `0f8995ba3fb976fe` conferido em teste).

## QA de planos (`src/ei/producao/planos.py`, `docs/QA_PLANOS.md`)

Validador mensurável das declarações por cena (`plano`,
`recurso_didatico`, `estimulo_em_s`) mergeado no PR #131 junto da
re-anotação EI-049–057: planos distintos ≥4, sem repetição
consecutiva, ≤3,0 s sem estímulo, cena de conta com recurso, payoff
com comparação e reação do Capitão declarada, mini-revelação ≤25% e
principal ≤60%. Obrigatório do EI-049 em diante no portão
`scripts/check.py`; EI-048 e legados sem declaração não quebram.
(Este PR trazia um validador equivalente, `qa_planos.py`, removido na
reconciliação para não duplicar a regra.)

## Impacto se mergear

`mascote.py`/`humor.py` entram no hash de quem os usa: renders do
lote 5 (EI-048–057) e demais cenas com o personagem ficam
desatualizados e precisam de re-render + nova homologação sobre o MP4
exato antes de publicar. Fila, canal e publicações intactos nesta
branch; prova de render fora da fila (folha de expressões + cenas do
EI-048 + vídeo curto de 3 cenas).
