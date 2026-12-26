# M2a — Esteira de produção leve

12/12/2026. `src/ei/producao/` leva um roteiro JSON (`roteiros/`) até o MP4, sem depender dos artefatos congelados do EI-03 ao EI-08.

## Fluxo
1. **Roteiro** (`roteiro.py`): validação de campos, cálculo com fonte, fala sem algarismo (a voz lê por extenso) e lista de bloqueio da estratégia (explosivo, arma, veneno, desafio imitável, personagem protegido).
2. **Voz** (`voz.py`): Piper pt-BR, uma síntese por cena, com o tempo de cada palavra tirado do alinhamento fonético. Velocidade 0,92 (`length_scale`), mais ágil que o padrão. Se a contagem de palavras divergir, os tempos são distribuídos e a cena fica marcada no relatório.
3. **Cenas** (`cenas.py`, `desenho.py`): desenho 2D em cairo, com paleta saturada, contorno grosso, personagem recorrente, raio-x e "soco" de zoom em cada corte.
4. **Legenda** (`legenda.py`): blocos de até 3 palavras, com a palavra falada em amarelo.
5. **Som** (`som.py`): 14 efeitos e trilha sintetizados em numpy, com ducking sob a voz e `loudnorm` no FFmpeg.
6. **QA** (`montagem.py`): duração de 60 a 150 s, LUFS de −18 a −14, pico até −1,5 dBTP (termo de abertura), sem trecho preto nem congelado, gancho no início e final em loop. Resultado em `relatorio.json`.

Uso: `python -m ei.producao.montagem roteiros/ei-001-pum-mundial.json --saida saida` (`--rascunho` renderiza em meia resolução).

## Por que 2D em cairo, e não VTK (ADR-021)
A estética que a estratégia pede (desenho saturado, personagem, corte a cada 2 s) é 2D. No cairo o quadro sai em ~30 ms, o vídeo de 76 s fica pronto em 89 s com 2 núcleos, e não há GPU nem OpenGL a configurar no Actions. O VTK continua no repositório para planos 3D específicos, se o P3 pedir.

## Resultado do piloto EI-001 ("E se todo mundo peidasse ao mesmo tempo?")
76,4 s, 22 cenas, alinhamento exato em todas, −15,7 LUFS, pico −1,2 dBTP, 0 trechos pretos, 0 congelamentos. QA aprovado. Render de 89 s.

## Dependências
`requirements-voz.txt` + `requirements-producao.txt`, a fonte Inter (`fonts-inter` no Ubuntu) e o FFmpeg.

## EI-003 — primeiro caso real (F1), 12/12/2026

- Roteiro `roteiros/ei-003-ciclovia-tim-maia.json`: queda de um trecho da Ciclovia Tim Maia (21/04/2016). O mecanismo (tabuleiro só apoiado, onda batendo por baixo) é atribuído ao Crea-RJ. O que o projeto previa é ponto em disputa e não é afirmado.
- Regras de caso real: `sensivel: true` exige `trilha: "sobria"`. Nenhum nome ou imagem de vítima. Opinião técnica tem dono na fala, e número ilustrativo é dito "numa conta de exemplo". **Processo penal não entra em fala, tela nem metadado**, e um teste reprova se voltar.
- **Correção de 26/12/2026:** a primeira versão do EI-003 citava a condenação de 2020 sem dizer que ela foi revertida em 20/06/2023 (TJRJ, 0229670-38.2016.8.19.0001). O vídeo jguxt5T9418 saiu da agenda antes de ir ao ar e está em `retidos` no registro. Lição: em caso real, a busca por desfecho posterior é obrigatória antes do roteiro.
- Nova cena `ciclovia` com 13 modos (calma, queda, estrutura, apoio, peso, costao, jato, raiox, forcas, vira, projeto, justica, ancorada) e nova trilha `trilha_sobria` (pad lento, sem percussão).
- Resultado local: 82,8 s, −15,5 LUFS, pico −1,3 dBTP, QA aprovado.

## Fotos reais em casos reais (12/12/2026)

Pedido do Osvaldo: num caso real, a foto faz a pessoa lembrar do caso pelo noticiário.

- **Fonte única: Wikimedia Commons.** A licença precisa ser domínio público, CC0 ou CC BY. Ficam de fora CC BY-SA (a mesma licença se estenderia ao vídeo), NC (o canal é comercial), ND (a foto é recortada e animada) e foto de jornal sem licença. As fotos da Agência Brasil anteriores a 23/02/2017 estão no Commons como CC BY.
- **A licença é conferida duas vezes:** na sondagem (`fotos.yml`) e de novo no render (`scripts/fotos_commons.py roteiro`). Se a licença mudar ou sumir, o render falha.
- **Crédito obrigatório:** aparece na tela durante a foto e vai para `creditos.txt`, que alimenta a descrição na publicação (M4). Sem crédito, a montagem falha e o QA reprova (`fotos_com_credito`).
- **Sem vítima, sem corpo, sem resgate de pessoa e sem rosto identificável em primeiro plano.** O recorte (`centro`, `altura`) é escolhido para tirar pessoas do quadro.
- **O gancho nunca é foto:** a abertura continua sendo animação própria, que é a assinatura do canal. A foto entra depois, para situar o espectador, e faz a ponte para o desenho.

## EI-004 — duelo (22/12/2026)
- Cena `duelo`, reutilizável, com 9 modos (frente, corte, carga, flamba, aperto, agua, forma, placar, campeao). Hoje as peças são pilar quadrado e redondo; outro duelo pede só o desenho da peça nova.
- Os números ditos vêm de conta: 30 cm de lado contra 34 cm de diâmetro com a mesma área, e 4,7% a mais de inércia no quadrado. A correnteza fica sem percentual, porque o coeficiente não foi conferido em fonte.

## Escuta por segundo programa, tempo por palavra e procedência (26/12/2026)

- O relatório de cada vídeo traz `palavras` (início e fim de cada palavra da legenda) e `procedencia` (voz, fonte, desenho e som, com licença e hash). O artefato leva também a legenda em `.vtt`.
- `python scripts/ouvir.py PASTA` transcreve o MP4 sem ver o roteiro e lista as trocas, destacando números e unidades. É apoio ao revisor: não homologa nem reprova sozinho.
- Texto central respeita 5% de margem de cada lado; um teste desenha todas as cenas da fila e reprova texto perto da borda.
- **Em aberto:** "viga" é ouvida como "vida" por dois programas. Quatro grafias testadas não mudaram isso. A legenda mostra a palavra certa; falta escuta humana ou decisão de trocar o termo.
