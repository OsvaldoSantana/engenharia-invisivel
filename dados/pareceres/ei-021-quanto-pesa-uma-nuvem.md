# Parecer de homologação — ei-021-quanto-pesa-uma-nuvem

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: render local preparado na rodada anterior (sem auto-homologação:
  quem preparou o MP4 não o homologou; esta revisão é da rodada seguinte)
- Data da revisão: 2026-12-28T23:27:49Z
- Fórmula: F6 · Título: Quanto pesa uma nuvem? ☁️
- MP4 homologado (sha256): d64e6f2d17918d6f0313389f56d64e491d361d7def08c79246211862c21d4e6f
- Roteiro (sha256): efdf6f458117471dc6bc124cda85f1396d213b65345a0f83cc81dff5f752fc19 — conferido: o arquivo em `roteiros/ei-021-quanto-pesa-uma-nuvem.json` tem este hash
- Relatório do render local (sha256): d16c679997d3f8283f4942d6402d7fd2c3ef005ef21de56d03ca4841e040bbee
- Origem do MP4: render local em 28/12/2026 (o render do estoque-35 reprovou
  em pico, -0,8 dBTP; este render corrige o pico para -3,2 dBTP)
- QA técnico do render local: aprovado nos 16 itens, sem reprovas

Limitação declarada: revisor (muse) e produtor são do mesmo fornecedor de
modelo. Esta revisão é independente do produtor no processo — quem preparou
não homologou — mas não é auditoria externa de outro fornecedor nem revisão
humana. O código confere existência e hash deste parecer; a autoria se
confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Contas refeitas: cúmulo de exemplo de 1 km de lado = 10⁹ m³; a 0,5 g de
água líquida por m³ (valor típico, fontes USGS e LeMone/NCAR no roteiro),
são 5×10⁸ g = 500 t de água; a 5 t por elefante de exemplo (arredondamento
declarado; macho adulto de savana ~6 t, fêmea ~2,8 t, fonte San Diego Zoo),
100 elefantes. Dez gotas de conta-gotas: 0,5 g ÷ 1 g/mL ÷ 0,05 mL = 10.
Gotinha de 20 µm de raio cai a 4,8 cm/s (Stull, cap. 7): 1 km a essa
velocidade leva ~5,8 h com ar parado, e a fala diz "quase seis horas" com a
ressalva do ar parado; corrente ascendente acima de 1 m/s (LeMone: com
frequência vários m/s) vence a queda. Ar no mesmo km³: ~1 kg/m³ × 10⁹ m³ =
1 milhão de t, 2.000× a água (Scientific American). Um milhão de gotinhas
por gota de chuva típica (Stull). Ressalvas na fala e na legenda: conta de
exemplo, só água líquida, valor típico de cúmulo, nuvem de verdade varia,
desenho sem escala; a balança é brincadeira visual registrada na nota do
roteiro.

## Audiovisual — aprovado

Medições do QA sobre o MP4 exato acima: 1080×1920, h264/aac, 30 fps,
duração 86,6 s (formato 60–150 s), LUFS integrado -16,0, pico -3,2 dBTP,
trechos pretos 0, congelamentos 0, decodificou inteiro. Folha de quadros
(1 s, 15 s, 30 s, 45 s, 60 s, 80 s) e capa conferidas visualmente nesta
revisão: textos de tela legíveis e coerentes com os números (500 t, 1 m³,
ar subindo), sem promessa enganosa. Ressalva: não ouvi o áudio dos bytes
exatos; a aprovação se apoia nas medições do QA técnico e na leitura do
roteiro/cenas.

## Direitos — aprovado

Desenho procedural de código próprio (`src/ei/producao`), sem fotos nem
imagem de terceiros neste roteiro (creditos_fotos vazio no relatório). Voz
Piper pt_BR faber (dataset CC0 segundo o model card, repositório MIT, base
Hi-Fi TTS CC BY 4.0), fonte Inter (OFL 1.1), efeitos e trilha sintetizados
por código próprio. Procedência registrada em `config/procedencia.json`.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com `"revogada": true`
em `dados/homologacoes.json` se qualquer hash mudar.
