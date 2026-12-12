# M2a — Esteira de produção leve

12/12/2026. `src/ei/producao/` leva um roteiro JSON (`roteiros/`) até o MP4, sem depender dos artefatos congelados do EI-03 ao EI-08.

## Fluxo
1. **Roteiro** (`roteiro.py`): validação de campos, cálculo com fonte, fala sem algarismo (a voz lê por extenso) e lista de bloqueio da estratégia (explosivo, arma, veneno, desafio imitável, personagem protegido).
2. **Voz** (`voz.py`): Piper pt-BR, uma síntese por cena, com o tempo de cada palavra tirado do alinhamento fonético. Velocidade 0,92 (`length_scale`), mais ágil que o padrão. Se a contagem de palavras divergir, os tempos são distribuídos e a cena fica marcada no relatório.
3. **Cenas** (`cenas.py`, `desenho.py`): desenho 2D em cairo, com paleta saturada, contorno grosso, personagem recorrente, raio-x e "soco" de zoom em cada corte.
4. **Legenda** (`legenda.py`): blocos de até 3 palavras, com a palavra falada em amarelo.
5. **Som** (`som.py`): 14 efeitos e trilha sintetizados em numpy, com ducking sob a voz e `loudnorm` no FFmpeg.
6. **QA** (`montagem.py`): duração de 60 a 150 s, LUFS de −18 a −14, pico até −1 dBTP, sem trecho preto nem congelado, gancho no início e final em loop. Resultado em `relatorio.json`.

Uso: `python -m ei.producao.montagem roteiros/ei-001-pum-mundial.json --saida saida` (`--rascunho` renderiza em meia resolução).

## Por que 2D em cairo, e não VTK (ADR-021)
A estética que a estratégia pede (desenho saturado, personagem, corte a cada 2 s) é 2D. No cairo o quadro sai em ~30 ms, o vídeo de 76 s fica pronto em 89 s com 2 núcleos, e não há GPU nem OpenGL a configurar no Actions. O VTK continua no repositório para planos 3D específicos, se o P3 pedir.

## Resultado do piloto EI-001 ("E se todo mundo peidasse ao mesmo tempo?")
76,4 s, 22 cenas, alinhamento exato em todas, −15,7 LUFS, pico −1,2 dBTP, 0 trechos pretos, 0 congelamentos. QA aprovado. Render de 89 s.

## Dependências
`requirements-voz.txt` + `requirements-producao.txt`, a fonte Inter (`fonts-inter` no Ubuntu) e o FFmpeg.

## EI-003 — primeiro caso real (F1), 12/12/2026

- Roteiro `roteiros/ei-003-ciclovia-tim-maia.json`: queda da Ciclovia Tim Maia (21/04/2016). Mecanismo explicado pela perícia do Crea-RJ e confirmado pelo TJRJ: tabuleiro só apoiado no pilar, jato da onda de baixo para cima fora do projeto.
- Regras de caso real aplicadas por validação: `sensivel: true` exige `trilha: "sobria"`. Nenhum nome ou imagem de vítima. A causa é atribuída à perícia e à Justiça, e o número ilustrativo é dito "numa conta de exemplo".
- Nova cena `ciclovia` com 13 modos (calma, queda, estrutura, apoio, peso, costao, jato, raiox, forcas, vira, projeto, justica, ancorada) e nova trilha `trilha_sobria` (pad lento, sem percussão).
- Resultado local: 82,8 s, −15,5 LUFS, pico −1,3 dBTP, QA aprovado.
