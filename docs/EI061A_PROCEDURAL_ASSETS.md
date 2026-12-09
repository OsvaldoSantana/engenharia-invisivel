# EI-06.1a - Biblioteca procedural independente do motor grafico

## Escopo e base

Incremento paralelo ao EI-04.2b bloqueado (credencial e conciliacao). Base exata do PR #16, head `34f3c3369a59a7ea1df8616e6396b1a0faf2fd7b`, arvore `2d1fb0fd64c5ffb1f600dfb1e5c95f2a2726d8f7`. PR #15 independente e nao incorporado. Nenhuma mudanca ao plano, codigo, evidencias ou resultados do benchmark EI-05.1; nenhum efeito externo, gasto, publicacao, inferencia ou acesso a credenciais. EI-05.2 comparacao de backends continua pendente. Esta e a entrega inicial de ativos geometricos, nao o compilador de cenas, animacao, glTF/GLB ou acabamento final.

## Contrato

`research/assets/catalog01.json`: 8 geradores autorais de primitivas (plate, open_tank, liquid_block, round_member, fluid_link, door_leaf, hinge_pin, marker), 5 materiais RGB/opacidade, dimensoes e coordenadas em metros, sistema destro Z-up, versao 1, origem procedural do projeto e status `internal_use_distribution_review_pending`. O status nao afirma licenca aberta ou direitos de distribuicao verificados. Nenhum asset, textura, fonte ou malha de terceiros redistribuido no catalogo. A implementacao usa codigo fechado de geradores, nao expressoes executaveis em dados. Nomes, parametros, limites, material, IDs, origem, campos extras e numeros finitos validados. Transforms por translacao, cilindros Z ou X allowlisted; sem rotacao arbitraria. Material e geometria separados de camera. Entrada de `instantiate` e `connection` deve ser o catalogo validado e registros gerados internamente; dados externos devem passar pelo carregador e reconstruir/validar o relatorio. Nao usar tais helpers como validador generico de malhas externas. Hash do catalogo e hash do codigo vinculados ao relatorio; verificacao reconstroi a cadeia, nao aceita apenas hash fornecido pelo chamador.

O gerador usa plano EI-05.1 (hash `35cda0003300331c6eab97e727e6c071c3c2768841d038e8d14706bafef1879d`), claims e modelos EI-03. Tres cenas x frames amostrados 0,45,89 = 9 montagens. 8 tipos, 54 instancias, 63 primitivas, 33 conexoes por coincidencia de datums (1e-9 m); 9 placas e 24 membros cilindricos. Mesma definicao parametrizada, nao 54 ativos independentes. Conexoes nao sao juntas de engenharia, verificacao de colisao ou certificacao de estanqueidade. Reservatorio recortado e volume estatico; altura da superficie e do datum usam mesma escala em metros. Porta com eixo fixo, coordenada do marcador a distancia r do eixo, forca perpendicular pressuposta, sem rotacao ou atrito. Pistoes com raio sqrt(A/pi) em metros, mesmos raios do fluido/pistao; ligacao azul intersecta intencionalmente os volumes liquidos pelos datums axiais; nao e flange real. Curso e trabalho calculados, nao animados. Estado comparativo, nao dinamica temporal. Mantem limitacoes e claim IDs da ciencia sem aprovar QG-02. Sem capacidade nominal, instrucoes de dimensionamento ou levantamento de cargas.

## QA e evidencias

Subportao `QG-PROCEDURAL-ASSET-CATALOG`: somente autoinspecao estrutural e geometrica; nao libera QG-04/05/07, revisao cientifica, producao ou publicacao. 12 testes novos: cobertura e reuso, procedencia/licenca/limites, gerador externo e campo extra, unidade, duplicata, dimensoes nao finitas/booleanas, paredes invalidas, link curto, distancia ao eixo, profundidade, area e trabalho, conexoes deslocadas, adulteracao mesmo com hash recalculado, bloqueio de portao completo. 270 testes de regressao existentes e 12 novos = 282 aprovados em quatro execucoes (198 + 59 + 13 + 12), sem falhas/skips; Linux/Python 3.13.5. Base nao inclui PR #15. Nao representa Windows ou CI remota. `asset_preview.py` e adaptador VTK opcional que consome exclusivamente o relatorio reconstruido. Seis PNGs 760x630 e prancha 1600x2440 gerados, reabertos, dimensoes e hashes conferidos. VTK 9.6.2, llvmpipe; aviso inicial X server sem impedir render. Inspecao autoral da prancha: marcador de datum junto ao piso, ponto de aplicacao visivel e conexao hidraulica visivel nos extremos. Nao mede fidelidade de cada pixel, geometria CAD, retencao ou qualidade independente. `research/assets/preview01.json` e metadados dos arquivos efetivamente renderizados, arquivos binarios entregues fora do Git. Nao compara motores, nem executa animacao completa. Fontes locais somente para a prancha, nao redistribuidas. O futuro adaptador Three.js/Blender deve preservar unidades, eixos, conexoes e materiais, com teste de paridade.

## Reproducao (PowerShell em checkout autorizado)

Usar a venv existente e conferir commit; nao precisa da chave Claude. Instalar dependencias graficas opcionais apenas se permitido na maquina e se ausentes; sem alterar ambiente de producao. `requirements-render.txt` do EI-05.1 nao mudou. Usar diretorio novo para cada exportacao; nao alterar journal do piloto.

```powershell
Set-Location "$env:USERPROFILE\Projetos\engenharia-invisivel"
$env:PYTHONPATH = "src"
$python = ".\.venv\Scripts\python.exe"
& $python -m unittest discover -s tests -p test_assets.py -v
& $python -m ei.assets --report "logs/ei061a-catalog-$(Get-Date -Format yyyyMMdd-HHmmss).json"
# Em ambiente grafico autorizado, com requirements-render.txt e fontes locais:
& $python -m ei.asset_preview --directory "logs/ei061a-previews-$(Get-Date -Format yyyyMMdd-HHmmss)"
```

Proximo EI-06.1b: operacoes de animacao allowlisted, trajetorias e interpolacao com limites, ancora de pivo, demonstracao de fluxo apenas onde modelo fisico autoriza, aplicacao de forca, destaque e medida, continuidade temporal e testes de geometria em cada frame. EI-06.2: expandir biblioteca (tubos curvos, valvulas, engrenagens e transmissoes), homologar ativos de cada pauta; EI-05.2 comparacao entre engines em paralelo. EI-07 nao libera cenas sem os portoes e evidencias necessarios. Nao executar canary/remaining sem resolver credencial e estado financeiro.
