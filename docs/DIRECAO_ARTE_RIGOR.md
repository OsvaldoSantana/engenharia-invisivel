# Direção de arte com rigor

Regra de 30/12/2026, da prova-rigor da abertura do EI-049 aprovada
pelo Osvaldo. A prova anterior tinha sido rejeitada: telha
irreconhecível (retângulo laranja com etiqueta por cima), faixa
amarela pobre, conceito genérico sem rigor nem contexto. A prova
aprovada desenhou a telha pela geometria real (capa + canal da
telha portuguesa, sombreamento seguindo a curvatura, borda inferior
ondulada com espessura), pôs o objeto em contexto (telhado com
fileiras sobrepostas, cumeeira, ripas, beiral, calha) e assinou a
cena. Esta é a regra que fica para o pipeline — não é gosto de um
episódio, é o padrão de desenho do canal daqui em diante.

## A regra

1. **Objeto central pela geometria real.** O objeto da conta é
   desenhado com os traços que o fazem ser ele (curvatura, perfil,
   peças, proporções), reconhecível em ~1 s **sem etiqueta**. A
   etiqueta didática pode existir para ensinar o nome das partes
   (capa/canal), mas nunca é o que identifica o objeto: se tirando
   o texto sobra um retângulo genérico, o desenho reprova e é
   refeito — não se declara reconhecível o que não é. Reconhecível
   é o objeto (ponte longa sobre a baía), não o nome próprio
   (Rio–Niterói é contexto de placa).
2. **Assinatura de marca em toda cena:** faixa tinta com grade de
   projeto (papel milimetrado escuro), régua na cor da conta,
   Capitão Prancheta Viva (conceito C) integrado vazando da faixa,
   nome do canal em duas linhas, carimbo inclinado e @ do perfil.
   Paleta própria: tinta, papel, cor do objeto/conta, azul da
   conta. Nada de faixa amarela genérica.
3. **Cena pensada para o conteúdo, não template:** a sequência de
   cenas nasce do objeto e da conta (objeto hero → contexto →
   corte/zoom no mecanismo → conta no contexto), não de um molde
   trocando o desenho do meio.
4. **Fundo claro quente** (papel), **placas** didáticas legíveis,
   **palavra gigante** de abertura da cena e **cena numerada**.

### Exceção da cena 0 (proposta em 01/01/2027)

Com `abertura: limpa`, a cena 0 não leva papel claro, placa, número de
cena nem assinatura: só o objeto pela geometria real (regra 1 inteira),
em fundo escuro, e a pergunta. As regras 2 a 4, e a declaração
`direcao_arte`, valem da cena 1 em diante. Motivo e medição em
`docs/DESEMPENHO_2027-01-01.md`.

## Declaração obrigatória no roteiro (EI-050 em diante)

Campo `direcao_arte` no JSON do roteiro:

```json
"direcao_arte": {
 "objeto_central": {
  "nome": "panela de pressão",
  "geometria_real": ["traço concreto 1", "traço concreto 2",
                     "traço concreto 3"],
  "reconhecivel_sem_etiqueta": true,
  "teste_1s": "o que quem vê identifica em ~1 s sem ler nada"
 },
 "assinatura_marca": ["faixa_tinta", "grade_projeto",
                      "capitao_prancheta_viva", "carimbo"],
 "cena_do_conteudo": true,
 "fundo_claro_quente": true,
 "placas": true,
 "palavra_gigante": true,
 "cena_numerada": true
}
```

- `geometria_real`: ≥ 3 traços distintos e concretos do objeto
  (o que o desenho mostra), não sinônimos do nome.
- `reconhecivel_sem_etiqueta` só aceita `true`: declarar `false`
  reprova — o caminho é redesenhar, não registrar a fraqueza.
- `assinatura_marca`: catálogo fechado, os quatro itens
  obrigatórios.
- Os cinco elementos de cena declarados `true`.

EI-049 é a própria prova aprovada e os episódios anteriores já
estão publicados ou são legados: sem declaração, silêncio
(grandfather). Não há grandfather transitório para EI-050–057: os
oito roteiros já carregam a declaração verdadeira do objeto de
cada um, e o re-render deles é quem tem de desenhar o declarado.
Declaração presente é validada inteira em qualquer episódio.

## Item de QA verificável

`src/ei/producao/direcao_arte.py`, ligado em `scripts/check.py`
(portão de merge, como o QA de planos): reprova roteiro EI-050+
sem declaração, declaração parcial, geometria com menos de 3
traços ou traços vagos/repetidos, `reconhecivel_sem_etiqueta`
diferente de `true`, assinatura incompleta ou fora do catálogo e
elemento de cena não declarado. O módulo mora em `estoque.FORA`:
portão de QA não desenha e não refaz vídeo pronto — mas a
declaração entra no JSON do roteiro, então EI-050–057 mudam de
versão e são re-renderizados com a direção nova, como já estava
decidido.

Declarado ≠ desenhado: o portão confere a declaração; quem confere
o desenho é a homologação sobre o MP4 exato, olhando o frame sem
etiqueta (teste de 1 s) e a assinatura. Declaração que o frame não
cumpre é defeito do render, não da regra.

## Rubric do lote 6 (tema + direção + QA de planos)

Episódio novo do lote 6 só entra na fila se passar nos três eixos;
reprovar em um é refazer aquele eixo, não compensar com outro.

**Tema**

- [ ] Conta central única, com fontes no roteiro e ressalva do
      exemplo declarada (hipótese ≠ fato).
- [ ] Objeto do dia a dia ou obra conhecida, com mecanismo
      invisível que a conta revela — não curiosidade solta.
- [ ] Fórmula sem repetição adjacente na fila e pacote de carisma
      dentro das metas de pauta do `check.py`.

**Direção de arte (esta regra)**

- [ ] `direcao_arte` declarada e verde no `check.py`.
- [ ] Frame da cena 0 sem texto: objeto identificado em ~1 s por
      quem não leu o título (conferido na homologação).
- [ ] Assinatura completa e legível da cena 1 em diante; paleta
      tinta/papel/cor da conta, sem faixa genérica.
- [ ] Cenas nascem do conteúdo (hero → contexto → mecanismo →
      conta), fundo claro quente, placas, palavra gigante, cena
      numerada.

**QA de planos** (`docs/QA_PLANOS.md`, automático)

- [ ] ≥ 4 planos distintos, nenhum repetido em cenas consecutivas.
- [ ] Nenhum trecho > 3,0 s sem estímulo visual novo.
- [ ] Cena de conta com recurso didático; payoff com comparação e
      reação do Capitão Prancheta Viva declarada.
- [ ] Mini-revelação até 25%, payoff até 60%, sem meta-conversa de
      abertura nem fala repetida.

## Autocrítica que a regra carrega

A prova aprovada ainda tinha fraquezas declaradas (telhado frontal
e simétrico, telha hero lendo "chapa ondulada" para quem nunca viu
telha portuguesa, textura limpa demais, Capitão pequeno). A regra
não congela a prova como teto: ela fixa o piso — geometria real,
reconhecimento sem etiqueta, assinatura, cena do conteúdo — e cada
lote deve empurrar o desenho além dela (perspectiva, variação de
material, presença do Capitão), registrando a autocrítica do lote
como a prova registrou a dela.
