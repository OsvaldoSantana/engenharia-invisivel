# Parecer: ei-004-pilar-redondo-ou-quadrado

- Revisor: auditoria-independente (agente Claude em contexto separado, que não viu a produção)
- Produtor: claude-gestor
- Data (UTC): 2027-01-02T03:08:33Z
- MP4 (sha256): `7d593fe2487889faf9e88fedc4e201460670e1176ee9c8fd1b20c825a7bdc2c5`
- Roteiro (sha256): `4a1107593225d7f4dd0507815e1d50ee5d60e3b63b40ece170c7502801712fc6`
- Relatório (sha256): `f487ceffbb9873fc5ee7fa02d3e39304653d1f02f6617453c4f9fb4cd09b42d3`
- Artefato: estoque-54
- Execução: 53203134952
- Os três hashes foram recalculados por mim e conferem.

**Limitação declarada.** Revisor e produtor são da mesma família de modelo; erros correlacionados são possíveis. Esta não é uma auditoria humana. O áudio foi medido, não ouvido: não posso atestar pronúncia, entonação nem ruído.

## Fatos

Contas refeitas em Python:
- Área do quadrado: 30² = 900 cm². Diâmetro de mesma área: √(4 × 900 ÷ π) = 33,85 cm ("quase trinta e quatro"; tela "≈ 34 cm"). Confere.
- Inércias de mesma área: a razão quadrado ÷ redondo é π ÷ 3 = 1,0472, ou 4,7% a mais ("uns cinco por cento"). Confere.
- Força da água: (1,2 × 33,85) ÷ (2,0 × 30) = 0,68. As setas da cena 16 usam 0,75 e 0,51, também 0,68. Confere, e a tela avisa "sem escala".

Conceitos, julgados por conhecimento técnico próprio:
- Pilar curto com carga centrada: a área governa. Correto como ordem de comparação.
- Pilar esbelto: a carga de Euler depende da inércia. Correto.
- Confinamento: estribo circular aperta por igual; estribo quadrado simples é eficaz nos cantos e menos no meio do lado. Correto e condizente com o modelo de Mander. A fala lembra que mais estribos reduzem a diferença.
- Correnteza: "costuma empurrar menos" e "é um dos motivos" são formulações prudentes.
- O manual da TxDOT citado foi localizado na busca, mas **não li a tabela**. Os coeficientes 1,20 e 2,00 batem com os valores usuais que conheço. https://www.txdot.gov/manuals/des/hyd/chapter-9--bridges/section-4--hydraulics-of-bridge-openings/momentum-balance-method.html
- Fonte citada e não aberta: https://doi.org/10.1061/(ASCE)0733-9445(1988)114:8(1804)

## Audiovisual

- Vi 40 quadros, dois por cena.
- Números da tela iguais aos da fala: 30 cm, ≈ 34 cm, 900 cm², +5% e 5%.
- O desenho respeita a proporção entre o lado de 30 e o diâmetro de 34.
- As duas colunas flambam com a mesma curvatura, sem exagerar a vantagem de 5%.
- O placar final repete os quatro rounds: empate, quadrado, redondo, redondo.
- Nenhum texto cortado; rótulos e legenda não se sobrepõem.
- Medição própria: −16,1 LUFS, LRA 3,9 LU, pico −2,4 dBTP, sem silêncio de 0,7 s ou mais abaixo de −45 dB. Duração 90,30 s.
- O texto do .vtt é idêntico ao do roteiro (255 palavras).
- O relatório técnico registra zero trecho preto e zero congelamento. Não repeti essa medição.

## Direitos

O roteiro não tem campo de imagem ou foto. O relatório lista `creditos_fotos` vazio. Nos quadros vistos só há desenho procedural; não vi foto, logotipo nem marca de terceiros. Não há como confirmar pela imagem qual voz foi usada; aceitei a informação recebida (Piper faber) sem verificar.

## Ressalvas (não impedem a publicação)

- Cenas 10 a 13 (44,6 a 63,9 s): a ponta de uma seta amarela encosta na palavra "ilustrativo". Continua legível.
- Cena 9 (39,5 s): o contador passa por 1% a 4% antes de parar em 5%.
- Cena 8: "uns cinco por cento" é 4,7% e só vale para a flambagem elástica de Euler. Fala e tela avisam ("MODELO IDEAL").
- Cena 5: o empate supõe o mesmo aço e ignora o confinamento, que só aparece no terceiro round.
- Não há comentário fixado com fonte no roteiro.

## Conclusão

APROVADO. As contas fecham e cada comparação traz sua hipótese na fala ou na tela. O vídeo termina dizendo que quem escolhe é o projeto e não orienta ninguém a mexer em pilar.
