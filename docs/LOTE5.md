# Lote 5 — EI-048 a EI-057 (27/12/2026)

Dez episódios novos, os primeiros com o pacote de carisma completo
(Capitão Prancheta, ritual de abertura/fechamento com bordão visual,
opinião, humor com callback, reciprocidade, entonação por cena,
pergunta binária, CTA e loop). Entram na fila depois do bloco do
lote 4 (após EI-041), antes dos já postados EI-001/003/014 no fim,
intercalando fórmulas, sem mexer nas posições existentes nem nos
homologados. Homologação é etapa posterior, sobre o MP4 exato —
nada aqui está homologado.

| Ep. | Fórmula | Conta central | Duração | QA |
|---|---|---|---|---|
| EI-048 varal roupa molhada | F2 | H = w·L²/(8·f) = 25·16/1,6 = 250 N ≈ 25 kgf (2,5× o peso, exemplo 10 kg/4 m/20 cm) | 72,9 s | aprovado, pico −3,2 dBTP |
| EI-049 telha de barro | F5 | 50 mm/h × 100 m² = 5.000 L/h; NBR 8039 (francesa) 32–40% | 73,5 s | aprovado, −3,3 |
| EI-050 baldes piscina olímpica | F6 | 50×25×2 m = 2,5 milhões de L = 250 mil baldes de 10 L; 1/min → 174 dias | 78,8 s | aprovado, −2,8 |
| EI-051 panela de pressão | F3 | 80 kPa (exemplo) → fervura ≈117 °C; tampa 22 cm → 3.041 N ≈ 310 kgf (100 kPa → ≈388 kgf) | 79,7 s | aprovado, −2,9 |
| EI-052 ponte Rio–Niterói | F4 | ΔL = α·L·ΔT = 3,19 m se peça única (ΔT 20 °C, exemplo); trecho de 125 m → 3 cm/junta | 79,6 s | aprovado, −3,2 |
| EI-053 Itaipu vertedouro | F1 | 62.200 m³/s ÷ 2.500 m³ = 24,88 piscinas olímpicas/s (capacidade máxima) | 77,7 s | aprovado, −3,1 |
| EI-054 cadeira plástica | F2 | 90 kgf ÷ 4 = 22,5 kgf/perna; inclinada, 45 kgf/perna de trás; ensaio Inmetro 154/182 kg | 72,3 s | aprovado, −3,1 |
| EI-055 escada rolante | F5 | passo 0,40 m ÷ 0,5 m/s = 0,8 s/degrau = 75 degraus/min | 73,4 s | aprovado, −3,2 |
| EI-056 peso dos brasileiros | F6 | 214.211.951 (IBGE 2026) × 70 kg (exemplo) ≈ 15 Mt = 49,2% do concreto de Itaipu (12,7 Mm³ × 2.400 kg/m³) | 77,9 s | aprovado, −2,9 |
| EI-057 gelo boia | F3 | fração submersa = 917/1.000 = 91,7% (8,3% fora; no mar, 10,5% fora) | 73,0 s | aprovado, −3,1 |

Ordem na fila: 048 (F2), 049 (F5), 050 (F6), 051 (F3), 052 (F4),
053 (F1), 054 (F2), 055 (F5), 056 (F6), 057 (F3) — sem repetição
adjacente de fórmula, inclusive na fronteira com o lote 4
(…040 F1, 041 F4, 048 F2). Vulnerabilidade em 048, 051, 054 e 057
(4 de 10). Renders locais em `engenharia-invisivel-post/lote5/<id>/`
com `relatorio.json`, voz faber, QA técnico aprovado nos 10
(pico ≤ −1,5 dBTP, duração 60–80 s).

## Revisão independente

Revisor separado dos autores refez as 10 contas à mão (todas
conferem) e conferiu fontes/URLs, caveats e o pacote de carisma.
Correções aplicadas: selo antigo "OPINIÃO DO ZÉ" (e "CONFISSÃO DO
ZÉ") trocado para Capitão em `opiniao.py`/`vulnerabilidade.py`, com
teste; EI-054/EI-055 ganharam `tela` no gancho (QA
`gancho_ate_1s` reprovava com `titulo_hook`); EI-051 encurtado de
83,4 s para 79,7 s cortando fala sem tocar na conta; testes de
transição do carisma atualizados para o primeiro lote "novo"
(ei-048+ fora dos legados congelados). Fontes conferidas na página
(Itaipu vertedouro/barragem, IBGE Estimativas 2026, Inmetro
cadeiras, NBR 8039 32–40%). Nenhum bloqueante. Limitação declarada:
autores e revisor são modelos de IA do mesmo fornecedor.

## Ressalvas

- Bordão só visual: "Oxe, bora fazer a conta" é gíria candidata,
  ainda não aprovada para a voz; aparece no balão do ritual, não
  na fala.
- Voz pernambucana pendente: renders com a voz faber atual, como o
  resto do estoque.
- Humor e callback em 10 de 10 estão acima da meta de pauta
  (~1 em 2 e ~1 em 4) — avisos do `check.py`, decisão de pauta do
  lote com pacote completo, não erro.
- Homologação posterior, sobre o MP4 exato de cada episódio;
  hashes dos homologados intactos (pino do EI-006 conferido na
  suíte).
