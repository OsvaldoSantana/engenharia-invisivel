# Parecer: ei-014-elefante-ou-salto-fino

- Revisor: auditoria-independente (agente Claude em contexto separado, que não viu a produção)
- Produtor: claude-gestor
- Data (UTC): 2027-01-02T03:10:16Z
- MP4 (sha256): `8b8357521e4a061426fbfa72bfdc8fad5093d4279dd829aaed136e5f13f0a5a8`
- Roteiro (sha256): `71e97641bc4719682f233ea1d55b607ea9a0ee34a74adaed2c7fb81bee918db7`
- Relatório (sha256): `a82f3e9ea12ff83bb7776c46e90f3f49fec14b0f5ba26cf2ee72ddf329c3d358`
- Artefato: estoque-54
- Execução: 53203134952
- Os três hashes foram recalculados por mim e conferem.

**Limitação declarada.** Revisor e produtor são da mesma família de modelo; erros correlacionados são possíveis. Esta não é uma auditoria humana. O áudio foi medido, não ouvido: não posso atestar pronúncia, entonação nem ruído.

## Fatos

Contas refeitas em Python:
- Área da pata: π × 40² ÷ 4 = 1.256,6 cm².
- Pressão do elefante: 5.000 kgf ÷ 4 ÷ 1.256,6 = 0,995 kgf/cm² ("cerca de um quilo de força por centímetro quadrado"). Confere.
- Salto: 60 × 0,5 ÷ 1 cm² = 30 kgf/cm². Confere.
- Razão: 30 ÷ 0,995 = 30,2 ("umas trinta vezes"). Confere.
- Unidades: a fala e a tela usam quilo de força, não quilo, ao falar de pressão. Correto.

Conceitos, julgados por conhecimento técnico próprio:
- Pressão é força dividida por área; salto fino marca madeira e afunda na grama; esteira distribui carga. Correto.
- A sapata reduz a pressão no solo. Correto.
- "O tamanho dela depende da carga, do solo e de quanto ele cede" está certo, porque recalque também governa. A fala remete à sondagem e ao projeto.
- O resultado é robusto: mesmo com o elefante apoiado em duas patas, o salto apertaria cerca de 15 vezes mais.
- A busca localizou o estudo citado de Panagiotopoulou (o título trata de pressão da pata de elefantes africanos andando), mas **não li o texto**. Cinco toneladas é massa comum para um adulto grande. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5098964/

## Audiovisual

- Vi 40 quadros, dois por cena.
- Números da tela iguais aos da fala: 5 toneladas, 60 kg, 40 cm, 1 cm², ≈ 1 kgf, 30 kgf e 30×.
- Nas cenas 1, 6 e 7 a marca da pata e a do salto estão em proporção real: cerca de 200 px contra 5 px, ou 40 para 1.
- As cenas 8 e 9 trazem o aviso "EXEMPLO PARADO · ÁREA APROXIMADA".
- As cenas 15 e 16 comparam pilar sem e com sapata com clareza.
- Nenhum texto cortado nem legenda sobre rótulo.
- Medição própria: −16,3 LUFS, LRA 3,4 LU, pico −2,4 dBTP, sem silêncio de 0,7 s ou mais abaixo de −45 dB. Duração 82,23 s.
- O texto do .vtt é idêntico ao do roteiro (244 palavras).
- O relatório técnico registra zero trecho preto e zero congelamento. Não repeti essa medição.

## Direitos

O roteiro não tem campo de imagem ou foto. O relatório lista `creditos_fotos` vazio. Nos quadros vistos só há desenho procedural; não vi foto, logotipo nem marca de terceiros. Não há como confirmar pela imagem qual voz foi usada; aceitei a informação recebida (Piper faber) sem verificar.

## Ressalvas (não impedem a publicação)

- Cena 12 (47,2 s): o título diz "AFUNDA", mas o salto não entra no chão. Só as setas sugerem a diferença de pressão.
- Cenas 8, 9 e 11: a seta do salto é cerca de quatro vezes a da pata, e não trinta. Não há aviso "sem escala". Os números na tela corrigem a leitura.
- Cena 13 (51,4 s): a fala cita trator de esteira e a tela mostra só um boneco apontando para o vazio.
- Cena 9: 30 kgf por cm² supõe metade do corpo toda na ponta do salto, sem apoio na frente do sapato. A fala traz o "se"; é um caso extremo.
- Cena 6: a pata de 40 cm e o apoio na sola inteira são hipóteses do roteiro, não medida de fonte.
- Não há comentário fixado com fonte no roteiro.

## Conclusão

APROVADO. As contas fecham, as hipóteses estão na fala e o vídeo não dá receita de fundação: manda fazer sondagem e projeto. As ressalvas são de desenho.
