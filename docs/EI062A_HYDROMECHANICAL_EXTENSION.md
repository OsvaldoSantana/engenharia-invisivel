# EI-06.2a — Extensão hidráulica e mecânica procedural

## Escopo e compatibilidade

Base exata do candidato #18 `a1883e7e7b0503331bf4d2b1ea93f74978d151e1`, árvore `e2b248e85bd60802e5f9d663ffc2017701c035fe`. Este incremento acrescenta seis geradores em catálogo EI-HYDROMECH-2. Não substitui `assets.py`, `motion.py`, `render_benchmark.py`, os catálogos v1, seus vídeos ou seus registros. Reutiliza o membro cilíndrico v1 como eixo. Apenas os registros do enum/allowlist QA existentes são estendidos. Sem efeitos externos, sem credencial, sem alterar o piloto financeiro ou a política.

| Pacote | Entrega | Limite |
|---|---|---|
| EI-06.2a.1 | Tubo anular reto e curva plana de 90°, raios internos/externos em m e tangentes analíticas nas extremidades | Não são tubulações dimensionadas para pressão. |
| EI-06.2a.2 | Luva e tê; rede com sete instâncias, seis pares de portas e três terminais | Cascas do tê se intersectam; não é união booleana ou junta certificada. |
| EI-06.2a.3 | Gaveta idealizada, obturador com curso limitado e vista frontal do lúmen | Não calcula perda de carga, vazão, vedação ou capacidade. Não usar posição parcial como previsão de vazão. |
| EI-06.2a.4 | Engrenagem externa parametrizada por dentes inteiros, módulo em m, espessura; extrusão de contorno trapezoidal didático | Não é perfil evolvente ou geometria apta a fabricar. |
| EI-06.2a.5 | Trem simples de 2 a 5 rodas, círculos primitivos nominais tangentes; eixos do catálogo anterior | Não é transmissão composta, planetária ou dimensionamento de carga. |
| EI-06.2a.6 | Razão angular assinada e fase cinemática, 20 rpm na entrada, 18/36 ou 18/27/36 dentes | A fase é uma relação nominal; não comprova ausência de interferência de dentes. |
| EI-06.2a.7 | Subgate QG-HYDROMECH-EXTENSION, rastreabilidade e revalidação de parâmetros, malhas, portas e estados | Autoinspeção estrutural, ciência preliminar; não autoriza produção. |
| EI-06.2a.8 | Três MP4 locais, 90 quadros cada, 1080×1920/30 fps, 9 s no total | Sem locução, áudio ou avaliação independente. |

## Ciência e contratos

Referências consultadas em 09/12/2026: DOE-HDBK-1018/1-93, capítulo *Valves*, reprodução em https://engineeringlibrary.org/reference/valves-doe-handbook (gaveta, abrir/fechar, não regular); CMU, *Introduction to Mechanisms*, capítulo 7 §7.6.1 https://www.cs.cmu.edu/~rapidproto/mechanisms/chpt7.html (razão por dentes, sentido em contatos externos, intermediárias); KHK https://khkgears.net/new/gear_knowledge/the-first-step-of-mechanism-design-using-gears/ (parâmetros e cinemática nominal de engrenagens). Quatro claims HM preliminares, distintos dos pacotes científicos EI-03 anteriores. Revisão de especialista pendente. Sem reproduzir imagens de terceiros. As fontes não homologam as malhas deste projeto.

- Porta: posição XYZ, normal unitária exterior, raio interno. Pareamento de posição, oposição de normais e mesmo raio, tolerância 1e-8 m para coordenadas/raio e 1e-8 adimensional para normais. Uma conexão por porta e terminais esperados na rede demonstrativa. Não significa estanqueidade; a luva não representa rosca/vedação.
- Curva: centro (0,R,0), caminho (R sen t,R(1-cos t),0), 0 ≤ t ≤ pi/2, comprimento analítico pi R/2; malha discretizada em 32 segmentos, anéis com 48 lados, tangentes de extremidade exatas. Casca individual fechada por anéis nas extremidades. O tê usa duas cascas sobrepostas; não é uma malha única com interior unido.
- Gaveta: 21 quadros com passagem disponível, 48 em transição indeterminada e 21 isolados; caminho principal permanece disponível. O traço ciano representa caminho disponível, não água em movimento. A posição parcial da gaveta não indica porcentagem da vazão. Vazão/pressão ficam nulas. 135 mm de curso no modelo didático; deslocamento máximo 4,132 mm por quadro.
- Engrenagens nominais externas: r=m*z/2, distância de centros r1+r2 e omega2/omega1=-z1/z2; fase nominal com oposição dente/espaço. O par 18/36 recebe +20 rpm e entrega -10 rpm; o trem 18/27/36 recebe +20, intermediária -13,333, saída +10 rpm. Relação de redução em módulo 2:1 nos dois casos. Convenção Z+, anti-horário visto do +Z. Intermediária simples cancela no produto de razões em módulo. Passo angular máximo 4°/quadro. Sem validação de contato, resistência, eficiência, folga, colisão, fabricação ou transmissão de potência real. Marcadores visuais acompanham as rotações.
- Metadados congelados `research/assets/hydromech02.json` e `hydromech_media02.json`. `hydromech_trace02.json` contém o plano, relatório e hashes de todos os frames. Catálogo com parâmetros e materiais fechados; apenas funções permitidas, sem caminhos de modelo, execução de expressões ou DSL arbitrária. A geometria é neutra; o adaptador gráfico é VTK. Report reconstruído por hash, autorização de produção/publicação falsa. Proveniência de licença: geração procedural do projeto, distribuição pendente de revisão.

