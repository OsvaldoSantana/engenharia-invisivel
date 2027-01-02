# Parecer: ei-027-torre-de-pisa

- Revisor: auditoria-independente (agente Claude em contexto separado, que não viu a produção)
- Produtor: claude-gestor
- Data (UTC): 2027-01-02T03:08:33Z
- MP4 (sha256): `2bbb5abcbefdfa42f2e3a32357fc8f13dde3539d19acf5140f9b6967d04fe773`
- Roteiro (sha256): `e2c2cb86826773d009c175e07b9652147af91a1a2c447d0bfe1069ed4b4579f5`
- Relatório (sha256): `8e26f584713573c9803a6b6e8d43a7aa6a7e977a7dad063ae1ced5604ceb8b8b`
- Artefato: estoque-54
- Execução: 53203134952
- Os três hashes foram recalculados por mim e conferem.

**Limitação declarada.** Revisor e produtor são da mesma família de modelo; erros correlacionados são possíveis. Esta não é uma auditoria humana. O áudio foi medido, não ouvido: não posso atestar pronúncia, entonação nem ruído.

## Fatos

Contas refeitas em Python:
- 1 grau em 55 m: 55 × π ÷ 180 = 0,960 m. Fala e tela "quase um metro". Confere.
- Meio grau: 0,480 m ("quase meio metro"). O medido de 44 cm é coerente em ordem de grandeza.
- Raio da base: 19,6 ÷ 2 = 9,8 m ("quase dez"; tela "9,8 m"). Excentricidade de 2,3 m, dentro da base. Confere.
- De 09/02/1999 a 06/06/2001 são 848 dias, ou 2,32 anos ("pouco mais de dois anos"). Confere.
- 1.880 segundos de arco = 0,522 grau ("meio grau"). Confere.
- 1990 a 1999: nove anos. Confere.

Fatos julgados pelo que conheço do caso e pelas citações do roteiro:
- Lado sul mais afundado, retirada de solo sob o lado norte, 5,5 graus, fechamento em 1990 e risco real de ruína são o relato técnico corrente da obra.
- A instabilidade por inclinação em solo mole (cena 9) está correta e evita a explicação simplista de que basta o peso cair na base.
- **Não li as fontes.** A busca localizou duas delas, só com título e endereço:
  - https://www.ice.it/en/my-home/repository/vetrine/40476/1683720430.2645.pdf
  - https://ingenia.org.uk/articles/the-stabilisation-of-the-leaning-tower-of-pisa/
- Fonte citada e não aberta: https://www.geocasehistoriesjournal.org/issues/volume-1-3/leaning-tower-of-pisa-behaviour-after-stabilization-operations/pdf

## Audiovisual

- Vi 38 quadros, dois por cena, e mais dois ampliados da cena 15 (64 e 68 s).
- Números da tela iguais aos da fala: 2,3 m, 9,8 m, 5,5°, 55 m, 1 grau e 44 cm.
- Na cena 7, a marca de 2,3 m e a de 9,8 m estão em proporção correta entre si.
- A torre pende para o sul (direita) em todas as cenas de inclinação, e o solo sai do lado norte (esquerda), como na fala.
- Nenhum texto cortado nem legenda sobre rótulo.
- Medição própria: −17,1 LUFS, LRA 3,2 LU, pico −2,4 dBTP, sem silêncio de 0,7 s ou mais abaixo de −45 dB. Duração 83,56 s.
- O texto do .vtt é idêntico ao do roteiro (252 palavras).
- O relatório técnico registra zero trecho preto e zero congelamento. Não repeti essa medição.

## Direitos

O roteiro não tem campo de imagem ou foto. O relatório lista `creditos_fotos` vazio. Nos quadros vistos só há desenho procedural; não vi foto, logotipo nem marca de terceiros. Não há como confirmar pela imagem qual voz foi usada; aceitei a informação recebida (Piper faber) sem verificar.

## Ressalvas (não impedem a publicação)

- Cena 15 (62,8 a 71,5 s): **defeito de desenho que recomendo corrigir no próximo render.** A parede da torre termina no ar e os vãos escuros dos arcos continuam até o pé da tela, como barras soltas no céu. Em cenas_pisa.py, modo "topo", o retângulo da parede tem 700 px de altura e deveria ir até o fim do quadro. Não afeta o número, a leitura nem a explicação, por isso não reprovei.
- Cena 11 (44,8 s): "Nove anos depois, a ideia doida" data a execução (1999), não a ideia, que é anterior. Houve também outras medidas antes, como contrapesos.
- Cena 6 (22,2 s): a regra da base é apresentada sem ressalva e só é corrigida na cena 8 ("essa regra é pra chão duro"). A sequência resolve.
- Cenas 1, 4, 9, 12 e 14 usam giro ou curva exagerados, com aviso na tela.
- O valor publicado de 44 cm não é único: a nota do roteiro registra 38 cm em outra fonte.

## Conclusão

APROVADO com ressalva visual na cena 15. Contas e sentido físico conferem, e o vídeo não sugere que alguém cave sob uma construção. Os fatos históricos não foram lidos na fonte.
