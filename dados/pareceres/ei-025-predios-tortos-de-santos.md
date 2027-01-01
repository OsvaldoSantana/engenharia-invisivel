# Parecer de homologação — ei-025-predios-tortos-de-santos

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: claude-gestor (sem auto-homologação)
- Data da revisão: 2026-12-27T16:21:03Z
- Fórmula: F1 · Título: Por que os prédios de Santos são tortos? 🏢
- MP4 homologado (sha256): c42fe9a33c6e6115ebfdd148932145784c0023edce2a66be2f915dfd2e76e87c
- Roteiro (sha256): 35a572bd3e8fb35dbf9fd6322afde0292e9b08619577eba0f2145345a3d68958 — conferido: o arquivo em `roteiros/ei-025-predios-tortos-de-santos.json` tem este hash
- Relatório do render (sha256): 51148466949a74c15b5a997ab09ca462d827e5a64ec2ac4796b6d1db379fe53f
- Origem do MP4: artefato estoque-14, execução 52124013864, renderizado em 2026-12-27T14:52:24Z (validade de 80 dias do artefato)
- QA técnico do estoque: aprovado, sem reprovas

Limitação declarada: revisor (muse) e produtor (claude-gestor) são do mesmo
fornecedor de modelo. Esta revisão é independente do produtor no processo —
quem produziu não homologou — mas não é auditoria externa de outro fornecedor
nem revisão humana. O código confere existência e hash deste parecer; a autoria
se confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Caso real sem vítima e sem culpa jurídica: mecanismo de adensamento da argila mole sob areia firme, com fontes primárias citadas com URL (Prefeitura de Santos; Revista Geotecnia; Milton Vargas/USP; Pesquisa FAPESP; dissertação EESC/USP). Contas refeitas: 4% × 1 m = 4 cm por metro (cena 13); 4% × 55 m = 2,2 m, e a conferência cruzada fecha — tan(2,2°) × 55 m ≈ 2,1 m e a dissertação publica 210 cm — por isso a fala diz "mais de dois metros" e compara com porta de 2,1 m (cenas 14–15). Areia 7–12 m e argila 10–20 m, recalque de 85/60 cm no prédio de 14 andares, estacas de 55 m e levantamento em 35 dias (2/1 a 6/2/2001) batem com as fontes; a fala ressalva que a obra toda levou bem mais. Ressalvas registradas: os 65 prédios são a contagem da prefeitura para a orla (2012, repetida em 2026), dita com atribuição na fala; levantamento de 2023 fala em 319 na cidade toda (nota do roteiro). A tela "CULPA DO VIZINHO?" é pergunta retórica sobre superposição de cargas (cenas 11–12), não atribuição de culpa a pessoa ou empresa.

## Audiovisual — aprovado

Medições do estoque sobre o MP4 exato acima: duração 85.75 s (formato
60–150 s), LUFS integrado -16.2, pico -2.4 dBTP,
trechos pretos 0, congelamentos 0,
decodificou inteiro: sim. Roteiro com
21 cenas lido por completo (falas, textos de tela e rodapés
conferem com os números e ressalvas da seção de fatos); título e descrição
coerentes com o conteúdo, sem promessa enganosa.
Ressalva: não ouvi nem vi quadros dos bytes exatos deste MP4 nesta revisão; a aprovação audiovisual se apoia nas medições do QA técnico do estoque sobre o arquivo exato e na leitura integral do roteiro/cenas. Escuta e folha de quadros do artefato seguem recomendadas antes do primeiro envio automático.
O envio confere o hash do MP4 antes de subir, então o arquivo publicado é o
homologado.

## Direitos — aprovado

Desenho procedural de código próprio (`src/ei/producao`), sem fotos nem imagem
de terceiros neste roteiro. Voz Piper pt_BR faber (dataset CC0 segundo o model
card, repositório MIT, base Hi-Fi TTS CC BY 4.0), fonte Inter (OFL 1.1),
efeitos e trilha sintetizados por código próprio. Procedência registrada em
`config/procedencia.json`.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com `"revogada": true`
em `dados/homologacoes.json` se qualquer hash mudar.
