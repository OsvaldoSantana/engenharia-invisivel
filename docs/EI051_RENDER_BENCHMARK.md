# EI-05.1 — Baseline gráfico procedural VTK

## Escopo e precedências

Execução em paralelo a EI-04.2b, conforme `docs/IMPLEMENTATION_PLAN.md`: EI-05 depende de EI-00, não do piloto pago. Base `main` do PR #14 (`0998dc1b2b6b529ce3b8341c9e05d99c5e034fd1`), árvore `9fa116c8b9460decdb17a794364f7745c09e253c` reconstruída do bundle e incrementos, sem incorporar PR #15. Nenhuma alteração em autenticação, journal, orçamento, roteiros, publicação ou Histórias da Tronqueira. Não utilizar a credencial exposta; a rotação e o status do piloto real continuam pendentes. Não repetir uma cobrança de resultado incerto.

Este incremento entrega o primeiro baseline comparável local de EI-05, não encerra EI-05. Blender EEVEE e Three.js não estavam instalados no ambiente (chromium e node disponíveis, pacote three ausente). Não instalar recursos remotos sem necessidade nem substituir um motor por números inventados. Comparação entre motores, hardware alvo, qualidade cega e custo de produção integral permanecem pendentes. O terceiro cenário é um objeto hidráulico estilizado, não um personagem nem uma animação de macaco comercial.

## Protocolo executado

- Plano `EI-RENDER-BENCH-1` vincula os três pacotes científicos pendentes, respectivos hashes, IDs de afirmação, casos extremos, limites e hashes do código/dependências. A função de avaliação já existente calcula valores por quadro. Comparação suave de estados idealizados, não dinâmica real. Pressão: 0,5–3 m de profundidade, 4.905–29.430 Pa; porta: 0,1–0,8 m, 20 N perpendicular, 2–16 N·m; hidráulica: área de entrada varia de 0,01 a 0,0001 m², saída 0,01 m², 100 N e 100 mm de entrada, ganho de 1 a 100, curso de saída de 100 a 1 mm, trabalho ideal 10 J. Não apresentar o último como instrução de levantamento de veículos.
- Geometria autoral feita de primitivas VTK (tanque, porta, pistões), câmeras ortográficas e luzes, anotação Pillow. Sem imagem generativa, CFD, simulação de atrito, voz ou áudio. Fontes instaladas localmente, identificadas por hash; não redistribuídas. Ilustração de benchmark, não assets homologados de EI-06.
- Três segundos por trecho, 90 quadros, 30 fps, 1080×1920. Área 3D de 1080×1050, composição 2D na resolução final. Dez quadros de aquecimento por processo. Nove processos individuais, ordem rotativa balanceada: P/T/J, T/J/P, J/P/T. FFmpeg H.264 libx264, veryfast, CRF 20, duas threads de encoder, yuv420p. O driver Mesa usa renderização por software.
- Tamanho, resolução, FPS, contagem de quadros decodificados e duração inspecionados por ffprobe, hash SHA-256 dos bytes. O subportão `QG-RENDER-BENCHMARK-EVIDENCE` reconstitui plano e traços e reabre os nove arquivos; nunca libera produção. O relatório é um registro do executor, não uma atestação autenticada dos tempos ou da fidelidade de todos os pixels. Nenhuma revisão científica/visual independente. A mesma geometria/câmera/texto e pipeline de codificação deverão ser preservados na comparação posterior; outra fonte, driver ou versão deve ser registrada e pode exigir bloco separado.
- Amostragem por quadro de RSS do processo e filhos; não é VRAM, PSS nem pico absoluto, pode contar páginas compartilhadas mais de uma vez. Limite amostrado de 6 GB não substitui o limite do sistema operacional. 1 GB livre é pré-requisito deste microbenchmark, não valida a exigência de 10 GB de produção. Não extrapolar os três segundos para um Short inteiro; complexidade, cenas, composição, áudio e hardware alteram os custos.

## Resultado observado

Linux/Python 3.13.5; VTK 9.6.2, EGL, llvmpipe LLVM 19.1.7, Pillow 12.3.0, NumPy 2.3.5, FFmpeg 7.1.5; 5 CPUs acessíveis, quota cgroup de 4 CPUs e limite de memória 4 GiB. Não é o notebook alvo. Não medidos energia ou VRAM.

| Cena | Repetições | Render+encode mediana (s) | Mín.–máx. (s) | Mediana do p95 por quadro (ms) | RSS amostrada máxima (MB decimal) | Setup + aquecimento + render/encode mediana (s) |
|---|---:|---:|---:|---:|---:|---:|
| Pressão | 3 | 8,535 | 8,308–8,725 | 122,24 | 689,54 | 10,743 |
| Torque | 3 | 8,154 | 8,051–8,193 | 117,73 | 688,50 | 10,286 |
| Pistões | 3 | 7,941 | 7,889–8,239 | 110,58 | 687,71 | 9,797 |

