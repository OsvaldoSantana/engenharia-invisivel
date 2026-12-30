# Parecer de homologação — ei-051-panela-de-pressao

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: re-render na direção prova-rigor aprovada em 30/12/2026
  (branch rigor/ei-051-053), reaproveitando áudio e timing do pacote
  anterior já sincronizado; revisão feita depois do render, sobre os
  bytes exatos do MP4 (quadros extraídos do arquivo, contas refeitas,
  faixa de áudio conferida idêntica à do pacote anterior).
- Data da revisão: 2026-12-30T17:40:00Z
- Título: Por que a panela de pressão apita? 🍲
- MP4 homologado (sha256): 46c600f33b3dc6c9eccd58d8204d61c0d2fe9c988afbf7b1aeab42ee26866ee9
- Roteiro (sha256): 8351892bdd4a579c792b5842ec78448f8ca97fff0a3ec1692c64863003e8dd20 — conferido com
  roteiros/ei-051-panela-de-pressao.json na main (inclui a declaração direcao_arte do
  PR #136; fala, contas e timing inalterados)
- Relatório do render (sha256): e717bd83400a586c8206be238c13071423b6d5ec91ce69ce9b54708e8f945b4e
- QA técnico: aprovado nos 16 itens, sem reprovas

Limitação declarada: revisor e produtor são do mesmo fornecedor de
modelo e, nesta rodada, o mesmo agente executou o re-render e a
revisão pós-render. É revisão separada do processo de render, não
auditoria externa nem revisão humana; se o titular quiser
independência plena, outro revisor deve refazer este parecer sobre o
mesmo hash antes de publicar.

## Fatos — aprovado

Contas refeitas: área da tampa π×(11 cm)² = 380,13 cm²; força 80.000 Pa × π×(0,11 m)² = 3.041 N ≈ 310 kgf; a 100 kPa, 3.801 N ≈ 388 kgf (fala arredonda para 390). Faixa 70–90 kPa e exemplo de 80 kPa declarados como dos modelos citados/exemplo; 117 °C é interpolação declarada da tabela de saturação. Ressalva na fala e na legenda: modelos variam, pressão nominal gravada na panela, válvula ou borracha vencida pede manutenção, sem improviso.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 86.57 s,
LUFS integrado -16.2, pico -3.2 dBTP,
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
