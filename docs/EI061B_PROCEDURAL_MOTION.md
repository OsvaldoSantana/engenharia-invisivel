# EI-06.1b - Operacoes e animacoes procedurais

## Escopo e base

Execucao paralela ao EI-04.2b, que aguarda rotacao da credencial e conciliacao de status. Main `847dc9c1471377b7db6ce1e83471b7483964d887` contem os PRs #16 e #17 e tem o mesmo conteudo da arvore `89c4339a82d8d4026816c3e656c882370f028e59`. PR #15 nao integrado e nao incluido nesta suite. Sem mudanca no piloto, journal, orcamento, API, benchmark EI-05.1 ou catalogo EI-06.1a. Nenhum efeito externo ou publicacao. Operacoes de rascunho; ainda nao e compilador generico EI-07.

## Contrato e operacoes

`research/assets/motion01.json` define tres trilhas fixas com campos exatos, alvos e pivots allowlisted e limites de opacidade/rotacao. Sem interpretador de expressoes, caminhos externos ou plugins arbitrarios. `motion.py` gera um plano preso por hash ao catalogo, benchmark, claims, modelos e codigo da animacao/worker. Interpolacao smoothstep (u*u*(3-2*u)); estados cientificos calculados pelo benchmark original, nunca interpolacao independente de grandezas derivadas. Transformacao rigida Z-up em torno da ancora da dobradica (porta e marcador juntos) com 0 a 28 graus. Opacidade local por instancia, sem mudar material original, fisica ou dimensoes. Medidas e setas vinculadas a ancoras e grandezas calculadas; tamanho da seta esquematico e nao proporcional a N. Camera fixa e escala de enquadramento independente da fisica. O renderer reutiliza fontes/atores VTK e atualiza geometria e transformacoes em todos os frames. Rotacao de cilindros fora deste contrato e bloqueada pelo worker. Nao ha animacao de enchimento, trajetoria de fluido, dinamica da porta, curso fisico de pistao ou simulacao de colisao. A troca de altura/area representa comparacao de configuracoes idealizadas; a rotacao e demonstrativa. Helpers de baixo nivel recebem somente planos/montagens reconstruidos e confiaveis; `verify_plan` e `verify` recalculam, nao confiam apenas em hash fornecido. Nenhuma garantia CAD/estanqueidade.

## Evidencia cientifica e continuidade

Tres clipes, 90 frames cada (0..89, 30 fps), 270 estados, 1.620 instancias ao longo dos frames, 990 coincidencias de datums (nao juntas reais). Cada frame possui SHA-256, estado, instancias, conexoes, ancoras, medidas, setas, claim IDs, limites e status nao autorizado. As relacoes fisicas sao conferidas em todos os frames: p=rho*g*h, perpendicularidade e produto vetorial do torque, area circular, razao de forcas e cursos e igualdade de trabalho ideal. Abertura visual da porta nao e resultado de integracao de equacoes de movimento; a forca acompanha a rotacao. Continuidade: mesma topologia/IDs/materiais/camera/conexoes; limite de movimento 0,10 m por frame para centros/ancoras e parametros, 1,1 grau por frame, delta de opacidade 0,02. Limites de interpolacao sao orcamentos geometricos do rascunho, nao velocidades fisicas, nem garantia de ausencia de artefatos. Maiores movimentos: 0,042133 m (pressao), 0,012400 m (torque), 0 m de deslocamento de centros no caso hidraulico; maior variacao de raio 0,000906421 m (pistoes); maximo 0,471890 grau/frame (porta). Nao pressupor verificacao de colisao, malha, estabilidade estrutural ou funcionamento real.

Subportao `QG-PROCEDURAL-MOTION-TRACE`: seis criterios de autoinspecao, nao libera QG-02, QG-04, QG-05, QG-06 ou QG-07. Relatorio `research/assets/motion_trace01.json` vinculado ao plano `1e9347e50c59e73032f9308c7b7c849602f5c363f48b8ff41734b3e711efc2d6`, artefato `64da516a79736a2985d964e2526c672500a70bf50a0cfa680f60006c5d8fe459`. 13 novos testes: interpolacao/pivo, limites, alteracao de trilha e plano, pressao/torque/pistoes em todos os frames, opacidade, continuidade e integridade da midia. Unitarios de evidencia mockam ffprobe; reabertura de videos reais separada.

