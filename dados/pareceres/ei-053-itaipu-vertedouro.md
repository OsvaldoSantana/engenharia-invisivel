# Parecer de homologação — ei-053-itaipu-vertedouro

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: re-render na direção prova-rigor aprovada em 30/12/2026
  (branch rigor/ei-051-053), reaproveitando áudio e timing do pacote
  anterior já sincronizado; revisão feita depois do render, sobre os
  bytes exatos do MP4 (quadros extraídos do arquivo, contas refeitas,
  faixa de áudio conferida idêntica à do pacote anterior).
- Data da revisão: 2026-12-30T17:40:00Z
- Título: Itaipu despeja quantas piscinas por segundo? 🏊
- MP4 homologado (sha256): ad07f311f2a5ea390a8935a9478513e7bcd21d4087d353dc8066428ecda8ee1f
- Roteiro (sha256): b106fd1c68c86e37d895167fe44ad7126e8067f4efb047cd483a0047f87206ea — conferido com
  roteiros/ei-053-itaipu-vertedouro.json na main (inclui a declaração direcao_arte do
  PR #136; fala, contas e timing inalterados)
- Relatório do render (sha256): eec442533e09f6fc42c78e45afe33c0848b514fa270fd33fbb1f1a83935755d3
- QA técnico: aprovado nos 16 itens, sem reprovas

Limitação declarada: revisor e produtor são do mesmo fornecedor de
modelo e, nesta rodada, o mesmo agente executou o re-render e a
revisão pós-render. É revisão separada do processo de render, não
auditoria externa nem revisão humana; se o titular quiser
independência plena, outro revisor deve refazer este parecer sobre o
mesmo hash antes de publicar.

## Fatos — aprovado

Contas refeitas: volume mínimo da piscina olímpica 50 m × 25 m × 2 m = 2.500 m³; 62.200 m³/s ÷ 2.500 m³ = 24,88 ≈ 25 piscinas/s. Vazão é a capacidade máxima do vertedouro (Itaipu Binacional, 40× a média das Cataratas), não o despejo de todo dia; piscina mais funda guarda mais e a razão diminui — ressalvas na fala e na legenda. Desenho esquemático, sem escala.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 81.03 s,
LUFS integrado -15.8, pico -3.1 dBTP,
trechos pretos 0, congelamentos
0, decodificou inteiro. Direção prova-rigor
conferida em quadros extraídos do MP4 exato (abertura e payoff):
objeto pela geometria real reconhecível sem etiqueta, fundo claro
quente, palavra gigante, cena numerada, placas, legenda karaokê em
placa e assinatura faixa tinta/grade/Capitão Prancheta Viva/carimbo.
Áudio idêntico ao do pacote anterior (stream copiado sem re-encode),
sincronia e timing inalterados. Ressalva: não ouvi o áudio dos bytes
exatos; a aprovação se apoia no QA técnico, na identidade da faixa
com a já sincronizada e na linha do tempo do relatório.

## Direitos — aprovado

Desenho procedural próprio, voz Piper (dataset CC0, repo MIT), fonte
Inter (OFL), som sintetizado por código próprio. Nenhuma foto ou
imagem de terceiros. Declaração de animação em código com voz
sintética na legenda.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com
`"revogada": true` em `dados/homologacoes.json` se qualquer hash mudar.
Nada foi publicado por esta rodada; fila intercalada intocada.
