# QA de planos e linguagem visual didática

Regra de 29/12/2026, da avaliação do Osvaldo: "o plano visual do
vídeo foi muito o mesmo e menos dinâmico… o recurso visual para ser
mais intuitivo e didatico é importante e o estímulo visual é o que
prende". Diagnóstico: defeito do sistema de cenas do lote 5
(biblioteca sem regra de plano) — corte para o mesmo enquadramento,
não falta de corte.

## Declaração obrigatória por cena (roteiro JSON, do EI-049 em diante)

- `plano`: `geral | close_personagem | close_objeto | diagrama |
  zoom_detalhe | raio_x | comparacao | antes_depois`
- `recurso_didatico`: lista de `seta_proporcional |
  deformacao_exagerada | contagem | comparacao_escala |
  objeto_conhecido | zoom_ponto_critico | antes_depois | raio_x |
  troca_de_escala` — só o que a cena de fato desenha ou passará a
  desenhar via `componentes.py` (pendência registrada, nunca
  declarada como pronta)
- `estimulo_em_s`: instantes relativos à cena em que algo visual
  novo acontece (entrada/pouso de elemento, reação, ciclo do objeto
  bespoke). Respiração/piscar do mascote não conta.

## Itens automáticos (`src/ei/producao/planos.py`, portão no check.py)

1. Planos distintos ≥ 4 por vídeo.
2. Nenhum plano repetido em cenas consecutivas.
3. Tempo sem estímulo novo ≤ 3,0 s (estimulos + cortes; duração
   estimada pela fala, 2,75 palavras/s do lote 5).
4. Cena de conta com ≥ 1 `recurso_didatico`.
5. Payoff em plano `comparacao` ou com
   `seta_proporcional`/`comparacao_escala`, e reação do Capitão
   Prancheta Viva (conceito C) declarada em `reacao_capitao`.
6. Mini-revelação (spoiler) na cena 1 até 25% do vídeo; payoff
   principal até 60%; sem meta-conversa de abertura nem fala
   repetida (cauda de eco).

## Pendências de desenho (declarado ≠ desenhado ainda)

Funções que faltam para o desenho acompanhar a declaração dos
EI-049–057. Até entrarem, o re-render usa o desenho atual:

- **Geral**: `capitao_prancheta_viva()` em `mascote.py` — conceito C
  (prancheta é a cabeça, papel amassa no susto, carimbo na testa no
  veredito, capacete minúsculo torto). Hoje o mascote é o boneco com
  prancheta na mão; a reação do payoff está declarada no roteiro.
- **EI-049**: `_projecao_horizontal()` (planta/diagrama da área,
  cena 8) e zoom da amarração em `cenas_telha.py` (cena 14;
  antes/depois 32%→40% pode usar o parâmetro `raso` existente).
- **EI-050**: cota por eixo + `_piscina_corte_lateral()` (largura e
  fundura, cenas 5–6) e comparador balde×piscina no payoff
  (`componentes.comparador_escala` ligado em `cenas_piscina.py`).
- **EI-051**: interior/raio-x do vapor (cena 4), `zoom_valvula()`
  (cena 5) e `seta_proporcional()` em `componentes.py` para o
  empurrão do payoff crescer com o valor (310→390 kgf).
- **EI-052**: zoom da junta já no spoiler (cena 1; reusar
  `junta_zoom`) e comparação de escala dos 3,19 m no payoff
  (objeto conhecido ao lado da conta).
- **EI-054**: `setas_proporcionais_perna()` — 22,5 × 45 kgf lado a
  lado no payoff, comprimento = magnitude.
- **EI-055**: `contagem_degraus_pente()` — contagem animada dos
  degraus passando no pente no payoff (75/min).
- **EI-056**: comparador gente×concreto já no payoff (reusar o
  `comparador` da cena 11) e barra da metade no veredito.
- EI-053 e EI-057: payoff já desenha a comparação (grade de 25
  piscinas acendendo; pontinha do gelo fora da água).
