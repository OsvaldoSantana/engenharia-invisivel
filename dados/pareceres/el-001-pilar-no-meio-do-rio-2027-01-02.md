# Parecer: el-001-pilar-no-meio-do-rio

- Revisor: auditoria-independente (agente Claude em contexto separado, que não viu a produção)
- Produtor: claude-gestor
- Data (UTC): 2027-01-02T03:24:07Z
- MP4 (sha256): `51b8cd957d45ea89dc7ae3e413d9f1b2ab16cd8b2cbc800f02e5e25a0062718c`
- Roteiro (sha256): `932b32bdf57251bb693bc42feb91f02e090ff54cb8f80c5bd790da568aacdc3c`
- Relatório (sha256): `47c3f4e04a1e9547ab988a2650123bfb4dfbb85b3b0d388ecf9344025bb3d93e`
- Artefato: nenhum no GitHub: render local do produtor em 02/01/2027
- Execução: não há execução do Actions
- Os três hashes foram recalculados por mim e conferem.

**Limitação declarada.** Revisor e produtor são da mesma família de modelo; erros correlacionados são possíveis. Esta não é uma auditoria humana. O áudio foi medido, não ouvido: não posso atestar pronúncia, entonação nem ruído.

## Fatos

**Segunda revisão.** Este parecer substitui o anterior, que valia para o MP4 `87bf14c7…`. Comparei o roteiro novo com o antigo campo a campo:
- Falas alteradas: só as das cenas 78, 79 e 80. Visual alterado: cenas 10, 16, 33, 34, 35 e 51. A descrição ganhou "sem contar o atrito da tampa com as chapas". Cálculos, fontes, capa e as demais cenas não mudaram no roteiro.
- Cena 78, "é o rio cavando o pé da fundação": resolve a restrição anterior ao pilar. Correto.
- Cena 79, "o peso da ponte continua apoiado lá embaixo": correto para estaca na rocha, e deixou de sugerir que a erosão não importa.
- Cena 80, "deixar a cova crescer é pedir problema": correto, porque a estaca descalçada perde travamento lateral.

Contas refeitas em Python, com água a 1,0 tf/m³ e concreto a 2,4 tf/m³:
- Volume: 11 × 11 × 10 = 1.210 m³, ou 1,21 milhão de litros (tela "1,2 milhão"). Confere.
- Pressão a 10 m: 10 tf/m², equivalente a dez carros de cerca de 1 t em 1 m². Confere.
- Empuxo na parede: 10² ÷ 2 = 50 tf por metro. Confere.
- Subpressão a 13 m: 13 tf/m². Tampa: 2,4 × 3 = 7,2 tf/m² ("umas sete"). Sobra: 5,8 × 121 = 701,8 tf ("setecentas"). Confere.
- Espessura só por peso: 10 ÷ 1,4 = 7,14 m ("mais de sete"; tela "7,1 m"). Confere.
- Aderência em 8 estacas de 1,5 m: 6,2 tf/m², cerca de 8,8 psi, dentro da faixa de 7 a 15 psi citada no roteiro (faixa não conferida na fonte).

Física e sequência, julgadas por conhecimento técnico próprio: fundo que "ferve" por fluxo ascendente, inundar para igualar níveis, tremonha imersa, estacas antes da tampa, sondagem por golpes em 30 cm e hidratação do cimento estão corretos.

Ponte do Brooklyn (1870, três mortes, 24 m em Manhattan, Roebling doente, Emily, 1883) e a estatística de erosão nos EUA batem com o que conheço. **Não li as páginas**: a busca da primeira revisão devolveu só títulos e endereços, e não fiz nova busca.
- https://www.history.com/topics/landmarks/brooklyn-bridge
- https://www.history.com/articles/brooklyn-bridge-construction-deaths
- https://www.fhwa.dot.gov/federal-aidessentials/companionresources/111riskbasedscour.pdf

## Audiovisual

- Vi 226 quadros do arquivo novo: dois por cena nas 87 cenas, mais quatro por cena nas dez alteradas e doze nas transições duvidosas.
- Cena 16: o rótulo só aparece quando a chapa já está no lugar. Corrigido.
- Cenas 34 e 35: bolhas e grãos ficam dentro da água. Na 35 o nível baixa com a bomba, de acordo com a fala.
- Cena 53: a haste e a amostra somem até 283,3 s, antes de a ensecadeira chegar. Corrigido.
- Cena 79: as setas nas estacas descem até a rocha, como diz a fala.
- Números da tela iguais aos da fala nas demais cenas. Não achei piora em cena que não foi alterada.
- Medição própria: 1920 × 1080, 498,1 s, −16,1 LUFS, LRA 4,2 LU, pico −3,0 dBTP. Sem trecho preto, sem congelamento de 1,5 s ou mais e sem silêncio de 0,7 s ou mais abaixo de −45 dB.
- O texto do .vtt é idêntico ao do roteiro (1.438 palavras).
- A capa não mudou na pasta desde a primeira revisão (`b6497116…`). "CHÃO SECO NO RIO?!" é entregue na cena 59, com gente no fundo seco.

## Direitos

O roteiro não tem campo de imagem ou foto. O relatório lista `creditos_fotos` vazio. Nos quadros vistos só há desenho procedural; não vi foto, logotipo nem marca de terceiros. Não há como confirmar pela imagem qual voz foi usada; aceitei a informação recebida (Piper faber) sem verificar.

## Ressalvas (não impedem a publicação)

- Cena 51 (272,5 a 278,9 s): o rótulo "amostra da rocha" agora aponta para o cilindro certo, mas só fica legível por cerca de meio segundo (de 278,4 a 278,9 s). Ele entra a 5,2 s numa cena de 6,4 s. Adiantar para cerca de 3,5 s ou mantê-lo na cena 52.
- Cena 33 (171,3 a cerca de 173 s): por menos de dois segundos, enquanto o nível sobe, os grãos ainda aparecem acima da água. Depois ficam dentro dela até o fim da cena 35.
- Cena 10 (54,6 a 58,7 s): o ponteiro começa na água e só encosta na casca laranja por volta de 57 s, quando o monte cresce.
- Cenas 51 e 79: a caixa do rótulo surge vazia por um instante antes de o texto crescer (278,3 s e 439,6 s).
- Cena 34 (178,5 a 184,6 s): o título "PERDEU O PÉ" cobre a linha da água e parte das bolhas. Continua legível.
- Cenas 80 a 86: as pedras da direita aparecem apoiadas sobre um vão escuro, como se flutuassem na borda da cova.
- Cena 44 (cerca de 230 s): as 700 t ignoram o atrito da tampa com as chapas. A descrição agora diz isso; a fala continua sem dizer.
- Capa: as pessoas estão grandes demais para uma caixa de 11 m. É escala de capa, não de projeto.
- Cena 86 promete um próximo vídeo sobre túnel: só vale se ele for mesmo publicado.

## Conclusão

APROVADO para o MP4 `51b8cd95…`. As correções de fala melhoraram a precisão e nenhuma cena piorou. O que sobrou é detalhe de desenho e de tempo de rótulo. Os fatos históricos e a estatística de erosão seguem sem leitura direta da fonte.
