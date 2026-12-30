# Parecer de homologação — ei-054-cadeira-plastica

- Revisor: muse, agente distinto do produtor (homologação independente
  pedida em 30/12/2026; autorizado pelo titular em 27/12/2026, Fase 0
  item 0.4). Este revisor não produziu o render.
- Produtor: re-render na direção prova-rigor adotada por Osvaldo em
  30/12/2026 14h08 BRT, código no PR #138 (branch rigor/ei-054-057),
  com a correção da margem de texto (teto de 880 px na palavra gigante
  do cabeçalho em `rigor.cabecalho`, mesmo do EI-050) que substituiu o
  MP4 anterior reprovado no QA de margem.
- Data da revisão: 2026-12-30T19:42:46Z
- Fórmula: F2 · Título: Isso aguenta? Cadeira plástica de festa 🪑
- MP4 homologado (sha256): 14a9125c129fe5ba6927d31e3e697db05ec9377183ce471aae6bcd8570e75c7a
- Roteiro (sha256): 8711348eece26360e9d00d409b8c52b00cb286385f8b5c11153246b30da6acba — conferido com roteiros/ei-054-cadeira-plastica.json na main (inclui a declaração direcao_arte do PR #136)
- Relatório do render (sha256): df3953b82cccf2b65b7434a511c57d7ede1a4c0b294e00a3881ab2e03e18ace7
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

Contas refeitas pelo revisor: pessoa de 90 kg parada = 90 kgf; reparto
perfeito em 4 pernas = 22,5 kgf/perna; inclinando pra trás, com as
pernas da frente fora do chão, o modelo idealizado põe 90 ÷ 2 =
45 kgf em cada perna de trás. Ensaio do Inmetro (Portaria nº 166/2021,
ABNT NBR 14776:2013): classe residencial 154 kg, uso irrestrito
182 kg, cadeira nova em laboratório. Ressalvas na fala, nas placas e
na legenda: conta idealizada (pessoa parada, reparto perfeito) não
aprova cadeira nenhuma; além da compressão entra flexão na perna de
trás; plástico envelhecido no sol trinca fora da conta.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 74,74 s, LUFS integrado -16,0, pico
-3,0 dBTP, trechos pretos 0, congelamentos 0, decodificou inteiro.
Folha de quadros das 19 cenas, capa e frame de 1 s extraído pelo
revisor do MP4 exato conferidos visualmente. Cadeira plástica
monobloco de festa reconhecível sem etiqueta no frame de 1 s: encosto
vazado de ripas, assento, pernas abertas e pilha de cadeiras
empilháveis ao lado; lateral inclinada onde a física pede. Folha:
palavra gigante dentro da margem, cena numerada, placas de conta
(90 kgf ÷ 4 = 22,5 kgf; 90 kgf ÷ 2 = 45 kgf), barras do ensaio
(90/154/182 kg), fundo claro quente e assinatura completa (faixa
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
