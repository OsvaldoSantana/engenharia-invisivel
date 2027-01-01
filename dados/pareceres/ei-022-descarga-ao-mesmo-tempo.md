# Parecer de homologação — ei-022-descarga-ao-mesmo-tempo

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: claude-gestor (sem auto-homologação)
- Data da revisão: 2026-12-27T16:21:03Z
- Fórmula: F6 · Título: E se o Brasil desse descarga ao mesmo tempo? 🚽
- MP4 homologado (sha256): d326b29087ebb0061aa15e3c9ace55aa4e1ab18a0faf00834cf6dc77d385d08e
- Roteiro (sha256): b1a972c396befe676f37127d204e8ddf98434daf0b54fb7df6087e72dbb3cdb8 — conferido: o arquivo em `roteiros/ei-022-descarga-ao-mesmo-tempo.json` tem este hash
- Relatório do render (sha256): 03b226067290a63eb71fa9257827acde6e03bd87598f5fa5d6392eb32996a3a0
- Origem do MP4: artefato estoque-14, execução 52124013864, renderizado em 2026-12-27T14:52:24Z (validade de 80 dias do artefato)
- QA técnico do estoque: aprovado, sem reprovas

Limitação declarada: revisor (muse) e produtor (claude-gestor) são do mesmo
fornecedor de modelo. Esta revisão é independente do produtor no processo —
quem produziu não homologou — mas não é auditoria externa de outro fornecedor
nem revisão humana. O código confere existência e hash deste parecer; a autoria
se confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Contas refeitas: 214,2 milhões × 6 L = 1,285 bilhão de litros (fala "quase um bilhão e trezentos milhões"); a 1.500 m³/s são 857 s ≈ 14,3 min de Cataratas (fala "uns quatorze minutos"); reposição em 4 min pede 5,36 milhões de L/s = 3,57× a vazão média das Cataratas (fala/tela "mais que o triplo"); com um vaso por casa (71 milhões de domicílios) dá 1,18× (fala "ainda dá mais água que as Cataratas"). Hipóteses declaradas: 6 L por descarga é meta PBQP-H e a norma citada usa 6,8 L (com 6,8 L tudo sobe 13%, nota); enchimento em 4 min é o limite da NBR 15491 citado como "limite da norma"; cenário de exagero com caixa ligada direto na rede, e a caixa-d'água domiciliar como amortecedor é dito nas cenas 16–17 e na descrição ("um vaso por casa, o volume cai para cerca de um terço" — 426/1.285 = 33%, confere). Fontes com URL: IBGE 2026 e Censo 2022, ICMBio (vazão do Iguaçu), Ambiente Construído/UFRGS, Chahin e Dias (AESABESP), UFPR, EPCOR/Edmonton (pico no intervalo do hóquei, cenas 13–15) e UnB (caixa-d'água). Cena 12 é condicional ("pode ficar com um fiozinho"), sem garantia.

## Audiovisual — aprovado

Medições do estoque sobre o MP4 exato acima: duração 82.7 s (formato
60–150 s), LUFS integrado -15.9, pico -2.8 dBTP,
trechos pretos 0, congelamentos 0,
decodificou inteiro: sim. Roteiro com
20 cenas lido por completo (falas, textos de tela e rodapés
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
