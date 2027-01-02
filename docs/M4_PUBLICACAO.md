# M4 e M6 — Publicar e aprender

22/12/2026. O titular aprovou publicação direta em público, um vídeo por dia, e pediu que cada vídeo melhore o próximo.

## Publicar (`publicar.yml`, 10h17 de Brasília, com nova chance às 13h47)
1. Confere o canal autenticado pelo ID guardado e atualiza o registro (`dados/publicacoes.json`). Etiqueta trocada ou vídeo repetido no canal para tudo.
2. Pega o próximo da `fila` que tenha **homologação independente** e baixa do estoque o MP4 exato. Nada é renderizado aqui.
3. **Reserva** a vaga na main: confere MP4, relatório e roteiro por hash e prende junto o horário, a aprovação, o canal, a homologação e a origem do MP4.
4. **Reivindica** o envio na main, antes do primeiro byte. Relê tudo; se algo mudou desde a reserva, cancela. Se dois processos chegam juntos, mesmo da mesma execução, só um push entra e só ele envia.
5. **Última conferência:** relê a main já com a reivindicação feita. Revogou ou mudou, cancela e solta a vaga.
6. Envia agendado para as 19h de Brasília e grava o recibo.

Toda gravação é uma transação na main (`registro.py`): lê num commit fixo, faz push sem força e relê se perdeu a corrida.

| Onde caiu | O que fica | O que acontece |
|---|---|---|
| antes da reivindicação | reserva sem tentativa | nada saiu; a vaga é solta depois de 2 horas |
| depois da reivindicação | tentativa sem recibo | `INCERTO`: não reenvia até achar o vídeo no canal |
| o YouTube recusou no início | nada | nada saiu; a vaga é solta |

**Ponto de não retorno: a última fotografia da main**, tirada logo antes do primeiro pedido ao YouTube. Git e YouTube não têm transação em comum, então o que mudar depois dela não cancela, mesmo que o envio ainda não tenha começado. 

Se outra rotina gravar um vídeo na mesma entrada, o envio não sai. Se isso acontecer durante o envio, os dois IDs ficam guardados (`divergencias`), nenhum recibo é apagado e a publicação para até alguém conferir no canal e limpar a lista por PR.

O vídeo sobe privado e agendado: até a hora marcada, o cancelamento é no Studio. Para parar tudo antes: `"ligada": false` em `config/canal.json`.

**Publicação desligada desde 26/12/2026.** `"bloqueio"` com qualquer texto vale mais que `"ligada"`. Para ligar, por PR: QA independente desta versão do envio, um vídeo homologado, a credencial conferida pelo teste de leitura, e então tirar o bloqueio e pôr `"ligada": true`.

## Homologar (`dados/homologacoes.json`)
O QA técnico verde não libera envio. Quem revisa (`revisores_independentes` em `config/canal.json`, nunca o produtor) escreve o parecer em `dados/pareceres/`, citando o hash do MP4, e os dois entram por PR:

