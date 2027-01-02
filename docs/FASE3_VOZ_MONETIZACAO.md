# Fase 3 — Voz própria e monetização (itens 3.6 e 3.7)

27/12/2026. Fonte dos limiares: pesquisa e planejamento de 27/12/2026
(`pesquisa-e-planejamento-engenharia-invisivel.md`, seções 1 e 2). Este
documento não promete receita, não projeta ganho e não clona voz de ninguém:
é o caminho e os degraus, com o que é fato oficial separado do que é
secundário/não verificado.

## 1. Voz própria (3.6) — estado e caminho

### Estado hoje

- Produção narra com **Piper pt_BR "faber"** (TTS genérico, não imita pessoa
  real), modelo com SHA-256 conferido (`docs/M1_VOZ.md`).
- As duas tentativas de voz nova estão **suspensas desde 26/12/2026**:
  a base de sessões da Câmara (semelhança 0,925–0,987 com falantes da base,
  acima do limite 0,90; sem consentimento dos falantes para voz sintética) e
  a base Common Voice 22 (licença CC0 ampla, mas sem autorização específica
  de adulto para voz sintética comercial). Rotas de treino no Actions foram
  removidas; sobrou `voz-propria.yml`, que só consulta estado agregado.
- **Não há voz nova homologada nem treino liberado.** Nada foi clonado e
  nada entra em produção sem amostra aprovada pelo titular.

### Por que voz própria (e por que não é urgente)

Ativo de marca e defesa contra a leitura de "conteúdo inautêntico" do
YouTube (conteúdo repetitivo/produzido em massa é inelegível para
monetização desde 15/07/2025; a revisão é do canal inteiro). A recomendação
da pesquisa é adiar para depois da Fase 2: não é gargalo de retenção hoje.

### Caminho, na ordem — cada passo é decisão do titular

1. **Escolher a fonte da voz** (decisão do titular, sem atalho):
   - **A própria voz do titular**, gravada por ele, com consentimento dele
     registrado; ou
   - **Locutor contratado**, com licença **por escrito** para treino de IA e
     uso comercial (referência de mercado em `docs/M1_VOZ.md`: locução
     R$ 250–1.000/hora de gravação; licença de treino tende a custar mais e
     alguns locutores recusam — pede orçamento); ou
   - **Manter a Piper faber** (opção válida; a declaração de IA já cobre a
     voz sintética nas quatro plataformas).
   - Fora de cogitação, já decidido: podcast/vídeo de terceiros, base sem
     licença comercial, qualquer voz de pessoa real sem autorização
     específica. Voz é direito de personalidade.
2. **Amostra antes de treino**: gravar a amostra (frases do canal, termos
   técnicos) e o titular **ouvir e aprovar** o timbre pretendido. Sem
   aprovação da amostra, não há treino.
3. **Consentimento conferido por pessoa**: autorização de cada adulto
   verificada e guardada **fora do repositório**; no repo entra só o
   registro com hash do material e da evidência. O código confere hashes e
   métricas — não prova que a pessoa existe, é adulta e autorizou
   (`docs/M1_VOZ.md`, suspensão de 26/12/2026).
4. **Homologação** (`src/ei/homologacao_voz.py`): 60 frases diferentes fora
   do treino, 20 termos técnicos dentro delas, erro de transcrição comparado
   com a faber, pior semelhança com qualquer pessoa do registro abaixo de
   0,90, falantes de teste separados, teste cego e hash do modelo real.
   Passar no portão não homologa sozinho: falta a revisão independente.
5. **Troca só com aprovação**: voz nova só entra em produção depois de
   amostra aprovada pelo titular; episódios já postados não são renarrados
   sem decisão nova.

### O que falta hoje (bloqueios reais)

- Decisão do titular sobre a fonte (passo 1) e a amostra (passo 2).
- Caderno de treino redesenhado (avaliação por pessoa, modelo final sem
  vetores individuais, retomada provada) e revisão independente — só depois
  do consentimento conferido.
