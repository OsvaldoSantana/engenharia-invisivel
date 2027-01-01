# Parecer de homologação — ei-055-escada-rolante

- Revisor: muse, agente distinto do produtor (homologação independente
  pedida em 30/12/2026; autorizado pelo titular em 27/12/2026, Fase 0
  item 0.4). Este revisor não produziu o render.
- Produtor: re-render na direção prova-rigor adotada por Osvaldo em
  30/12/2026 14h08 BRT, código no PR #138 (branch rigor/ei-054-057),
  com a correção da margem de texto (teto de 880 px na palavra gigante
  do cabeçalho em `rigor.cabecalho`, mesmo do EI-050) que substituiu o
  MP4 anterior reprovado no QA de margem.
- Data da revisão: 2026-12-30T19:42:46Z
- Fórmula: F5 · Título: Como o degrau da escada rolante some? 🛗
- MP4 homologado (sha256): 22fcd555b95390c6145bb762cd62ab3deb9d2a7fd036a3da1ad0aecf13bd9660
- Roteiro (sha256): 9825c1d5bceb3836169cc71a5d37dec9faf6e24dd88a109d908bb581ee00ab95 — conferido com roteiros/ei-055-escada-rolante.json na main (inclui a declaração direcao_arte do PR #136)
- Relatório do render (sha256): a56625ebfca1907b4cc520c4ce0e4e730b690063b14edc203f327988514dabd7
- QA técnico do render: aprovado nos 16 itens, sem reprovas (conferido
  item a item no relatório; problemas_de_conta e problemas_de_legenda
  vazios). QA de margem de texto refeito pelo revisor na árvore
  candidata (main + código do PR #138 corrigido):
  `test_nenhum_texto_sai_da_margem_em_nenhum_instante` verde, sem
  achados; tests/test_planos e tests/test_direcao_arte verdes.

Limitação declarada: revisor e produtor são agentes do mesmo
fornecedor/família de modelo (Muse), embora agentes distintos e este
revisor não tenha produzido o render — erros e vieses correlacionados
são possíveis. Não é auditoria externa nem revisão humana.

## Fatos — aprovado

Contas refeitas pelo revisor: passo de 0,40 m ÷ velocidade típica de
0,5 m/s = 0,8 s entre degraus no pente; 60 ÷ 0,8 = 75 degraus/min.
Mecanismo correto: degraus presos a uma corrente fechada, rodinhas
guiadas por duas trilhas que mandam na postura, achatam perto do
patamar, deslizam sob o pente e retornam por baixo, de cabeça pra
baixo, escondidos na estrutura; corrimão sincronizado. Ressalvas na
fala, na placa e na legenda: desenho esquemático, velocidade e passo
variam por modelo e fabricante.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 75,32 s, LUFS integrado -16,0, pico
-3,2 dBTP, trechos pretos 0, congelamentos 0, decodificou inteiro.
Folha de quadros das 19 cenas, capa e frame de 1 s extraído pelo
revisor do MP4 exato conferidos visualmente. Escada rolante
reconhecível sem etiqueta no frame de 1 s: degraus ranhurados em
diagonal com demarcação, balaustrada de vidro, corrimão em laço e
pente na extremidade; corrente fechada, trilhas e retorno desenhados
nas cenas de raio-x. Folha: palavra gigante dentro da margem, cena
numerada, placas de conta (40 cm ÷ 0,5 m/s = 0,8 s; 75 degraus/min),
fundo claro quente e assinatura completa (faixa tinta/grade/Capitão
Prancheta Viva/carimbo "a conta aparece"/@). Ressalva menor: algumas
etiquetas didáticas pequenas ficam parcialmente sobrepostas ao
desenho; o objeto se reconhece sem elas. Ressalva: não ouvi o áudio
dos bytes exatos; a aprovação se apoia no QA técnico e na linha do
tempo do relatório.

## Direitos — aprovado

Desenho procedural próprio, voz Piper (dataset CC0, repo MIT), fonte
Inter (OFL), som sintetizado por código próprio. Nenhuma foto ou
imagem de terceiros. Declaração de animação em código com voz
sintética na legenda.

## Conclusão

Homologado para publicação, nas ressalvas acima. Nada foi publicado
por esta revisão; fila intercalada intocada. Revogar com
`"revogada": true` em `dados/homologacoes.json` se qualquer hash mudar.