## Evidência e reprodução

Linux, Python 3.13.5, VTK 9.6.2, llvmpipe. VTK, Pillow, NumPy, psutil, FFmpeg/libx264 e FFprobe opcionais (`requirements-render.txt` já existente). Base QA não requer os binários de vídeo. Execute em ambiente autorizado com dependências existentes:

```
python scripts/check.py
# Linux/macOS, configure PYTHONPATH=src (no PowerShell: $env:PYTHONPATH='src').
python -m ei.hydromech --report logs/hydromech-local.json
# Em um novo diretório local existente, ex. media/hydromech-new:
python -m ei.hydromech_worker --directory media/hydromech-new --scene hydraulic_branch
python -m ei.hydromech_worker --directory media/hydromech-new --scene gear_pair
python -m ei.hydromech_worker --directory media/hydromech-new --scene gear_idler
python -m ei.hydromech_evidence --directory media/hydromech-new --report logs/hydromech-media-local.json
```

Não sobrescreva relatórios ou mídias existentes. Renderizador reusa atores; FFprobe decodifica os 90 quadros e verifica resolução, FPS, duração, codec, áudio ausente; o verificador reinspeciona os três arquivos e compara hash, recibos e escopo do relatório. Não autentica os tempos nem a fidelidade de todos os pixels. As nove imagens de verificação (quadros 0,44,89 por cena) são extraídas dos MP4 finais e inspecionadas pelo implementador. Não foi feita avaliação independente. Nenhum custo externo nesta execução. Não confundir RSS amostrada do Python com memória total/VRAM, ou extrapolar os tempos para episódio inteiro.

- Plano `678d9af6cdf6901715d0f2e0bf26277bfd92a2163980b1323eddf3f429b74575`; relatório `95254b0f397627c8b300a3a543c5eb391c23c1a263f44d4f3fa386f05c73695c`; evidência mídia `9ef5a5c675cdce45c83c62be7e2520ef8bd7f056082e1a954b394c1fcffdb3ef`. Tempos render+compose+encode 6,713 s hidráulica, 3,071 s par, 3,761 s intermediária. Soma 13,546 s; maior RSS amostrada 436.375.552 bytes, sem processos filhos.
- 270 quadros, 540 verificações de pares de portas (seis por quadro hidráulico), 270 de pares de círculos primitivos (um e dois por quadro mecânico), kinemática e fase por quadro. Malhas individuais com arestas em exatamente duas faces e áreas não nulas nos casos de teste. Sem verificação de interseções globais.
- 309 IDs distintos aprovados: primeira execução `scripts/check.py` interrompida por limite do ambiente após 270 resultados individuais `ok`; segunda bateria de três módulos concluiu 42 testes, três repetidos, 39 novos. 14 testes do incremento (todos dentro dos 309); também concluíram isoladamente. Zero falhas/skips nos resultados contados. Reconstituídos hashes antigos de EI-06.1a `9135c9e15540a60651dfc6ed65b34adb2cc1dcc5c6ad1bc6549eebb33af7860a` e EI-06.1b `64da516a79736a2985d964e2526c672500a70bf50a0cfa680f60006c5d8fe459`.
- Binários de vídeo não incluídos no Git; pacote de evidências distribuído separadamente. Windows e CI remota não executados. PR #15 independente, não incluído na suíte, e piloto real Claude permanece bloqueado até nova chave e reconciliação; não reinicializar journal.

## Próximo incremento

EI-07.1: compilador de cenas determinístico com allowlist, escolha de componente/trilha a partir de roteiro e claim IDs, cronologia por quadros, orçamento de recursos, relatório de cobertura por trecho e preview. Não permitir saída narrativa livre transformar-se em execução de código. Primeiro reaproveitar os três temas EI-03/04 com ciência disponível; novos claims HM só entram em roteiros após handoff/revisão científica. Comparar motores EI-05.2 em paralelo; ampliar catálogo apenas por demanda medida, sem fixar engine. Aceite: um roteiro congelado compila para timeline e preview verificáveis, sem publicação nem consumo externo.
