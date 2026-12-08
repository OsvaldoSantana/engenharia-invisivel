# EI-04.1 — Baseline competitivo de engenharia narrativa

## Escopo e dependências

Compilador determinístico offline para as três pautas do EI-03.2. Nove rascunhos em português, três tratamentos por pauta, sem provedor generativo, coleta, voz, render, gasto ou publicação. A base local reconstruída tem a árvore Git `4edd86d4f1f3e7e3c5ceaac1443562fc9492595b` (head do PR #10); a suíte baseline passou 180/180. Os PRs #8, #9 e #10 são dependências ainda abertas na inspeção inicial; #7 chegou à main. Integração em ordem, sem aprovar QG-02/QG-03 por merge de código.

## Arquitetura

`research/narrative/baseline01.json` contém nove ganchos e três conclusões redigidos pelo implementador, vinculados ao hash do handoff científico. Não é um corpus de preferência, nem texto aprovado. `ei.narrative` reconstrói EI-03.2 dos insumos versionados, exige cobertura de todas as três pautas e usa `compile_outline` para selecionar a pergunta, os dois claims, um exemplo congelado e as limitações. Não recebe saída livre de provedor, não executa código de catálogo. O catálogo é uma entrada autoral de confiança limitada: aceitar seu formato não prova que uma nova redação seja verdadeira. Alterações no catálogo exigem revisão; o hash não autentica autor.

Três tratamentos ativos, três ângulos reservados (consequência, comparação, utilidade). Curiosidade: pergunta, fundamento, consequência/limite, exemplo, resolução. Contraste: desafio a uma inferência, inversão da ordem dos dois claims, exemplo, resolução. Demonstração: pergunta visual, exemplo primeiro, os dois claims, resolução. São tratamentos compostos (gancho **e** ordem), não um A/B que isola um único fator. O gancho muda, o conteúdo dos claims, o exemplo numérico e a conclusão permanecem iguais dentro de cada pauta. Os papéis `context`, `discovery`, `demonstration` acompanham os blocos, não necessariamente uma ordem fixa. `script.json` v1 permanece compatível; todos os roteiros têm status draft. Cada registro guarda rastreabilidade segmento–bloco, condições, fontes, limitações, hash do payload comum, hash do handoff e hash do próprio rascunho. Referenciar um claim não prova entailment de um gancho ou de uma conclusão.

A verbalização do exemplo usa somente valores calculados e um vocabulário de números deliberadamente pequeno, com conversões decimais exatas. Escolhas congeladas: HYD-HIGH, TOR-FAR, JAC-GAIN. Os exemplos deixam explícito seu caráter idealizado; os resultados hidráulicos não são capacidade ou procedimento de levantamento. As conclusões preservam limitações centrais e os blocos de ciência continuam íntegros em metadados. O revisor deverá conferir se **todas as condições relevantes são compreensíveis para quem ouve**, e não apenas se constam nos metadados. Os rascunhos reutilizam literalmente os dois claims qualificados do EI-03.2; o texto ainda é mais técnico/repetitivo do que o desejado para vídeo final. Nenhum juízo de fluência, interesse ou segurança especializado foi inventado. Ações visuais do schema são etiquetas/intenção, não cenas existentes ou demonstração de fidelidade gráfica. Nenhuma chamada TTS ou medição audiovisual.

## Benchmark estrutural e duração

| Pauta | Curiosidade | Contraste | Demonstração |
|---|---:|---:|---:|
| Chuveiro | 161 palavras / 66,62 s | 162 / 67,03 s | 164 / 67,86 s |
| Maçaneta | 152 / 62,90 s | 156 / 64,55 s | 155 / 64,14 s |
| Macaco hidráulico | 189 / 78,21 s | 192 / 79,45 s | 192 / 79,45 s |

Estimativa nominal a 145 palavras/minuto, sem pausas, prosódia, edição, respiração, transições visuais ou áudio real. Nove de nove também entre 45–90 s na sensibilidade a 130–170 ppm (53,65–88,62 s nos extremos). Um rascunho hidráulico inicialmente ultrapassou o limite nominal; outras versões ultrapassaram a sensibilidade lenta. Ajustes encurtaram ganchos/conclusão, preservaram os claims e verbalização dos resultados. A janela nominal é gate do compilador; sensibilidade é indicador explícito e regressão do piloto, não duração garantida. QA futuro deve medir locução real e alinhar cada segmento.

## Revisão editorial cega (preparada, não executada)

`blind_packet` exporta nove textos agrupados por pauta com IDs neutros e ordem pseudorrandômica congelada. A chave de correspondência fica em arquivo separado para o responsável (não distribuir junto); texto pode revelar o estilo e o revisor com acesso ao Git pode descobrir a atribuição, portanto cegamento apenas de rótulos. Rubrica ordinal 1–5: interesse do gancho, correspondência promessa/recompensa, clareza, progressão e potencial visual. Julgamento declarado requer justificativa e cobertura das nove versões; validação de hash, IDs, tipos estritos e conflito declarado. `record_review` retorna registros descritivos sem escolher vencedor, autenticar identidade ou autorizar ranking. Não usar avaliações sintéticas nem notas do implementador como preferência de espectadores. Próxima fase deve comparar roteiros com revisor(es) independente(s), depois testar voz/previews com participantes consentidos. Resultado principal de interesse narrativo deve ser pré-registrado antes da coleta; métrica de retenção só com exposição real. Nenhuma resposta recebida. Não confundir nove versões com nove episódios originais publicáveis.

## QA e execução

Subportão `QG-NARRATIVE-DRAFT-CHECK` valida binding, igualdade do payload, tratamentos distintos, contrato de script, duração nominal e ausência de aprovação. `verify` reconstrói os insumos e rejeita mutações mesmo com hashes recalculados. Esta autoinspeção não valida verdade de texto arbitrário, qualidade narrativa, expertise de um revisor, aprovação científica, render ou audiência. QG-02/QG-03/QG-07 continuam bloqueados. O intake é offline, sem ledger transacional, sem aprovação de publicação e sem efeitos externos.

- `python scripts/check.py`: 198/198 em Linux/Python 3.13.5 (180 baseline + 18 novos, zero skips). Regressões incluem exemplo estrangeiro/alternativo, handoff obsoleto, tratamento repetido, rascunho longo demais, campos extras, números não verbalizáveis, relatório adulterado e tentativa de promoção. A falha inicial de sombra de variável no unblinding foi reproduzida e corrigida antes da suíte final.
- `PYTHONPATH=src python -m ei.narrative --as-of 2026-12-07 --report logs/ei041.json --blind-packet logs/ei041-blind.json --review-key logs/ei041-review-map.json`. PowerShell: `$env:PYTHONPATH='src'`. Os caminhos devem ser novos; logs ignorados no Git. Zero chamadas pagas, zero áudio medido, zero avaliações recebidas, zero scripts aprovados.
- Homologação Windows/Python 3.12, CI remota, autenticação/revisão científica e narrativa independente e validação empírica ainda pendentes.

## Próximo

EI-04.2a: preparar adaptador de provedor (Claude) e contrato de resposta restrita, com simulação local de timeout, uso de tokens, custos, idempotência, limites e QA. Somente depois de orçamento independente aprovado e credencial específica configurada fora do Git/chat, realizar pequeno experimento pago EI-04.2b. Comparar baseline com variantes de texto fluente revisadas claim-by-claim; manter a mesma pauta/fatos e medir duração de áudio real em fase posterior. Não consumir os US$ 7,17 sem autorização específica. Resolver PRs pendentes em ordem; não tornar contagem de testes substituto da qualidade.
