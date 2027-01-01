# Dívida técnica e pendências registradas

Atualizado em 30/dez/2026 (auditoria pedida pelo Osvaldo). Item sai daqui
quando resolvido com PR mergeado; não apagar sem resolver.

## Qualidade / testes
- `scripts/check.py` completo não fecha verde localmente: OOM/`/tmp` cheio
  com renders paralelos e dependências ausentes no venv (`num2words`,
  `numpy`, `jsonschema`); falhas pré-existentes também vistas no CI.
  Testes direcionados das frentes de 30/dez verdes. Ação: rodar check
  completo em ambiente limpo e registrar resultado.
- Workflows GitHub Actions (Estoque/Publicar Short/Testes) falhando
  27–30/dez sem causa confirmada; App sem permissão `workflows`.
  Renderização não é garantida sem checar.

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
