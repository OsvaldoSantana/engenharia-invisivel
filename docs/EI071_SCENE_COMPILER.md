# EI-07.1 — Compilador de cenas e primeira prévia audiovisual

## Escopo e linhagem

2026-12-09. Extensão do candidato EI-06.2a (PR #19, head `0b7ef32c5fae6e81ff7120e1947d48ec93432f5e`, árvore `3ff34f52e4087f3782751e3355be1675d8b5b00b`). Main ainda após #17; #18 e #19 pendentes no início. #15 de autenticação não incluído. Nenhuma chamada de provedor, gasto externo, publicação, alteração do piloto ou de suas reservas. Nenhum arquivo de geometria, física ou evidência anterior foi alterado. Alterações em QA apenas acrescentam um subportão. Artefato narrativo `bbe7dfeaa1fbb22406eda18005c54327ee0f809cfdb61721873531d5117e579e`, catálogo v1 `9135c9e15540a60651dfc6ed65b34adb2cc1dcc5c6ad1bc6549eebb33af7860a`, motion trace `64da516a79736a2985d964e2526c672500a70bf50a0cfa680f60006c5d8fe459` preservados.

## Pacotes .1–.7

- Contrato aditivo `schemas/scene_preview_plan.json`, separado de `scene_manifest.json` v1 (não é promoção de um manifesto aprovado). `scene_compiler.py` reconstrói os nove roteiros EI-04.1, os modelos, catálogo e a trilha EI-06.1b. Entrada é um objeto `script` exato de um dos rascunhos congelados; não aceita roteiro modificado ou arbitrário, nem resposta de provedor, aprovação declarada, caminhos executáveis ou código externo. A API de baixo nível recebe contexto interno reconstruído; não é fronteira de segurança contra código Python arbitrário no mesmo processo.
- Interpreta papéis, IDs de claims, blocos do handoff, ordem real do tratamento e ação solicitada. Rotas fechadas por modelo científico. Preserva texto, claims, limites, IDs, hashes, caso numérico e ordem dos cinco segmentos. Não inventa valores ou deduz semântica de linguagem livre. Compara entradas e saídas do caso à amostra final do modelo. As três famílias pressão/torque/pistões estão cobertas; seis novos tipos EI-06.2a não são usados porque os claims HM ainda precisam de handoff narrativo/científico. Não confundir 14 tipos disponíveis com 14 tipos homologados pelo compilador.
- Operações efetivas: `model_intro` (estado inicial; não alega novo corte de malha), `compare_states` (amostra monotônica do traço anterior, destaque de instância), `case_hold` (caso final exato, medidas calculadas), `text_limit` (sem modelo quando não há suporte). A ação solicitada no roteiro v1 e sua adaptação ficam registradas. Pressão em escoamento e aplicação radial de força não são simuladas. Todos os encerramentos mantêm as ressalvas em texto. 15/45 cenas são cartões explicativos, não animações físicas. Pressão estática, torque perpendicular e pistões ideais não são simulação dinâmica. Setas esquemáticas.
- Seleção automática das instâncias e câmera ortográfica herdada do modelo, sem otimização cinematográfica, movimento de câmera, composição narrativa inédita ou análise de oclusão. Cortes explícitos entre segmentos. O worker VTK aplica foco via iluminação ambiente e reusa atores por prévia. Valida hash de cada estado selecionado e câmera; reusa somente último estado renderizado (memória limitada). Não usa o MP4 anterior como fonte de pixels.
- Timeline alvo 1080×1920/30 fps, entre 45–90 s; duração nominal do roteiro, distribuição proporcional à contagem de palavras com arredondamento cumulativo inteiro. Prévia amostrada em 540×960/10 fps, cada amostra corresponde a um frame-alvo múltiplo de 3. Sem lacunas/sobreposições, limites exclusivos no final. Cartões de legenda preservam todos os tokens/pontuação, normalizando apenas espaços; duração estimada, sem alinhamento fonético. Manifesto declara áudio indisponível no momento da compilação. 9 planos, 45 cenas, 148 legendas, 18.900 quadros-alvo (630 s somados), 6.300 amostras mapeadas. Só um plano foi materializado em mídia neste incremento.
- Novo `QG-SCENE-COMPILER-DRAFT`, self-check estritamente estrutural. `verify()` reconstrói de fontes congeladas, não confia em hash autoatribuído. 15 novos testes (entrada exata/rejeição, schema, intervalos, legenda, cobertura, endpoints, caso, ordem, limites, rehash adulterado, PCM, mock FFprobe, trace). 324 IDs distintos aprovados em 4 baterias concluídas (15+200+93+16), zero erros/falhas/skips. Preservação de hashes upstream testada. Sem parecer independente ou autorização de produção; QG-02/03/04/05/06/07 completos continuam não homologados.

## Pacote .8 — evidência audiovisual efetivamente produzida

Selecionado o primeiro rascunho (curiosity, pressão hidrostática) para demonstrar o pipeline ponta a ponta. `NAR-35c3f23e44c8e8923ac2e9e9`, 67 s, 5 cenas, 16 cartões de legenda. Intervalos 0–4,6 / 4,6–16,6 / 16,6–28,7 / 28,7–49,1 / 49,1–67 s. MP4 H.264 yuv420p, 540×960, 10 fps, 670 quadros, AAC mono 22.050 Hz. 92 transições de estado renderizadas (90 na comparação, 1 intro e 1 caso); demais frames reutilizam o último estado ou cartão textual. 14,320 s de execução medida da etapa de voz+render+composição+encode (exclui montagem do contexto e inicialização da janela; não extrapolar para FHD/30 fps), RSS do processo Python/VTK amostrada máxima 360.947.712 bytes; não inclui filhos/VRAM e pode perder picos. Linux/Python 3.13.5, VTK 9.6.2, llvmpipe. O limite gráfico foi deliberadamente de prévia, não de produção final.

Voz de referência **offline**, eSpeak 1.48.15 pt-br, opcional `--scratch-voice`. Cinco segmentos inteiros gerados a partir do texto exato; PCM mono 16-bit 22.050 Hz, retiming `atempo` medido e limitado 0,65–1,55 e preenchimento de silêncio (sem cortar fala); slots vinculados ao plano estimado. 1.477.350 amostras totais; fatores reais 0,981–1,293. Isso sincroniza limites dos slots, não cada palavra/caption, nem valida naturalidade/pronúncia. Voz e duração não aprovadas para produção; EI-08 deve substituir pela medição de fala e legendas alinhadas. Sinal WAV RMS 2961,51, pico absoluto 27127 (s16); FFmpeg decodificou áudio e vídeo completos sem erro. Não houve avaliação auditiva independente. Primeira versão foi descartada após inspeção revelar mensagem interna em inglês na resolução; a versão final está em português. Cinco quadros extraídos do MP4 final inspecionados pelo implementador; 148 layouts de legenda dos nove manifestos verificados com fontes locais (teste de composição, não 148 renders 3D nem avaliação de todos os pixels).

Relatórios completos exportados fora do Git. Índices auditáveis `research/scenes/compiler01.json` e `research/scenes/preview01.json`. Hash canônico compiler `fd829decf0ddafbf10bfb109783403cde1dfc5978aaff8e1e11dedd770d9e3e2`; manifesto selecionado `1e0c6e2ba6cc3e701cb898b4bb24773835ff2e9516413561ffcbaf3d65fdd76c`; evidência completa mídia `3ce1ad0090b9c84cf4aef62949b0832afa58c290d83988b139245544c687fb57`; MP4 SHA-256 `cabea9dfd0a5ae5736bb6a2befce63d320e3dddc0d7b78bb01a7f31fc843ac85`. Reinspeção de arquivo, PCM e trace por `--verify`; não autentica origem independentemente, não comprova correspondência semântica de todos os pixels ou inteligibilidade da voz.

## Reprodução local (PowerShell; somente em equipamento/rede autorizados)

Após integrar precedências e revisar candidato, utilizar ambiente QA existente, instalar dependências gráficas opcionais em ambiente próprio quando autorizado (requirements-render.txt; FFmpeg/FFprobe no PATH; eSpeak/NG pt-br opcional). Não enviar chave ou executar piloto. Em diretório novo a cada execução, sem sobrescrever evidências:

```powershell
Set-Location "$env:USERPROFILE\Projetos\engenharia-invisivel"
$python = ".\.venv\Scripts\python.exe"
& $python scripts/check.py
if ($LASTEXITCODE -ne 0) { throw "QA reprovado" }
$env:PYTHONPATH = "$PWD\src"
$out = "logs/ei071-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $out -ErrorAction Stop | Out-Null
& $python -m ei.scene_compiler --report "$out/plans.json"
if ($LASTEXITCODE -ne 0) { throw "Compilacao reprovada" }
# Se as dependencias graficas estiverem instaladas no Python selecionado:
& $python -m ei.scene_preview_worker --directory $out
# Opcional: usar --scratch-voice na chamada anterior somente se eSpeak pt-br instalado.
if ($LASTEXITCODE -ne 0) { throw "Preview reprovado" }
& $python -m ei.scene_preview_worker --directory $out --verify
```

Para compilar isoladamente `--script caminho.json --report caminho-novo.json`, sendo JSON do objeto script congelado. `--script-id` no worker escolhe qualquer dos nove IDs. Saída padrão sem voz (não requer eSpeak); se usar voz, ambiente precisa ter eSpeak e FFmpeg. No preview silencioso, o plano continua com duração estimada. Nunca substituir arquivo de evidência pré-existente. As dependências gráficas são opcionais; ambiente QA puro não gera vídeo. Homologação do renderer em Windows, CI remota e comparação de engines pendentes. Não promover a produção/publicação.

## Próximo incremento

EI-07.2 — Direção visual e cobertura semântica: homologar novas rotas de claims e handoff para engrenagens/válvula, criar planos multishot por segmento, câmera com limites, variedade e legibilidade, testar os outros dois temas com prévia de duração integral; registrar lacunas sem fingir demonstração física. EI-08 — qualidade de voz, duração real por segmento/locução, alinhamento de legendas, mixagem, loudness e QA audiovisual. Critério: reduzir cartões estáticos onde houver cobertura científica real e obter cenas verificáveis sem programação individual. Não elevar a produção antes de revisão humana independente.
