# Parecer de homologação — ei-057-gelo-boia

- Revisor: muse, agente distinto do produtor (homologação independente
  pedida em 30/12/2026; autorizado pelo titular em 27/12/2026, Fase 0
  item 0.4). Este revisor não produziu o render.
- Produtor: re-render na direção prova-rigor adotada por Osvaldo em
  30/12/2026 14h08 BRT, código no PR #138 (branch rigor/ei-054-057),
  com a correção da margem de texto (teto de 880 px na palavra gigante
  do cabeçalho em `rigor.cabecalho`, mesmo do EI-050) que substituiu o
  MP4 anterior reprovado no QA de margem.
- Data da revisão: 2026-12-30T19:42:46Z
- Fórmula: F3 · Título: Por que o gelo boia e a pedra afunda? 🧊
- MP4 homologado (sha256): e9b7a745a49503b95535d6ca10d984a1b3fc9e96abf2d6054515f184b6fd2d29
- Roteiro (sha256): 4b52ef4e93be0b6fceb64ccd495a5c954ba33337f5309e5f1aea04421359ac89 — conferido com roteiros/ei-057-gelo-boia.json na main (inclui a declaração direcao_arte do PR #136)
- Relatório do render (sha256): 67505de367d01d3d04c789daa8b8fe1ede378c543c597d6281b61cbf3bcbbd69
- QA técnico do render: aprovado nos 16 itens, sem reprovas (conferido
  item a item no relatório; problemas_de_conta e problemas_de_legenda
  vazios). QA de margem de texto refeito pelo revisor na árvore
  candidata (main + código do PR #138 corrigido):
  `test_nenhum_texto_sai_da_margem_em_nenhum_instante` verde, sem
  achados; tests/test_planos e tests/test_direcao_arte verdes.

Limitação declarada: revisor e produtor são agentes do mesmo
fornecedor/família de modelo (Muse), embora agentes distintos e este
revisor não tenha produzido o render — erros e vieses correlacionados
são possíveis. Não é auditoria externa nem revisão humana.

## Fatos — aprovado

Contas refeitas pelo revisor: gelo 917 kg/m³ ÷ água 1.000 kg/m³ =
91,7% submerso, 8,3% fora (dito "noventa e dois por cento" e "oito
por cento" na fala, 92%/8,3% nas placas — arredondamento consistente;
valores de tabela, água doce perto da densidade máxima). Granito com
2.700 kg/m³, mais denso que a água, afunda. No mar (1.025 kg/m³):
(1.025 − 917) ÷ 1.025 = 10,5% fora, como na placa. Iceberg segue a
mesma conta. Ressalvas na fala, nas placas e na legenda: valor de
tabela; bolha de ar e temperatura mexem um pouco no valor; a confissão
da abertura é declarada história inventada.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 77,12 s, LUFS integrado -16,2, pico
-3,2 dBTP, trechos pretos 0, congelamentos 0, decodificou inteiro.
Folha de quadros das 19 cenas, capa e frame de 1 s extraído pelo
revisor do MP4 exato conferidos visualmente. Copo com água, cubos de
gelo na linha d'água e pedra no fundo reconhecíveis sem etiqueta no
frame de 1 s; iceberg com a parte submersa desenhada na mesma
proporção. Folha: palavra gigante dentro da margem, cena numerada,
placas de conta (917 ÷ 1.000 kg/m³ = 92% submerso; 8,3% fora; 10,5%
fora no mar), fundo claro quente e assinatura completa (faixa
tinta/grade/Capitão Prancheta Viva/carimbo "a conta aparece"/@).
Ressalva menor: algumas etiquetas didáticas pequenas ficam
parcialmente sobrepostas ao desenho; o objeto se reconhece sem elas.
Ressalva: não ouvi o áudio dos bytes exatos; a aprovação se apoia no
QA técnico e na linha do tempo do relatório.

## Direitos — aprovado

Desenho procedural próprio, voz Piper (dataset CC0, repo MIT), fonte
Inter (OFL), som sintetizado por código próprio. Nenhuma foto ou
imagem de terceiros. Declaração de animação em código com voz
sintética na legenda.

## Conclusão

Homologado para publicação, nas ressalvas acima. Nada foi publicado
por esta revisão; fila intercalada intocada. Revogar com
`"revogada": true` em `dados/homologacoes.json` se qualquer hash mudar.
