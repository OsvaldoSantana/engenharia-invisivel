# EI-02.3b — Painel exploratório e QA transversal

Status: protocolo executável e QA de desenho implementados; nenhuma coleta real, aprovação de pauta, promoção ou publicação. A base EI-02.3a contém 38 candidatas, não conteúdo verificado. A validação em Windows e revisão independente permanecem abertas. Este incremento não consome saldo Anthropic.

## Auditoria da qualidade existente

A fundação possui 11 contratos, regras, testes e um pipeline exclusivamente sintético. `QA_APPROVED` em `operational.py` não é aprovação audiovisual. `EDITORIAL_SPEC.md`, `RENDER_SPEC.md` e `EXPERIMENT_PROTOCOL.md` especificam controles científicos, narrativos, visuais e estatísticos ainda não homologados. Não há comprovação de audiência, auditoria independente ou contrato anterior de QA. O novo `schemas/qa_report.json` e `ei.qa` verificam identidade do artefato, conjunto obrigatório de critérios, resultados, ausência de pendências e origem do parecer. Apenas QG-PANEL-DESIGN possui critérios implementados; todos os relatórios desta versão têm `release_authorized=false`. Validação estrutural não autentica um revisor nem prova a veracidade da evidência. Não altera o estado operacional sintético nem habilita efeitos externos.

| Gate | Artefato / evidência obrigatória | Responsável | Ação na falha |
|---|---|---|---|
| QG-01 | Pauta, origem, licença/finalidade, deduplicação, demanda desconhecida explícita | Radar + revisão editorial | Quarentena |
| QG-02 | Claim por fonte/seção, unidades, condições, limitações, parecer especializado quando necessário | Revisor científico distinto do autor | Retorno à pesquisa |
| QG-03 | Roteiro congelado, promessa entregue, originalidade, compreensão, precisão, avaliação cega | Revisor narrativo distinto do gerador | Até duas revisões; depois rejeição |
| QG-04 | Manifesto, ações permitidas, cobertura dos frames, física, ativos licenciados | Validador técnico + revisor | Retorno ao diretor |
| QG-05 | Prévia, legibilidade, sincronização preliminar e compreensão | Revisor visual/painel | Refazer apenas cenas afetadas |
| QG-06 | MP4, ffprobe, áudio, legendas, resolução, fps, duração, sincronização, inspeção visual | QA audiovisual | Reparo seletivo |
| QG-07 | Hash do MP4, relatórios anteriores, política e autorização explícita | Responsável por liberação | Bloquear publicação |
| QG-08 | Origem, janela, consentimento, cobertura, finalidade, exclusões | Curador de dados | Quarentena/retificar |
| QG-09 | Protocolo congelado, unidades, faltantes, incerteza, ausência de leakage | Revisor estatístico | Sem atualização de estratégia |
| QG-10 | Regressão, evidência comparável, orçamento, rollback e aprovação | Revisor independente | Manter champion |

Critério eliminatório não pode ser compensado por média. Mudanças invalidam QA vinculado ao hash anterior; dependências e revisão independente serão exigidas no futuro orquestrador real. QA é transversal, não sinônimo de contagem de testes. Implementar os gates específicos junto aos módulos correspondentes; EI-09 integra, não posterga sua criação. Não chamar nenhum gate futuro de aprovado.

## Protocolo EI-PANEL-1 (proposta congelada para piloto)

Objetivo: estimar interesse declarado na pergunta, não propensão viral nem efeito causal do tema. Adultos voluntários, amostra de conveniência; sem menores, incentivos não autorizados ou dados pessoais diretos. Cada participante recebe uma vaga única na ordem de recrutamento, sem escolher o bloco. Duas permutações do catálogo e janelas circulares de seis pautas, embaralhamento de cartões e vagas com seed 20261207. Para 38 pautas, 76 vagas, 456 exposições planejadas, 12 por pauta; não são participantes recrutados. Não é um desenho perfeitamente balanceado por pares ou posição. A randomização é reproduzível para o ambiente testado; o hash do plano congelado deve ser verificado antes de coletar, não regenerado silenciosamente após mudanças.

O participante recebe apenas pergunta, posição e prompt neutro: escolheria assistir a um vídeo curto que respondesse à pergunta? Sim/não/pular. Não mostrar pontuação, família, referência, desempenho ou outras respostas. Registrar apresentação e resposta honestamente; uma resposta ausente não é exposição observada nem desinteresse. Não usar esta etapa para comparar roteiros, vídeos ou estratégias de gancho.

### Consentimento proposto EI-CONSENT-1 (revisar antes de uso)