## Midia efetivamente produzida

3 MP4, 1080x1920, H.264/yuv420p, 30 fps, 90 frames decodificados cada, sem audio. `motion_evidence.py` reconstruiu os traces e reinspecionou os 3 MP4 com ffprobe e hash de bytes. Relatorio `research/assets/motion_media01.json` SHA canonico `2548eb551eabe98e4f4bd584858f430d25a48bb62098f628d9a450248c946184`. Tempo de render/composicao/encode (inclui fechamento do encoder, exclui setup e probes): pressao 11,254 s, torque 8,715 s, pistoes 10,024 s; soma 29,993 s. Pico RSS amostrado do processo Python/VTK 453.439.488 bytes, sem FFmpeg/filhos/VRAM ou medida energetica; pode perder picos. VTK 9.6.2, Python 3.13.5, Linux llvmpipe LLVM 19.1.7. Aviso X server, renderer offscreen funcionou. Uma execucao por tema, nao benchmark comparativo de motores. Inspecao autoral de nove frames decodificados (0/45/89), textos legiveis, conexoes visiveis, setas esquematicas, sem corte evidente. Nao implica fidelidade semantica de todos os pixels, autenticidade independente dos tempos, validacao humana, retencao ou qualidade de episodio. Binarios e prancha fora do Git; fontes locais nao redistribuidas. Materiais/ativos continuam com revisao de distribuicao pendente.

## QA e reproducao

295 IDs distintos aprovados localmente: 200 no primeiro grupo, 93 resultados aprovados no segundo (interrompido por limite da ferramenta no inicio do teste de portabilidade), 2 de portabilidade em execucao separada concluida. Sem falhas ou skips nos resultados contabilizados. 282 anteriores +13 novos. Nao representa Windows ou CI remota. Portabilidade anterior do piloto nao homologa este renderer. Revisao cientifica, narrativa e visual independente, CI, Windows, comparacao Three.js/Blender, colisao, dinamica e testes de episodio completo continuam pendentes. Nenhuma despesa externa ou chamada Claude.

PowerShell em computador autorizado, checkout do PR, venv existente. Para teste offline nao ha necessidade de VTK ou credencial. Para render, ambiente grafico autorizado com `requirements-render.txt`, ffmpeg/ffprobe e fontes locais; manter separado do ambiente do piloto. Usar diretorio novo, nao sobrescrever evidencias ou reinicializar journal.

```powershell
Set-Location "$env:USERPROFILE\Projetos\engenharia-invisivel"
$env:PYTHONPATH = "src"
$python = ".\.venv\Scripts\python.exe"
& $python -m unittest discover -s tests -p test_motion.py -v
& $python -m ei.motion --report "logs/ei061b-trace-$(Get-Date -Format yyyyMMdd-HHmmss).json"
# Somente no ambiente grafico homologado, com dependencias opcionais:
$dir = "logs/ei061b-videos-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $dir -ErrorAction Stop
foreach ($scene in @("pressure", "lever", "pistons")) {
    & $python -m ei.motion_worker --directory $dir --scene $scene
    if ($LASTEXITCODE -ne 0) { throw "Render interrompido: $scene" }
}
& $python -m ei.motion_evidence --directory $dir --report "$dir/media.json"
```

Proximo EI-06.2a: expandir catalogo de forma incremental, tubos curvos/conexoes/valvula didatica, e engrenagens/transmissao com razao e sentido, validacao de dimensoes e pontos de contato, novos modelos cientificos vinculados ou manter como geometria sem claims. Nao quebrar EI-05.1/EI-06.1a/EI-06.1b; versionar catalogo novo sem alterar hashes historicos. EI-05.2 permanece paralelo. Depois EI-07: compilador restrito de cenas que consome roteiros e operacoes, sem promocao indevida. Piloto Claude permanece bloqueado ate status/credencial rotacionada e conciliacao.
