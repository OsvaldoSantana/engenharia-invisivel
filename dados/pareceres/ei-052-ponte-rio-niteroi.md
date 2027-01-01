# Parecer de homologação — ei-052-ponte-rio-niteroi

- Revisor: muse, agente distinto do produtor (homologação independente
  pedida em 30/12/2026; autorizado pelo titular em 27/12/2026, Fase 0
  item 0.4). Este revisor não produziu o render.
- Produtor: re-render na direção prova-rigor adotada por Osvaldo em
  30/12/2026 14h08 BRT, código no PR #137 (branch rigor/ei-051-053).
- Data da revisão: 2026-12-30T18:24:03Z
- Fórmula: F4 · Título: A ponte Rio–Niterói cresce no calor? 🌉
- MP4 homologado (sha256): 5aa4b59b7ff0b1b009584e497d1e4ddc64b693b896a1a6b4c345c396274adb1b
- Roteiro (sha256): 7f1bd937ec838b0fc59c63dcc33ae550e2d1e3b466ee3cbeeccf066771bab26c — conferido com roteiros/ei-052-ponte-rio-niteroi.json na main (inclui a declaração direcao_arte do PR #136)
- Relatório do render (sha256): 680880bdfd8e84e931cd057595e5710988cc758779dcf388db4f473e0993944c
- QA técnico do render: aprovado nos 16 itens, sem reprovas (conferido
  item a item no relatório; problemas_de_conta e problemas_de_legenda
  vazios)

Limitação declarada: revisor e produtor são agentes do mesmo
fornecedor/família de modelo (Muse), embora agentes distintos e este
revisor não tenha produzido o render — erros e vieses correlacionados
são possíveis. Não é auditoria externa nem revisão humana. Para
EI-051–053, este parecer substitui o do PR #140, em que revisor e
produtor eram o mesmo agente.

## Fatos — aprovado

Contas refeitas pelo revisor: ΔL = 13.290 m × 12×10⁻⁶/°C × 20 °C = 3,1896 m ≈ 3,19 m na hipótese declarada de peça única; trecho de exemplo 125 m × 12×10⁻⁶ × 20 = 0,030 m = 3 cm. Extensão 13,29 km, 8,83 km sobre a água e inauguração em 1974 com fonte no roteiro; estrutura mista (concreto protendido + trecho central metálico) e ΔT de 20 °C são exemplo, não medição — ressalva na fala, na placa "exemplo ≠ medição da ponte" e na legenda. Desenho esquemático, sem escala, declarado na tela.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 82.69 s, LUFS integrado
-16.0, pico -3.5 dBTP, trechos pretos
0, congelamentos 0,
decodificou inteiro. Folha de quadros, capa e frame de 1 s extraído
pelo revisor do MP4 exato conferidos visualmente. Ponte longa sobre a baía reconhecível sem etiqueta no frame de 1 s: tabuleiro reto com pista e veículos, pilares repetidos dentro da água, vão central destacado; o nome Rio–Niterói é contexto de placa, conforme a regra. Folha: sol/calor, placa da conta ΔL, ressalva visual, palavra gigante, cena numerada, fundo claro quente e assinatura completa (faixa tinta/grade/Capitão/carimbo/@).
Ressalva: não ouvi o áudio dos bytes exatos; a aprovação se apoia no
QA técnico e na linha do tempo do relatório.

## Direitos — aprovado

Desenho procedural próprio, voz Piper (dataset CC0, repo MIT), fonte
Inter (OFL), som sintetizado por código próprio. Nenhuma foto ou
imagem de terceiros. Declaração de animação em código com voz
sintética na legenda.

## Conclusão

Homologado para publicação, nas ressalvas acima. Nada foi publicado
por esta revisão; fila intercalada intocada. Revogar com
`"revogada": true` em `dados/homologacoes.json` se qualquer hash mudar.
