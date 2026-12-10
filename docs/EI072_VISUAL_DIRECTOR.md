# EI-07.2 — Direção visual determinística de rascunhos

## Escopo e precedência

Incremento aditivo sobre o candidato EI-07.1 PR #20 (`4be6bde93f02852f51aeca411234d6b3fde4494e`, árvore `e60ac4af075e407c813d6278c5de8d1d7e480352`). PRs #18/#19/#20 ainda abertos na consulta inicial; candidato direto contra main, precedências a integrar. PR #15 independente. Nenhum efeito sobre credencial, journal, teto do piloto Claude ou publicação. Os hashes históricos dos compiladores e modelos permaneceram idênticos. O índice EI-07.1 continua apontando para `fd829decf0ddafbf10bfb109783403cde1dfc5978aaff8e1e11dedd770d9e3e2`; a extensão HM reconstruída preserva `95254b0f397627c8b300a3a543c5eb391c23c1a263f44d4f3fa386f05c73695c`.

## Implementação

- EI-07.2.2: cada cue congelado do plano pai define uma tomada identificável com seu segmento, blocos, claims, intervalo, texto e hash. 9 planos, 45 segmentos, 148 tomadas, duração e cobertura de 18.900 frames-alvo (6.300 amostras a 10 fps) intactas. Cada tomada tem no mínimo 45 frames-alvo. Nenhuma aprovação narrativa inferida. O aumento de tomadas não equivale a 148 geometrias distintas: a composição e ênfase podem variar com a mesma trajetória.
- EI-07.2.3: câmera ortográfica derivada do ponto de vista original, quatro modos permitidos (overview/compare/detail/recap), azimute relativo limitado a ±8°, smoothstep por segmento. O enquadramento é conservador: usa raios XY e limites verticais de caixas de todas as primitivas, e extremos de medidas/setas. Escala fixa em comparações e comum a todos os objetos, sem truque de escala individual. A margem é validada em todas as amostras dos modelos EI-06.1b; maior passo de câmera 0,46814°/amostra e menor margem 29,43 px no viewport de 540×440. O modelo e câmera não reiniciam em cada cue. Não há otimização de oclusão ou câmera para ambientes arbitrários.
- EI-07.2.4: cortes explícitos nas mudanças de segmento/tipo de composição; 51 cortes, 88 fronteiras contínuas, 9 inícios. Continuidade significa câmera/estado no mesmo segmento; ênfase gráfica pode mudar numa fronteira. Saltos entre segmentos são cortes entre estados didáticos, não eventos físicos interpolados. Sem dissoluções, blur ou síntese de frames.
- EI-07.2.5: painel de duas medidas com ênfase alternada, valores sempre lidos do estado científico. Na descoberta de torque, diagramas de linhas de ação e braço/força usam o mesmo modelo `knowledge.evaluate('torque', ...)`: caso de referência 0,8 m × 20 N a 90° = 16 N·m; comparadores calculados a 0° = 0 e 0,4 m × 40 N a 90° = 16 N·m. São comparações ideais, não novas medições ou capacidade real de abertura. Setas esquemáticas, não escala de força. Em pistões, áreas, força de saída, curso calculado e trabalho ideal; sem animação do curso real. Em pressão, somente hidrostática. A mudança de foco por cue é heurística, não sincronização semântica fina.
- EI-07.2.6: registro de 3 rotas HM com hashes do plano, trace, IDs de ativos e claims próprios preliminares. Todos os seis tipos novos cobertos no registro. 9 tomadas contextuais nos planos de pressão/pistões usam a rede separada no frame 0, sem alegar que representa o macaco ou calcula pressão/vazão. Linhas representam caminho, não fluxo. Engrenagens não são inseridas na explicação de torque da porta; duas rotas próprias renderizadas em prancha, sem roteiro HM aprovado. Handoff científico e narrativo específico ainda necessário para episódios de engrenagens. Não equivale a promoção dos claims HM.
- EI-07.2.7: verificação de igualdade por reconstrução do plano completo (inclusive adulterações rehashed), cobertura, limites da câmera, fontes e estados. 296 verificações de layout (início e fim de 148 tomadas), texto dentro das regiões e sem sobreposição; cada frame dos 2 vídeos revalida a composição e pontos das setas/medidas. As verificações não provam todos os pixels, atenção ou compreensão de espectadores. Novo subgate `QG-VISUAL-DIRECTION-DRAFT` estrutural e sem release. As 15 cenas text-only do pai são substituídas por combinações de contexto/diagramas/recap e 9 cartões explícitos de limite em tomadas; unidades de contagem distintas, não medir redução percentual como melhoria de retenção.
- EI-07.2.8: 2 prévias integrais de curiosidade, torque e pistões, em 540×960, 10 fps, H.264/AAC mono 22.050 Hz. 63 + 78 s, 630 + 780 frames. 10 segmentos de locução eSpeak pt-br ajustados aos slots sem truncar; cues permanecem estimados por pesos de palavras, não alinhados ao áudio palavra por palavra. 12 frames extraídos dos MP4 reinspecionados pelo implementador. FFprobe contou frames/streams e duração; FFmpeg decodificou integralmente vídeo/áudio. A primeira prévia de pressão EI-07.1 não foi re-renderizada como episódio inteiro neste incremento. A prancha auxiliar contém 3 estados renderizados frame 45; não novos vídeos de engrenagens.

