# Fila de pesquisa e ativos próprios (EI-LAB-001)

26/12/2026. Só começa depois do P0 (envio imutável, portão de voz e fatos na main, estoque refeito). R$ 0, CPU, sem baixar pesos nem dados e sem segunda GPU. Não para a produção.

| Ordem | Pacote | O que já existe | Hipótese a medir | Só avança se |
|---|---|---|---|---|
| 1 | A01/A03: contrato físico e auditor de contas | `fatos.py`: afirmação, fonte, conta refeita e garantia perigosa barrada | Pega erro antes do render e corta retrabalho | Os três vídeos reprovados seguem barrados nos testes e o retrabalho fica em 20% ou menos |
| 2 | A02: corpus próprio | `afirmacoes` em cada roteiro, `knowledge.py` | Pauta nova sai mais rápido reaproveitando fonte já conferida | 30 pautas e 12 dossiês com fonte por afirmação |
| 3 | A01: catálogo de cenas e peças | Cairo em `ei.producao`; 8 geradores e 5 materiais do EI06 | 60% das tomadas com peça reaproveitada, sem parecer repetido | Ganho de tempo medido em 3 episódios |
| 4 | A06: conferência da narração | Alinhamento do Piper, `config/pronuncia.json` | Transcrição acha erro de termo que o ouvido deixa passar | Exige baixar modelo de transcrição: depende de liberação |
| 5 | A04/A07: identidade visual e sons | `identidade/`, 14 efeitos em código | Manifesto evita dúvida de direito | Manifesto completo |
| 6 | A05: pauta repetida | `dedup.py` | Busca por candidatos reduz pauta repetida | 300 pares ou mais de conteúdo próprio, dois avaliadores e desempate |

Em espera: A08 (juiz visual), A09 (voz, só com base autorizada), A10 (roteirista ajustado), A11 (métricas) e A12 (produto interativo).

## Resultado registrado: deduplicação (EI-ML01-P0)
48 pares sintéticos, 24 no teste, rótulos de um autor só. No teste: conceitual atual F1 0,632 (precisão 85,7%, recall 50%); híbrido 0,600; TF-IDF em grade exploratória 0,581 (palavras) e 0,588 (caracteres), com muitos falsos positivos.
**Decisão:** não mudar o portão nem os limiares. A ferramenta aponta candidatos; quem decide é o editor, sem exclusão automática.

## Resultado registrado: semelhança de voz (26/12/2026)
**Pergunta:** as cinco notas de 0,925 a 0,987 provam que a voz treinada copia alguém, ou que é original? **Nenhuma das duas coisas.** O treino mediu cosseno com `wavlm-base-plus-sv` e não calibrou:
- Falta a distribuição de pessoas diferentes (impostores) e da mesma pessoa em falas inéditas (genuínos). Sem elas, 0,95 não tem significado.
- A nota é o **maior** valor entre todos os falantes e todas as frases: sobe só por haver mais falantes.
- O alvo é um centroide, e a "voz média" também é média. Média tira o ruído e empurra o cosseno para cima.
- Canal, sexo, língua e frase entram na nota junto com o timbre.

Misturar vários falantes pode gerar voz original. A nota agregada só não prova isso.

`scripts/pd/calibrar_similaridade.py`, refeito depois do parecer R02 do PR 88:
- Escolhe o limiar num grupo de pessoas e mede o erro em outro. Alvos, calibração e teste não têm ninguém em comum.
- Entrada estrita: nota numérica de verdade, matriz completa, fala única, só códigos, modelo e versão congelados. Fora disso não há resultado.
- FAR e FRR com intervalo de 95%, sorteando pessoas e alvos. EER marcado como interpolado, com os dois limiares vizinhos.
- Diz o que a amostra não garante: zero erro em 20 pessoas ainda permite acusar 14% por engano. O teto aceito é 5%, o que pede cerca de 60 pessoas no teste.
- Uma fala muito parecida no meio de outras diferentes vai para revisão. O resultado negativo é só "sem evidência de semelhança sistemática neste painel".

Com vozes inventadas, uma voz inédita passou de 0,85 e não foi acusada; uma cópia foi. Calibrando com 30 pessoas, o erro no teste chegou a 9% em 12 sorteios, em vez de 1%; com 100, a 2%. E a voz de mistura também é apontada como semelhante, sem ser cópia de ninguém: a nota não separa as duas coisas. A `concentracao_no_mesmo_alvo` ajuda a olhar, mas não decide. **Isso testa o método, não a voz treinada. É triagem: não libera nem condena voz.**

Para uma resposta de verdade, nesta ordem:
1. Controles com dado que autorize este uso (autorização escrita, licença conferida ou voz sintética licenciada): 20 alvos, cerca de 100 pessoas na calibração e 60 ou mais no teste (200 para ter folga), com falas separadas das do centroide, mesmo canal e mesmas frases.
2. Dois modelos de verificação de falante. Se discordarem, é inconclusivo.
3. Sotaque à parte: classificador próprio e juízes da região. Timbre parecido e sotaque parecido são perguntas diferentes.
4. Escuta cega ABX com cópia e voz sem relação como controles; critério congelado antes.

Voz continua em HOLD, sem treino e sem baixar amostra. Produção: Faber.

## Resultado registrado: repetição visual (26/12/2026)
`scripts/pd/repeticao_visual.py` comparou começo, meio e fim de cada cena nos nove MP4 do estoque. De 0% (EI-001) a 29% (EI-005) das cenas têm sósia em outro episódio. Quase tudo é o boneco sozinho sobre fundo roxo, em geral na cena 2, logo depois do gancho; o resto é contador e carimbo. As cenas de explicação não se repetem.
**Decisão:** não refazer os nove. No próximo lote, EI-013 e EI-015 já mostram o objeto do episódio na cena 2; EI-012 e EI-014 ainda usam o boneco sozinho. O limiar de 0,90 é exploratório: aponta para o editor olhar, não reprova.

## Regras de cada experimento
Hipótese, base de comparação, critério e teste congelados antes de rodar; custo e tempo medidos; resultado registrado mesmo se for ruim. Sem ganho claro, para o experimento e guarda o que serve. O piloto com imagem gerada é separado: os vídeos do canal seguem com simulação em código.
