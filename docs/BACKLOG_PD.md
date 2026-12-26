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

## Regras de cada experimento
Hipótese, base de comparação, critério e teste congelados antes de rodar; custo e tempo medidos; resultado registrado mesmo se for ruim. Sem ganho claro, para o experimento e guarda o que serve. O piloto com imagem gerada é separado: os vídeos do canal seguem com simulação em código.