810 quadros entregues, 27 segundos de mídia de benchmark somando repetições. Total medido 74,036 s de render+encode das nove execuções concluídas. Um processo da segunda repetição da pressão foi interrompido pelo limite da ferramenta; verificou-se ausência de processos ativos, separou-se a mídia parcial e repetiu-se somente esse trabalho local, sem contar a tentativa interrompida na mediana. Não é garantia de recuperação automática. Inspeção de quadros antes do benchmark detectou conexão visual solta entre pistões e uma sobreposição de legenda; foram corrigidas. Os seis quadros extraídos da primeira repetição após codificação foram inspecionados visualmente pelo implementador. Hash de vídeo idêntico entre as três repetições de cada cena neste ambiente; não implica determinismo entre GPUs/versões. Relatório completo em `research/render/benchmark01.json`; plan SHA `35cda0003300331c6eab97e727e6c071c3c2768841d038e8d14706bafef1879d`, artifact SHA `d5b8f8d71615a5b576d3de637521b3b8d41f1a652198124414493eed7b5095d6`, SHA-256 dos bytes do relatório `eb78995e577fc3bb40d983ef4c8f6b54c7825c23ebf09e6c5c6df57caa780426`. Vídeos distribuídos como evidência local, não versionados no Git. Custo incremental de API zero; energia/custo computacional não medidos.

## QA

270 IDs distintos de testes executados com sucesso em Linux (149 do grupo A, 108 resultados individuais antes do timeout do grupo B, dois testes de portabilidade em execução separada concluída e 11 novos em execução concluída). Sem falhas ou skips contabilizados. O conjunto inclui os 259 anteriores do #14. Testes novos de plano, extremos científicos, invariantes de volume e trabalho, limites de frame, adulteração, cobertura, backend, ambiente, tempo, hash de mídia e bloqueio de produção. Probes mockados somente nos testes unitários; a inspeção real das nove mídias foi executada separadamente, e a verificação do relatório repetida. Hash SHA-256 do log agrupado `35cdbce2017e989601205ff561cd2cc64cade1eec6ed423400887b059719cfd0`. QA Windows/CI do novo incremento não executado; PR #15 não integrado neste candidato. Não chamar o subportão de QG-05 completo.

## Reprodução

Em computador autorizado, com FFmpeg/ffprobe disponíveis e uma venv separada de renderização. Verificar espaço, licença/dependências e autorização de instalação. O ambiente base continua sem VTK. Instalar somente de origem confiável; os pins representam o ambiente observado, não uma homologação Windows.

```powershell
Set-Location "$env:USERPROFILE\Projetos\engenharia-invisivel"
py -3 -m venv .venv-render
.\.venv-render\Scripts\python.exe -m pip install -r requirements.txt -r requirements-render.txt
$env:PYTHONPATH = "$PWD\src"
New-Item -ItemType Directory -Path "media" -Force | Out-Null
.\.venv-render\Scripts\python.exe -m ei.render_benchmark --directory "media/ei051-$(Get-Date -Format yyyyMMdd-HHmmss)"
```

Criar previamente apenas o diretório pai `media`; o subdiretório da execução deve ser novo. O programa não sobrescreve evidência. Não executar concorrente em máquina corporativa sem autorização. Após falha, preservar arquivos e logs, não reaproveitar resultados parciais como sucessos. A verificação com `verify_report(load(directory/'benchmark.json'), directory)` exige os nove arquivos. O cap local de mídia e o QA não alteram journal Claude. Para comparar com outro backend, implementar adaptador com exatamente o mesmo plano físico, câmera, geometria, anotação e codificação; comprovar paridade dos frames-chave e medir separadamente. Não afirmar vencedor antes de avaliação independente de qualidade e desempenho.

## Próximo incremento

EI-05.2: homologar reprodução Windows/driver/GPU no hardware autorizado e implementar backend alternativo elegível com paridade visual; três cenas × três repetições; avaliação cega de clareza e qualidade, esforço de implementação e métricas comparáveis. EI-06.1: biblioteca procedural versionada de componentes hidráulicos e mecânicos com dimensões, materiais, operações e testes geométricos. A escolha definitiva de motor requer evidências adicionais; pode-se preparar o contrato de ativos sem fixar backend. EI-04.2b continua bloqueado por rotação de chave e verificação do journal/custo.
