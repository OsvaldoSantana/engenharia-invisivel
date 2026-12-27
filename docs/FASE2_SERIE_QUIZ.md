# Fase 2 — série nomeada (E5) e "Isso aguenta?" (E6) (27/12/2026)

Experimentos E5/E6 do planejamento, autorizados pelo titular em 27/12/2026.
Branch `fase2/serie-quiz`, sem publicação: postar é do agente principal, na
cadência de 1.000 Views ou 24 h. Bio intacta; nenhum roteiro homologado
(EI-006, 025, 007, 022, 008, 024, 002, 009) foi tocado.

## E5 — Série "Raio-X da sua casa"

Invólucro de postagem, não de render: título, legenda, comentário fixado e
capa são montados por `src/ei/producao/serie.py` a partir do roteiro, sem
alterá-lo. O módulo entrou no `FORA` de `estoque.py` (não desenha nada),
então aplicar a série num vídeo pronto não muda `versao()` do estoque, não
quebra hash de roteiro e não invalida homologação. É o mesmo raciocínio do
comentário fixado da Fase 0: ato de postagem, custo marginal zero.

Padrão:

- **Título:** `Raio-X da sua casa #NN: <título do roteiro>` (conferido ≤ 100
  caracteres, limite do YouTube).
- **Legenda:** título da série, descrição do roteiro (com as ressalvas),
  CTA de série ("Segue o Engenharia Invisível pra ver o próximo raio-x da
  sua casa. 🏠"), declaração de mídia sintética, pergunta binária e até 5
  hashtags (`#engenharia #casa #raioxdasuacasa #<tema> #engenhariainvisivel`).
- **Comentário fixado:** `Raio-X da sua casa #NN · <pergunta binária> Fonte:
  <fonte curta>.` Quando o roteiro já traz `comentario_fixado` (lote 3), ele
  é reaproveitado com o prefixo da série.
- **Capa 1080×1920:** faixa amarela no topo com `RAIO-X DA SUA CASA #NN`
  (y 130–300), gancho curto em branco com contorno no centro (y 760–1160),
  assinatura `ENGENHARIA INVISÍVEL` em y 1560, nada abaixo de y 1680
  (interface do Reel). Fundo: quadro do vídeo aos ~1,5 s escurecido ou
  raio-x procedural. `serie.desenhar_capa()` desenha; a especificação
  completa sai em `pacote()['capa']`.
- **Numeração:** é da série, não da fila. Posts fora da série entram no meio
  sem renumerar; episódio novo da série pega o próximo número livre.

Próximos 6 temas domésticos ainda não homologados, na ordem da fila atual
(depois dos 8 homologados). Pacote pronto de cada um:
`PYTHONPATH=src python -m ei.producao.serie <id>` (com `--capa capa.png`
desenha a capa).

| # | Vídeo | Título de postagem | Comentário fixado |
|---|---|---|---|
| #01 | ei-004-pilar-redondo-ou-quadrado | Raio-X da sua casa #01: Pilar redondo ou quadrado: qual aguenta mais? 🟠🟦 | Raio-X da sua casa #01 · O pilar da sua casa é redondo ou quadrado? Fonte: Euler (flambagem); TxDOT Hydraulic Design Manual. |
| #02 | ei-010-macaneta-longe-da-dobradica | Raio-X da sua casa #02: Por que a maçaneta fica longe da dobradiça? 🚪 | Raio-X da sua casa #02 · Você já empurrou uma porta do lado errado: sim ou não? Fonte: NASA Glenn (torque = força × distância). |
| #03 | ei-029-chuveiro-pouca-agua | Raio-X da sua casa #03: Por que MENOS água deixa o chuveiro MAIS quente? 🚿 | Raio-X da sua casa #03 · Aí em casa, registro aberto ou quase fechado? Fonte: USP/GREF; Cemig. Testa a temperatura antes do banho. |
| #04 | ei-011-torneira-pingando | Raio-X da sua casa #04: Quanta água uma torneira pingando joga fora? 🚰 | Raio-X da sua casa #04 · Torneira pingando aí: você conserta na hora ou deixa pra depois? Fonte: USGS (gota de torneira = 0,25 mL). |
| #05 | ei-030-degrau-diferente | Raio-X da sua casa #05: Por que um degrau diferente derruba a gente? 👣 | Raio-X da sua casa #05 · Qual escada já te pegou: a de casa ou a da rua? Fonte: Applied Ergonomics (degrau 1 cm mais alto); NBR 9077. |
| #06 | ei-012-elevador-vazio-quer-subir | Raio-X da sua casa #06: Por que o elevador vazio quer SUBIR? 🛗 | Raio-X da sua casa #06 · Você mora em prédio com elevador: sim ou não? Fonte: TK Elevator (contrapeso de 40% a 50% da carga). |

Exemplo de legenda pronta (#01, gerada pelo código):

> Raio-X da sua casa #01: Pilar redondo ou quadrado: qual aguenta mais? 🟠🟦
>
> Mesma área de concreto, quatro rounds: peso, pilar comprido, o que acontece por dentro e correnteza. As contas são de modelo ideal; no pilar de verdade, quem escolhe é o projeto.
>
> Segue o Engenharia Invisível pra ver o próximo raio-x da sua casa. 🏠
>
> Animação feita em código, com voz sintética. Engenharia do dia a dia, sem fórmula decorada: só a conta e o desenho.
>
> O pilar da sua casa é redondo ou quadrado?
>
> #engenharia #casa #raioxdasuacasa #pilar #engenhariainvisivel

Leitura do E5 (critério do planejamento): 6 posts da série; manter o
invólucro se follows/1.000 views dos posts da série superar os posts fora de
série no mesmo período. Registrar série/número no registro de cada post —
sem isso a leitura mistura série com fórmula e CTA.

## E6 — "Isso aguenta?" #01: a rede de dormir

Formato F2 interativo: pergunta binária, **pausa antes da conta** (cena 2:
"Pausa o vídeo e comenta seu chute"), raio-x da decomposição de forças,
conta, barra de carga até o veredito e CTA de série após o payoff.

- **Roteiro:** `roteiros/ei-036-isso-aguenta-rede.json` (20 cenas, F2),
  validado por `roteiro.validar` e `fatos.conferir` (sem problemas).
- **Cena:** módulo novo `src/ei/producao/cenas_rede.py` (registro automático
  de `cenas_*.py`; vídeo que não usa a cena não é refeito), reusando
  `boneco` e `veredito` genéricos. Modos incluem `aposta`, `pausa` e
  `barra` (barra de carga com marca de um peso inteiro).
- **Conta:** pessoa de 80 kg parada, rede simétrica, corda a 30° da
  horizontal: T = peso/(2·sen30°) = **80 kgf em cada gancho** — o peso
  inteiro, não metade. A componente pra parede é 69 kgf. Esticada a 15°:
  **155 kgf por gancho**, 1,93× o peso. Fontes no roteiro: OpenStax,
  University Physics v. 1, cap. 12 (equilíbrio estático) e manual de
  fabricante de rede (ângulo ideal de 30° a 45°; bucha adequada à parede).
- **Ressalvas na fala e na descrição:** conta de papel com a pessoa parada;
  sentar de uma vez e balançar somam força; a conta não aprova parede,
  gancho nem bucha — quem decide a fixação é o profissional.
- **Enquete de Stories (antes do Reel, pra colher a aposta):**
  - Pergunta: `Isso aguenta? 🪢 Rede com uma pessoa de 80 kg: cada gancho sente…`
  - Opções: `Metade do peso (40 kg)` | `O peso inteiro (80 kg)`
  - Texto do Story: "ISSO AGUENTA? #01 / Rede com uma pessoa de 80 kg. /
    Cada gancho sente quanto? / [enquete] / Resposta no Reel de hoje.
    Comenta seu chute antes!"
- **Comentário fixado:** "Isso aguenta? #01 · Você chutou metade ou o peso
  inteiro? Fonte: OpenStax, University Physics v. 1, cap. 12 (equilíbrio
  estático); ângulo de 30° de manual de fabricante de rede. Conta de papel,
  pessoa parada: balanço e tranco aumentam a força, e quem decide a fixação
  é o profissional."
- **Pacote de postagem:** `PYTHONPATH=src python -m ei.producao.serie
  ei-036-isso-aguenta-rede` devolve título, legenda, fixado, enquete e
  especificação de capa (faixa `ISSO AGUENTA? #01`).
- **Render local feito** (27/12/2026): MP4 1080×1920, 84,4 s, QA técnico
  aprovado em todos os itens (LUFS −16,3; pico −2,3 dBTP; sem preto nem
  congelamento; contas e legenda conferidas), capa e metadados em
  `~/workspace/engenharia-invisivel-post/isso-aguenta-01/`
  (sha256 do MP4 `db673b81…d0c3`, roteiro `a57e4f62…afd`). Quadros
  conferidos em folha de contato: aposta, pausa, barra de carga e veredito
  legíveis. Falta a homologação independente sobre esse MP4 exato.

Leitura do E6: formato recorrente se comentários/1.000 superar a base
(~0,7) sem piorar skip, em 4 posts. Este é o episódio 1; os próximos reusam
`aposta`/`pausa`/`barra` com outro objeto doméstico.

## Posição sugerida na fila

O EI-036 **não entrou** em `config/canal.json` neste PR: ele ainda precisa
de homologação independente sobre o MP4 exato, como qualquer vídeo da fila.
Sugestão: inserir logo depois dos 8 homologados e do EI-021 (posição 10,
antes do EI-027), como primeiro F2 interativo — a fila já tem F2 nas
posições 3 e 7, e o quiz testa comentário de posição sem deslocar
homologado. Se a homologação atrasar, a fila pula para o próximo homologado,
sem travar a cadência. Inserir na fila é decisão do titular/agente principal
no merge, junto com o registro da série nos posts E5.

## Testes

`tests/test_serie_quiz.py` (8 testes): candidatos na ordem da fila e fora
dos homologados, pacote completo sem tocar no roteiro, recusa de numeração
sem registro, `serie.py` fora do hash de estoque, portões do roteiro do
quiz, conta do veredito, mecânica (binária → pausa → conta → veredito → CTA
→ loop) e enquete com 2 opções.
