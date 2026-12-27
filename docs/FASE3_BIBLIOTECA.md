# Fase 3 (Escalar), item 2 — biblioteca de cenas parametrizadas, 27/12/2026

Autorizado pelo titular em 27/12/2026. Nada publicado. Nenhum módulo
`cenas_*.py` existente foi refatorado e nenhum roteiro existente foi
alterado: a biblioteca é arquivo novo e o episódio-prova é roteiro novo,
fora da fila e do estoque (como o EI-036), sem deslocar o EI-006.

## O que é

`src/ei/producao/componentes.py` (328 linhas): componentes reutilizáveis
extraídos dos padrões que se repetiam nos 32 módulos `cenas_*.py`
(5.134 linhas no total). Cada componente desenha na área útil
(y 220–1180, legenda em ~1340), recebe `ctx, t` + parâmetros nomeados,
tem movimento próprio (pop/crescimento/pulso, para o QA de congelamento)
e **não inventa número**: rótulos e valores vêm do roteiro e continuam
conferidos por `fatos.conferir`.

| Componente | Padrão extraído de | Parâmetros principais |
|---|---|---|
| `cenario` | fundo/raio-x/alerta + chão em todo `cenas_*` | `modo`, `chao` |
| `tela` | `_tela` privado de `cenas.py` (sem importar `cenas.py`: seria ciclo) | `visual.tela/rodape`, `y`, `tam` |
| `personagem` | boneco recorrente | expressão, ação, cor, `vira`, EPI |
| `cartao` | `cenas_rede._cartao` | rótulo, cor, tamanho, atraso |
| `pausa_binaria` | rede modos `aposta`/`pausa`, quiz Isso aguenta? | 2 opções, pergunta, símbolo de pausa |
| `barra_carga` | rede modo `barra` (marca de referência, troca de cor acima dela) | valor/máximo, marca, rótulos |
| `comparador_escala` | arco `barras`, cura `metade` | itens, `escala` linear/raiz/log + `nota` declarando o truque |
| `corte_transversal` | barbacã/brita/isopor/tábua modo `corte` | camadas (fração, cor, hachura, rótulo) |
| `conta_na_tela` | porta `conta`, rede `conta` | termos, operador, resultado, nota/ressalva |
| `grafico_sensibilidade` | descarga `grafico` | curvas 0..1, eixos, nota "sem escala" |
| `cota` | porta `medida`, `medida_base` | x1/x2, rótulo |
| `veredito` | `cenas.veredito` (carimbo) | texto, cor |
| `panela`, `colher` | objetos domésticos (como `desenho.copo`/`caixa_agua`) | tamanho, cor, `calor` 0..1 nas setas |

Regras de uso:

- Episódio novo nasce com `cenas_<tema>.py` compondo componentes; desenho
  bespoke só para o objeto central do tema, e objeto que se repetir sobe
  para a biblioteca.
- Escala não linear (`raiz`/`log`) exige `nota` na tela declarando.
  Gráfico ilustrativo exige nota "desenho sem escala".
- Número na tela continua vindo do `visual` do roteiro (conferido por
  fatos); constante numérica dentro do módulo de cena é só proporção de
  desenho, como já era nos `cenas_*`.

## Hash de estoque: biblioteca não refaz quem não usa

`estoque.versao()` hasheia todo `producao/*.py` que não seja `cenas_*`
não usado — um `componentes.py` novo mudaria a versão de todos os não
homologados e forçaria re-render do estoque. Correção mínima em
`estoque.py` (que já estava fora do próprio hash): `componentes.py` só
entra no hash de episódio cujo módulo de cena o importa. Conferido:
`versao('ei-006-pilar-dentro-do-rio')` = `5ee05f78e2e26166` antes e
depois (teste trava esse valor); idem EI-010/EI-021/EI-036 medidos à mão.
Mudar a biblioteca refaz só quem a usa, como já acontecia com `cenas_*`.

## Prova: EI-037 colher de metal ou de pau

Tema doméstico novo (F3), fora da fila: por que a colher de metal esquenta
a mão na sopa. Cálculo: condutividade térmica do inox 16 W/(m·K) ÷
carvalho 0,17 W/(m·K) = 94,1× (Engineering ToolBox, valores típicos à
temperatura ambiente; lei de Fourier q = k·A·ΔT/L com o mesmo cabo).
Ressalvas na fala e na nota: muda a liga/madeira, muda o número; cabo
mais grosso, sopa mais fria e tempo de contato também pesam; gráfico
declarado sem escala. CTA novo completo: pausa binária antes da conta,
follow após o payoff, final em loop ecoando a abertura e
`comentario_fixado` binário com fonte.

- Roteiro: `roteiros/ei-037-colher-de-metal-ou-de-pau.json`
  (19 cenas, 221 palavras, SHA-256
  `ed272af967888713dd0e8eff1c6927606e99880533f387dbfa401588cee95537`).
- Cena: `src/ei/producao/cenas_colher.py` — importa **só**
  `componentes` (teste por AST); nenhum desenho próprio.
- Render local 1080×1920 com o pipeline do repo e voz Piper local
  (faber, SHA conferido pelo código): **76,73 s, QA aprovado 16/16**
  (LUFS −16,4; pico −3,5 dBTP; sem preto/congelamento; contas e legenda
  OK). MP4/capa/VTT/relatório em
  `~/workspace/engenharia-invisivel-post/biblioteca-prova/`
  (MP4 SHA-256 `c3f9a3a83deccf105cf51367a20ba67f385b97712f1199218684babc90d5b053`;
  capa "94× MAIS CALOR?" `0e872d6ad38c8facbf335565812423a6778ff34aab2e344102dfe0646a710913`).
  Sem escuta humana: aprovação técnica + fatos refeitos; homologação é
  de outro revisor, e entrar na fila é decisão do titular.

## Ganho medido

| Métrica | Módulos `cenas_*` existentes | Prova EI-037 |
|---|---|---|
| Linhas do módulo de cena | média 160,4 · mediana 178,5 · mín. 46 · máx. 275 (32 módulos) | **77 linhas (48% da média)** |
| Economia por episódio novo | — | **~83 linhas** de desenho que não se reescrevem |
| Custo da biblioteca | — | 328 linhas, amortiza em **~4 episódios** |
| Tempo de render | estoque no CI: média 54,6 s (34 renders) | 252,8 s locais — CPU compartilhada e outro render simultâneo na mesma máquina; **não é ganho nem perda da biblioteca**: o pipeline (cairo+ffmpeg+Piper) é o mesmo e o custo por quadro não muda |

O ganho é de autoria/manutenção: episódio novo compõe 12 componentes
prontos em vez de redesenhar barra, comparador, corte, conta, gráfico e
pausa; correção visual num componente vale para os próximos episódios
(quem já renderizou e não usa a biblioteca não é refeito — ver hash
acima). Limitação honesta: um episódio só não prova que todo tema cabe
na biblioteca; temas com objeto central novo ainda pedem desenho bespoke
desse objeto (foi o caso de `panela`/`colher`, que já nasceram na
biblioteca por serem reutilizáveis).

## Validação

- `tests/test_biblioteca_fase3.py` — 5 testes: todos os componentes
  desenham em 5 instantes; prova só importa `componentes`; prova tem
  menos da metade das linhas da média dos `cenas_*`; roteiro válido
  (fatos/frases sensíveis vazios), fora da fila, CTA novo, conta refeita;
  versão do EI-006 inalterada.
- Suíte existente relevante rodada sem regressão (produção, fatos,
  variantes, série/quiz, estado/estoque).
