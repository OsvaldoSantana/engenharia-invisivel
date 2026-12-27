# Parecer de homologação — ei-024-ponte-que-balancava

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: claude-gestor (sem auto-homologação)
- Data da revisão: 2026-12-27T16:21:03Z
- Fórmula: F4 · Título: Por que tem peso com mola dentro desta ponte? 🌉
- MP4 homologado (sha256): d33a509a46462c96f74b1959876d55a5991baaad47805d1552e6d68992eefa39
- Roteiro (sha256): eb8c5b4457e47c3569c6ce920a42b43890417123c770d6c066cbf5f7b0f78921 — conferido: o arquivo em `roteiros/ei-024-ponte-que-balancava.json` tem este hash
- Relatório do render (sha256): b7363fe9b93274e7e704925aba56280fee629676b96db1024efdee521bbbe022
- Origem do MP4: artefato estoque-14, execução 52124013864, renderizado em 2026-12-27T14:52:24Z (validade de 80 dias do artefato)
- QA técnico do estoque: aprovado, sem reprovas

Limitação declarada: revisor (muse) e produtor (claude-gestor) são do mesmo
fornecedor de modelo. Esta revisão é independente do produtor no processo —
quem produziu não homologou — mas não é auditoria externa de outro fornecedor
nem revisão humana. O código confere existência e hash deste parecer; a autoria
se confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Caso real (Ponte Rio-Niterói) sem vítima e sem culpa: oscilação por desprendimento de vórtices e atenuadores dinâmicos sincronizados, com fontes com URL (Mecánica Computacional/AMCA; Revista do Clube Naval/Marinha; Informes de la Construcción/CSIC; Battista e Pfeil, ICE 2010). Contas refeitas: período = 1/0,32 Hz = 3,125 s (fala "um vaivém a cada uns três segundos"); 120 t / 3.420 t = 3,51%, equivalente a 2,81 kg numa pessoa de 80 kg (fala "como três quilos", tela 3 kg — arredondamento declarado pelo "como"). Divergência de fonte tratada no vídeo: 120 t é a maior conta e a fala diz "pela maior conta que achamos" (a outra fonte dá 32 × 2 t = 64 t); a nota registra que 3.420 t é a viga central içada, não o vão todo, então a razão é estimativa por cima. Vão de 300 m, amplitude perto de 0,5 m sem carros, vento de 55–60 km/h, 32 caixas instaladas em 2004 (COPPE/UFRJ) e fechamento antes a 50 km/h e hoje "em geral, só perto de oitenta" batem com as fontes. Atraso de cerca de um quarto de ciclo descrito sem prometer eliminação do balanço ("freio no balanço").

## Audiovisual — aprovado

Medições do estoque sobre o MP4 exato acima: duração 84.13 s (formato
60–150 s), LUFS integrado -16.0, pico -2.3 dBTP,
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
