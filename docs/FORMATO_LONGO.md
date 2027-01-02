# Vídeo longo horizontal (piloto EL-001)

01/01/2027. Short traz inscrito; vídeo longo é o que paga melhor por mil Views e, com 8 minutos ou mais, aceita anúncio no meio.

## O que é
- 1920×1080, 8 a 10 minutos, com capítulos. Mesma ideia do formato obra: tenta errado, dá errado na tela, conserta.
- **Um mundo só.** A obra inteira existe num cenário contínuo (`rio.py`), e cada fala muda o *estado* dela (`nivel`, `escoras`, `tampao`…).
  A câmera viaja entre as falas. Nada de desenho novo a cada frase nem imagem gerada.
- Detalhes em quadro (`insets.py`) só quando a conta ou a coisa não cabe no corte.
- Pergunta aberta no começo, respondida no último capítulo.

## Como se faz
```
PYTHONPATH=src python -m ei.longo.motor longos/el-001-pilar-no-meio-do-rio.json --folha previa.png --cenas 0-19
PYTHONPATH=src python -m ei.longo.motor longos/el-001-pilar-no-meio-do-rio.json --saida saida
PYTHONPATH=src python -m ei.longo.capa  longos/el-001-pilar-no-meio-do-rio.json capa.png
```
O relatório traz QA técnico, capítulos prontos para a descrição, contas e hash. `tests/test_longo.py` confere se os números ditos batem com as
contas, se o estado passa de uma cena para a outra sem salto e se toda cena desenha.

## Regras
- O pacote `src/ei/longo` fica fora de `ei.producao`: mexer nele não refaz nenhum Short do estoque.
- Homologação igual à dos Shorts: quem produziu não aprova, e o parecer cita o hash do MP4.
- Roteiro próprio e desenho próprio a cada vídeo. Cenário reaproveitado só com outra obra dentro.

## Como decidir se continua (escrito antes do primeiro post)
Com 7 dias no ar: seguir com o segundo se a duração média passar de 3 min **ou** se a taxa de cliques passar de 4%. Se a retenção cair mais de 40%
no primeiro minuto, refazer a abertura antes de produzir outro. Um vídeo não prova tendência; é o mínimo para decidir o próximo.
