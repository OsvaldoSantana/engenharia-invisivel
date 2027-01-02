# Parecer: ei-021-quanto-pesa-uma-nuvem

- Revisor: auditoria-independente (agente Claude em contexto separado, que não viu a produção)
- Produtor: claude-gestor
- Data (UTC): 2027-01-02T03:08:57Z
- MP4 (sha256): `64bb1aa6b97547cb38afdcae0adfc1868d16bc8c5398ea7466df448ac5d55544`
- Roteiro (sha256): `efdf6f458117471dc6bc124cda85f1396d213b65345a0f83cc81dff5f752fc19`
- Relatório (sha256): `3f75147de236deb4564f71817636037411e99afe142f1757d70a6bfacb7ebe23`
- Artefato: estoque-54
- Execução: 53203134952
- Os três hashes foram recalculados por mim e conferem.

**Limitação declarada.** Revisor e produtor são da mesma família de modelo; erros correlacionados são possíveis. Esta não é uma auditoria humana. O áudio foi medido, não ouvido: não posso atestar pronúncia, entonação nem ruído.

## Fatos

Contas refeitas em Python:
- Volume: 1 km³ = 10⁹ m³ ("um bilhão"). Confere.
- Água: 0,5 g/m³ × 10⁹ m³ = 5 × 10⁸ g = 500 t. Confere.
- Elefantes: 500 ÷ 5 = 100. Contei os desenhados na cena 1, por fileira: 4 + 7 + 10 + 11 + 12 + 12 + 12 + 11 + 11 + 10 = 100.
- Gotas: 0,5 mL ÷ 0,05 mL = 10. Confere.
- Queda: pela lei de Stokes, gotinha de 20 µm de raio cai a cerca de 4,8 cm/s ("uns cinco"). Confere.
- Tempo: 100.000 cm ÷ 4,8 cm/s = 5,79 h ("quase seis horas"). O relógio da cena 12 para perto de 5h47. Confere.
- Ar: 1 kg/m³ × 10⁹ m³ = 1 milhão de toneladas, 2.000 vezes a água. A densidade de 1 kg/m³ é razoável para cerca de 2 km de altitude. Confere.
- Gota de chuva de 1 mm de raio com a água de gotículas de 10 µm: 10⁶. Confere com "mais ou menos um milhão".

Conceitos, julgados por conhecimento técnico próprio:
- Gotículas caem devagar e correntes ascendentes as sustentam; ao coalescer, ficam grandes e caem. Correto.
- "Muitas vezes, sobe a mais de um metro por segundo" é plausível para cúmulos e está formulado com cautela.
- A busca localizou as fontes abaixo, mas **não li o texto**. Um dos títulos devolvidos trata da afirmação de cerca de 500.000 kg, a mesma ordem da conta.
  - https://www.usgs.gov/water-science-school/science/how-much-does-a-cloud-weigh
  - https://www.globe.gov/explore-science/scientists-blog/archived-posts/sciblog/index.html_p=121.html

## Audiovisual

- Vi 40 quadros, dois por cena.
- Números da tela iguais aos da fala: 1 km, 1 m³, 0,5 g, 10 gotas, 1 bilhão de m³, 500 t, 5 t, 5 cm/s, mais de 1 m/s e 1 milhão de t.
- A cena 11 avisa "gotinha ampliada".
- As balanças pendem para o lado certo: empate na cena 8 e ar mais pesado nas cenas 15 e 16.
- Nenhum texto cortado nem legenda sobre rótulo.
- Medição própria: −17,2 LUFS, LRA 3,2 LU, pico −2,4 dBTP, sem silêncio de 0,7 s ou mais abaixo de −45 dB. Duração 86,65 s.
- O texto do .vtt é idêntico ao do roteiro (248 palavras).
- O relatório técnico registra zero trecho preto e zero congelamento. Não repeti essa medição.

## Direitos

O roteiro não tem campo de imagem ou foto. O relatório lista `creditos_fotos` vazio. Nos quadros vistos só há desenho procedural; não vi foto, logotipo nem marca de terceiros. Não há como confirmar pela imagem qual voz foi usada; aceitei a informação recebida (Piper faber) sem verificar.

## Ressalvas (não impedem a publicação)

- Cena 7 (27,2 s): uma balança não leria 500 t, porque o ar em volta sustenta o ar da nuvem. A nota do roteiro admite a brincadeira; a tela só diz "SÓ DE ÁGUA".
- Cena 1 (1,6 s): "uma fofinha dessas" vem antes de dizer que a nuvem do exemplo tem 1 km de lado. A hipótese aparece na cena 3.
- Cena 12: as seis horas supõem ar parado e gotinha que não evapora. A fala traz a primeira condição; a segunda está só na nota.
- Cena 11: a gotinha reinicia a queda várias vezes ao lado da régua, então a régua não serve para medir a velocidade.
- Cena 19 (84,1 s): o visor volta a "? ? ?" com o título "PESA, SIM". Mostrar 500 t seria mais claro.

## Conclusão

APROVADO. Todas as contas fecham, as hipóteses principais estão na fala e o desenho não contradiz os números. Não há risco para quem assiste.
