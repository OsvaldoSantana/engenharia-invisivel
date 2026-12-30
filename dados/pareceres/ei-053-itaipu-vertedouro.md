# Parecer de homologação — ei-053-itaipu-vertedouro

- Revisor: muse, agente distinto do produtor (homologação independente
  pedida em 30/12/2026; autorizado pelo titular em 27/12/2026, Fase 0
  item 0.4). Este revisor não produziu o render.
- Produtor: re-render na direção prova-rigor adotada por Osvaldo em
  30/12/2026 14h08 BRT, código no PR #137 (branch rigor/ei-051-053).
- Data da revisão: 2026-12-30T18:24:03Z
- Fórmula: F1 · Título: Itaipu despeja quantas piscinas por segundo? 🏊
- MP4 homologado (sha256): ad07f311f2a5ea390a8935a9478513e7bcd21d4087d353dc8066428ecda8ee1f
- Roteiro (sha256): b106fd1c68c86e37d895167fe44ad7126e8067f4efb047cd483a0047f87206ea — conferido com roteiros/ei-053-itaipu-vertedouro.json na main (inclui a declaração direcao_arte do PR #136)
- Relatório do render (sha256): eec442533e09f6fc42c78e45afe33c0848b514fa270fd33fbb1f1a83935755d3
- QA técnico do render: aprovado nos 16 itens, sem reprovas (conferido
  item a item no relatório; problemas_de_conta e problemas_de_legenda
  vazios)

Limitação declarada: revisor e produtor são agentes do mesmo
fornecedor/família de modelo (Muse), embora agentes distintos e este
revisor não tenha produzido o render — erros e vieses correlacionados
são possíveis. Não é auditoria externa nem revisão humana. Para
EI-051–053, este parecer substitui o do PR #140, em que revisor e
produtor eram o mesmo agente.

## Fatos — aprovado

Contas refeitas pelo revisor: volume mínimo da piscina olímpica 50 m × 25 m × 2 m = 2.500 m³; 62.200 m³/s ÷ 2.500 m³ = 24,88 ≈ 25 piscinas/s. Vazão é a capacidade máxima do vertedouro (Itaipu Binacional, 40× a média das Cataratas), não o despejo de todo dia; piscina mais funda guarda mais e a razão diminui — ressalvas na fala, na placa "capacidade MÁXIMA ÷ piscina de volume MÍNIMO" e na legenda. Desenho esquemático, sem escala, declarado.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 81.05 s, LUFS integrado
-15.8, pico -3.1 dBTP, trechos pretos
0, congelamentos 0,
decodificou inteiro. Folha de quadros, capa e frame de 1 s extraído
pelo revisor do MP4 exato conferidos visualmente. Vertedouro de barragem reconhecível sem etiqueta no frame de 1 s: blocos/contrafortes enfileirados, calhas com lâmina de água branca e espuma descendo até o rio abaixo, comportas no topo. Folha: payoff com grade de ~25 piscinas, placas, palavra gigante, cena numerada, fundo claro quente e assinatura completa (faixa tinta/grade/Capitão/carimbo/@).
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
