# Parecer de homologação — ei-004-pilar-redondo-ou-quadrado

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: render local preparado na rodada anterior (sem auto-homologação:
  quem preparou o MP4 não o homologou; esta revisão é da rodada seguinte)
- Data da revisão: 2026-12-29T14:01:55Z
- Fórmula: F2 · Título: Pilar redondo ou quadrado: qual aguenta mais? 🟠🟦
- MP4 homologado (sha256): b50874d12722afc1385bb9fd4e732911df828af9b65befcbe64760d9cd0b2ed3
- Roteiro (sha256): 4a1107593225d7f4dd0507815e1d50ee5d60e3b63b40ece170c7502801712fc6 — conferido: o arquivo em `roteiros/ei-004-pilar-redondo-ou-quadrado.json` tem este hash
- Relatório do render local (sha256): 49bcbb9450f64332f89882adb375d59569149f93116d50fceb0fc8173e6d2da8
- Origem do MP4: render local em 29/12/2026 do roteiro da fila.
- QA técnico do render local: aprovado nos 16 itens, sem reprovas

Limitação declarada: revisor (muse) e produtor são do mesmo fornecedor de
modelo. Esta revisão é independente do produtor no processo — quem preparou
não homologou — mas não é auditoria externa de outro fornecedor nem revisão
humana. O código confere existência e hash deste parecer; a autoria se
confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Contas refeitas: área do quadrado 30² = 900 cm²; diâmetro do redondo de
mesma área √(4×900/π) = 33,85 cm; momento de inércia do quadrado
30⁴/12 = 67.500 cm⁴, do redondo π×33,85⁴/64 = 64.458 cm⁴, vantagem de
4,7% ≈ "uns cinco por cento" no modelo ideal de Euler; arrasto relativo
1,2×33,85 ÷ (2,0×30) = 0,68. Fontes no roteiro: Euler/geometria das
seções, Mander, Priestley & Park (1988), SciTePress 79159 (2019), TxDOT
Hydraulic Design Manual tabela 9-3. Ressalvas na fala e na legenda: mesma
área, mesmo concreto e mesma armadura total; pilar real soma fissuração,
fluência, imperfeição, excentricidade e armadura; o raio-x mostra um
arranjo só (um estribo simples em cada seção) e com mais aros no quadrado
a diferença pode diminuir; coeficientes de água são sugeridos para pilar
isolado. Não se afirma capacidade de projeto nem vencedor universal.

## Audiovisual — aprovado

Medições do QA sobre o MP4 exato acima: 1080×1920, h264/aac, 30 fps,
duração 90,2 s (formato 60–150 s), LUFS integrado -16,1, pico -3,2 dBTP,
trechos pretos 0, congelamentos 0, decodificou inteiro. Folha de quadros
e capa conferidas visualmente nesta revisão: rounds legíveis (peso,
flambagem, "um aro simples em cada - ilustrativo" no raio-x, correnteza),
sem promessa enganosa. Ressalva: não ouvi o áudio dos bytes exatos; a
aprovação se apoia nas medições do QA técnico e na leitura do roteiro/cenas.

## Direitos — aprovado

Desenho procedural de código próprio (`src/ei/producao`), sem fotos nem
imagem de terceiros neste roteiro. Voz Piper pt_BR faber (dataset CC0
segundo o model card, repositório MIT, base Hi-Fi TTS CC BY 4.0), fonte
Inter (OFL 1.1), efeitos e trilha sintetizados por código próprio.
Procedência registrada em `config/procedencia.json`.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com `"revogada": true`
em `dados/homologacoes.json` se qualquer hash mudar.