```json
{"ei-NNN-slug": {"produtor": "muse", "revisor": "dot", "em": "2026-12-26T15:00:00Z",
  "parecer": "dados/pareceres/ei-NNN.md", "parecer_sha256": "…",
  "sha256": "…", "roteiro_sha256": "…", "relatorio_sha256": "…",
  "itens": {"fatos": "aprovado", "audiovisual": "aprovado", "direitos": "aprovado"}}}
```
`produtor` (`agente` ou `agente/sessao`) é obrigatório desde 02/01/2027 e não pode ser o revisor. Se o mesmo agente produz e revisa em tarefas separadas, nomear as duas: `"produtor": "muse/render-1"` e `"sessao_revisor": "muse/revisao-1"`; não é revisão independente, e o parecer diz isso. Os três hashes do vídeo estão em `dados/estoque.json`. `"revogada": true` cancela. O código confere que o parecer existe, tem o hash informado e fala daquele MP4, e que o arquivo ainda está na validade (80 dias). **Não prova quem escreveu:** a autoria se confere no PR. **Falta uma cópia de reserva** do MP4 homologado fora do artefato, que vence em 90 dias; até existir, publicar dentro da validade.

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
`YT_OAUTH`: um segredo só, com o cliente e a autorização. Entra inteiro ou não entra, e a gravação não apaga nada. Os três antigos (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`) só valem se ele não existir. Sem credencial, Publicar falha com `BLOQUEADO`. **Para revogar**, apagar `YT_OAUTH` não basta se os três antigos existirem: conferir os quatro nomes e retirar o acesso do app na conta Google.
Escopos: `youtube.upload`, `youtube.readonly`, `yt-analytics.readonly`.

## Canal (criado em 22/12/2026)
- youtube.com/@EngenhariaInvisivelRaioX, ID `UC6r1dZH9XHMfOVI7RjZqB2g`, conta de marca do titular.
- Ícone e capa: `scripts/identidade.py`, em `identidade/`.
- Autorização: cliente OAuth "App para computador" num projeto do Google só deste canal e `scripts/autorizar_youtube.ps1` no PowerShell. O script exige o caminho do JSON, confere as três permissões e o canal, grava o segredo e não apaga arquivo nem segredo.
- Conferência sem publicar: workflow **Conferir o canal (dry-run)**, só leitura.

## Estados e estoque (26/12/2026)
De 22 a 25/12 o Publicar terminou verde sem publicar nada, porque faltavam os segredos, e o render dependia dessa mesma etapa. Agora:
- **Publicar** informa `BLOQUEADO` (vermelho), `DESLIGADO`, `FILA_VAZIA`, `AGUARDA_HOMOLOGACAO`, `EM_DIA` ou `PLANEJADO`. Cada vídeo é `AGENDADO`, `A_CONFERIR`, `PUBLICADO`, `SAIU_DO_AR` ou `INCERTO`; só o canal confirma `PUBLICADO`.
- **Estoque** (`estoque.yml`) renderiza a fila sem depender do YouTube. Meta: 14 dias de roteiro e 7 MP4 aprovados. O manifesto é `dados/estoque.json`; o MP4 fica 90 dias como artefato. O homologado fica congelado; o resto é refeito quando muda o que ele usa.
- **Homologação:** desde 26/12 a publicação é automática, só para MP4 com QA independente. Substitui a aprovação do titular por versão.
- **Métricas** ficam desligadas (`metricas_publicas: false`) até o titular liberar a divulgação.
- **EI-003** foi agendado pelo Studio, fora deste pipeline: `jguxt5T9418`, 26/12 às 19h de Brasília.

## Registro multiplataforma (Fase 0, 27/12/2026)

`dados/publicacoes.json` tem três blocos: `videos` (legado do pipeline do YouTube: reserva, reivindicação e recibo — continua sendo a fonte dele), `retidos` e, desde a Fase 0, `plataformas`: por episódio × plataforma, `{id, url, publicado_em, origem, mp4_sha256, views_d1, views_d7, observacoes_views, declaracao_ia, notas}`. Post numa plataforma não tira o episódio da fila de outra. **Antes de postar à mão em qualquer rede**, rodar `PYTHONPATH=src python -m ei.producao.publicacao pode-postar ID --plataforma instagram --arquivo X.mp4`: lê a main de agora e as branches `dados/*` e recusa vídeo repetido, sem parecer válido ou com arquivo diferente do homologado. Por baixo, a trava é `ja_publicado(registro, episodio, plataforma)` em `src/ei/producao/publicacao.py` (para o YouTube ela também consulta o legado `videos`, e envio incerto conta como publicado). `registrar_plataforma()` recusa duplicar e exige id, url, publicado_em e origem.

Backfill de 27/12/2026: Instagram @engenhariainvisivelraiox — EI-003 Ciclovia (26/12, 1.501 Views observadas em 27/12 12h43 BRT), EI-014 Elefante vs salto fino (noite de 26/12, 1.345 Views em 27/12 12h43 BRT) e EI-001 Pum mundial (27/12 12h53 BRT); YouTube EI-003 `QJ-M1BNccgE` espelhado do legado. Só fato datado entra: sem hora exata de publicação, a observação não vira `views_d1`; `views_d1`/`views_d7` ficam `null` até haver observação na janela, e `mp4_sha256` fica `null` onde o arquivo postado não foi confirmado (não se presume o hash do estoque).

**Cadência (titular, 29/12/2026, mantida em 01/01/2027):** postar o próximo a cada 1.000 Views do vídeo anterior ou 3h após ele, com piso de 3h, **sem limite diário**. Em `config/canal.json`: bloco `cadencia` e `publicacao.por_dia: null` (sem teto no agendamento; número positivo voltaria a ser teto). A publicação automática do YouTube segue desligada pelo bloqueio vigente — cadência editorial não liga o pipeline.

## Declaração de mídia sintética/IA (Fase 0, 27/12/2026)

Base: pesquisa de 27/12/2026, seção 1.5. O conteúdo é animação procedural não-realista com narração TTS genérica (Piper), que não imita pessoa real. Decisão conservadora vigente, espelhada em `declaracao_ia` no registro e em `DECLARACAO_IA` no código; **ratificação do titular pendente**:

| Plataforma | Declarar? | Fundamento |
|---|---|---|
| YouTube | Sim, `status.containsSyntheticMedia: true` | Animação irrealista é isenta, mas TTS genérico não é endereçado pela política; declarar custa no máximo o rótulo na descrição expandida. A descrição já divulga "narração por voz sintética". Antes era `false`; mudou na Fase 0. |
| Instagram | Sim, selo de IA (`ai_info`) | Áudio que soa real sem rótulo perde recomendação (descoberta por não seguidores); na dúvida sobre a voz, rotular. Os Reels já saem com `ai_info`; origem (autodeclaração × detecção) a confirmar no app. |
| Facebook | Sim, selo de IA (`ai_info`) | Mesma regra Meta do Instagram. |
| TikTok | Sim, rótulo de IA | Provavelmente não obrigatório para animação estilizada + TTS genérico, mas incentivado e sem custo de distribuição declarado. |

## Envio pelo YouTube Studio (em uso desde 01/01/2027)

Enquanto `YT_OAUTH` não existe, o Claude envia pelo Studio, no Chrome do titular já logado no canal. Passos:

1. Conferir `ja_publicado()` e o SHA-256 do MP4 contra `dados/homologacoes.json`.
2. Enviar em `studio.youtube.com/channel/<canal>/videos/short?d=ud`. O arquivo vai em partes de até 3,6 MB e só é entregue ao formulário se o hash do arquivo remontado bater com o homologado.
3. Título, descrição e tags de `corpo_do_video`. Marcar: não é para crianças, sem promoção paga, conteúdo alterado ou sintético "Sim", idioma Português (Brasil).
4. Esperar "Nenhum problema foi encontrado" nas verificações. Conferir o horário na tela antes de clicar em Programar.
5. Registrar em `plataformas.<episódio>.youtube`. Agendado leva `programado_para` e `publicado_em: null` até a conferência.

Primeira leva: EI-002 no ar em 01/01 às 22h00; EI-008, 025, 022 e 024 programados para 02/01 às 01:15, 04:15, 07:15 e 10:15. País do canal definido como Brasil.

Lições da segunda leva (02/01): depois da meia-noite o Studio sugere o dia seguinte, e o campo de hora ignora a primeira digitação. Conferir data e hora por código antes de clicar em Programar. Capa própria exige telefone verificado no canal (Configurações, Canal, Qualificação para recursos); sem isso o envio da imagem falha sem avisar. Verificado em 02/01/2027. A verificação vale por canal: antes de abrir youtube.com/verify, trocar o perfil ativo em youtube.com/channel_switcher.