Participação voluntária, exclusivamente para explorar interesse em temas de vídeos educativos. Confirme ter 18 anos ou mais; poderá pular perguntas ou sair sem consequência. Usaremos código aleatório e respostas sim/não/pular; não solicitaremos nome, e-mail, telefone ou documento. Resultados agregados para relatório interno, sem treinamento, publicação de respostas individuais ou marketing direto. Antes do recrutamento o responsável deve definir canal para dúvidas/retirada, armazenamento com acesso restrito e prazo de retenção; proposta: excluir respostas brutas e registros de consentimento após 90 dias do encerramento, salvo obrigação legítima documentada. A retirada antes do fechamento exige remover as respostas associadas e recalcular os relatórios; informar limites de retirada de agregados já anonimizados. Nenhum dado deve entrar no Git. Esta minuta não é aceite jurídico nem autorização para iniciar coleta.

### Intake local

O plano é gerado do catálogo; `cards_for_slot` ou `--slot S001 --card-file logs/card-s001.json` exporta o cartão cego. Entrega manual pelo pesquisador. O arquivo de respostas exige `origin`, `plan_sha256`, `participants`, `responses`. Para cada adulto consentido: `slot`, `participant_id` aleatório no padrão PID- + 32 hex, `adult_confirmed=true`, `consented=true`, `consent_version=EI-CONSENT-1`. Resposta: `slot`, `position` (1–6), `answer` (yes/no/skip). Nenhum texto livre. Um registro separado de aprovação contém `approval_id`, `plan_sha256`, `consent_version`, `purpose=exploratory_reporting`, `recruitment=voluntary_adult_convenience`. O software valida a declaração, não identidade, autenticidade do consentimento ou unicidade humana; o responsável verifica fora do código. Não há formulário online nem coleta automática. Manter arquivos brutos, aprovação e relatórios contendo dados reais exclusivamente em armazenamento local controlado, fora de Git; códigos de vagas não são credenciais. Remover dados retirados antes de analisar, reter apenas o necessário. Arquivos fictícios dos testes nunca são exportados como evidência real.

### Análise

Desfecho primário: proporção de sim entre sim/não; pular e ausências separados; cobertura = respostas válidas / exposições planejadas. Exibir estimativas apenas para origem first_party, aprovação declarada, >=10 válidas por pauta e >=80% da cobertura planejada. IC Wilson 95% ilustrativo por pauta, condicional aos respondentes; não corrige seleção, comparações múltiplas ou dependência entre pautas avaliadas pela mesma pessoa. Com 12/tema, 6 sim têm intervalo aproximado 25,4–74,6%: piloto de viabilidade, não seleção definitiva. Mesmo com cobertura suficiente, ranking, promoção e treinamento permanecem bloqueados. Não calcular estatísticas confirmatórias sem dimensionamento posterior, recrutamento, registro e revisão. Para aprovar pauta será necessário QG-01/02, outras evidências, protocolo de ranking e revisão independente; não transformar nota de IA em demanda.

## Executar e aceitar

`python scripts/check.py` e `PYTHONPATH=src python -m ei.panel --as-of 2026-12-07 --plan logs/panel-plan.json --report logs/panel-report.json --slot S001 --card-file logs/card-s001.json` (PowerShell: `$env:PYTHONPATH = "src"`). Arquivos de saída novos, não sobrescrever; se falha parcial, preservar e investigar antes de repetir. O relatório sem dataset deve mostrar zero participantes, zero respostas, taxas nulas, 76 vagas, 456 exposições planejadas, QA de desenho aprovado e autorização de release falsa. Para intake real acrescentar `--responses <arquivo-local>` e `--approval <arquivo-local>` somente após autorização explícita, registro do protocolo, revisão de privacidade e consentimento. Não publicar, não pagar participantes nem contratar fornecedores nesta etapa.

Aceite local: suíte anterior + regressões de balanceamento, cegamento de campos, alteração de plano, consentimento, repetição, dados ausentes, escopo, fixture, matemática e QA. A suíte de matemática usa dados sintéticos confinados ao teste; relatório operacional vazio. Revisão independente precisa testar tentativa de promoção, privacidade, viés, plano alterado e consistência da base. Próximo: EI-02.4 — corpus de pares rotulados para deduplicação semântica e avaliação de precisão/recall; depois EI-02.5 (ranking somente quando evidência adequada), EI-03 (claims e QA científico), EI-04 (roteiros com QA narrativo). Não bloquear desenvolvimento offline pela ausência de participantes, mas não declarar demanda validada.
