# Parecer de homologação — ei-002-caixa-dagua-laje

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: claude-gestor (sem auto-homologação)
- Data da revisão: 2026-12-27T16:21:03Z
- Fórmula: F2 · Título: Quanto pesa uma caixa-d'água de mil litros em cima da laje? 💧🏠
- MP4 homologado (sha256): f2bb69ad1a097dc8c9feb818799e86fd938fd7053a5543c4fcf230e856c9cc66
- Roteiro (sha256): f4d1ee368cbc8c19c8af159f13723c3e0cca83b6f5b8958164cc7a12137c3f12 — conferido: o arquivo em `roteiros/ei-002-caixa-dagua-laje.json` tem este hash
- Relatório do render (sha256): d4e08658f653b4b7dd476dac20c02a5bb4e3a6c8e5926fd9e4fb19f35e689725
- Origem do MP4: artefato estoque-12, execução 52034796541, renderizado em 2026-12-27T01:12:04Z (validade de 80 dias do artefato)
- QA técnico do estoque: aprovado, sem reprovas

Limitação declarada: revisor (muse) e produtor (claude-gestor) são do mesmo
fornecedor de modelo. Esta revisão é independente do produtor no processo —
quem produziu não homologou — mas não é auditoria externa de outro fornecedor
nem revisão humana. O código confere existência e hash deste parecer; a autoria
se confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Contas refeitas: 1.000 L × 1 kg/L = 1.000 kg só de água; com a caixa vazia do modelo citado (16,7 kg) dá 1.016,7 kg, ou 13,56 pessoas de 75 kg (fala "mais que treze pessoas", rodapé com a hipótese); base de 1,16 m de diâmetro tem área π × 1,16²/4 = 1,057 m² (fala "pouco mais de um metro quadrado", "mais de uma tonelada" nesse canto). Caminho da carga (laje → viga ou parede estrutural → pilar → fundação), parede de vedação que não carrega e ausência de "lugar mágico" estão corretos e sem garantia: a frase sensível "tem que aguentar a parte dela" é requisito, e o veredito é "DEPENDE DO PROJETO", com "chama um engenheiro pra conferir" antes de instalar ou trocar (cenas 18–19) e descrição vedando avaliar a laje do espectador. Ressalva: peso vazio e base são de um modelo específico (Fortlev 02010007, fichas de varejistas) e a fala diz "essa aqui"; base firme/nivelada/maior que o fundo conforme manual do fabricante (cena 17).

## Audiovisual — aprovado

Medições do estoque sobre o MP4 exato acima: duração 87.73 s (formato
60–150 s), LUFS integrado -16.1, pico -2.3 dBTP,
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