- Cinco artefatos antigos do treino suspenso continuam públicos no GitHub
  até o titular decidir o destino.

## 2. Monetização (3.7) — limiares, sem promessa

> Ordem de prioridade atualizada em 01/01/2027: `docs/MONETIZACAO_2027-01-01.md`.

Com ~1 seguidor e ~2,8 mil views em 27/12/2026, **nenhum limiar está
perto**. Monetização é consequência de retenção + seguidor, não decisão
deste trimestre. Qualquer número de receita hoje seria invenção — por isso
não há nenhum aqui.

| Plataforma | Degrau | Limiar | Natureza da fonte |
|---|---|---|---|
| Instagram | Presentes em Reels | Conta profissional, 18+, **500+ seguidores**, Brasil na lista | **Secundário** (ajuda oficial não abriu na pesquisa) |
| Instagram | Assinaturas | **10.000+ seguidores**, Brasil na lista | Secundário |
| Instagram | Bônus | Só por convite, sem limiar público; Brasil **não verificado** | Secundário |
| YouTube (YPP) | Entrada antecipada (fãs/Shopping, sem anúncios) | **500 inscritos** + 3 uploads públicos válidos em 90 dias + 3.000 horas qualificadas/12 meses **ou** 3 mi de views qualificadas de Shorts/90 dias; Brasil incluído | **Fato oficial** |
| YouTube (YPP) | Anúncios/Premium (até 31/01/2027) | 1.000 inscritos + 4.000 horas qualificadas/12 meses **ou** 10 mi de views de Shorts/90 dias (horas do feed de Shorts não contam) | Fato oficial |
| YouTube (YPP) | Anúncios/Premium (novos, a partir de 01/02/2027) | 1.000 inscritos + 8.000 horas/365 dias **ou** 20 mi de views de Shorts/90 dias | Fato oficial |
| Facebook | Content Monetization | **Somente por convite**, sem limiar público; presença de 30+ dias, conteúdo original; Brasil na lista **não verificado** — confirmar no Painel Profissional | Secundário |
| Facebook | Estrelas | 500 seguidores por 30 dias consecutivos | Secundário |
| TikTok | Creator Rewards | Brasil entre os 8 países; conta pessoal, 18+, **10.000 seguidores** e **100.000 views nos últimos 30 dias**; só vídeos originais de **1 min ou mais** geram recompensa (secundário) — os ~86 s atuais passam, corte de 50 s não | Fato oficial (limiar) + secundário (1 min) |
| TikTok | Presentes de LIVE/vídeo | Limiar oficial no Brasil **não verificado** (secundário cita LIVE a partir de 1.000 seguidores) | Não verificado |

Leitura da pesquisa: o primeiro degrau alcançável é **Instagram Presentes
(500 seguidores)** e, depois, **YPP entrada antecipada (500 inscritos)**.
Atingir o número não entra automaticamente em programa nenhum: no YPP há
revisão do canal inteiro (~1 mês), políticas de monetização, AdSense, 2FA e
sem advertências ativas — e a revisão de "conteúdo inautêntico" pode
desligar a monetização de tudo. O compilado longo (item 3.5) existe também
porque horas qualificadas do YPP vêm de vídeo longo, não do feed de Shorts.

### Regras quando um degrau chegar perto

1. Conferir elegibilidade **no painel da conta** (a tela é a fonte; limiar
   secundário/não verificado não vira decisão).
2. Dados fiscais/conta são do titular; nenhum cadastro é feito por agente.
3. Afiliado/produto digital só como hipótese pós-audiência; usar a
   credencial de engenheiro como argumento comercial é decisão nova do
   titular (decisão anterior: não usar).
4. Declarar mídia sintética conforme `dados/publicacoes.json` em todas as
   superfícies — errar para menos custa recomendação/monetização; o custo
   do selo é menor (pesquisa, seção 1.5).