## Evidências e desempenho

- `research/scenes/director02.json`: índice de 9 planos, hashes, takes, checks e QA. Relatório integral `ei072-plans.json` fora do Git.
- `research/scenes/director_media02.json`: índice dos dois MP4, hashes, voz, medições e prancha auxiliar; cada `preview.json` integral e respectivos binários entregues separadamente.
- Linux/Python 3.13.5/VTK 9.6.2/llvmpipe. Dois renders concorrentes (LP_NUM_THREADS=2); medidas observadas, não benchmark isolado comparável. Torque 14,451 s, hidráulica 26,383 s, 269 e 679 atualizações de estado gráfico respectivamente; maior RSS amostrada do processo 487.591.936 bytes, sem filhos/VRAM. Tempo inclui criação do stage, voz, render, composição e encode, exclui construção dos planos e reinspeção. Não extrapolar para FHD ou hardware Windows. Nenhuma chamada API ou despesa externa.
- 339/339 testes distintos aprovados em uma execução completa de `python -m unittest discover -s tests -v`, 42,051 s; 324 anteriores + 15 novos, zero falhas/skips. A execução focada de 15 testes também passou (não somada). Layout optional requer dependências de render; teste skip se ausentes. A suíte de regressão contém os controles históricos.

## Reprodução local

Em ambiente autorizado, dependências core e `requirements-render.txt`, FFmpeg/FFprobe e eSpeak (pt-br), fonte local permitida. Use diretórios novos, nunca sobrescreva resultados.

```sh
export PYTHONPATH=src
python -m ei.visual_director --report director-report.json
python -m ei.director_worker --layout-check
mkdir torque pistons auxiliary
python -m ei.director_worker --directory torque --script-id NAR-db4f465f1f26e63a9401ff41
python -m ei.director_worker --directory pistons --script-id NAR-ff83268157c4d7a97ee3521f
python -m ei.director_worker --directory torque --verify
python -m ei.director_worker --directory pistons --verify
python -m ei.director_worker --directory auxiliary --auxiliary-board
python -m unittest discover -s tests -v
```

## Aceite e próximos passos

Aceite técnico local do piloto restrito: concluído. Não há homologação editorial/científica independente, de pronúncia, de Windows, CI remota, paridade de motores ou retenção. O teste não compara ganhos pedagógicos com grupos reais. A direção ainda usa regras e cues; sem reconhecimento de frases a partir da voz, close-ups seletivos com oclusão garantida, transições cinematográficas avançadas ou edição sonora final. Os claims e roteiros continuam pendentes. A extensão não libera produção ou publicação. Próximo EI-08: voz de qualidade em português, medida e alinhamento de áudio por frase/palavra, legendagem temporal, mixagem e validação de inteligibilidade; comparar amostras offline e verificar licença/custo antes de escolher TTS. Em paralelo, handoff científico HM para ampliar temas e validação de enquadramento dinâmico por backend. Integrar as precedências e repetir a suíte combinada antes da promoção.
