# Auditoria de 01/01/2027

Depois de cinco dias sem Claude (27 a 31/12/2026), com o Muse operando. Base: main em `bcfd53d`.
Feita com os prompts de `docs/PROMPTS_AUDITORIA.md`: três frentes em sessões separadas, só leitura, e conferência
dos achados antes de corrigir. Quem auditou, corrigiu e revisou é da mesma família de modelo: **não é revisão independente.**

## O que o período deixou
- 62 PRs mesclados e 24 Reels postados, sem nenhum repetido.
- CI vermelho em todos os PRs desde 28/12 (PR 119). Nenhuma das 13 falhas vinha de memória ou biblioteca: eram 4 causas,
  e uma delas acusava defeito de verdade.
- Views: mediana de 1.297 nos 15 primeiros Reels e de 132 nos 8 seguintes. A queda começou no EI-015 (29/12, 18h29),
  antes do personagem, do bordão e da arte nova. **A causa não está provada.**

## Corrigido neste PR

| Achado | Prova | Correção |
|---|---|---|
| `rigor_005.py` e `rigor_029.py` mudavam a versão de todos os vídeos e mandavam refazer 46 | sem os dois, o EI-006 volta à versão que 10 testes esperavam | `rigor*.py` só conta para quem o importa; teste cria um arquivo novo e exige versão igual |
| `metricas.py` e `radar_f1.py` no hash, sem desenhar nada | fora do alcance de `montagem.py` | fora do hash. Por isso o valor fixado nos 10 testes muda, depois de provado que o antigo voltava |
| Duas execuções do Estoque em sequência perdiam o registro da segunda | 7 execuções; a 53042537481 jogou fora 46 renders | gravação por transação na main, vídeo a vídeo |
| Vídeo subido à mão no YouTube voltaria para a fila | `escolher` devolvia um vídeo que `ja_publicado` dizia publicado | a fila consulta as duas fontes |
| Nada conferia o arquivo antes de postar no Instagram: 8 Reels saíram com MP4 diferente do homologado | hash do post contra o do parecer | comando `pode-postar` e teste sobre os dados reais, com os casos antigos em lista fechada |
| Quem produz podia homologar: o produtor era um nome fixo, e o Muse produz e revisa | EI-032 e EI-050 dizem isso no parecer | campo `produtor`, obrigatório desde 02/01/2027 e diferente do revisor |
| EI-003 e EI-014 já estavam no Facebook e no TikTok e não constavam | recibos do vidIQ e da Buffer | registrados, com link e hora |
| 7 dos 10 posts do E7 com etiqueta de outro experimento | `experimentos.json` contra `publicacoes.json` | etiquetas corrigidas; o painel avisa etiqueta fora do protocolo |
| O painel, por ordem de episódio, escondia a queda de Views | tabela por data | seção por ordem de publicação, com alerta |
| Três testes com expectativa vencida (D+1 vazio, cena `pum`, link na fonte) | histórico de #119 e #146 | expectativa corrigida, proteção mantida |
| A main podia quebrar com todos os PRs verdes | #105 e #106, em 27/12 | Testes roda também na main |

## Aberto

| Assunto | Por que não foi feito aqui | Dono |
|---|---|---|
| Ritmo: 24 h em `config/canal.json` e `CLAUDE.md`, 3 h no ADR 029 | regra do titular | titular |
| O Actions desenha a arte antiga em EI-005, 029, 032, 051, 052 e 053; o que foi ao Instagram é a nova. Os scripts `render_rigor_*` correm por fora | escolher qual versão vale para o YouTube | titular |
| 24 dos 32 MP4 homologados não têm cópia no GitHub | estão na máquina do Muse | titular pede ao Muse |
| Com a publicação ligada, duas rodadas do dia marcam o mesmo horário | depende do ritmo no YouTube. **Resolver antes de ligar** | titular, depois agente |
| E7 compara vídeo com personagem contra "normal", e 3 dos 5 normais já têm o personagem. E3, E7 e E10 decidem por follows, com 4 follows em 16.568 Views | encerrar ou refazer experimento | titular |
| Exigir o CI verde para mesclar | proteção da main precisa de exceção para os robôs que gravam dados | titular |
| Pico do áudio (23 de 54 reprovados) | está no PR 161 | tarefa do estoque |
| EI-039, 040, 042, 043, 044, 046 e legenda do EI-059: falas que a conta não sustenta ou que pedem ressalva | roteiros em uso pela tarefa do estoque | tarefa do estoque |
