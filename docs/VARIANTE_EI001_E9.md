# Variante do EI-001 (E9) — republicação de vencedor com gancho novo

Autorizado pelo titular em 30/12/2026 (frente C). **Nada publicado,
nada inserido na fila.** A variante está pronta e aguardando decisão
do Osvaldo sobre entrar na fila e homologação de revisor
independente sobre o hash do MP4 (produtor não homologa o próprio
trabalho, `docs/M4_PUBLICACAO.md`).

Base: EI-001 pum coletivo é o campeão do canal (1.677 Views,
publicado em 27/12/2026, único realmente compartilhável até aqui).
PESQ-36: republicar o vencedor em variante de gancho iterou
5k→57k em outro canal. O experimento E9 está registrado em
`dados/experimentos.json`.

## O que muda e o que não muda

- **Não muda:** fato, conta, fontes e ressalvas. `calculos` é
  idêntico ao do EI-001 original (conferido por teste): 50 mL/pum
  (700 mL/dia ÷ 14 episódios, Hasler 2006) × 8 bilhões =
  400 milhões de litros = 400.000 m³; cubo de 73,68 m ≈ 74 m de
  lado; metano entérico do gado (75% de 100 Tg/ano, dados de 2011,
  FAO/Wolf et al. 2017) ≈ 307,6 milhões de m³/dia, razão de
  769× — "mais de 750 vezes". Estudo que mediu 90 mL (Tomlin,
  Lowis & Read, Gut 1991) continua declarado na fala e na legenda.
- **Muda:** o gancho. Frame 1 com o número ("UM PUM SEU", copinho
  de 50 mL hero), veredito parcial na cena 1 ("Spoiler: vaca
  ganha", fecha até ~5 s), micro-payoff da conta (400 milhões de
  litros) na janela de 8–12 s, payoff dos 750× antes de 60% do
  vídeo, sem meta-conversa de abertura e sem cauda de eco (nenhuma
  fala repetida; o final ecoa o visual, não o texto). Sem o atraso
  de 0,55 s do ritual na cena 0: o número não espera a batida.
- **Direção de arte com rigor** (`docs/DIRECAO_ARTE_RIGOR.md`):
  declaração `direcao_arte` no roteiro e desenho novo em
  `src/ei/producao/cenas_pum.py` — copinho tronco-cônico com nível,
  cubo isométrico com cota de 74 m ao lado do prédio de 20 andares
  contáveis, vaca manchada de focinho rosa e chifres, conta como
  objeto-documento (recibo pautado com carimbo), fundo claro
  quente, palavra gigante, cena numerada, placas e assinatura em
  faixa tinta com grade, Capitão Prancheta Viva e carimbo em todas
  as cenas. QA de planos declarado por cena (`docs/QA_PLANOS.md`),
  com reação do Capitão no payoff.
- **Capa-cartaz:** Capitão grande em susto + vaca e cubo pela
  geometria real + placa "PERDE PRA VACA" (3 palavras), gerada por
  `cenas_pum.capa_pum`. Fonte na legenda e no comentário fixado
  binário ("humanidade ou vacas?").

## Arquivos

- Roteiro: `roteiros/variantes/ei-001-pum-variante.json`
  (14 cenas, 138 palavras; fora da fila e do estoque, como as
  variantes da Fase 2).
- Cenas: `src/ei/producao/cenas_pum.py` (módulo novo; só entra no
  hash de estoque de quem usa o tipo `pum`).
- MP4/capa/legenda locais (não vão para o repo):
  `~/workspace/engenharia-invisivel-post/variante-ei001/`
  (`ei-001-pum-variante.mp4`, `.vtt`, `relatorio.json`, `capa.jpg`,
  `legenda.txt`, `folha.jpg`).

## QA medido sobre o MP4 pronto

Render local com o motor/voz do estoque (Piper faber), medido sobre
o MP4 pronto por `scripts/variantes.py qa` (45–60 s; o QA do
estoque reprova só a duração, por desenho):

| Item | Medido |
|---|---|
| Duração | 54,06 s (1080×1920, 30 fps, h264/aac) |
| LUFS integrado | −16,0 |
| Pico | −3,5 dBTP (teto −1,5) |
| QA variante | aprovado, 16/16 itens |
| Tempos | gancho 0–2,2 s; veredito parcial fecha em 4,5 s; micro-payoff (400 milhões) fecha em 8,5 s; payoff 750× começa em 25,9 s (48%) |
| SHA-256 MP4 | `e04276929d63af6a926be97bb4646383a00288906781da25574d7886fbba4ed2` |
| SHA-256 roteiro | `1862f7cd2df1cbd3569a7258a6aa24d520ffde6fc5b8bf8062fcb8d95c338e34` |
| SHA-256 capa.jpg | `e9d47e839cf5f1030db1f41e76dbfed18078943d399094424aba1b369be110ee` |

Sem escuta humana do produtor: a aprovação aqui é técnica + fatos
refeitos; homologação é de outro revisor, olhando o frame sem
etiqueta (teste de 1 s) e a assinatura.

## Limitações declaradas

- n=1 não prova nada: a leitura do E9 é sinal para repetir a
  jogada em outro vencedor, não conclusão (critério no registro do
  experimento).
- A comparação é contra o EI-001 original postado em outro momento
  do canal (audiência e contexto diferentes); share+save/1.000 e
  follows/1.000 reduzem, não eliminam, esse viés.
- Declarado ≠ desenhado: quem confere o desenho é a homologação
  sobre o MP4 exato.
