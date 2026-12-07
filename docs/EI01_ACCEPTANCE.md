# EI-01 - nucleo operacional (candidato a revisao)

Base remota homologada: `3cf0798aa12f5fe8427eab7df8cc6e83dd12eac3`, tag `ei-00-v0.1.0`, privado. CI remota ainda nao executada. EI-01 e uma fatia vertical **sintetica**, nao autorizacao de produzir/publicar ou conclusao de todos os adaptadores.

## Contrato operacional

- `Store`: SQLite local, schema v1 (`PRAGMA user_version`), FK, WAL, synchronous FULL, uma conexao por transacao `BEGIN IMMEDIATE`. Recusa schema desconhecido e mudanca silenciosa de politica (fingerprint persistido).
- `register` e `enqueue`: apenas episodios `FIX-`, jobs locais de custo zero, estado anterior valido, hash de entrada, maximo de tentativas da politica, unicidade de ID/chave/episodio+alvo. Reenvio identico retorna estado; conflito rejeitado.
- `claim`: uma tarefa elegivel por transacao, ordenada por vencimento/ID; lease com token aleatorio. Lease vencido recuperado por nova consulta; backoff exponencial 2/4 s, maximo de tres tentativas. Token vencido ou substituido nao conclui tarefa. Nao ha heartbeat ou worker permanente nesta entrega.
- `complete_fixture`: revalida os 10 contratos da fixture e compara hash/conteudo; registra resultado, sucesso e transicao em uma transacao. QA_APPROVED aqui e **apenas estado sintetico**, sem midia ou aprovacao editorial real.
- `reserve` e `settle`: reservas em centavos e contabilidade atomica por episodio e mes; calendario fixo UTC-03 nesta versao; reservas pendentes/incertas atravessam meses; custos conciliados nao sao contados duas vezes. Valores positivos so em modo de simulacao explicito com politica sintetica; sem adaptadores externos. Retorno idempotente nao autoriza repetir chamada. Liberacao exige evidencia textual, nao comprovante externo verificado. Estouro de estimativa registra o valor e bloqueia novas reservas. Recibo unico por fornecedor; divergencias exigem revisao. O mes e o da reserva; conciliacao por competencia real e autorizacao de mudanca de politica ficam para incremento posterior.
- `backup`/`restore`: API online SQLite, integrity_check, foreign_key_check, versao, destino novo (sem sobrescrita). Restauracao deve ocorrer com worker original parado, nunca executar duas copias produtivas. Nao inclui objetos de midia, backup externo ou failover distribuido.

## Evidencias executadas localmente

Linux/Python 3.13.5. `python scripts/check.py`: 65 testes OK (42 base + 23 novos). Nenhum acesso externo ou despesa. Teste real de encerramento abrupto de subprocesso com `os._exit(23)`, relogio controlado para expirar lease, retomada e fencing; concorrencia de dois threads; limite de tentativas; idempotencia; reservas simultaneas; custo incerto entre meses; recibo duplicado com rollback; backup e restore.

`python scripts/ei01_demo.py --db state/demo.db --backup state/demo-backup.db`: oito transicoes, 8 jobs SUCCEEDED, 33 eventos de auditoria. Reexecutar sobre mesma base nao cria jobs; restauracao independente preservou QA_APPROVED sintetico. Usar banco dedicado para demo, sem outros jobs concorrentes. Se lease ainda estiver valido ou backoff pendente, executar novamente apos o vencimento. Nao sobrescrever backups.

## Portoes

- Aprovado local: persistencia, idempotencia, reserva atomica, recuperacao, rastreabilidade, fatia sintetica.
- Pendente: revisao independente, CI GitHub manual (sem iniciar consumo de cota), Windows/Python 3.12, homologacao de politicas reais, extensao para handlers reais, heartbeat e reconciliacao de efeitos externos.
- Sem alteracoes de config/policy.json, nenhum dado da Tronqueira, sem segredos, sem jobs agendados, sem midia produzida ou publicacao.

## Proximo incremento

EI-01.1: revisar candidato, homologar Python 3.12/Windows e fluxo de recovery. EI-02: radar editorial, lote inicial pequeno (30 candidatas de tres familias), deduplicacao por objeto/fenomeno/descoberta, evidencia e viabilidade de ativos. So ampliar a 300 candidatas apos medir taxa de aprovacao e custo. EI-05 benchmark grafico pode seguir em paralelo com hardware autorizado.
