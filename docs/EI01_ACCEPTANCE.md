# EI-01 - nucleo operacional (candidato a revisao)

Base remota homologada: `3cf0798aa12f5fe8427eab7df8cc6e83dd12eac3`, tag `ei-00-v0.1.0`, privado. CI remota ainda nao executada. EI-01 e uma fatia vertical **sintetica**, nao autorizacao de produzir/publicar ou conclusao de todos os adaptadores.

## Contrato operacional

- `Store`: SQLite local, schema v1 (`PRAGMA user_version`), FK, WAL, synchronous FULL, uma conexao por transacao `BEGIN IMMEDIATE`. Recusa schema desconhecido e mudanca silenciosa de politica (fingerprint persistido).
- `register` e `enqueue`: apenas episodios `FIX-`, jobs locais de custo zero, estado anterior valido, hash de entrada, maximo de tentativas da politica, unicidade de ID/chave/episodio+alvo. Reenvio identico retorna estado; conflito rejeitado.
- `claim`: uma tarefa elegivel por transacao, ordenada por vencimento/ID; lease com token aleatorio. Lease vencido recuperado por nova consulta; backoff exponencial 2/4 s, maximo de tres tentativas. Token vencido ou substituido nao conclui tarefa. EI-01.1 adiciona renovacao explicita de lease com fencing e claim por ID; nao ha heartbeat autonomo ou worker permanente nesta entrega.
- `complete_fixture`: revalida os 10 contratos da fixture e compara hash/conteudo; registra resultado, sucesso e transicao em uma transacao. QA_APPROVED aqui e **apenas estado sintetico**, sem midia ou aprovacao editorial real.
- `reserve` e `settle`: reservas em centavos e contabilidade atomica por episodio e mes; calendario fixo UTC-03 nesta versao; reservas pendentes/incertas atravessam meses; custos conciliados nao sao contados duas vezes. Valores positivos so em modo de simulacao explicito com politica sintetica; sem adaptadores externos. Retorno idempotente nao autoriza repetir chamada. Liberacao exige evidencia textual, nao comprovante externo verificado. Estouro de estimativa registra o valor e bloqueia novas reservas. Recibo unico por fornecedor; divergencias exigem revisao. EI-01.1 conserva reservas ativas entre meses e reconhece a cobranca no mes corrente da conciliacao inicial (na transicao charged), mantendo o mes anterior no audit. Repeticao exata da liquidacao no mesmo estado e idempotente; divergencia rejeitada. Conciliacao por competencia documental real e autorizacao de mudanca de politica ficam para incremento posterior.
- `backup`/`restore`: API online SQLite, integrity_check, foreign_key_check, versao, destino novo (sem sobrescrita). EI-01.1 escreve arquivo .partial no mesmo diretorio, valida, sincroniza e publica por hard link atomico sem sobrescrita; sistema de arquivos sem hard links falha fechado. Arquivo parcial orfao nao e backup homologado. Restauracao deve ocorrer com worker original parado, nunca executar duas copias produtivas. Nao inclui objetos de midia, backup externo ou failover distribuido.

## Evidencias executadas localmente

Linux/Python 3.13.5. `python scripts/check.py`: 65 testes OK (42 base + 23 novos). Nenhum acesso externo ou despesa. Teste real de encerramento abrupto de subprocesso com `os._exit(23)`, relogio controlado para expirar lease, retomada e fencing; concorrencia de dois threads; limite de tentativas; idempotencia; reservas simultaneas; custo incerto entre meses; recibo duplicado com rollback; backup e restore.

`python scripts/ei01_demo.py --db state/demo.db --backup state/demo-backup.db`: oito transicoes, 8 jobs SUCCEEDED, 33 eventos de auditoria. Reexecutar sobre mesma base nao cria jobs; restauracao independente preservou QA_APPROVED sintetico. Usar banco dedicado para demo, sem outros jobs concorrentes. Se lease ainda estiver valido ou backoff pendente, executar novamente apos o vencimento. Nao sobrescrever backups.

## Portoes

