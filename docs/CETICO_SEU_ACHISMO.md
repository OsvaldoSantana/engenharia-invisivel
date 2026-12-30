# Seu Achismo — o cético recorrente

Personagem de apoio do Engenharia Invisível, criado para a primeira
mini-série (EI-058–061, o prédio de 20 andares) e reutilizável em
qualquer episódio. Desenho em código: `src/ei/producao/cetico.py`
(opt-in no hash de estoque, como o mascote: quem não usa, não refaz).

## Função dramática

Ele é o vizinho do térreo que todo prédio tem. Três gestos, sempre
nessa ordem:

1. **Duvida** — braços cruzados, sobrancelha erguida: "isso aí não
   pesa tudo isso, não."
2. **Aposta errado** — dedo levantado, queixo alto: ele crava o
   número da intuição (200 carros, 20 toneladas, 5 toneladas de
   vento). O chute é declarado como hipótese no roteiro; ele nunca é
   fonte de número, só do erro que a conta corrige.
3. **Trava** — pés plantados, tremidinha: "peraí. Prova." É o gesto
   que obriga o Capitão a mostrar o mecanismo, não só o resultado.

Quando a conta fecha, ele se **converte** (chapéu na mão, polegar
levantado) — e já pede a próxima conta, que é o motor do
cliffhanger entre partes da mini-série.

A vítima da gag é a intuição dele, nunca uma pessoa real nem o
espectador: quem assiste apostou junto (pergunta de decisão) e erra
junto, sem ser humilhado — o Achismo erra por ele.

## Silhueta

Inconfundível em preto e oposta à do Capitão Prancheta Viva:

- Capitão: largo e retangular — prancheta-cabeça, corpo curto,
  botas gigantes, capacete minúsculo.
- Seu Achismo: **alto e fino** — chapéu-coco (domo + aba, fita
  vermelha), nariz comprido e pontudo, cabeça oval alongada, óculos
  redondos, bigode fino caído, terno comprido em triângulo até os
  joelhos, pernas finas, sapato pontudo comprido.

Em silhueta lê-se chapéu-coco + nariz + triângulo; nenhum dos três
existe no Capitão. `cetico(..., silhueta=True)` desenha a versão em
preto para o teste de leitura.

## Expressões mínimas

| expressão    | pose                                             |
|--------------|--------------------------------------------------|
| `duvida`     | braços cruzados, "?" flutuando                   |
| `aposta`     | dedo levantado, peito estufado                   |
| `trava`      | pés plantados, tremidinha, linhas de plantado    |
| `espanto`    | chapéu pula, braços abertos, olhos arregalados   |
| `convertido` | chapéu na mão, polegar levantado                 |

API espelha a do mascote:
`cetico(ctx, x, y, s, t, expressao, vira, entrada, silhueta)`,
com `(x, y)` = pés e `s` = altura em px.
