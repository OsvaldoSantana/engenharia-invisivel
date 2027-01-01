# Parecer de homologação — ei-050-baldes-piscina-olimpica

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: render local prova-rigor desta rodada (30/12/2026), a
  partir da branch rigor/ei-050-piscina (PR #139)
- Data da revisão: 2026-12-30T17:51:54Z
- Fórmula: F6 · Título: Quantos baldes enchem uma piscina olímpica? 🏊
- MP4 homologado (sha256): 1bce505405409cb3f91ebb20a192ad6b50601511599b453dc058ec6ffbbff4a0
- Roteiro (sha256): 57f873873a4d4ba6dcb3a1d7fe5b9b65664031af7e29483ece98d2fb2723319f — conferido com roteiros/ei-050-baldes-piscina-olimpica.json (fala e visual do MP4 são os deste roteiro)
- Relatório do render local (sha256): 3c24064e5ee851e957adcaadabbc1d5abafe0362b005bcadac57e9fe8ef19aef
- QA técnico do render local: aprovado nos 16 itens, sem reprovas

Limitação declarada: produtor e revisor são do mesmo fornecedor de
modelo e, nesta rodada, o mesmo agente produziu o render e fez esta
verificação (atribuição expressa da rodada, com piso de publicação
às 16h52 BRT). Não é auditoria externa nem revisão humana; uma
segunda homologação por agente distinto antes de publicar continua
bem-vinda e, se feita, substitui este parecer.

## Fatos — aprovado

Contas refeitas: 50 × 25 × 2 m = 2.500 m³ = 2.500.000 L; ÷ balde de
10 L = 250.000 baldes; a 1 balde/min sem parar, 250.000 min ≈
173,6 dias, dito "perto de cento e setenta e quatro dias" na fala e
"174 DIAS" na tela. Com a fundura atual de 2,5 m: 50 × 25 × 2,5 =
3.125 m³, ou 312.500 baldes. Fontes no roteiro: World Aquatics
(50 × 25 m; fundura mínima atual de 2,5 m em Olimpíada/Mundial) e
mínimo clássico de 2 m das FINA Facilities Rules 2021–2025.
Ressalvas na fala e na legenda: fundura de 2 m é o exemplo clássico,
balde de 10 L e ritmo de 1/min são hipóteses declaradas, piscina
real tem borda/escada/nível abaixo da borda e a conta é da caixa
ideal, desenho sem escala. Fala de continuidade corrigida para a
intercalação: "Igual na telha de barro, a água de novo aprontou
quietinha, sem fazer barulho." — sem referência a episódio passado.

## Audiovisual — aprovado

1080×1920, h264/aac, 30 fps, 84,1 s, LUFS integrado -15,9, pico
-3,1 dBTP, trechos pretos 0, congelamentos 0, decodificou inteiro,
legenda completa e em ordem. Folha de quadros das 21 cenas e capa
(1,5 s) extraídas do MP4 exato e conferidas visualmente: direção
prova-rigor aplicada — piscina olímpica reconhecível pela geometria
(10 raias com boias, blocos de partida numerados, bandeirinhas de
costas, escada de inox, azulejos), baldes reconhecíveis, fundo
claro quente, cena numerada com palavra gigante, placas, faixa
tinta com grade/Capitão Prancheta Viva/carimbo, planos variados
(geral oblíquo, planta, corte, close, comparação, caixa) e legenda
legível na placa tinta. Payoff "250 MIL BALDES" aos 36,9 s.
Ressalva: não ouvi o áudio dos bytes exatos; a aprovação se apoia
no QA técnico e na linha do tempo do relatório.

## Direitos — aprovado

Desenho procedural próprio, voz Piper (dataset CC0, repo MIT), fonte
Inter (OFL), som sintetizado por código próprio. Nenhuma foto ou
imagem de terceiros. Declaração de animação em código com voz
sintética na legenda.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com
`"revogada": true` em `dados/homologacoes.json` se qualquer hash mudar.
