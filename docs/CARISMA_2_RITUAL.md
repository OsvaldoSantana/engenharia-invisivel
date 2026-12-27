# Carisma, item 2 de 7 — ritual (abertura, bordão, assinatura, veredito), 27/12/2026

Autorizado pelo titular em 27/12/2026 ("monte um plano com muita pesquisa e
implemente item a item individualmente"). Nada publicado, nenhum episódio
existente alterado: o ritual é **opt-in por roteiro** e nenhum roteiro ou
cena atual o usa. Este item entrega os componentes e as regras; colocá-lo
num episódio é decisão posterior (titular).

## Decisão

- **Abertura fixa de ~2 s que não atrasa o hook:** o título/gancho do
  episódio entra no quadro desde t=0; o ritual é moldura dele, não vinheta
  antes dele. Roteiro do quadro: faixa-assinatura varre o topo (0–0,5 s),
  mascote (item 1) desliza da esquerda até a posição padrão (0–0,55 s),
  balão com o bordão entra com pop (a partir de 0,3 s) e tudo assenta até
  ~1 s, deixando o segundo restante para o hook respirar antes da conta.
- **Bordão PROVISÓRIO: "Oxe, bora fazer a conta"** — "oxe" marca a voz
  pernambucana que já está na narração, sem fantasia regional (regra do
  item 1), e "fazer a conta" é a promessa do canal. Alternativas para o
  titular escolher (o código não depende do texto):
  1. **Oxe, bora fazer a conta** (provisório, usado na prova)
  2. **Eita, aguenta ou não aguenta?**
  3. **Segura essa conta aí**
  4. **Bora conferir no prumo**
- **Assinatura visual:** faixa de 4 cores da bandeira de Pernambuco no topo
  (azul `#3155A4`, amarelo `#FFB511`, vermelho `#C34342`, verde `#00AD4A`,
  mesma paleta do mascote) + "ENGENHARIA INVISÍVEL" à direita. Mesma faixa,
  mesmo lugar, episódio após episódio — é o reconhecimento em meio segundo,
  inclusive sem som e em miniatura.
- **Assinatura sonora (procedural, sem sample de terceiros):** batida seca
  de prancheta em t=0 (ruído curto determinístico + corpo grave de 190 Hz)
  seguida de arpejo em ré maior — D5 587,33 Hz (0,10 s), F#5 739,99 Hz
  (0,22 s), A5 880,00 Hz (0,34 s), B5 987,77 Hz (0,46 s) e D6 1.174,66 Hz
  (0,58 s, cauda longa). Total ~1,0 s, pico 0,55 (sob a voz). Timbre: seno
  + harmônicos 2 (0,35) e 3 (0,12), ataque de 5 ms, queda exponencial.
  Cinco notas simples/cantáveis com salto final distintivo: o meio-termo
  entre reconhecimento e lembrança que a literatura sugere (abaixo). No
  fechamento, o mesmo motivo resolve para baixo (D6–A5–F#5–D5).
- **Fechamento com veredito (~2,6 s):** mascote na expressão `veredito`
  (dedo para cima + check verde), frase-padrão parametrizável
  (`Veredito: {veredito}` por padrão; o texto do veredito vem do roteiro e
  continua conferido por fatos — o ritual não inventa conclusão), botão de
  CTA "Segue pra próxima conta" e eco do bordão ("… — de novo?") costurando
  com a abertura quando o vídeo repete (loop).

## Pesquisa — fato, hipótese, não verificado

| Afirmação | Estado | Fonte |
|---|---|---|
| Skip rate do Reels = % que sai nos primeiros 3 s (métrica do Instagram desde ago/2025); em 9,77 mi de Reels orgânicos (H1 2026) ficou entre 60,5% e 65,5% conforme o tamanho da conta | Fato reportado (estudo de fornecedor, via fonte secundária) | Socialinsider H1 2026, via framewizards.com/blog/video-hooks-playbook; definição via heduno.com/guides/creators/write-hooks-that-stop-the-scroll |
| >63% dos anúncios TikTok de maior CTR põem a mensagem-chave nos primeiros 3 s; marca+mensagem em 5 s associou-se a maior intenção de compra em Reels | Fato **de publicidade paga** — transferir para orgânico é inferência, não medição | TikTok for Business; Meta/Toluna (dez/2025), via framewizards.com/blog/video-hooks-playbook |
| Shorts com <60% de "stayed to watch" raramente performam; os melhores ficam em 70–90% (5.400 Shorts, 33 canais, dados de 2023) | Fato reportado (correlação observacional, não causalidade) | Galloway & Gileta, via heduno.com/guides/creators/write-hooks-that-stop-the-scroll |
| Saudação, vinheta de canal ou cartão de logo consome a janela dos 3 s antes de o espectador ter motivo para ficar; abrir com a promessa/hook | Guia prático de plataforma/criador (consenso, não estudo controlado) | forelab.co/learn/social-video-craft; shortgenius.com/blog/intro-and-outro |
| Logos sonoros: complexidade melódica ajuda o **reconhecimento** e atrapalha a **lembrança cantada** (90 logos, N=1.860) | Fato (estudo revisado por pares; online, piano, sem nomes de marca — mede memória, não venda) | Silas et al. (2026), *Psychology of Aesthetics, Creativity, and the Arts*, doi.org/10.1037/aca0000870 |
| Logo sonoro de ~6 tons gerou maior disposição a pagar que 3 ou 9 tons | Fato reportado (estudo de 2012, via fonte secundária) | Krishnan, Kellaris & Aurand (2012), via tadadam.com/en/blog/simple-or-distinctive-sonic-logo |
| 75,1% identificaram marcas famosas só pelo som (N=353, Taiwan, 2010); duração do logo não afetou reconhecimento | Fato **para marcas já famosas** — não promete nada para canal novo | Wu, Fu, Huang & Wang (2010), via tadadam.com/en/blog/brand-recognition-by-sound-alone |
| Intro/outro consistentes e bordão fixo fazem o espectador reconhecer o canal e voltar; fechar costurando com a abertura aumenta loop/reassistida | **Hipótese** de guias de criador — plausível, sem estudo controlado encontrado; testar com os dados do canal (Fase 1: medir) | clipopai.com/blog/twelve-clips-one-brand-strip-the-batch-intro-and-outro-pass-nobody-automates-d7c1f57c.html; yiha.ai/blogs/how-to-make-a-loop-video-for-tiktok-reels-and-shorts |
| "Ritual/assinatura aumenta retenção em X% / seguidores em Y%" (números de blog de marketing) | **Não verificado** — sem fonte primária; não usar em decisão nem em promessa | — |

Leitura honesta: a evidência forte é sobre **não desperdiçar os primeiros
3 s** e sobre **memória de som curto**; a evidência de que ritual/bordão
gera retorno neste canal é hipótese. Por isso a abertura foi desenhada como
moldura do hook (título visível desde t=0, ritual cabe em ~2 s) e não como
vinheta: se o ritual custar skip rate, quem diz é a medição, e a variante
curta é a saída pronta.

## Regras de uso (editorial)

1. **Hook primeiro, sempre:** título/gancho do episódio visível desde t=0;
   o ritual nunca empurra a promessa para depois de ~2 s.
2. **Variante curta (~0,9 s)** quando o hook é notícia urgente (queda,
   acidente, fato do dia): só faixa + mascote já em posição + título, sem
   balão — o bordão vai só na voz e a assinatura sonora continua.
3. **Consistência ou nada:** mesma faixa, mesmo bordão, mesmo som, mesma
   posição do mascote. Ritual que muda toda semana não vira reconhecimento.
4. **Veredito não inventa:** a frase-padrão só emoldura o veredito do
   roteiro (conferido por fatos, como hoje); CTA é um só (seguir).
5. **Opt-in por roteiro:** episódio novo declara o uso; episódio existente
   e homologado não ganha ritual retroativamente. Bordão e som só viram
   definitivos por decisão do titular.

## Implementação

- `src/ei/producao/ritual.py` (novo, ao lado de `mascote.py`):
  `abertura(ctx, t, titulo, bordao, variante='normal'|'curta')`,
  `fechamento(ctx, t, veredito, frase_padrao, cta, bordao)`,
  `faixa_assinatura(ctx, t)`, `assinatura_sonora(variante)` (sinal float
  mono 44,1 kHz, determinístico), `mixar_assinatura(mix, inicio_s)` e
  `escrever_wav_assinatura(caminho)`. Parametrizável por
  título/bordão/veredito/CTA; variante inválida levanta `ValueError`.
  Movimento contínuo (mascote respirando, brilho viajando na faixa, pulso
  do CTA) para o QA de congelamento.
- `som.py` e `montagem.py` **não foram alterados** (entram no hash de
  todos os vídeos): a assinatura é sintetizada em `ritual.py` no mesmo SR
  e formato de `som.mixar`, e quem adota o ritual mistura com
  `mixar_assinatura()` no sinal que já tem.
- `src/ei/producao/estoque.py`: `ritual.py` entra no hash de
  `estoque.versao()` só para quem o importa — mesmo tratamento de
  `componentes.py`/`mascote.py`; quem usa o ritual também passa a depender
  de `mascote.py` (que ele importa). Hash de quem não usa não muda
  (conferido por teste com o pino do EI-006).
- `tests/test_carisma_ritual.py`: durações, abertura normal/curta distintas
  e parametrizáveis, fechamento parametrizável, variante inválida, faixa
  nas cores PE, assinatura sonora (duração, pico, determinismo, notas no
  espectro, mistura sem mutar, WAV), opt-in (nenhuma cena/roteiro existente
  cita o ritual) e hash de estoque inalterado.
- Prova local (fora do repo, em
  `~/workspace/engenharia-invisivel-post/carisma/item2-ritual/`):
  `abertura.png`, `abertura-curta.png`, `fechamento.png` (1080×1920),
  `assinatura-abertura.wav`, `assinatura-fechamento.wav` e
  `demo-ritual.mp4` (~4,6 s: abertura + fechamento com a assinatura),
  conferidos visualmente.

## Pendências do titular

1. Escolher o bordão definitivo entre as 4 opções (ou outro) — troca é só
   texto, código não muda.
2. Ouvir `assinatura-abertura.wav`/`assinatura-fechamento.wav` e aprovar o
   som (notas, batida de prancheta) ou pedir ajuste.
3. Aprovar o visual da prova (faixa, balão, carimbo, CTA) ou pedir ajuste.
4. Decidir em qual episódio o ritual estreia (opt-in); nada foi publicado
   nem agendado neste item.
