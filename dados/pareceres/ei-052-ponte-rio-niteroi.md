# Parecer de homologação — ei-052-ponte-rio-niteroi

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: re-render na direção prova-rigor aprovada em 30/12/2026
  (branch rigor/ei-051-053), reaproveitando áudio e timing do pacote
  anterior já sincronizado; revisão feita depois do render, sobre os
  bytes exatos do MP4 (quadros extraídos do arquivo, contas refeitas,
  faixa de áudio conferida idêntica à do pacote anterior).
- Data da revisão: 2026-12-30T17:40:00Z
- Título: A ponte Rio–Niterói cresce no calor? 🌉
- MP4 homologado (sha256): 5aa4b59b7ff0b1b009584e497d1e4ddc64b693b896a1a6b4c345c396274adb1b
- Roteiro (sha256): 7f1bd937ec838b0fc59c63dcc33ae550e2d1e3b466ee3cbeeccf066771bab26c — conferido com
  roteiros/ei-052-ponte-rio-niteroi.json na main (inclui a declaração direcao_arte do
  PR #136; fala, contas e timing inalterados)
- Relatório do render (sha256): 680880bdfd8e84e931cd057595e5710988cc758779dcf388db4f473e0993944c
- QA técnico: aprovado nos 16 itens, sem reprovas

Limitação declarada: revisor e produtor são do mesmo fornecedor de
modelo e, nesta rodada, o mesmo agente executou o re-render e a
revisão pós-render. É revisão separada do processo de render, não
auditoria externa nem revisão humana; se o titular quiser
independência plena, outro revisor deve refazer este parecer sobre o
mesmo hash antes de publicar.

## Fatos — aprovado

Contas refeitas: ΔL = 13.290 m × 12×10⁻⁶/°C × 20 °C = 3,1896 m ≈ 3,19 m na hipótese declarada de peça única; trecho de exemplo 125 m × 12×10⁻⁶ × 20 = 0,030 m = 3 cm. Extensão 13,29 km, 8,83 km sobre a água e inauguração em 1974 com fonte ANTT no roteiro; estrutura mista (concreto protendido + trecho central metálico) e ΔT de 20 °C são exemplo, não medição — ressalva na fala e na legenda. Desenho esquemático, sem escala.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 82.70 s,
LUFS integrado -16.0, pico -3.5 dBTP,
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
