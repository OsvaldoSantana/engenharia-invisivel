# Parecer de homologação — ei-051-panela-de-pressao

- Revisor: muse, agente distinto do produtor (homologação independente
  pedida em 30/12/2026; autorizado pelo titular em 27/12/2026, Fase 0
  item 0.4). Este revisor não produziu o render.
- Produtor: re-render na direção prova-rigor adotada por Osvaldo em
  30/12/2026 14h08 BRT, código no PR #137 (branch rigor/ei-051-053).
- Data da revisão: 2026-12-30T18:24:03Z
- Fórmula: F3 · Título: Por que a panela de pressão apita? 🍲
- MP4 homologado (sha256): 46c600f33b3dc6c9eccd58d8204d61c0d2fe9c988afbf7b1aeab42ee26866ee9
- Roteiro (sha256): 8351892bdd4a579c792b5842ec78448f8ca97fff0a3ec1692c64863003e8dd20 — conferido com roteiros/ei-051-panela-de-pressao.json na main (inclui a declaração direcao_arte do PR #136)
- Relatório do render (sha256): e717bd83400a586c8206be238c13071423b6d5ec91ce69ce9b54708e8f945b4e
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

Contas refeitas pelo revisor: área da tampa π×(11 cm)² = 380,13 cm²; força a 80 kPa = 80.000 Pa × π×(0,11 m)² = 3.041 N ≈ 310 kgf; a 100 kPa, 3.801 N ≈ 388 kgf (fala arredonda para 390). Faixa 70–90 kPa, exemplo de 80 kPa e 117 °C declarados como exemplo/interpolação; ressalva na fala e na legenda: modelos variam, pressão nominal gravada na panela, válvula ou borracha vencida pede manutenção, sem improviso. Callback aos baldes da piscina (EI-050, anterior na fila intercalada) sem referência a episódio futuro.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 86.58 s, LUFS integrado
-16.2, pico -3.2 dBTP, trechos pretos
0, congelamentos 0,
decodificou inteiro. Folha de quadros, capa e frame de 1 s extraído
pelo revisor do MP4 exato conferidos visualmente. Panela de pressão reconhecível sem etiqueta já no frame de 1 s extraído do MP4 exato: corpo cilíndrico de alumínio com brilho vertical, tampa com aba de trava, pino central vermelho subindo com vapor, cabo longo e alça curta; etiquetas (pino/aba/corpo) ensinam partes, não identificam o objeto. Folha de quadros: planta da tampa com grade de área, corte com água fervendo e setas de força, placas, palavra gigante, cena numerada, fundo claro quente e assinatura completa (faixa tinta com grade, Capitão Prancheta Viva vazando da faixa, nome do canal, @engenhariainvisivelraiox, carimbo "a conta aparece").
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
