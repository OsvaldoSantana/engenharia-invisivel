# Dívida técnica e pendências registradas

Atualizado em 30/dez/2026 (auditoria pedida pelo Osvaldo). Item sai daqui
quando resolvido com PR mergeado; não apagar sem resolver.

## Qualidade / testes
- As falhas de 28 a 31/dez eram 4 causas lógicas, iguais no CI e em
  ambiente limpo, e não falta de memória nem de biblioteca. Corrigidas em
  01/jan/2027: `docs/AUDITORIA_2027-01-01.md`.
- Estoque fica vermelho quando um vídeo passa do pico de áudio (PR #161) e
  Publicar fica vermelho porque os segredos `YT_*` estão vazios, de
  propósito (`docs/M4_PUBLICACAO.md`).

## Voz
- Voz pernambucana não adotada: tratamento de áudio e Chatterbox com
  referência da base de treino em avaliação; adoção só após escuta e
  decisão do Osvaldo. Ver `docs/M1_VOZ.md`.
- Diálogo Capitão × Seu Achismo narrado por uma voz só (faber), marcado
  por balão/expressão, até a frente de voz fechar.

## Produção pendente de teste (PESQ-38/39/40)
- SFX Kit (CC0) como camada de som + Earshot como QA de áudio: teste A/B.
- HyperFrames (HTML→MP4), rea-video, ffmpeg-skill: episódio-prova fora da fila.
- Ferramentas de cota do Claude (Graphify, Ponytail lite, Context Mode,
  TokenEconomizer): uma por vez, medindo antes/depois.

## Plataformas
- YouTube: publicação automática desligada; credencial `YT_OAUTH` em
  GitHub Secrets não confirmada; comentários do canal do Histórias da
  Tronqueira aguardam acesso.
- Facebook: sem consentimento profissional para Page. TikTok: manual.

## Higiene de branches
- Muitas branches locais/remotas antigas (fase0–3, carisma/*, rigor/*,
  serie/*, variante/* já mergeadas). Limpar as mergeadas após conferir
  que nenhum trabalho único vive nelas; stash de preservação de 28/dez
  (`preserva-trabalho-local-2026-12-28-coleta`) idem.
