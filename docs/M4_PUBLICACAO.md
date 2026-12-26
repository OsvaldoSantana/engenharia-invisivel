# M4 e M6 — Publicar e aprender

22/12/2026. O titular aprovou publicação direta em público, um vídeo por dia, e pediu que cada vídeo melhore o próximo.

## Publicar (`publicar.yml`, 10h17 de Brasília, com nova chance às 13h47)
1. Confere o canal autenticado pelo ID guardado e atualiza o registro (`dados/publicacoes.json`). Etiqueta trocada ou vídeo repetido no canal para tudo.
2. Pega o próximo da `fila` que tenha **homologação independente** e baixa do estoque o MP4 exato. Nada é renderizado aqui.
3. Confere os hashes do MP4, do relatório e do roteiro e grava a reserva. Se a main andou desde o checkout, a reserva não entra e nada é enviado.
4. Relê a main no GitHub na hora de enviar. Publicação desligada, homologação revogada, roteiro, fila ou canal alterados, ou horário vencido cancelam o envio.
5. Envia agendado para as 19h de Brasília e grava o recibo.

A reserva só vale para a execução e a tentativa que a fizeram. Se o envio cair no meio, o vídeo não é reenviado até ser achado no canal. Sobra um intervalo curto entre a última leitura da main e o primeiro byte; o vídeo sobe privado e agendado, então ainda dá para cancelar no Studio. Para parar tudo: `"ligada": false` em `config/canal.json`.

## Homologar (`dados/homologacoes.json`)
O QA técnico verde não libera envio. Quem revisa (`revisores_independentes` em `config/canal.json`, nunca o produtor) emite o parecer sobre um arquivo exato, e ele entra por PR:

```json
{"ei-NNN-slug": {"revisor": "dot", "em": "2026-12-26T15:00:00Z", "parecer_sha256": "…",
  "sha256": "…", "roteiro_sha256": "…", "relatorio_sha256": "…",
  "itens": {"fatos": "aprovado", "audiovisual": "aprovado", "direitos": "aprovado"}}}
```
Os três hashes do vídeo estão em `dados/estoque.json`. `"revogada": true` cancela. O arquivo registra quem revisou, mas não prova identidade: a garantia é o PR com o parecer.

O `config/policy.json` continua valendo para gasto (R$ 0) e para a cadeia antiga EI-01 a EI-08, que não publica. A publicação tem chave própria em `config/canal.json`.

## Aprender (`aprender.yml`, 7h43 de Brasília)
- Mede os primeiros 7 dias de cada vídeo e lê a curva de retenção.
- Cada vídeo guarda uma ficha com o que estava na tela em cada segundo. A curva é cruzada com a ficha, e o relatório `dados/APRENDIZADO.md` mostra as três cenas que mais perderam público.
- Compara tipos de cena, gíria e ritmo só com 5 vídeos ou mais de cada lado, e só com vídeos de 100 views ou mais. Antes disso, diz que é cedo.
- O YouTube pode não devolver a curva de vídeos com poucas views. Nesse caso ficam só os totais.

## O que a Tronqueira já ensinou (relatório de 22/12/2026)
- 30 Shorts somaram 9.932 views em 7 dias; 10 longos, 495. Este canal segue só com Shorts.
- Um Short sozinho fez 38% das views. Poucos vídeos puxam o canal, então vale testar formatos diferentes cedo e repetir o que estourar.

## Segredos (só em GitHub Secrets)
`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`. Sem eles, Publicar falha com `BLOQUEADO`.
Escopos: `youtube.upload`, `youtube.readonly`, `yt-analytics.readonly`.

## Canal (criado em 22/12/2026)
- youtube.com/@EngenhariaInvisivelRaioX, ID `UC6r1dZH9XHMfOVI7RjZqB2g`, conta de marca do titular.
- Ícone e capa: `scripts/identidade.py`, em `identidade/`.
- Autorização: cliente OAuth "App para computador" num projeto do Google só deste canal e `scripts/autorizar_youtube.ps1` no PowerShell. O script exige o caminho do JSON, confere as três permissões e o canal, grava os três segredos e não apaga arquivo nenhum.
- Conferência sem publicar: workflow **Conferir o canal (dry-run)**, só leitura.

## Estados e estoque (26/12/2026)
De 22 a 25/12 o Publicar terminou verde sem publicar nada, porque faltavam os segredos, e o render dependia dessa mesma etapa. Agora:
- **Publicar** informa `BLOQUEADO` (vermelho), `DESLIGADO`, `FILA_VAZIA`, `AGUARDA_HOMOLOGACAO`, `EM_DIA` ou `PLANEJADO`. Cada vídeo é `AGENDADO`, `A_CONFERIR`, `PUBLICADO` ou `INCERTO`; só o canal confirma `PUBLICADO`.
- **Estoque** (`estoque.yml`) renderiza a fila sem depender do YouTube. Meta: 14 dias de roteiro e 7 MP4 aprovados. O manifesto é `dados/estoque.json`; o MP4 fica 90 dias como artefato. O homologado fica congelado; o resto é refeito quando muda o que ele usa.
- **Homologação:** desde 26/12 a publicação é automática, só para MP4 com QA independente. Substitui a aprovação do titular por versão.
- **Métricas** ficam desligadas (`metricas_publicas: false`) até o titular liberar a divulgação.
- **EI-003** foi agendado pelo Studio, fora deste pipeline: `jguxt5T9418`, 26/12 às 19h de Brasília.
