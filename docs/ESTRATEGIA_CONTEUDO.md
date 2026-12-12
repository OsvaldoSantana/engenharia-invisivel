# Estratégia de conteúdo — v2 (12/12/2026)

Base: 90 Shorts brasileiros de engenharia e ciência que estouraram nos últimos meses (vidIQ, 12/12/2026). Nenhum é aula. Ciência pela ciência não viraliza; o que viraliza é história, mistério, consequência e espetáculo, com a engenharia como revelação.

## Assinatura do canal: visão de raio-x
Todo vídeo mostra o invisível. O objeto fica transparente e aparece a força correndo pela estrutura, a pressão empurrando a água, a carga chegando no limite. O visual nasce do cálculo da própria pauta: a física é calculada, não inventada. Isso diferencia o canal de vídeo gerado por IA e protege contra a regra de "conteúdo inautêntico" do YouTube.

## Fórmulas (testar todas nos 15 primeiros; os números decidem o que fica no P3)
| # | Fórmula | Evidência (múltiplo da média do canal) | Exemplo de pauta nossa |
|---|---|---|---|
| F1 | **A engenharia por trás da notícia**: casos reais e eventos que as pessoas não entendem | desastres e falhas: Palace II 20x, cobertura arrancada pelo vento 357x, torre que caiu 65x e 143x | ponte, viaduto, prédio ou cobertura que caiu; apagão; alagamento |
| F2 | **Isso aguenta?** Obra brasileira com barra de carga até o veredito e colapso simulado se reprovar | fórmula nova (sem concorrente com cálculo); apoio em "obra torta" e "cano torto" | caixa-d'água na laje, puxadinho, rede na varanda |
| F3 | **Mistério do cotidiano** | degrau de 17 cm 90x, ferro espetado na laje 22x, caminhão de lixo 191x | chuveiro esfria quando dão descarga |
| F4 | **História com protagonista e reviravolta** | "ponte mais curta de propósito" 57x e 16x | Citicorp: o engenheiro que achou a falha no próprio prédio |
| F5 | **Montagem passo a passo** | estádio 13,1 mi, ponte 9,6 mi, casa na encosta 8,2 mi; canais pequenos 400–500x | como se constrói uma caixa-d'água de prédio |
| F6 | **E se... em escala absurda** (sobe para co-carro-chefe com F1) | todo mundo de mãos dadas até a Lua 4 mi (34x), bilhões pulando juntos 1,9 mi (29x), pular na Terra 65x, xixi no Grand Canyon 22x, Lua caindo 55x | e se todo mundo peidasse ao mesmo tempo; e se alguém girasse a Terra ao contrário em velocidade absurda |

Decisões do titular (12/12):
- Casos reais com mortes podem ser contados, com foco na explicação técnica. Regras: nada de imagem ou nome de vítima, culpa só com fonte oficial e, em caso recente, só "o que se sabe até agora".
- O canal não usa credencial de engenheiro como argumento: em vídeo curto, não pesa para viralizar.

## Regras de roteiro (funil de viralidade, checado no QA antes de render)
1. **Gancho visual no 1º segundo** (o colapso, o veredito ou o absurdo mostrado antes) e frase de até 8 palavras.
2. Uma pergunta só, respondida no final, com **protagonista ou consequência**: pessoa, obra, dinheiro, risco.
3. Ressalva no máximo uma vez, pela voz da cena. Nada de tom de aula.
4. Revelação nos últimos 15%, com **final em loop** que emenda no início.
5. Duração de **60 a 150 s** (teto do Short: 3 min). Montagem passo a passo pode chegar a 150 s.
6. Título curto em forma de pergunta ou afirmação surpreendente; sem hashtag no meio.

## Linguagem da narração (v2, observação do titular confirmada nos dados)
- **Informal, de conversa:** "você", "olha só", "spoiler: dá ruim", gíria leve e humor. Frase de até 12 palavras. Zero tom de aula. Os títulos que estouram falam assim ("Todo mundo riu do seu cano torto 😂").
- Humor escatológico e absurdo é permitido (xixi no Grand Canyon fez 22x). A conta continua certa: a graça é a resposta real ser mais absurda que a pergunta.
- Voz: Piper "faber", escolhida pelo titular depois de comparar com 3 vozes Kokoro (12/12). Gíria e linguajar inesperado fazem parte do diferencial e **não são barrados**; o que se controla é a forma de dizer. Cada gíria nova é testada em 3 a 5 formas, o titular escolhe de ouvido e a forma aprovada entra em `config/girias.json` (ex.: "de boa" soa natural no início da frase, "De boa mesmo é…", e artificial no fim, depois de vírgula). Pronúncias corrigidas ficam em `config/pronuncia.json`.
- **Contexto das gírias (12/12):** cada gíria tem uma função no vídeo, e a checagem do roteiro reprova se ela aparece fora dela. As funções são teaser (só nas 3 primeiras cenas), transição (abre a frase), reação (logo depois de um número), ênfase (junto do número), veredito (terço final) e chamada (2 últimas cenas). Outras regras: no máximo uma gíria por fala, distância mínima de 3 cenas entre gírias, nada leve a uma cena de distância de fala sobre morte, e em caso com vítimas só a gíria-assinatura "bora". Gíria nova entra como candidata e só vai para roteiro depois do teste de ouvido. O guia completo, com significado, quando cabe, quando não cabe e exemplos bons e ruins, está em `config/girias.json`; a checagem está em `src/ei/producao/girias.py`.

## Estética que prende (v2)
- **Visual de desenho 3D estilizado:** low-poly, cores saturadas e contorno forte. Nada de painel de dados.
- **Personagem recorrente:** um boneco simples feito em código, que vive as consequências ("você construiu…", "você pulou…"). Personagem segura a retenção e vira marca.
- **Ritmo:** troca de plano a cada 1,5 a 2 s, câmera sempre em movimento, zoom no ponto da revelação.
- **Legenda palavra por palavra,** grande, com destaque na palavra falada, no terço central da tela.
- **Efeitos sonoros sintetizados** (whoosh, impacto, rangido, estouro), sem biblioteca de terceiros.
- **Raio-x continua como assinatura:** o mundo de desenho fica transparente e mostra a força ou a pressão calculada.

## Fora do canal (bloqueio no QA)
- Instrução para fazer explosivo, arma, veneno ou "bomba caseira", em qualquer forma: as diretrizes do YouTube derrubam vídeo e canal, e o canal não ensina isso. O tema pode virar o fenômeno e o risco, sem receita (ex.: por que gás de esterco já explodiu fazendas).
- Desafio perigoso que o público possa imitar.
- Personagem com direitos autorais desenhado ou no título (Super-Homem, Goku etc.). Usa-se um personagem genérico ("um cara super rápido").

## Notícia (F1) automatizada
Um monitor de RSS de notícias (Google Notícias, grátis) busca termos de engenharia ("desabou", "interditado", "cedeu", "rompeu", "apagão"). Uma pauta com fonte vira roteiro em até 48 h. Se ninguém explicou a causa ainda, o vídeo explica o mecanismo físico possível e diz uma vez que a perícia não saiu.

## Riscos
Amostra de 90 vídeos e de poucos meses. A montagem passo a passo já tem muita cópia. O visual do VTK precisa de direção de arte (cor forte, câmera em movimento, colapso convincente) para não parecer técnico.
