# Fase 1 — Medir (implementação)

Cadência vigente, decidida pelo titular em 27/12/2026: **1 vídeo a cada 1.000 Views ou a cada
3 horas do vídeo anterior, com piso de 3 h, sem limite diário** (ritmo mantido pelo titular em 01/01/2027). Nada aqui publica em rede social.

## 1. Coleta de Insights do Instagram

Comando (onde o conector do Instagram existe — máquina do operador/Muse, não o GitHub Actions):

```sh
cd ~/workspace/engenharia-invisivel && PYTHONPATH=src python3 -m ei.producao.metricas
```

O que ele faz, em ordem:

1. Lê `dados/publicacoes.json` e, para cada episódio com `plataformas.<ep>.instagram.id`, chama
   `/opt/hatch/bin/instagram-cli insights-media --account-id 17841445055045296 --media-id <id>`
   (@engenhariainvisivelraiox).
2. Grava uma observação datada em `plataformas.<ep>.instagram.observacoes` com Views, Viewers,
   Likes, Comments, Shares, Saves, Reposts, Follows, Content interactions, Profile activity,
   Average watch time (s) e Reels skip rate (%) — só métricas oficiais; ausente ou com `status`
   no lugar do valor entra como `null`, nunca zero inventado.
3. Se o registro só tinha a data de publicação, substitui pela hora exata que o Insights devolve.
4. Fecha `views_d1`/`views_d7` com a primeira observação de idade ≥ 24 h/168 h (a idade real fica
   na observação; `views_d1_em`/`views_d7_em` guardam quando foi observado).
5. Regenera `dados/PAINEL.md`. `--painel` regenera só o painel, sem coletar.

Se o Instagram responder 429, a coleta para na hora, sem nova tentativa na mesma rodada.

## 2. Painel mínimo

`dados/PAINEL.md`: por vídeo (fórmula, duração, idade, Views, taxas de Likes/Comments/Shares/
Saves/Follows por 1.000 Views, Average watch time, Reels skip rate), agregado, hooks e a seção
"o que ainda não dá para concluir". Uma página, sem dashboard novo. Viewers não se soma entre posts.

## 3. Aprendizado do YouTube — estado real em 27/12/2026

- `config/canal.json`: `metricas_publicas: false` e `publicacao.ligada: false` (bloqueio de 26/12).
  O repositório é público: com `metricas_publicas: false`, o workflow **Aprender**
  (`.github/workflows/aprender.yml`, diário 07h43 BRT) encerra sem medir, de propósito.
- Secrets `YT_*` (`YT_OAUTH`, ou `YT_CLIENT_ID`/`YT_CLIENT_SECRET`/`YT_REFRESH_TOKEN`): existência
  **não confirmada**. Sem eles, `src/ei/producao/aprendizado.py` não chama a Analytics API e não há
  retenção por cena — é exatamente essa a parte que depende do titular.
- Sem credencial, o que já funciona: conferência pública via oEmbed oficial
  (`aprendizado.publico(video_id)`), que confirma existência/título/canal do vídeo publicado sem
  raspar página. Em 27/12/2026 confirmou o EI-003 (`QJ-M1BNccgE`) público no canal
  @EngenhariaInvisivelRaioX. oEmbed não traz Views nem retenção.

### O que falta do titular para retenção por cena

1. Liberar a divulgação das métricas no repositório público: `metricas_publicas: true`
   (decisão dele; os números do Instagram já entram no registro/painel por esta fase).
2. Criar/confirmar a credencial OAuth do canal (consentimento em produção, não Testing, para o
   refresh token não expirar em 7 dias) e gravá-la **direto nos GitHub Secrets** como `YT_OAUTH`
   (JSON com as três partes) — nunca em texto no chat nem no repositório.
3. Com 1+2, o workflow Aprender já existente passa a gerar `dados/metricas.json` e
   `dados/APRENDIZADO.md` com a curva de retenção cruzada com a ficha de cenas. Atraso esperado
   da Analytics: 48–72 h; `completo` só marca em D+10.

Publicação automática do YouTube continua desligada: ligar é decisão separada (item 3.4 da Fase 3),
não consequência de medir.

## 4. Rotina recorrente (coleta diária)

Quem agenda é o operador; o comando exato da coleta diária é o da seção 1. Sugestão de instrução
para o agendador (cron do Muse, 1×/dia, fora da janela da checagem de Views de 2 h em 2 h):

> No repositório ~/workspace/engenharia-invisivel, rode
> `PYTHONPATH=src python3 -m ei.producao.metricas`, confira o diff de `dados/publicacoes.json` e
> `dados/PAINEL.md`, e abra/commit o resultado com a mensagem "Métricas do Instagram (Fase 1)".
> Se der 429, pare e reporte sem repetir. Não publique nada em rede social.

Coleta diária basta: D+1/D+7 fecham na primeira observação após 24 h/168 h, e Insights pode
atrasar até ~48 h — coletar em rajada só queima rate limit.
