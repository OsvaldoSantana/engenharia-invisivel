# Parecer de homologação — ei-027-torre-de-pisa

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: render local preparado na rodada anterior (sem auto-homologação:
  quem preparou o MP4 não o homologou; esta revisão é da rodada seguinte)
- Data da revisão: 2026-12-29T03:30:00Z
- Fórmula: F4 · Título: Por que a Torre de Pisa não cai? 🗼
- MP4 homologado (sha256): 0f317d449cd5cea6d05fc771e806d505c759e578cba8ef7074ca8bed6d1284b9
- Roteiro (sha256): e2c2cb86826773d009c175e07b9652147af91a1a2c447d0bfe1069ed4b4579f5 — conferido: o arquivo em `roteiros/ei-027-torre-de-pisa.json` tem este hash
- Relatório do render local (sha256): 32a63f218fbb624f37c19ba7c1196c92e9d15a6d7ebb9d294e1df5aebe42d34d
- Origem do MP4: render local em 28/12/2026 (o render do estoque-35 reprovou
  em pico, -0,9 dBTP; este render corrige o pico para -3,4 dBTP).
  Esta é a versão normal da fila, não a variante curta EI-027.
- QA técnico do render local: aprovado nos 16 itens, sem reprovas

Limitação declarada: revisor (muse) e produtor são do mesmo fornecedor de
modelo. Esta revisão é independente do produtor no processo — quem preparou
não homologou — mas não é auditoria externa de outro fornecedor nem revisão
humana. O código confere existência e hash deste parecer; a autoria se
confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Contas refeitas: raio da base 19,6 ÷ 2 = 9,8 m, contra excentricidade de
2,3 m (o prumo cai dentro da base); topo por grau 55 × π ÷ 180 = 0,96 m;
meio grau = 0,48 m, contra 44 cm medidos publicados — diferença explicada
na nota do roteiro (torre curva, altura de referência varia, vara reta é
simplificação; a Institution of Civil Engineers cita 38 cm). Espera
1999 − 1990 = 9 anos; retirada de solo de 9/2/1999 a 6/6/2001, pouco mais
de dois anos; fechamento em 1990 com 5,5 graus. Fontes no roteiro: Burland,
Jamiolkowski & Viggiani (2009), dossiê ICE, Ingenia, Institution of Civil
Engineers, Jamiolkowski, Lancellotta & Pepe (1993). Ressalvas na fala e na
legenda: regra da base vale para corpo rígido em chão firme; em solo mole
existe instabilidade por inclinação; desenho com ângulo e curva exagerados,
sem escala. Não se afirma data de queda.

## Audiovisual — aprovado

Medições do QA sobre o MP4 exato acima: 1080×1920, h264/aac, 30 fps,
duração 83,3 s (formato 60–150 s), LUFS integrado -16,0, pico -3,4 dBTP,
trechos pretos 0, congelamentos 0, decodificou inteiro. Folha de quadros
(1 s, 15 s, 30 s, 45 s, 60 s, 78 s) e capa conferidas visualmente nesta
revisão: textos de tela legíveis e coerentes com os números (2,3 m / 9,8 m,
55 m, "ângulo exagerado", "curva exagerada"), sem promessa enganosa.
Ressalva: não ouvi o áudio dos bytes exatos; a aprovação se apoia nas
medições do QA técnico e na leitura do roteiro/cenas.

## Direitos — aprovado

Desenho procedural de código próprio (`src/ei/producao`), sem fotos nem
imagem de terceiros neste roteiro (creditos_fotos vazio no relatório). Voz
Piper pt_BR faber (dataset CC0 segundo o model card, repositório MIT, base
Hi-Fi TTS CC BY 4.0), fonte Inter (OFL 1.1), efeitos e trilha sintetizados
por código próprio. Procedência registrada em `config/procedencia.json`.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com `"revogada": true`
em `dados/homologacoes.json` se qualquer hash mudar.
