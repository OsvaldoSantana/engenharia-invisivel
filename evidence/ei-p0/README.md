# Engenharia Invisível — microbenchmark EI-P0

Demonstração experimental original de pressão hidrostática por geometria 3D procedural, criada em 07/12/2026. Nenhuma API de imagem, nenhuma imagem de referência reutilizada, nenhum áudio. O tanque aberto em corte representa uma sequência idealizada de estados de equilíbrio; não é CFD, dimensionamento, nem instrução de instalação. A pressão manométrica é p = rho*g*h, com rho=1000 kg/m³ e g=9,81 m/s². h é a profundidade do sensor abaixo da superfície.

## Reprodução

Requisitos: Python 3, dependências Python em `requirements.txt`, FFmpeg e FFprobe no PATH, fonte DejaVu Sans instalada (Arial é alternativa no Windows), contexto OpenGL/EGL compatível. Ambiente testado: Linux, VTK 9.6.2, Mesa llvmpipe via EGL, cgroup limitado a 4 CPUs; sem GPU dedicada. Não foram testados Windows, Blender nem Three.js. A primeira tentativa de conexão com X11 emitiu aviso; o fallback EGL funcionou. Para Linux headless, instale as bibliotecas EGL/Mesa conforme o ambiente. Os tempos não incluem instalação ou download de dependências.

```sh
python -m venv .venv
# Ative o ambiente conforme seu sistema.
python -m pip install -r requirements.txt
python render.py --width 720 --out pressao_720.mp4 --metrics nova_medicao_720.json
python render.py --width 1080 --out pressao_1080.mp4 --metrics nova_medicao_1080.json
ffprobe -v error -count_frames -show_streams pressao_1080.mp4
```

O script gera 180 quadros a 30 FPS, envia RGB por pipe ao FFmpeg e produz MP4 H.264/yuv420p. A área 3D é 1080×1060 na saída 1080×1920; o restante é composição 2D. A renderização, leitura dos pixels, composição e codificação foram medidas em uma execução por resolução. Não generalizar o benchmark para cenas complexas, renderização 3D de tela inteira ou produção em escala. `benchmark_*.json` contém os resultados observados e a inspeção ffprobe dos arquivos originais. O teste de fórmula, crescimento monotônico, formato, duração e quantidade de frames passou. A renderização não inclui geração de roteiro, voz, montagem de múltiplas cenas ou distribuição.

## Referências técnicas

- OpenStax, University Physics Volume 1, seção 14.1: https://openstax.org/books/university-physics-volume-1/pages/14-1-fluids-density-and-pressure
- VTK, documentação de seleção de backend: https://docs.vtk.org/en/v9.7.0/advanced/runtime_settings.html
- FFmpeg: https://ffmpeg.org/ffmpeg.html
- FFprobe: https://ffmpeg.org/ffprobe.html

O código cria seus próprios modelos por primitivas. Não inclui fontes, assets ou binários de terceiros; observe as licenças das dependências se redistribuí-las.
