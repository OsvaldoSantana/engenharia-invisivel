# Parecer de homologação — ei-011-torneira-pingando

- Revisor: muse, agente distinto do produtor (homologação independente
  pedida em 30/12/2026; autorizado pelo titular em 27/12/2026, Fase 0
  item 0.4). Este revisor não produziu o render.
- Produtor: render local na direção prova-rigor adotada por Osvaldo em
  30/12/2026, código em `src/ei/producao/rigor_011.py` +
  `scripts/render_rigor_011.py` (branch rigor/ei-011), pacote preparado
  em 1/jan/2027.
- Data da revisão: 2027-01-01T23:13:02Z
- Fórmula: F3 · Título: Quanta água uma torneira pingando joga fora? 🚰
- MP4 homologado (sha256): 3a6ebf2ff0ea7c33a247a18ea7d4359d2fd49734993a5c51c3067fc51d3cf53c
- Roteiro (sha256): 07f3bdb957432c82bf0982088295b42b477135585c0a9bbc9e5720c1025e4250 — conferido com roteiros/ei-011-torneira-pingando.json na main
- Relatório do render (sha256): febbfa1bd53c2bee871d86662f4fdb76ea04c551b504c27ca0d9c7283f1162e6
- QA técnico do render: aprovado nos 16 itens, sem reprovas (conferido
  item a item no relatório; problemas_de_conta vazio)

Limitação declarada: revisor e produtor são agentes do mesmo
fornecedor/família de modelo (Muse), embora agentes distintos e este
revisor não tenha produzido o render — erros e vieses correlacionados
são possíveis. Não é auditoria externa nem revisão humana.

## Fatos — aprovado

Contas refeitas pelo revisor: gota de 0,25 mL (estimativa do USGS,
1 L = 4.000 gotas) a 1 gota/s = 86.400 gotas/dia; 0,25 mL × 86.400 =
21.600 mL = 21,6 L/dia (mais que 2 baldes de 10 L, sobra 1,6 L);
21,6 × 365 = 7.884 L/ano, quase 8 caixas de 1.000 L; metade do ritmo =
3.942 L/ano ≈ 4.000 L. Ressalvas na fala e na legenda: tamanho da gota
e ritmo variam por torneira e o total muda junto; vedação gasta é causa
comum do pingo, não a única; desenho esquemático, sem escala.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 76,96 s, LUFS integrado -16,1, pico
-2,8 dBTP, trechos pretos 0, congelamentos 0, decodificou inteiro.
Folha de quadros (20 cenas) e capa-cartaz conferidas visualmente:
torneira de pia cromada reconhecível sem etiqueta (corpo, bica em arco,
arejador, volante de cruzeta, pia com cuba e ralo, parede de
azulejos), gota se formando/caindo, raio-x da vedação gasta, baldes e
caixas de 1.000 L acumulando a quantidade, Capitão Prancheta Viva com
reação desenhada e assinatura completa. Payoff parcial cedo: spoiler
"caixa-d'água" na cena 2 (~2,6 s), número 0,25 mL na cena 4.
Ressalva: não ouvi o áudio dos bytes exatos; a aprovação se apoia no
QA técnico e na linha do tempo do relatório.

## Direitos — aprovado

Desenho procedural próprio, voz sintética declarada, nenhuma foto ou
imagem de terceiros (creditos_fotos vazio no relatório). Declaração de
animação em código com voz sintética na legenda.

## Conclusão

Homologado para publicação, nas ressalvas acima. Nada foi publicado
por esta revisão; fila intercalada intocada. Revogar com
`"revogada": true` em `dados/homologacoes.json` se qualquer hash mudar.
