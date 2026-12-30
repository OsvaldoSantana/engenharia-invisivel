# QA de planos e linguagem visual didática

Origem: avaliação do titular (29/dez/2026) — "o plano visual do vídeo
foi muito o mesmo e menos dinâmico… o recurso visual para ser mais
intuitivo e didatico é importante e o estímulo visual é o que prende".
Diagnóstico: defeito do sistema de cenas do lote 5 (biblioteca sem
regra de plano), não só de um roteiro.

Implementação: `src/ei/producao/qa_planos.py` (validador mensurável,
testes em `tests/test_qa_planos.py`), cobrado no portão
`scripts/check.py`. Fora do hash de estoque de quem não o importa
(opt-in, como mascote/humor); `roteiro.py` não é tocado.

## Declaração por cena (roteiro JSON)

```json
{
  "fala": "…",
  "visual": {"tipo": "varal", "modo": "conta"},
  "plano": "diagrama",
  "recurso_didatico": ["seta_proporcional"],
  "estimulo_em_s": [0.0, 1.4],
  "payoff": "mini",
  "duracao_s": 3.6
}
```

- `plano`: `geral | close_personagem | close_objeto | diagrama |
  zoom_detalhe | raio_x | comparacao | antes_depois`
- `recurso_didatico`: lista de `seta_proporcional |
  deformacao_exagerada | contagem | comparacao_escala |
  objeto_conhecido | zoom_ponto_critico | antes_depois | raio_x |
  troca_de_escala | comparacao` (vazia só em cena de ritual/
  fechamento: primeira/última ou `papel`/`modo` de abertura/
  fechamento/ritual)
- `estimulo_em_s`: instantes relativos à cena em que algo visual novo
  acontece (plano, recurso, número ou reação do personagem)
- `payoff`: `"mini"` na mini-revelação, `"principal"` no número
  principal (ou `mini_payoff`/`payoff_principal: true`; principal
  também é reconhecido por `humor.cena_payoff` ou `modo: payoff`)
- `duracao_s` opcional; sem ele a duração é estimada pela fala
  (palavras/2,5 + 0,12 s, mínimo 1,2 s). Quem tem durações reais do
  planejamento passa `validar(roteiro, duracoes=[...])`.

## Itens automáticos (reprovam)

1. **Planos distintos** ≥ 4 por vídeo.
2. **Nenhum enquadramento repetido** em cenas consecutivas.
3. **Tempo sem estímulo novo** ≤ 3,0 s em qualquer trecho (união dos
   `estimulo_em_s` + cortes de cena + fim do vídeo).
4. **Cena de conta com recurso**: cena com número/cálculo
   (`modo` conta/calculo/formula/payoff, `valores`/`resultado` no
   visual, dígito na `tela` ou `"conta": true`) declara ≥ 1 recurso.
5. **Payoff com comparação**: cena do número principal com plano
   `comparacao` ou recurso `seta_proporcional`/`comparacao_escala`.
6. **Tempo-até-payoff**: mini-revelação ≤ 25% do vídeo e principal
   ≤ 60% (início da cena marcada / duração total).

Vocabulário é fechado: plano/recurso desconhecido, declaração parcial
e estímulo fora da cena reprovam com a cena nomeada.

## Aplicabilidade (não quebra legado)

- Roteiro **sem declaração e fora do lote 5** (EI-048–057):
  `aplicavel=False`, passa em silêncio.
- Roteiro que **declara** (qualquer cena) ou marca `"qa_planos": true`:
  cobrado por inteiro — declaração parcial reprova.
- **Lote 5 sem declaração**: `aplicavel=True` no validador (reprova
  nele), mas `scripts/check.py` trata como **aviso** listando os ids
  até a re-anotação EI-049–057 entrar; depois disso o aviso vira erro.
  Cena reprovada volta para reescrita de plano, não só de texto.

## Fora deste validador (precisa de render)

Personagem varia com o plano (close na aposta/veredito, menor no
diagrama, reação desenhada × declarada no payoff), ocupação média do
quadro ≥ 32% e composição repetida ≤ 30% das cenas são itens do QA
visual sobre quadros renderizados, não das declarações.
