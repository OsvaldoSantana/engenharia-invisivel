# Parecer de homologação — ei-009-lago-ou-piscina-na-barragem

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: claude-gestor (sem auto-homologação)
- Data da revisão: 2026-12-27T16:21:03Z
- Fórmula: F3 · Título: Lago gigante ou piscina: qual empurra mais a barragem? 🌊
- MP4 homologado (sha256): 98b1e5dffc6369811795e96d1ad041d10d8e32a0bc07ce105504d88ca87cc65f
- Roteiro (sha256): 6ead3664c9b5632267055c94b67d4980871dae3cf26ee68eae9772d8f46311fc — conferido: o arquivo em `roteiros/ei-009-lago-ou-piscina-na-barragem.json` tem este hash
- Relatório do render (sha256): 04f08bf15ebef5ed9ca1a5a1eaa93a0291481bd7f35cd7ee91edfb2a778ce80b
- Origem do MP4: artefato estoque-12, execução 52034796541, renderizado em 2026-12-27T01:12:04Z (validade de 80 dias do artefato)
- QA técnico do estoque: aprovado, sem reprovas

Limitação declarada: revisor (muse) e produtor (claude-gestor) são do mesmo
fornecedor de modelo. Esta revisão é independente do produtor no processo —
quem produziu não homologou — mas não é auditoria externa de outro fornecedor
nem revisão humana. O código confere existência e hash deste parecer; a autoria
se confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Hidrostática refeita: com γ = 1 tf/m³ e h = 10 m, pressão no fundo p = γ·h = 10 tf/m² (cena 6; comparação com dez carros de 1 tf em 1 m² é hipótese declarada); força total por metro de largura F = γ·h²/2 = 50 tf/m (cena 8); dobrando a fundura, F = 200 tf/m, quatro vezes mais, porque dobram parede molhada e pressão no fundo (cenas 13–15). O empate lago × piscina vale nas condições ditas na fala: mesma fundura, mesma largura de parede, água parada e só de um lado (cenas 1, 4, 10 e 16); a barragem real soma água de jusante, onda, terremoto e subpressão (cena 17 e descrição), e o formato fino em cima/gordo embaixo segue do crescimento da pressão. Fontes: OpenStax University Physics cap. 14 e College Physics 2e §11.4, USGS TWRI (p = γ·h), USACE EM 1110-2-2200 (cargas reais). "Um palmo" é comprimento em desenho sem escala, registrado na nota.

## Audiovisual — aprovado

Medições do estoque sobre o MP4 exato acima: duração 87.23 s (formato
60–150 s), LUFS integrado -15.9, pico -2.3 dBTP,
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
