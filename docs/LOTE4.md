# Lote 4 — EI-038 a EI-047 (27/12/2026)

Autorizado pelo titular em 27/12/2026 ("Produzir o lote 4 com a biblioteca
e o radar"). Dez episódios novos, todos com a biblioteca de cenas
parametrizadas (`componentes.py`), CTA completo, pergunta binária, cálculo
na tela com fonte e ressalva. Entram na fila depois do estoque atual
(após EI-023), intercalando fórmulas, sem mexer nos homologados nem nas
posições das variantes curtas EI-027/EI-010. Homologação é etapa posterior,
sobre o MP4 exato — nada aqui está homologado.

| Ep. | Fórmula | Conta central | Duração | QA |
|---|---|---|---|---|
| EI-038 ponte na correnteza | F1 radar | 266,4 mm/72h = 266,4 L/m²; arrasto exemplo 9.000 N ≈ 918 kgf | 76,3 s | aprovado, pico −2,9 dBTP |
| EI-039 caixa d'água na rajada | F1 radar | q = 0,613·V² ≈ 232 Pa a 70 km/h; momento do vento ≈ 21% do momento do peso (exemplo) | 76,5 s | aprovado, −3,6 |
| EI-040 muro e terra encharcada | F1 radar | empuxo seco 12,0 kN/m → saturado sem dreno 26,7 kN/m (2,22×) | 73,9 s | aprovado, −3,1 |
| EI-041 engenheiro achou a falha | F4 | Citicorp: vento diagonal +40% de tração em 4 de 8 diagonais | 74,5 s | aprovado, −3,4 |
| EI-042 prateleira de livros | F2 | 24 kg de livros → 15 kgf de arrancamento no parafuso de cima | 80,0 s | aprovado, −3,3 |
| EI-043 suporte do ar-condicionado | F5 | condensadora 35,65 kg → ≈11 kgf de tração no parafuso de cima | 80,0 s | aprovado, −3,2 |
| EI-044 todo mundo no chuveiro | F6 | metade das casas × 5.500 W ≈ 92% da capacidade centralizada | 80,9 s | aprovado, −3,0 |
| EI-045 Torre Eiffel cresce | F4 | ΔL = α·L·ΔT = 14,4 cm (ΔT 40 °C, exemplo) | 74,7 s | aprovado, −3,6 |
| EI-046 rede de proteção | F2 | ensaio NBR 16046: 500 N/malha nova, 320 N envelhecida (−36%) | 72,5 s | aprovado, −3,4 |
| EI-047 vidro temperado do box | F5 | flexão ~45 → 120 MPa (2,7×); compressão mínima 69 MPa | 76,0 s | aprovado, −3,0 |

Ordem na fila: 038 (F1), 042 (F2), 043 (F5), 044 (F6), 045 (F4),
039 (F1), 046 (F2), 047 (F5), 040 (F1), 041 (F4).

## Radar F1: fonte original

Os três casos do radar citam o veículo original (g1 MS/Cemtec, CNN
Brasil/Prefeitura de Guarulhos, g1 Zona da Mata/Cemaden) com título e data;
as URLs registradas como acesso são das republicações onde o texto foi
conferido, porque as páginas originais não retornaram na ferramenta de
busca. Sem atribuição de culpa e sem veredito sobre os casos: só a física,
com exemplo declarado.

## Revisão independente

Revisor separado dos autores refez as 10 contas à mão (todas conferem) e
aplicou correções factuais/de clareza nos 10 roteiros — destaques: EI-039
21% é razão de momentos, não de forças; EI-042 bucha em tijolo oco é
7 kgf na tabela do fabricante (não 10) e o binário de parafusos foi
reescrito (magnitudes iguais, o de cima é puxado); EI-038 binária refeita
para a conta de arrasto. Nenhum bloqueante. Todos re-renderizados após a
revisão, QA aprovado nos 10. Limitação declarada: autores e revisor são
modelos de IA do mesmo fornecedor.

## Ganho de autoria com a biblioteca

Módulos de cena do lote: 98–139 linhas (média ≈115), contra média de
160,4 linhas dos `cenas_*` pré-biblioteca — cerca de 28% menos código por
episódio, compondo componentes em vez de redesenhar padrões.
