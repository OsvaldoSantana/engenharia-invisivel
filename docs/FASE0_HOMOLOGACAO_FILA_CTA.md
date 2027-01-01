# Fase 0 — homologação em lote, fila intercalada e CTA (27/12/2026)

Itens 0.4 (homologação) e experimentos E3 (CTA/loop) e E4 (fórmulas
intercaladas) do planejamento. Branch local `fase0/homologacao-fila-cta`, sem
push e sem publicação: entra por PR, como manda `docs/M4_PUBLICACAO.md`.

## Cadência (titular, 27/12/2026)

**Postar o próximo a cada 1.000 Views do anterior OU a cada 24 horas do vídeo
anterior, o que vier primeiro. Sem limite diário** — mínimo de 1/dia pelo
prazo de 24h, podendo ser vários/dia se bater 1.000 Views. Registrado em
`config/canal.json` no campo `cadencia`.

Consequência para o estoque: o consumo mínimo é 1/dia e pode acelerar. Os 8
homologados abaixo cobrem no máximo 8 dias de piso; a fila de 32 não postados
(já com o lote 3, EI-026..EI-035, mergeado no PR #96), 32 dias no piso. As
metas atuais de estoque (14 dias de roteiro, 7 MP4 prontos) ficam curtas para
essa cadência — recomendação: subir `mp4_prontos` para 14, decisão do titular.

Ressalva: `publicacao.por_dia: 1` continua governando só o agendador automático
do YouTube, que está desligado e com bloqueio. Ele **não** implementa a
cadência acima (não há gatilho por Views no pipeline). Se a cadência valer
também para o YouTube automático, é mudança de código própria, fora deste item.

## Homologação em lote (0.4)

`muse` entrou em `revisores_independentes` por autorização do titular em
27/12/2026, com nota em `config/canal.json`. Produtor é `claude-gestor`; quem
produziu não homologou. **Limitação declarada em cada parecer:** revisor e
produtor são do mesmo fornecedor de modelo — independência de processo, não
auditoria externa nem revisão humana.

Oito vídeos homologados (os 8 primeiros publicáveis da fila nova), pareceres em
`dados/pareceres/` e registro em `dados/homologacoes.json`. Revisão de verdade:
roteiro lido por completo (falas, telas, rodapés, frases sensíveis), contas
refeitas a partir das entradas, fontes conferidas contra as afirmações,
`roteiro_sha256` do arquivo igual ao do estoque e medições do QA técnico sobre
o MP4 exato. Ressalva audiovisual declarada nos pareceres: exceto o EI-006
(render local do mesmo roteiro conferido em quadros), não houve escuta nem
folha de quadros dos bytes exatos do artefato; a aprovação se apoia nas
medições do estoque (duração, LUFS, pico, preto, congelamento, decodificação).

| Vídeo | Fórmula | Duração | LUFS | Pico |
|---|---|---|---|---|
| ei-006-pilar-dentro-do-rio | F5 | 89,09 s | −16,0 | −2,3 dBTP |
| ei-025-predios-tortos-de-santos | F1 | 85,75 s | −16,2 | −2,4 dBTP |
| ei-007-tabua-deitada-ou-em-pe | F2 | 83,37 s | −15,9 | −2,4 dBTP |
| ei-022-descarga-ao-mesmo-tempo | F6 | 82,70 s | −15,9 | −2,8 dBTP |
| ei-008-tampa-de-bueiro-redonda | F3 | 81,11 s | −16,2 | −2,9 dBTP |
| ei-024-ponte-que-balancava | F4 | 84,13 s | −16,0 | −2,3 dBTP |
| ei-002-caixa-dagua-laje | F2 | 87,73 s | −16,1 | −2,3 dBTP |
| ei-009-lago-ou-piscina-na-barragem | F3 | 87,23 s | −15,9 | −2,3 dBTP |

Validação com o código do repo: `homologacao.motivos()` vazio para os 8;
`publicacao.candidatos()` devolve os 8, nesta ordem, como homologados da fila;
`estoque.situacao()` mantém 22 prontos e lista só EI-005/EI-021 para
renderizar (os reprovados por pico de áudio, item 0.6).

Não homologados aqui: EI-001/EI-003/EI-014 (já postados no Instagram; a
homologação preparada do EI-001 fora do repo, se for para o YouTube, entra por
PR próprio), EI-005/EI-021 (QA técnico reprovado — `motivos()` reprovaria) e o
restante da fila (homologar em lote seguinte, antes de a cadência alcançá-lo).

## Fila intercalada (E4)

Antes: dos próximos 12 não postados, 8 eram F3 e nenhum era F1/F4/F6 (fila
total: F3 15/25). Depois, mantendo o EI-006 como próximo (já preparado e
revisado) e os já postados no fim da fila:

| # | Vídeo | Fórmula |
|---|---|---|
| 1 | ei-006-pilar-dentro-do-rio | F5 montagem |
| 2 | ei-025-predios-tortos-de-santos | F1 notícia/caso real |
| 3 | ei-007-tabua-deitada-ou-em-pe | F2 isso aguenta? |
| 4 | ei-022-descarga-ao-mesmo-tempo | F6 e se… absurdo |
| 5 | ei-008-tampa-de-bueiro-redonda | F3 mistério cotidiano |
| 6 | ei-024-ponte-que-balancava | F4 história/reviravolta |
| 7 | ei-002-caixa-dagua-laje | F2 isso aguenta? |
| 8 | ei-009-lago-ou-piscina-na-barragem | F3 mistério cotidiano |
| 9 | ei-021-quanto-pesa-uma-nuvem | F6 e se… absurdo (CTA novo; após correção do pico) |
| 10 | ei-027-torre-de-pisa | F4 história/reviravolta (lote 3, CTA novo) |
| 11 | ei-004-pilar-redondo-ou-quadrado | F2 isso aguenta? |
| 12 | ei-026-guindaste-cresce-sozinho | F5 montagem (lote 3, CTA novo) |
| 13 | ei-015-predio-alto-balanca | F3 mistério cotidiano |
| 14 | ei-028-todo-mundo-pula | F6 e se… absurdo (lote 3, CTA novo) |
| 15 | ei-010-macaneta-longe-da-dobradica | F3 mistério cotidiano |
| 16 | ei-032-ponte-de-pedra-sem-cola | F5 montagem (lote 3, CTA novo) |

Contagem nos 12 primeiros: F2 3, F3/F4/F5/F6 2 cada, F1 1 — nenhuma fórmula
repete em posts vizinhos. Os 8 primeiros são os homologados (prontos para
postar); o lote 3 entra a partir da posição 10 porque ainda não tem MP4 no
estoque: precisa renderizar, passar no QA e ser homologado antes de postar
(se não estiver pronto, a fila pula para o próximo homologado, sem travar a
cadência). Depois dos 16: EI-005 (F3, CTA novo), EI-029, EI-011, EI-030,
EI-016, EI-031, EI-012, EI-033, EI-019, EI-034, EI-017, EI-035, EI-020, EI-013,
EI-018, EI-023 (todos F3, ordenados por variedade de tema) e, no fim, os já
postados EI-001, EI-003 e EI-014. A reordenação em si é só
`config/canal.json`: não muda hash de roteiro nem versão de estoque.

Leitura do E4: registrar fórmula, duração e CTA de cada post; comparar
share+save/1.000 e follows/1.000 por fórmula; nenhuma conclusão com menos de
3 posts por fórmula (F1 só terá 1 nesta leva).

## CTA novo (E3): decisão e trade-off

CTA proposto: follow de série no meio, após o primeiro payoff ("Segue o
Engenharia Invisível pra ver o próximo raio-x."), final em loop ecoando a
abertura no lugar do "Agora me conta?" e pergunta binária no comentário
fixado, junto da fonte.

**Não aplicado nos 20 vídeos aprovados no estoque.** Números do custo de
aplicar agora: 21 dos 22 não postados do estoque antigo terminam em "Agora me conta?" (só o
EI-007 difere); editar a fala muda o `roteiro_sha256` e a versão de estoque de
cada um — 20 hashes de MP4 aprovado quebram, os prontos caem de 22 para 2
(só os já postados EI-001/EI-014), as 8 homologações acima nascem inválidas e
o EI-006 já preparado para postar teria de ser refeito (MP4, capa, metadados).
O re-render em si é barato — soma de 1.308 s ≈ 22 min pelos
`segundos_de_render` do estoque (média 65 s/vídeo) — mas exige nova rodada de
render no Actions, novo QA, nova homologação dos 8 e novo artefato, atrasando
justo o destrave da Fase 0, em troca de um efeito ainda hipotético (o estudo
citado mede views, não seguidores, e é correlacional). Com a cadência sem
teto, estoque pronto e homologado vale mais que CTA não testado.

**Aplicado onde o custo marginal é zero:** EI-005 e EI-021, reprovados por pico
de áudio, já precisam de re-render (item 0.6). Neles o CTA novo entrou de
verdade: follow após o payoff (EI-005 cena 10, EI-021 cena 8), final em loop
("E é por isso que a ponte tem um rasgo no asfalto." / "E é por isso que nuvem
fofinha também pesa.") e campo novo `comentario_fixado` com a pergunta binária
e a fonte. Duração estimada sobe ~3–4 s em cada um, dentro do formato. Depois
da correção do pico e do re-render, os dois precisam de homologação própria
antes de postar (posições 9 e 13 da fila; se não estiverem prontos, a fila
pula para o próximo homologado).

**Pergunta binária fixada já vale para todos**, sem re-render: é ato de
postagem, não de render. Tabela pronta para colar ao postar (o pipeline ainda
não posta comentário fixado — é manual, e o campo `comentario_fixado` do
roteiro é só o registro do texto):

| Vídeo | Comentário fixado (binário + fonte) |
|---|---|
| ei-006 | Você trabalharia lá dentro: sim ou não? Fonte: Caltrans Foundation Manual cap. 12; DNIT 121/2009-ES. |
| ei-025 | Você já viu um prédio torto de perto: sim ou não? Fonte: Prefeitura de Santos; Revista Geotecnia. |
| ei-007 | Tábua deitada ou em pé: qual você chutava? Fonte: flexão de viga biapoiada; módulo da NBR 7190. |
| ei-022 | Um vaso por casa ainda passa das Cataratas: você acreditou, sim ou não? Fonte: IBGE; ICMBio. |
| ei-008 | Na sua rua, a tampa é redonda ou quadrada? Fonte: largura constante (Science News; MIT 18.095). |
| ei-024 | Você já sentiu uma ponte balançar: sim ou não? Fonte: Battista e Pfeil (ICE, 2010); Revista do Clube Naval. |
| ei-002 | Alguém calculou o lugar da sua caixa: sim ou não? Fonte: manual técnico Fortlev; água = 1 kg/L. |
| ei-009 | Você tinha apostado no lago gigante: sim ou não? Fonte: OpenStax University Physics cap. 14; USGS. |
| ei-021 | (no roteiro, campo `comentario_fixado`) |
| ei-004 | O pilar da sua casa é redondo ou quadrado? Fonte: Euler (flambagem); TxDOT Hydraulic Design Manual. |
| ei-015 | Você moraria no último andar: sim ou não? Fonte: ASCE 7, Apêndice C; Guinness (Taipei 101). |
| ei-010 | Você já empurrou uma porta do lado errado: sim ou não? Fonte: NASA Glenn (torque = força × distância). |

**Patch pronto para os aprovados**, se o titular decidir pagar o re-render em
lote (aplicar a frase de follow ao fim da fala da cena indicada e trocar a
fala final pela de loop; depois re-render, QA e nova homologação):

| Vídeo | Follow após a cena | Fala final em loop |
|---|---|---|
| ei-006 | 13 (5 tf/m² no fundo) | E é assim que fazem um pilar de ponte dentro do rio. |
| ei-025 | 14 (mais de dois metros no topo) | E é por isso que os prédios de Santos são tortos. |
| ei-007 | 6 (nove vezes menos) | E é por isso que viga costuma ser mais alta que larga. |
| ei-022 | 8 (mais que o triplo das Cataratas) | E é por isso que não dá pra o Brasil inteiro dar descarga junto. |
| ei-008 | 12 (não tem jeito de passar) | E é por isso que a tampa do bueiro é redonda. |
| ei-024 | 15 (120 toneladas) | E é por isso que tem peso com mola dentro desta ponte. |
| ei-002 | 4 (mais que treze pessoas) | E é assim que mil litros viram mais de uma tonelada na laje. |
| ei-009 | 10 (empurrão é o mesmo) | E é por isso que quem manda na barragem é a fundura. |
| ei-004 | 14 (ponto pro redondo) | Então, pilar redondo ou quadrado: quem escolhe é o projeto. |
| ei-015 | 14 (660 toneladas de aço) | E é por isso que prédio alto balança de propósito. |
| ei-010 | 7 (dez quilos, cinco vezes mais) | E é por isso que a maçaneta fica longe da dobradiça. |

**Aplicado também em todo o lote 3 (EI-026..EI-035)**, que ainda não tem MP4
no estoque — nenhum hash para quebrar. Follow após o payoff de cada um
(EI-026 cena 11, EI-027 cena 15, EI-028 cena 8, EI-029 cena 9, EI-030 cena 8,
EI-031 cena 10, EI-032 cena 11, EI-033 cena 8, EI-034 cena 14, EI-035 cena 9),
final em loop e `comentario_fixado` binário com fonte em todos. Assim a leva
com CTA novo é de 12 posts (EI-005, EI-021 e o lote 3), contra a base dos
aprovados antigos — registrar CTA no registro de cada post, porque fórmula e
CTA variam juntos e a leitura precisa separar os dois. Para roteiros futuros,
o CTA novo já nasce no roteiro. Leitura do E3: follows/1.000 views como
métrica principal, comentários como secundária.

## Pendências do titular

1. Merge deste PR. (Escrita no GitHub destravada em 27/12/2026; lote 3 já
   mergeado no PR #96 e incorporado aqui.)
2. Publicação automática segue desligada com bloqueio; ligar é decisão e PR
   próprios (QA do envio, credencial conferida). Idem decidir se a cadência
   1.000 Views/24h vale para o YouTube automático — hoje o pipeline não a
   implementa (`por_dia: 1` é só o agendador desligado).
3. Escuta e folha de quadros dos MP4 exatos homologados (ressalva dos
   pareceres) e backup dos MP4 homologados fora do artefato (item 0.7, vence
   em 90 dias; validade de homologação é 80).
4. Correção do pico de EI-005/EI-021 (item 0.6): re-render já com CTA novo,
   depois homologação dos dois.
5. Renderizar o lote 3 (estoque), QA e homologação em lote seguinte — ele
   entra na fila a partir da posição 10 — e homologar o restante antes de a
   cadência alcançá-lo (no piso de 1/dia, os 8 cobrem até ~8 dias). Decidir a
   meta de estoque (`mp4_prontos`) para a cadência sem teto.
6. Comentário fixado é manual na postagem; automatizar é código novo.
