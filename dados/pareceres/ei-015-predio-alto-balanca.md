# Parecer de homologação — ei-015-predio-alto-balanca

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: render local preparado na rodada anterior (sem auto-homologação:
  quem preparou o MP4 não o homologou; esta revisão é da rodada seguinte)
- Data da revisão: 2026-12-29T21:29:45Z
- Fórmula: F3 · Título: Prédio alto balança DE PROPÓSITO? 🏙️
- MP4 homologado (sha256): adeeec679206f6a020177e63b73cd2238df7f0370f005d73df8dfa9c496f6d0b
- Roteiro (sha256): 6b682718065eaa96b3581458186b73d426123fb58b291ccadc337f6a416078c6 — conferido: o arquivo em `roteiros/ei-015-predio-alto-balanca.json` tem este hash
- Relatório do render local (sha256): b1147f7c7aff41442f295d28c5c99a64db03f5589996825899a687b0c3ee4f20
- Origem do MP4: render local em 29/12/2026 do roteiro da fila.
- QA técnico do render local: aprovado nos 16 itens, sem reprovas

Limitação declarada: revisor (muse) e produtor são do mesmo fornecedor de
modelo. Esta revisão é independente do produtor no processo — quem preparou
não homologou — mas não é auditoria externa de outro fornecedor nem revisão
humana. O código confere existência e hash deste parecer; a autoria se
confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Contas refeitas: 200 m ÷ 500 = 0,40 m no topo; 200 ÷ 3,2 m por andar =
62,5, "uns sessenta andares". Fontes no roteiro: ASCE 7, comentário do
Apêndice C (faixa de 1/600 a 1/400 da altura para vento de serviço) e
Guinness World Records (amortecedor do Taipei 101, 660 t, prédio de
508 m; na fala, "quinhentos metros"). Ressalvas na fala e na legenda:
movimento ampliado, sem escala; os quarenta centímetros são exemplo
(altura dividida por 500), referência americana para vento de serviço —
não é limite de segurança nem norma brasileira; conforto depende da
aceleração, não só do deslocamento; trinca nova ou porta que parou de
fechar pedem inspeção de um engenheiro.

## Audiovisual — aprovado

Medições do QA sobre o MP4 exato acima: 1080×1920, h264/aac, 30 fps,
duração 89,1 s (formato 60–150 s), LUFS integrado -16,1, pico -3,1 dBTP,
trechos pretos 0, congelamentos 0, decodificou inteiro. Folha de quadros
e capa conferidas visualmente nesta revisão: "movimento ampliado · sem
escala" rotulado na tela, bola de Taiwan identificada, sem promessa
enganosa. Ressalva: não ouvi o áudio dos bytes exatos; a aprovação se
apoia nas medições do QA técnico e na leitura do roteiro/cenas.

## Direitos — aprovado

Desenho procedural de código próprio (`src/ei/producao`), sem fotos nem
imagem de terceiros neste roteiro. Voz Piper pt_BR faber (dataset CC0
segundo o model card, repositório MIT, base Hi-Fi TTS CC BY 4.0), fonte
Inter (OFL 1.1), efeitos e trilha sintetizados por código próprio.
Procedência registrada em `config/procedencia.json`.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com `"revogada": true`
em `dados/homologacoes.json` se qualquer hash mudar.
