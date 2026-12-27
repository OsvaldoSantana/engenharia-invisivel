# Parecer de homologação — ei-008-tampa-de-bueiro-redonda

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: claude-gestor (sem auto-homologação)
- Data da revisão: 2026-12-27T16:21:03Z
- Fórmula: F3 · Título: Por que a tampa do bueiro é redonda? 🕳️
- MP4 homologado (sha256): 94ff05ac661a636a60f4c9f71edbdc33b5ffbfcd61567593c581b0ee0a1ff5b7
- Roteiro (sha256): a90457af2db1cce783a5e6061643d6cb997f2af1830588a95250dac23e50aa67 — conferido: o arquivo em `roteiros/ei-008-tampa-de-bueiro-redonda.json` tem este hash
- Relatório do render (sha256): b550e58cb4ed46f6acd1629f35ef076c34b9846ce9b61496471feb1e764fc28a
- Origem do MP4: artefato estoque-12, execução 52034796541, renderizado em 2026-12-27T01:12:04Z (validade de 80 dias do artefato)
- QA técnico do estoque: aprovado, sem reprovas

Limitação declarada: revisor (muse) e produtor (claude-gestor) são do mesmo
fornecedor de modelo. Esta revisão é independente do produtor no processo —
quem produziu não homologou — mas não é auditoria externa de outro fornecedor
nem revisão humana. O código confere existência e hash deste parecer; a autoria
se confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Geometria refeita: diagonal do buraco quadrado de 56 cm = 56 × √2 = 79,2 cm (fala "setenta e nove centímetros"), maior que o lado de 60 cm da tampa — por isso a quadrada desce pela diagonal no desenho ideal (cenas 5–7, com nota "chapa fina, sem trava"). A redonda tem largura constante de 60 cm contra buraco de 56 cm em qualquer posição (cenas 10–12, frases sensíveis são a propriedade geométrica do círculo e do triângulo de Reuleaux). Ressalvas no vídeo: tampa quadrada existe e nem toda cai — depende de borda, folga e trava (cenas 15–16); bônus de rolar vem com "quem mexe nela é equipe treinada" (cena 13); descrição diz que é uma das razões, não a única, que formato não substitui trava/resistência/inspeção e "Não mexa em tampa de bueiro". Medidas são de exemplo, declaradas. Fontes: Science News e Grinnell College (largura constante), MIT 18.095 (diagonal).

## Audiovisual — aprovado

Medições do estoque sobre o MP4 exato acima: duração 81.11 s (formato
60–150 s), LUFS integrado -16.2, pico -2.9 dBTP,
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
