# Fase 3, item 1 — Radar F1 de notícias

Fórmula F1 = "a engenharia por trás da notícia" (`docs/ESTRATEGIA_CONTEUDO.md`).
O radar encontra casos reais recentes (ponte que cedeu, prédio interditado,
cobertura arrancada, muro que desabou), pontua cada um e grava a pauta datada
em `dados/pauta_f1.md` + `dados/pauta_f1.json`. Ele **não produz roteiro nem
publica nada**: entrega pauta para decisão.

## Como rodar

```bash
PYTHONPATH=src python -m ei.producao.radar_f1            # janela padrão: 21 dias
PYTHONPATH=src python -m ei.producao.radar_f1 --dias 7   # só a última semana
```

Código de saída 2 = nenhum feed respondeu (rede bloqueada); o erro de cada
feed fica registrado na própria pauta. O histórico de pautas é o histórico do
Git do arquivo — cada varredura committada é um retrato datado.

## Fontes: só RSS público, sem scraping

O radar lê **somente feeds RSS/Atom públicos**, feitos para leitura
automatizada por leitores de RSS. Não baixa a página do artigo, não usa login,
não contorna paywall nem robots, e faz uma requisição por feed, com
User-Agent identificado (`EngenhariaInvisivel-RadarF1/1.0`). O que entra na
pauta é o que o feed publica: título, resumo, link e data.

| Fonte | Tipo | Peso |
|---|---|---|
| Agência Brasil — últimas notícias | agência oficial | 20 |
| G1 Brasil / G1 geral, CNN Brasil, BBC News Brasil, Metrópoles, Folha (em cima da hora) | veículo nacional | 16 |
| Poder360, UOL Notícias | veículo nacional | 14 |
| Google Notícias (3 buscas temáticas, `when:21d`) | agregador — link é redirect, fonte original extraída do título | 10 |

As buscas do Google Notícias seguem o desenho já aprovado na estratégia
("monitor de RSS de notícias (Google Notícias, grátis)"). Termos das buscas e
do filtro: evento forte (`desabou`, `cedeu`, `rompeu`, `desmoronou`,
`colapsou`, `tombou`, `arrancada`, `deslizamento`…) ou médio (`interditado`,
`rachadura`, `trinca`, `evacuado`…) **combinado** com estrutura (`ponte`,
`viaduto`, `barragem`, `muro`, `prédio`, `cobertura`, `marquise`, `passarela`,
`laje`, `encosta`, `caixa d'água`…). Evento sem estrutura é descartado — é o
que filtra metáfora ("time desabou", "bolsa desabou").

### Intake manual

Caso achado fora dos feeds (busca, indicação) entra em
`dados/pauta_f1_manuais.json` e é pontuado pela **mesma régua**, com
`origem: manual` rotulada na pauta — manual nunca se disfarça de achado de
feed. Peso sugerido: 14 veículo nacional com link direto, 12 republicação de
veículo nacional, 10 veículo regional. Resumo manual é factual, sem nome de
vítima.

## Pontuação (0–100)

| Critério | Máx | Como |
|---|---|---|
| Caso real | 30 | evento forte 18 (médio 10) + estrutura nomeada 12 |
| Conta na tela | 25 | fenômeno no catálogo de contas 25; estrutura genérica 12 |
| Fonte citável | 20 | peso da fonte (−4 se o feed não traz data) |
| Atualidade | 15 | ≤2 dias 15 · ≤7 dias 11 · ≤14 dias 7 · resto da janela 3 |
| Risco editorial | −35 | vítimas −20 · culpa −12 · impacto humano −5 · investigação em curso −3 |

Catálogo de contas (o raio-x calculado do caso): cobertura/telhado →
sucção do vento `q = 0,613·V²` (NBR 6123) vs peso próprio; caixa d'água →
massa da água (1 m³ = 1 t) e momento de tombamento; barragem → `p = ρ·g·h`;
muro → empuxo de terra saturada e drenagem; encosta → fator de segurança e
poropressão; ponte/viaduto → arrasto da correnteza e erosão da fundação;
marquise → `M = q·L²/2`; laje/piso → carga distribuída vs capacidade
(NBR 6120); adutora → pressão e golpe de aríete; prédio/rachadura → recalque
diferencial.

## Regra editorial (sensível)

Caso com **vítimas** (morte, ferido, desaparecido) ou **atribuição de culpa**
(negligência, indiciado, condenado por…) é marcado **sensível**, sai do
ranking principal e vai para a seção própria da pauta. Caso sensível exige
**homologação e aprovação do titular** antes de qualquer roteiro — o radar
nunca produz roteiro de caso sensível. Negação é respeitada: "não houve
vítimas" e "ninguém ficou ferido" não marcam sensível. Desalojados/famílias
fora de casa e investigação em curso marcam **atenção** (penalidade menor;
no vídeo, "o que se sabe até agora" uma única vez, conforme a estratégia).
A heurística é por palavra no título+resumo do feed: ela erra para o lado
conservador e a leitura humana da pauta continua obrigatória antes de produzir.

## Primeira varredura — 27/12/2026 (limitações reais)

Rodada da VM do Muse em 27/12/2026: **4 de 12 feeds responderam** (CNN
Brasil, BBC News Brasil, Metrópoles, Poder360). Agência Brasil, G1, Folha e
UOL foram barrados pelo proxy de saída da VM (`Tunnel connection failed: 403
Forbidden` — bloqueio da rede local, não do site) e o Google Notícias
respondeu `503` às três buscas. Os feeds gerais que responderam só trazem as
últimas horas (10–60 itens, todos de 27/12, domingo pós-Natal) e nenhum caso
estrutural estava neles: **zero candidatos vindos de feed nesta rodada**.

Consequências práticas:

1. **Feed geral tem memória curta.** Caso de 19–20/12 já saiu do feed em
   27/12. O radar só funciona como rotina frequente (diária); varredura
   esporádica perde o caso. As buscas temáticas do Google Notícias cobrem
   21 dias e são a rede de segurança — quando responderem.
2. **Onde rodar:** num runner sem o proxy da VM (GitHub Actions), Agência
   Brasil/G1/Folha/UOL tendem a responder; o Google Notícias pode continuar
   dando 503 para IP de datacenter. Ligar agendamento (cron no Actions
   gravando a pauta) é decisão do titular — este PR não liga automação nova.
3. A pauta de 27/12/2026 foi completada por **intake manual via busca**
   (6 casos de dez/2026, origem rotulada, links verificáveis), pontuados
   pela mesma régua. Vários links são republicações de g1/CNN porque o link
   direto do veículo não apareceu na busca — antes de produzir um caso,
   trocar pelo link direto da fonte original.

## Testes

`tests/test_radar_f1.py` (fixtures, sem rede): parse RSS/Atom e datas
RFC 822/ISO, fonte original do agregador, filtro anti-metáfora, janela e
decaimento de atualidade, conta por fenômeno, sensível por vítimas/culpa com
negação respeitada, dedup mantendo a fonte mais pesada, feed que falha
registrado sem derrubar a varredura e render da pauta.
