# Parecer de homologação — ei-010-macaneta-longe-da-dobradica

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: render local preparado antes desta rodada (sem
  auto-homologação: quem preparou o MP4 não o homologou; esta revisão
  é da rodada de publicação, 30/12/2026)
- Data da revisão: 2026-12-30T16:52:00Z
- Fórmula: F3 · Título: Por que a maçaneta fica longe da dobradiça? 🚪
- MP4 homologado (sha256): 2d363608b932800be3d92b1e384c23bc3c3595ea2972741d34d45f17bdc6bef0
- Roteiro (sha256): 8e109a023bb0221f468db46e6171d7be370f09bd575e55b8d7c64ff292041432 — conferido com roteiros/ei-010-macaneta-longe-da-dobradica.json
- Relatório do render local (sha256): e69cee28bd8847d818ca52898c9af4bac07533c07da0dd194687b880d78f3162
- QA técnico do render local: aprovado nos 16 itens, sem reprovas

Limitação declarada: revisor (muse) e produtor são do mesmo fornecedor
de modelo. Revisão independente no processo, não auditoria externa nem
revisão humana.

## Fatos — aprovado

Contas refeitas: com a mão em ângulo reto, torque = força × distância
à dobradiça; 2 kgf × 75 cm = 150 kgf·cm = 10 kgf × 15 cm, razão 5×
entre as posições; 150 kgf·cm ≈ 14,7 N·m. Força passando pelo eixo
(distância zero) não gera torque na porta ideal. Menos força na
maçaneta implica mais caminho da mão para o mesmo ângulo, sem contar
atrito. Fonte no roteiro: NASA Glenn, Torque (Moment). Ressalvas na
fala e na legenda: números de exemplo, ângulo reto, sem mola, atrito,
folga nem deformação; desenho sem escala. Versão normal da fila, não
a variante curta.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 82,5 s, LUFS integrado -15,9, pico
-3,3 dBTP, trechos pretos 0, congelamentos 0, decodificou inteiro.
Folha de quadros e capa conferidas visualmente nesta revisão: porta,
medida de 75 cm, conta 2 kgf × 75 cm = 10 kgf × 15 cm e vereditos
"TORQUE" e "LONGE DO EIXO GIRA MAIS" na tela.
Ressalva: não ouvi o áudio dos bytes exatos; a aprovação se apoia no
QA técnico e na linha do tempo do relatório.

## Direitos — aprovado

Desenho procedural próprio, voz Piper (dataset CC0, repo MIT), fonte
Inter (OFL), som sintetizado por código próprio. Nenhuma foto ou
imagem de terceiros. Declaração de animação em código com voz
sintética na legenda.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com
`"revogada": true` em `dados/homologacoes.json` se qualquer hash mudar.
