# Parecer de homologação — ei-006-pilar-dentro-do-rio

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: claude-gestor (sem auto-homologação)
- Data da revisão: 2026-12-27T16:21:03Z
- Fórmula: F5 · Título: Como fazem um pilar de ponte DENTRO do rio? 🌊
- MP4 homologado (sha256): 2c4c023bdee912866e9b7b66f84990bbeae0c08a5f848347f17063813e3b4091
- Roteiro (sha256): 833f315d15556d9f98c6614d48c0f68eb46d9a82d695fca7a01209de1e3ade48 — conferido: o arquivo em `roteiros/ei-006-pilar-dentro-do-rio.json` tem este hash
- Relatório do render (sha256): 0adec77b3eb426d5ba997e130b507db22d8623e63b6cc559cba0060a844ee170
- Origem do MP4: artefato estoque-12, execução 52034796541, renderizado em 2026-12-27T01:12:04Z (validade de 80 dias do artefato)
- QA técnico do estoque: aprovado, sem reprovas

Limitação declarada: revisor (muse) e produtor (claude-gestor) são do mesmo
fornecedor de modelo. Esta revisão é independente do produtor no processo —
quem produziu não homologou — mas não é auditoria externa de outro fornecedor
nem revisão humana. O código confere existência e hash deste parecer; a autoria
se confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Sequência da ensecadeira conferida cena a cena contra as fontes do roteiro (Caltrans Foundation Manual cap. 12; Iowa DOT 2405; DNIT 121/2009-ES): placas de aço cravadas, escavação e estacas com a caixa ainda cheia, selo de concreto lançado por tubo tremonha debaixo d'água, bombeamento só após o selo atingir a resistência do projeto e liberação da equipe (cena 10, frase sensível declarada — condição geral, não instrução), base e pilar a seco, retirada das placas com conferência. Conta refeita: p = γ·h = 1 tf/m³ × 5 m = 5 tf/m² no fundo, como fala e tela dizem (cena 13), com "água parada" dito na fala e correnteza ressalvada na nota. "Concreto não seca, reage com a água" está correto (hidratação). Ressalvas no vídeo e na descrição: um dos métodos, água rasa/média na nota, etapas esquemáticas com rodapé "só com projeto e equipe", sem medidas nem prazos de execução.

## Audiovisual — aprovado

Medições do estoque sobre o MP4 exato acima: duração 89.09 s (formato
60–150 s), LUFS integrado -16.0, pico -2.3 dBTP,
trechos pretos 0, congelamentos 0,
decodificou inteiro: sim. Roteiro com
20 cenas lido por completo (falas, textos de tela e rodapés
conferem com os números e ressalvas da seção de fatos); título e descrição
coerentes com o conteúdo, sem promessa enganosa.
Além das medições do estoque, conferi renderização local posterior do mesmo roteiro (roteiro_sha256 idêntico ao do estoque; MP4 local de 89,3 s, QA aprovado, LUFS −16,1, pico −3,0 dBTP): quadros das etapas 1–7 rotulados, rodapé de etapa esquemática, quadro de pressão "5 tf POR m², NO FUNDO". Os bytes desse render local diferem dos bytes do MP4 do estoque homologado aqui; a conferência visual é sobre o mesmo roteiro e código, não sobre os bytes exatos.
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
