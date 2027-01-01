# Parecer de homologação — ei-056-peso-dos-brasileiros

- Revisor: muse, agente distinto do produtor (homologação independente
  pedida em 30/12/2026; autorizado pelo titular em 27/12/2026, Fase 0
  item 0.4). Este revisor não produziu o render.
- Produtor: re-render na direção prova-rigor adotada por Osvaldo em
  30/12/2026 14h08 BRT, código no PR #138 (branch rigor/ei-054-057),
  com a correção da margem de texto (teto de 880 px na palavra gigante
  do cabeçalho em `rigor.cabecalho`, mesmo do EI-050) que substituiu o
  MP4 anterior reprovado no QA de margem.
- Data da revisão: 2026-12-30T19:42:46Z
- Fórmula: F6 · Título: Quanto pesam todos os brasileiros juntos? 🇧🇷
- MP4 homologado (sha256): 9fdd1f61da7275f8a3f6d9484b1264b3e1866a47817f9cbc8b3caaf740f81d3a
- Roteiro (sha256): eec333fdbfbfad6daca4807bfe7dadd12c685ce2965e7e1f123a368df3285af4 — conferido com roteiros/ei-056-peso-dos-brasileiros.json na main (inclui a declaração direcao_arte do PR #136)
- Relatório do render (sha256): 5ec09fe45bc3338deaa874791e76da783923ef6e1396c9071f250d3aee29949f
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

Contas refeitas pelo revisor: 214.211.951 pessoas (estimativa do
IBGE) × 70 kg de exemplo = 14.994.836,57 t ≈ 15 milhões de t.
Concreto de Itaipu: 12,7 milhões de m³ × 2.400 kg/m³ (valor
convencional de cálculo) = 30.480.000 t. Razão 49,2% ≈ quase metade,
dito "quarenta e nove por cento" na fala e "49%" na placa. Ressalvas
na fala, nas placas e na legenda: 70 kg é hipótese declarada de
exemplo, não média medida de ninguém; a barragem não foi pesada, a
conversão usa densidade convencional; se a massa de exemplo mudar, o
total muda junto, proporcional.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 79,66 s, LUFS integrado -15,8, pico
-3,2 dBTP, trechos pretos 0, congelamentos 0, decodificou inteiro.
Folha de quadros das 19 cenas, capa e frame de 1 s extraído pelo
revisor do MP4 exato conferidos visualmente. Multidão sobre balança
de plataforma com mostrador, no contorno do Brasil, reconhecível sem
etiqueta no frame de 1 s; Itaipu com contrafortes e vertedouro como
régua do comparador, balança de prato na hipótese dos 70 kg e cubo de
1 m³ na conversão. Folha: palavra gigante dentro da margem, cena
numerada, placas de conta (214,2 milhões × 70 kg = 15 milhões de t;
15 × 30,5 milhões de t; barra de 49%), fundo claro quente e
assinatura completa (faixa tinta/grade/Capitão Prancheta Viva/carimbo
"a conta aparece"/@). Ressalva menor: algumas etiquetas didáticas
pequenas ficam parcialmente sobrepostas ao desenho; o objeto se
reconhece sem elas. Ressalva: não ouvi o áudio dos bytes exatos; a
aprovação se apoia no QA técnico e na linha do tempo do relatório.

## Direitos — aprovado

Desenho procedural próprio, voz Piper (dataset CC0, repo MIT), fonte
Inter (OFL), som sintetizado por código próprio. Nenhuma foto ou
imagem de terceiros. Declaração de animação em código com voz
sintética na legenda.

## Conclusão

Homologado para publicação, nas ressalvas acima. Nada foi publicado
por esta revisão; fila intercalada intocada. Revogar com
`"revogada": true` em `dados/homologacoes.json` se qualquer hash mudar.
