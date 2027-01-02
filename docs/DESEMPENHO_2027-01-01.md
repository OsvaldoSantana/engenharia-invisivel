# Por que o alcance caiu no Instagram, e o que muda (01/01/2027)

Leitura direta do Instagram em 01/01/2027, 18h49 de Brasília: 27 Reels, 3 seguidores. Os quadros foram comparados
desenhando a cena 0 de cada vídeo a partir do código. Nenhuma causa está provada: os estilos saíram em datas diferentes.

## O que os números mostram

| Abertura (cena 0) | Posts | Saída em 3 s, mediana | Mínimo e máximo | Mais de 600 Views |
|---|---|---|---|---|
| **antiga**: fundo escuro, um objeto, pergunta dita no quadro zero | 18 | 28,7% | 20,2% a 42,9% | 12 de 18 |
| **capitao**: mascote e "Bora fazer a conta!" sobre a antiga (EI-048, 049) | 2 | 38,1% | 37,0% a 39,1% | 0 de 2 |
| **papel**: direção rigor, papel claro, etiquetas, faixa e mascote (EI-005, 029, 032, 050 a 053) | 7 | 50,0% | 41,6% a 65,7% | 0 de 7 |

1. **A abertura de papel perde mais gente, mesmo com alcance igual.** Entre os vídeos que ficaram em até 201 Views, a
   antiga (6 posts) perdeu de 23% a 42,9% e a de papel (7 posts) de 41,6% a 65,7% (permutação bilateral,
   p = 0,004). Só no período da queda são 3 contra 7 (p = 0,03).
2. **O problema não é só o bordão.** EI-005, 029 e 032 abrem com a pergunta, sem "Bora fazer a conta!", e perderam 42% a 56%.
3. **A queda parece ter começado antes da abertura nova.** EI-015, de abertura antiga, parou em 201 Views às 18h29 de 29/12, 1h40
   antes do primeiro Capitão. EI-028 e 010, também antigas, pararam em 147 e 142. O sinal é
   fraco: na fase boa, 3 de 15 também tinham parado em 137 a 148. Três seguidos, com a taxa daquela fase, teriam 0,8% de
   chance. Logo, a abertura piorou a retenção, mas
   outra coisa também segurou o alcance. O que é, os dados não dizem.
4. **O intervalo entre posts não separa os dois períodos.** A mediana foi de cerca de 4 h na fase boa (12 de 15 passaram
   de 600) e de cerca de 4 h na ruim (0 de 12).
5. **O E7 perdeu o controle.** Desde 30/12 a "fila normal" (EI-032, 005, 029) também saiu em papel e com o Capitão.
6. **A fila parou esperando refação.** O registro do EI-053 diz que o próximo, EI-011, aguarda a versão em papel. Nada saiu
   depois das 0h30 de 01/01.

O que o Instagram diz: o conteúdo não recomendável, ou a conta inteira, deixa de ir para quem não segue, e isso aparece em
Configurações, Conta, Status da Conta ([Instagram para criadores](https://creators.instagram.com/blog/instagram-recommendations-eligibility-tips-creators)).
Com 3 seguidores, quase todo o alcance vem de recomendação. Só o titular consegue abrir essa tela.

## O que muda

| Mudança | Onde |
|---|---|
| Próximos 16 posts de abertura antiga, sem refazer em papel. Os 8 primeiros são o E11; os outros 8 cobrem as 24 h até a leitura do oitavo | `config/canal.json`, `dados/experimentos.json` |
| EI-054 a 057 ganham a **abertura limpa**: fundo escuro, objeto em movimento, pergunta no quadro zero. Da cena 1 em diante, direção rigor inteira | `rigor_abertura.py`, cenas e roteiros |
| Pergunta ou número antes do bordão, conferido em todo roteiro do EI-054 em diante | `abertura.py`, `scripts/check.py` |
| Painel mostra a saída por estilo e manda parar com 3 posts seguidos do mesmo estilo perdendo 40% ou mais | `metricas.py` |
| E7 pausado; E2 passa a comparar abertura limpa e antiga, depois do E11 | `dados/experimentos.json` |
| Ritmo de 3 h, como o titular manteve em 01/01/2027, no lugar das 24 h antigas | `config/canal.json`, `CLAUDE.md` |

A direção rigor continua sendo o padrão aprovado pelo titular. Muda só a cena 0.

## Critério do E11, escrito antes

Contar quantos dos 8 passam de 600 Views em 24 h.

- **3 ou mais:** o alcance voltou com a abertura antiga, e ela vira o padrão.
- **2:** repetir com mais 4.
- **0 ou 1, mesmo perdendo menos de 35% nos 3 segundos:** a abertura não basta. Parar a fila e levar ao titular o Status da
  Conta e o ritmo.

## Limites

- EI-028 mostra 63 s de tempo médio num vídeo de 81 s: leitura anormal, fora das medianas de tempo.
- A média de tempo assistido depende de para quem o vídeo foi mostrado. Por isso a comparação principal usa só posts com
  alcance parecido.
- **Nenhum dos 8 próximos tem homologação.** EI-011, 033, 034, 041 e 045 foram reprovados só pelo pico do áudio, já corrigido
  na main (PR #161), e estão sendo gerados de novo. Sem o parecer de um revisor diferente do produtor, `pode-postar` recusa.
- A homologação de EI-054 a 057 não vale mais: o MP4 muda.
- A direção rigor foi aprovada pelo titular. A exceção da cena 0 só vale se ele mesclar este PR.

## EI-011

O PR #166 refez o EI-011 na direção de papel depois de este texto ser escrito. O roteiro volta à arte antiga, que é a do
E11. O parecer do PR #167 é do MP4 de papel (`3a6ebf2f`) e não serve para este vídeo.
