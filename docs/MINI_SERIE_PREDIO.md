# Mini-série 01 — O prédio de 20 andares (EI-058–061)

Primeira mini-série do canal, 30/12/2026. Mesmo objeto nas quatro
partes, um mecanismo invisível por parte, cliffhanger de cálculo no
fim de cada parte (a última fecha) e o Seu Achismo
(`docs/CETICO_SEU_ACHISMO.md`) duvidando, apostando errado e travando
em todas. **Fora da fila** (`config/canal.json` intacto) e sem
publicação: entrar na fila e postar é decisão do titular, na cadência
dele. Homologação é de revisor diferente do produtor.

## Por que este tema

- **Objeto desenhável pela geometria real** (regra prova-rigor):
  fachada com grade de janelas/varandas, caixa cilíndrica no topo,
  térreo com pilotis; corte com lajes, pilares, coluna e estacas.
  Reconhecível em ~1 s sem etiqueta, e o mesmo desenho sustenta os
  quatro mecanismos com zoom/destaque diferente por parte.
- **Conta forte em cada parte**, com norma brasileira como fonte e
  hipótese do exemplo declarada (não é um prédio real nem projeto).
- **Dor cotidiana**: peso que ninguém vê, pilar que ninguém nota,
  chuveiro fraco no último andar, vento que empurra sem aparecer.
- **Arco**: peso → quem segura → água lá em cima → vento de lado.
  Cada cliffhanger é a pergunta da parte seguinte, feita pelo cético.

## O prédio do exemplo (hipóteses declaradas nos roteiros)

20 andares, pavimento de 20 m × 15 m (300 m²), pé-direito de 3 m
(60 m), espessura equivalente de concreto de 20 cm por pavimento,
grade de 20 pilares, caixa de 60 m³, fachada de 1.200 m². Carro de
comparação: 1,5 tonelada. Desenho sem escala.

| Parte | Pergunta | Conta central | Fonte | Cliffhanger |
|---|---|---|---|---|
| 1 · EI-058 (F6) | Pesa quantos carros? | 150 t/andar → 3.000 t = 2.000 carros | NBR 6120:2019 (25 kN/m³) | Desce por quantos pilares? |
| 2 · EI-059 (F2) | Um pilar carrega quanto? | 196 tf no térreo = 130 carros; 82 kgf/cm², ~27% da classe | NBR 6120:2019 (153 kgf/m²) | A caixa guarda quantas toneladas? |
| 3 · EI-060 (F3) | Chuveiro fraco no topo? | 60 mil L = 60 t; 589 kPa no térreo × 29 kPa no topo | NBR 5626:2020 (400/10 kPa) | O vento pesa quanto? |
| 4 · EI-061 (F2) | Vento empurra quanto? | q=0,613·30² → 68 tf = 45 carros; peso vence 11× | NBR 6123 (q=0,613·Vk²) | Fecha: próxima série |

## Estrutura de cada parte

Dor/número na cena 0 (≤3 s), veredito parcial no spoiler da cena 1
(≤5 s), aposta errada do Seu Achismo, pergunta de decisão
(mais/menos), micro-payoff em 8–12 s, mecanismo no corte/planta,
payoff com comparação e reação do Capitão até 60%, trava do cético,
ressalva honesta, opinião, cliffhanger de cálculo e fechamento com
pergunta nos comentários. Sem meta-conversa de abertura e sem cauda
de eco (QA de planos). Selo **PARTE n/4** carimbado em toda cena e na
capa; cena numerada e palavra gigante como manda a direção de arte.

## Ressalvas (declaradas na fala, na legenda e no roteiro)

- É o prédio do exemplo: dimensões, espessura equivalente, grade de
  pilares, caixa e rajada são hipóteses; prédio real varia.
- Parte 1 conta só a estrutura: parede, piso, móvel, gente e caixa
  pesam ainda mais.
- Parte 2 é pilar médio de grade regular, sem coeficientes de
  majoração/minoração: ordem de grandeza, não projeto nem
  verificação de segurança.
- Parte 3 é pressão estática: nível da caixa e perda de carga mudam
  o valor no ponto de uso.
- Parte 4 é simplificada: sem coeficiente de arrasto/pressão da
  geometria, sem fatores S1/S2/S3 e sem resposta dinâmica da
  NBR 6123; a rajada já é a característica do exemplo, não a
  velocidade básica de uma cidade.

## Código

- `src/ei/producao/cenas_predio.py`: cena `predio` (modos abertura,
  spoiler, aposta, pergunta, medida, planta, conta, corte,
  comparacao, payoff, trava, vento, pressao, pilar_zoom, ressalva,
  veredito, cliffhanger, opiniao, fechamento), com a assinatura de
  marca e o selo PARTE n/4. Cena nova não refaz vídeo pronto.
- Roteiros `roteiros/ei-058…061-*.json` com `direcao_arte` declarada,
  planos/recurso/estímulo por cena e afirmações conferidas por
  `fatos.conferir`.
- Pacotes de postagem (MP4, capa-cartaz, legenda, relatório) fora do
  repo, em `~/workspace/engenharia-invisivel-post/mini-serie-01/`.
