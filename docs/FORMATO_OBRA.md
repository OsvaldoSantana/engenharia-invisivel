# Formato "obra que dá errado" (E12)

01/01/2027. Vale para roteiro com `"formato": "obra"`, a começar por EI-062 e EI-063.

## Por que mudar
- No Instagram, o tempo médio assistido separou 25 de 26 posts: com 21 s ou mais foram distribuídos; abaixo disso pararam perto de
  130 Views. A conta não tem restrição: o Status do perfil estava verde nos três itens em 01/01 às 21h33.
- O molde de 30/12 manda entregar o veredito em até 5 s. Dos 61 roteiros, 48 dizem "Spoiler" na segunda fala.
- No YouTube, canais pequenos de engenharia cresceram em dezembro com outra estrutura (busca no vidIQ em 01/01):

| Canal | Inscritos | Vídeo | Views | Idade |
|---|---|---|---|---|
| Radar Construtivo | 97 | ponte no meio do rio, 53 s | 52 mil | 3 dias |
| Decifrando o Mundo | 8,3 mil | muro de arrimo, 1min39 | 635 mil | 5 dias |
| Obra em 3D | 1,4 mil | casa na árvore, 1min03 | 321 mil | 1 mês |
| Gigantum | 173 | Itaipu, vídeo longo de 10min37 | 77 mil | 5 dias |

São os que deram certo, escolhidos por terem dado certo: servem de hipótese, não de previsão.

## A estrutura
1. Pergunta com perigo, dita no quadro zero.
2. Tenta do jeito errado e dá errado na tela, até 12 s.
3. Conserto. Aparece outra falha. Pelo menos três vezes.
4. A surpresa fica para depois de 75% do vídeo.
5. Convite para seguir na última fala, prometendo a próxima obra.

O portão é `src/ei/producao/trama.py`. Ele substitui veredito em 5 s, bordão, opinião, confissão, humor e declaração de planos.
Contas, fontes, gíria, bloqueio de conteúdo e QA do MP4 não mudam. Cada vídeo precisa de desenho próprio: a política de monetização do
YouTube recusa conteúdo repetitivo feito de molde.

## Como decidir
E12 em `dados/experimentos.json`, com o critério escrito antes do primeiro post. O painel avisa `PARE A FILA` com três posts seguidos
abaixo de 20 s.

## YouTube primeiro
O único Short do canal, EI-003, teve 1.061 Views, 92% de duração média assistida e 66,2% que não passaram adiante (Studio, 01/01). No
Instagram, o mesmo vídeo teve 38%. É um vídeo só. A fila do YouTube começa pelos 11 que passaram de 600 Views no Instagram.
