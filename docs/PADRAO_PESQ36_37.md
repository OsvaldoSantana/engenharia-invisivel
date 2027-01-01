# Padrão PESQ-36/37 — QA de roteiro, objeto-documento/fonte e capa-cartaz

Regras aprovadas pelo Osvaldo em 30/12/2026 (frente A). Somam-se ao
QA de planos (`docs/QA_PLANOS.md`) e à direção de arte com rigor
(`docs/DIRECAO_ARTE_RIGOR.md`): planos cuidam do estímulo visual,
direção de arte do desenho, e este padrão cuida da **estrutura do
roteiro** (quando a dor, o veredito e as entregas acontecem), do
**objeto-documento com fonte** e da **capa-cartaz** de postagem.

## QA de roteiro (PESQ-36/37)

1. **Dor/número ≤ 3 s.** A cena 0 abre com a dor ou o número da
   conta — não com tema genérico nem rodeio. Declarado em
   `gancho` {tipo: `numero`|`dor`, texto, em_s}, com `texto` sendo
   trecho literal da fala da cena 0 começando até 3 s.
2. **Veredito parcial ≤ 5 s.** A direção da resposta é entregue até
   5 s (trecho literal da cena 0 ou 1), sem esperar o payoff:
   quem chegou pelo gancho sabe para onde a conta vai.
3. **Micro-payoff a cada 8–12 s.** Uma entrega concreta a cada
   8–12 s, declarada em `micro_payoffs` [{cena, em_s, entrega}]
   com timestamps absolutos. O primeiro vem até 12 s depois do
   veredito parcial, os intervalos entre entregas ficam entre 8 e
   12 s, e depois do último sobram no máximo 12 s de
   fechamento/CTA. O timestamp tem de cair dentro da cena
   declarada (duração estimada pela fala, ritmo de `planos.py`).
4. **Sem meta-conversa inicial.** Nada de pedir interação
   (pausa/segue/comenta/deixa a pergunta) nas cenas 0–1: gancho e
   veredito vêm antes. O bordão ritual "Bora fazer a conta!" não é
   meta-conversa — é assinatura e não pede nada a quem vê.
5. **Sem cauda eco.** A fala final não repete a conclusão (nem
   literal, nem por paráfrase com alta sobreposição de palavras).
   Fecha-se com CTA/bordão, não com o veredito dito de novo.
   Declarado em `conclusao` (trecho literal da conclusão do
   payoff) + `fechamento_sem_cauda_eco: true`.

## Objeto-documento + fonte

- **Objeto-documento:** a conta é desenhada **no objeto** (número,
  seta e comparação sobre a geometria real dele), legível ao
  pausar o vídeo — não é placa solta ao lado que some em
  miniatura. Declarado em `objeto_documento` {objeto,
  conta_no_objeto, cena, legivel_ao_pausar: true}.
- **Fonte bibliográfica obrigatória no roteiro e na legenda:**
  `calculos.fontes` com URL rastreável em pelo menos uma fonte, e
  a legenda pública (`descricao` ou `comentario_fixado`) citando
  "Fonte:". Declarado em `fonte` {bibliografica, na_legenda: true};
  a declaração tem de casar com uma fonte real do roteiro (o
  autor/órgão declarado aparece em `calculos.fontes`).

## Declaração obrigatória no roteiro (roteiros novos)

Campo `roteiro_qa` no JSON do roteiro:

```json
"roteiro_qa": {
 "gancho": {"tipo": "numero", "texto": "trecho literal da cena 0",
            "em_s": 0},
 "veredito_parcial": {"texto": "trecho literal da cena 0 ou 1",
                      "em_s": 3.0},
 "micro_payoffs": [
   {"cena": 4, "em_s": 14, "entrega": "o que essa entrega prova"},
   {"cena": 7, "em_s": 24, "entrega": "a próxima entrega"}],
 "sem_meta_conversa_inicial": true,
 "conclusao": "trecho literal da conclusão do payoff",
 "fechamento_sem_cauda_eco": true,
 "objeto_documento": {
   "objeto": "panela de pressão",
   "conta_no_objeto": "oitenta quilopascais escritos na tampa",
   "cena": 10, "legivel_ao_pausar": true},
 "fonte": {"bibliografica": "OpenStax, College Physics",
           "na_legenda": true}
}
```

**Obrigatório para roteiros novos: EI-058 em diante e variantes
novas** (qualquer variante fora das duas legadas
`ei-010-macaneta-curto` e `ei-027-torre-de-pisa-curto`).
**EI-050–057 ficam grandfathered nesta regra** — estão em
re-render paralelo do lote 5 e a regra nova não pode colidir com
ele; EI-049 e anteriores também silenciam sem declaração.
Declaração presente é validada inteira em qualquer episódio:
opt-in não é declaração pela metade.

## Item de QA verificável

`src/ei/producao/roteiro_qa.py`, ligado em `scripts/check.py`
(portão de merge, como planos e direção de arte): reprova roteiro
novo sem declaração, declaração parcial, gancho/veredito fora da
fala ou tarde, micro-payoff fora da cadência 8–12 s ou fora da
cena declarada, cauda longa sem entrega, meta-conversa inicial,
cauda de eco, objeto-documento fraco/ilegível e fonte sem URL,
sem casar com o roteiro ou sem citação na legenda. O módulo mora
em `estoque.FORA`: portão de QA não desenha e não refaz vídeo
pronto.

Declarado ≠ provado: o portão confere a declaração contra o texto
e a duração estimada; quem confere tempo real, conta desenhada no
objeto e legibilidade ao pausar é a homologação sobre o MP4 exato.

## Capa-cartaz padrão

Gerador em `src/ei/producao/capa_cartaz.py` (ato de postagem, como
`serie.py`; fora do hash de estoque, não toca no roteiro):

- PNG **1080×1920**, fundo claro quente (papel com grade leve);
- **placa de no máximo 4 palavras** (cartaz se lê de longe, não é
  título) — placa maior reprova no gerador;
- **objeto pela geometria real**, grande, com a conta escrita nele
  (objeto-documento também na capa); objeto sem desenho cadastrado
  reprova — cadastre o desenho com `registrar_objeto()` em vez de
  gerar retângulo com etiqueta;
- **Capitão Prancheta Viva grande** ao lado do objeto;
- **selo de série quando aplicável** (`serie=` ou campo `serie` do
  roteiro; sem série declarada, sem selo inventado);
- **assinatura de marca**: faixa tinta com grade de projeto,
  ENGENHARIA INVISÍVEL, @engenhariainvisivelraiox e carimbo
  "A CONTA APARECE".

```bash
PYTHONPATH=src python -m ei.producao.capa_cartaz \
    ei-051-panela-de-pressao --saida /pasta/das/capas
# mini-série/variante do mesmo tema:
PYTHONPATH=src python -m ei.producao.capa_cartaz \
    ei-054-cadeira-plastica --saida /pasta/das/capas \
    --placa "AGUENTA MESMO?" --serie "Isso aguenta? #02"
```

Placa e conta padrão do lote 5 (EI-051–057) são leitura do que o
roteiro já diz (tela da cena 0 e conta da descrição); parâmetro
explícito sempre vence o padrão. As capas EI-051–057 geradas nesta
frente ficam fora do repo, na pasta de postagem
(`engenharia-invisivel-post/capas-cartaz/`), sem editar roteiro
nenhum do lote 5.