- Aprovado local: persistencia, idempotencia, reserva atomica, recuperacao, rastreabilidade, fatia sintetica.
- Pendente: revisao independente, CI GitHub manual (sem iniciar consumo de cota), Windows/Python 3.12, homologacao de politicas reais, extensao para handlers reais, heartbeat e reconciliacao de efeitos externos.
- Sem alteracoes de config/policy.json, nenhum dado da Tronqueira, sem segredos, sem jobs agendados, sem midia produzida ou publicacao.

## Proximo incremento

EI-01.1: revisar candidato, homologar Python 3.12/Windows e fluxo de recovery. EI-02: radar editorial, lote inicial pequeno (30 candidatas de tres familias), deduplicacao por objeto/fenomeno/descoberta, evidencia e viabilidade de ativos. So ampliar a 300 candidatas apos medir taxa de aprovacao e custo. EI-05 benchmark grafico pode seguir em paralelo com hardware autorizado.

## EI-01.1 - revisao de engenharia e endurecimento

Revisao pelo proprio implementador, nao auditoria independente. Candidato inicial: 65/65 testes reexecutados. Defeito reproduzido: reserva de 60 centavos em mes anterior, reserva de 40 no mes corrente e confirmacao dos 60 no mes corrente permitiam reservar mais 60; a cobranca desaparecia da soma mensal corrente. Corrigido reconhecimento no mes de confirmacao, sem liberar compromisso na virada do mes. Esta e uma politica conservadora de caixa, nao contabilizacao fiscal.

O backup anteriormente criava o nome final antes da validacao. Corrigido para gravacao temporaria, verificacao, fsync e publicacao atomica sem sobrescrita. Teste de encerramento real de subprocesso antes da publicacao confirma ausencia do nome final; nova tentativa funciona. Nao afirmamos resistencia integral a perda de energia ou falha do disco.

Renovacao de lease com token valido e nao expirado evita perda de titularidade durante tarefa longa; claim filtrado impede que o demo reserve tarefa alheia. Replay exato de settle e aceito sem duplicar audit; dados divergentes falham. Flag de simulacao estritamente booleana.

Resultado local: 73/73 testes (42 fundacao + 23 EI-01 + 8 EI-01.1), Linux/Python 3.13.5. Permanecem pendentes Windows/Python 3.12, CI remota e revisao independente. Antes de efeitos externos: intent/recibo duravel, conciliacao de resultado incerto e colisao de recibos, heartbeat do worker, politicas de retencao e migracao, segregacao de credenciais e aprovacao financeira. Nao habilitar efeitos externos nem mesclar antes do aceite.

## EI-01.2 - portao de aceite reproduzivel

Revisao adicional pelo implementador: `restore` aceitava um SQLite alheio com `user_version=1`, publicando um destino que `Store` nao conseguia abrir. A validacao agora exige identidade da estrutura SQL v1, integridade, FKs e metadados esperados; tambem rejeita destinos com sidecars preexistentes. Identidade estrutural nao e assinatura criptografica nem protege contra um arquivo adulterado com estrutura valida. O operador deve usar diretorio privado local e parar o worker original antes de restaurar. Tres testes de regressao adicionados.

`python scripts/accept_ei01.py --report logs/ei01-accept.json` roda em checkout limpo, registra commit/arvore, Python/OS/SQLite e executa a suite completa, demo, replay e restauracao com comparacao de todas as tabelas. A prova usa banco temporario e nao chama APIs. Para homologar a maquina-alvo, usar `py -3.12 -m venv .venv`, instalar `requirements.txt` com `.venv\Scripts\python.exe -m pip install -r requirements.txt` e executar `.venv\Scripts\python.exe scripts/accept_ei01.py --require-windows312 --report logs/ei01-windows.json`. Usar caminho novo para cada relatorio; nao enviar dados pessoais desnecessarios em caso de falha.

O resultado Linux/Python 3.13.5 nao substitui a prova Windows/Python 3.12. Revisao independente deve avaliar o commit final e os invariantes; nao existe aprovacao do Claude neste registro. CI remota manual depende de disponibilidade/autorizacao de cota. Nao mesclar enquanto os portoes de compatibilidade e revisao independente estiverem abertos. O candidato continua estritamente sintetico e com efeitos externos desabilitados.
