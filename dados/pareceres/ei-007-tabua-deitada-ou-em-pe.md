# Parecer de homologação — ei-007-tabua-deitada-ou-em-pe

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: claude-gestor (sem auto-homologação)
- Data da revisão: 2026-12-27T16:21:03Z
- Fórmula: F2 · Título: Tábua deitada ou em pé: qual dobra menos? 🪵
- MP4 homologado (sha256): 325b32230ec98a0a6567a84a699b255fb05f5f2f5fd5e8b4008c091410167738
- Roteiro (sha256): 399f57225e1e340726a899668a50482451a7d2329f5e6282d761649c852e47b7 — conferido: o arquivo em `roteiros/ei-007-tabua-deitada-ou-em-pe.json` tem este hash
- Relatório do render (sha256): 87a2b1ab35678d2a722716d6ed949a394114d7fcd40d2d05f09357423df1f6dc
- Origem do MP4: artefato estoque-12, execução 52034796541, renderizado em 2026-12-27T01:12:04Z (validade de 80 dias do artefato)
- QA técnico do estoque: aprovado, sem reprovas

Limitação declarada: revisor (muse) e produtor (claude-gestor) são do mesmo
fornecedor de modelo. Esta revisão é independente do produtor no processo —
quem produziu não homologou — mas não é auditoria externa de outro fornecedor
nem revisão humana. O código confere existência e hash deste parecer; a autoria
se confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Conta refeita do zero (viga biapoiada, carga no meio, δ = P·L³/(48·E·I)): P = 80 × 9,80665 N, L = 3 m, E = 10 GPa. Deitada (b=15 cm, h=5 cm): flecha 2,82 cm — fala "quase três centímetros", tela 2,8 cm. Em pé (b=5 cm, h=15 cm): 3,14 mm — fala/tela 3 mm. Razão de rigidez (15/5)² = 9× e de módulo resistente 15/5 = 3×, como dito nas cenas 6, 13 e 14; a frase sensível "resiste ao triplo" está condicionada a "no modelo ideal" na própria fala. Hipóteses ditas no vídeo: simulação com rodapé "não teste com peso de verdade" (cena 3), "MODELO IDEAL / sem o peso da tábua · desenho sem escala" (cenas 4–5), tombamento da tábua em pé solta (cena 15) e validade só travada dos lados, sem nó nem rachadura (cena 16). Descrição veda dimensionar obra e subir em tábua. Fontes: Euler-Bernoulli, NBR 7190 (ordem de grandeza do E), geometria do retângulo, cisalhamento na alma da viga em I.

## Audiovisual — aprovado

Medições do estoque sobre o MP4 exato acima: duração 83.37 s (formato
60–150 s), LUFS integrado -15.9, pico -2.4 dBTP,
trechos pretos 0, congelamentos 0,
decodificou inteiro: sim. Roteiro com
21 cenas lido por completo (falas, textos de tela e rodapés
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
