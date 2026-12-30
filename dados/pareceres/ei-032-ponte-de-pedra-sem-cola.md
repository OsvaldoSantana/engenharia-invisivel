# Parecer de homologação — ei-032-ponte-de-pedra-sem-cola

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: render local prova-rigor desta rodada (30/12/2026), código
  em `engenharia-invisivel-post/ei-032-src/render_ei032.py` sobre a base
  `ei.producao.rigor` do repo, voz/mix/QA da montagem
- Data da revisão: 2026-12-30T20:45:19Z
- Fórmula: F5 · Título: Ponte de pedra SEM COLA: por que não cai? 🪨
- MP4 homologado (sha256): 0f3a29049de04f2f5092a8c7810b692e23a4cccd5973ccdd402c77a7e2574112
- Roteiro (sha256): 41f4fff8ff790ceffef1d1486c22298f272d149cf3486fe038584a4d4a3e8d59 — conferido com roteiros/ei-032-ponte-de-pedra-sem-cola.json (fala e visual do MP4 são os deste roteiro)
- Relatório do render local (sha256): 7f0e490da1f75cedda2de4746161f0e4d74b80e580fd8b5adfb05b9f911dc1e9
- QA técnico do render local: aprovado nos 16 itens, sem reprovas

Limitação declarada: produtor e revisor são do mesmo fornecedor de
modelo e, nesta rodada, o mesmo agente produziu o render e fez esta
verificação (preparo do próximo da fila intercalada, piso de publicação
às 20h29 BRT de 30/12/2026). Não é auditoria externa nem revisão
humana; uma segunda homologação por agente distinto antes de publicar
continua bem-vinda e, se feita, substitui este parecer.

## Fatos — aprovado

Contas refeitas: palito de 1 cm × 1 cm × 28,1 m a 2.560 kg/m³ pesa
28,1 × 0,0001 × 2.560 = 7,19 kg, dito "uns sete quilos"; tensão na base
γ·h = 2.560 × 28,1 = 71.936 kg/m² = 7,19 kgf/cm² (ordem de grandeza,
declarada na legenda); 131 MPa = 1.335,8 kgf/cm², dito "acima de mil e
trezentos"; folga sobre os 8 kgf/cm² do estudo ≈ 167×; idade
2026 − 112 = 1.914 anos, dito "quase dois mil anos". Fontes no
roteiro: Turismo de Segovia (posterior a 112 d.C., 28,10 m, blocos de
granito sem argamassa) e Junta de Castilla y León (167 arcos no
folheto, 166 no portal — a fala diz "mais de cento e sessenta", que
cobre a divergência; vão de 4,50 m); Fernández Casado, Informes de la
Construcción 201 (CSIC, 1968): compressão nos pilares ≤ 8 kg/cm² na
condição mais desfavorável de vento e arcos reconstruídos no século XV
e em 1868, dito "alguns já foram refeitos"; ASTM C615 (densidade
mínima 2.560 kg/m³ e resistência mínima à compressão de 131 MPa);
Petroski e English Heritage (cimbre de madeira, pedra-chave por
último); MIT OCW 4.448 (alvenaria trabalha comprimida). Ressalvas na
legenda: o palito é ordem de grandeza (vãos, pilares que alargam na
base e vento ficam fora); os 1.300 são mínimo de norma para granito de
revestimento, não ensaio da pedra de Segóvia, granito alterado resiste
menos e parede de blocos resiste menos que o bloco; "sem cola" vale
para os blocos de granito, o canal do topo tem concreto de cal por
dentro; nas pontas da arcada quem segura o empuxo é o terreno ou um
pilar robusto; desenho sem escala. A pedra-chave é apresentada como a
última, não a mais forte.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 86,6 s, LUFS integrado -16,4, pico
-3,1 dBTP, trechos pretos 0, congelamentos 0, decodificou inteiro,
legenda completa e em ordem. Folha de quadros das 20 cenas e capa
(1,5 s) extraídas do MP4 exato e conferidas visualmente: direção
prova-rigor aplicada — aqueduto reconhecível pela geometria (dois
andares de arcos alinhados, aduelas em cunha com pedra-chave, fiadas
de granito desencontradas, canal de água no topo), arco isolado com
fluxo de aperto, cimbre de madeira, balança e barras 8 × 1.300,
fundo claro quente, cena numerada com palavra gigante, placas, faixa
tinta com grade/Capitão Prancheta Viva/carimbo e legenda legível na
placa tinta. Payoff numérico (8 × 1.300) na cena 12, veredito
"O PESO É A COLA" na cena 19. Ressalvas: na cena 6 a etiqueta
"estreita embaixo" encosta na borda do arco, sem perder leitura; não
ouvi o áudio dos bytes exatos, a aprovação se apoia no QA técnico e na
linha do tempo do relatório.

## Direitos — aprovado

Desenho procedural próprio, voz Piper (dataset CC0, repo MIT), fonte
Inter (OFL), som sintetizado por código próprio. Nenhuma foto ou
imagem de terceiros. Declaração de animação em código com voz
sintética na legenda.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com
`"revogada": true` em `dados/homologacoes.json` se qualquer hash mudar.
