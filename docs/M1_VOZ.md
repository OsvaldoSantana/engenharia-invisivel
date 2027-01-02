# M1 — Voz neural local (Piper)

12/12/2026. Substitui o eSpeak (voz formântica do EI-08) pela voz neural Piper pt_BR "faber" (medium), que roda local, sem rede na síntese e sem custo.

## Como funciona
- `PiperAligned` sintetiza cada segmento da narração como fala contínua, um bloco por frase, com 0,25 s de silêncio entre frases.
- O início de cada legenda sai do alinhamento fonético do próprio Piper: a primeira palavra da legenda marca o início. É alinhamento acústico de verdade, melhor que as marcas SSML do eSpeak.
- Nos 15 segmentos dos 3 roteiros, a contagem de palavras do texto bate exatamente com a do alinhamento. Se não bater, a síntese é rejeitada.
- O áudio é cortado nos mesmos lotes por frase que `timing()` já validava. A cadeia de verificação do EI-08 (hashes de lote, PCM, legendas, mix) continua valendo sem mudança.
- O eSpeak fica só como alternativa de teste (`--voice ESPEAK-BR-A`).

## Licença
O motor piper-tts 1.9.1 é GPL-3.0-or-later, usado como ferramenta local; o áudio gerado não é coberto pela GPL. O modelo, segundo o model card, usa dataset CC0 e foi ajustado a partir do Hi-Fi TTS, falante 92 (dataset CC BY 4.0 sobre gravações de domínio público da LibriVox). Dependências em `requirements-voz.txt` (separado, porque `requirements-render.txt` entra na cadeia de hashes histórica). O modelo não vai para o Git: `python scripts/baixar_voz.py` baixa e confere o SHA-256.

## Resultado (Linux, VTK 9.6.2, llvmpipe)
| Pauta | Duração (eSpeak → Piper) | Legendas | LUFS / pico | Render+encode |
|---|---|---|---|---|
| Pressão | 66,0 → 54,8 s | 16 | −15,9 / −1,98 dBTP | ~45 s |
| Torque | 60,2 → 51,1 s | 15 | −15,9 / −1,95 dBTP | 34,6 s |
| Hidráulica | 78,0 → 68,2 s | 18 | −16,1 / −1,98 dBTP | ~55 s |

A cadeia foi conferida com `audiovisual_worker verify`. Os vídeos ficam fora do Git.

## O que o M1 não resolve (vai para o M2 e para o roteiro)
- Os roteiros são acadêmicos e cheios de ressalvas. É o maior problema de retenção, e não é de voz.
- O layout parece painel de dados, com faixas "RASCUNHO · NÃO PUBLICAR". A animação continua em 10 Hz com repetição. A hidráulica passa de 60 s.

## Sotaque regional: levantamento dos dados para treino (12/12/2026)

O Osvaldo pediu treino real da voz com sotaque carioca ou pernambucano, sem ter alguém para gravar.

**Descartado: podcast ou vídeo do YouTube com pessoas reais.** Seria treinar com a voz de pessoas que não autorizaram. A voz é protegida como direito de personalidade, os termos do YouTube proíbem baixar o conteúdo, e o áudio tem direito autoral. Isso põe em risco o canal monetizado. O mesmo vale para o CORAA, que inclui o NURC-Recife (pernambucano): a licença é CC BY-NC-ND, que proíbe uso comercial e obra derivada.

**Common Voice pt 17.0 (CC0), medido em 12/12:** são 172,6 h validadas, das quais 123,9 h não têm sotaque informado.

| Marcado como | Horas | Falantes | Observação |
|---|---|---|---|
| Pernambucano | ~0 (9 falas) | 1 | inviável |
| Nordestino (todos) | ~0,6 | ~10 | pouco e misturado |
| Carioca | 1,9 | ~17 | 1,4 h são de **uma única mulher**; os homens somam ~0,45 h, de 6 pessoas |

Conclusões:
- **Pernambucano gratuito não existe** em base com licença comercial.
- **Carioca gratuito é fraco.** Treinar com o bloco grande seria copiar a voz de uma pessoa específica e trocar o narrador para voz feminina. Os homens dão ~27 min, de frases lidas e formais, com microfones caseiros. Isso basta para um experimento de sotaque leve, não para uma voz de canal.
- Uma saída futura é achar mais cariocas entre as 124 h sem marcação, detectando os marcadores do sotaque (chiado do /s/ e /r/ de final de sílaba). É pesquisa, sem garantia.
- **Locutor contratado** é o caminho de qualidade: 1 a 2 h gravadas, com licença por escrito para treino de IA e uso comercial. Na referência da Cronoshare, locução sai por R$ 250 a R$ 1.000 por hora de gravação. Licença para treino de IA tende a custar mais e alguns locutores recusam, então isso precisa de orçamento.

## Sotaque pelas sessões da Câmara (12/12/2026, decisão do Osvaldo)

- **Fonte:** discursos no Plenário. As transmissões são CC BY 4.0, e o crédito à Câmara vai na descrição dos vídeos. O sotaque escolhido é o pernambucano.
- **Princípio:** aprender o jeito de falar de um grupo, nunca a voz de uma pessoa.
  - Nenhum deputado passa de 12% da fala (`equilibrar`).
  - O timbre continua sendo o da voz do canal.
  - Uma checagem automática compara a voz gerada com a de cada falante do treino e reprova se ficar parecida com algum deles.
- **Manifesto:** `dados/voz/manifesto_pe.json`, gerado por `scripts/voz/coleta_camara.py`. São 257 trechos de 22 deputados, ~15 h de fala, em 128 sessões; o download total é de ~28 h, porque cada trecho leva ±90 s de folga.
- **Download:** o YouTube bloqueia tanto o sandbox quanto os servidores do GitHub ("confirme que não é robô"), como mostrou a sonda de 12/12. Por isso o download roda no PC do titular, com `scripts/voz/baixar_sessoes.ps1`. Não usamos cookies da conta Google dele em servidor, porque isso exporia a conta.
- **Próximos passos:**
  1. Alinhar áudio e texto com reconhecimento de fala e cortar frases de 2 a 12 s.
  2. Filtrar ruído, aplauso e fala sobreposta.
  3. Ajustar o modelo a partir do faber no Kaggle (GPU).
  4. Converter o timbre para o faber.
  5. Rodar o QA de semelhança com os falantes do treino.

### Atualização (12/12, tarde): fonte oficial sem YouTube

O Osvaldo perguntou se os sites do governo não tinham o arquivo, e têm. O **Arquivo Sonoro da Câmara** (imagem.camara.leg.br/internet/audio) publica o áudio de cada sessão do Plenário com o roteiro de oradores (nome e horário). O botão "Copiar áudio" gera um MP3 de qualquer trecho; na amostra, saiu em 32 kHz mono. O crédito pedido é "Arquivo da Câmara dos Deputados".

- `scripts/voz/arquivo_sonoro.py listar PE`: pega na API os dias em que deputados de PE discursaram, acha as sessões do Plenário nesses dias e recorta cada fala do roteiro, de 45 s a 15 min. Depois equilibra os falantes, com teto de 12% cada. O resultado está em `dados/voz/trechos_pe.json`: **544 trechos, 20 deputados, 24 h**.
- `scripts/voz/arquivo_sonoro.py baixar`: baixa pelo mesmo recurso público, com pausa entre pedidos, e retoma de onde parou.
- O caminho pelo YouTube foi descartado: a lista antiga, o script de PowerShell e a sonda saíram. Não é mais preciso usar o PC do titular.

### Suspensão (26/12/2026)

- **Resultado:** a sessão 2 terminou no Kaggle (época 348, passo 89.846). O processo do GitHub acabou em falha porque só espera 5h30. As 5 amostras ficaram com semelhança de 0,925 a 0,987 com falantes da base, acima do limite de 0,90.
- **Decisão:** a voz não entra na produção e o treino com essa base para. As falas são públicas, mas não há consentimento dos falantes para gerar voz sintética. O workflow que enviava qualquer pasta ao Kaggle foi removido.
- **Produção:** segue a Piper faber, com hash conferido.
- **Voz nova:** só com base consentida, licenciada ou sintética original, e aprovada por `src/ei/homologacao_voz.py`: 50 frases inéditas ou mais, 20 termos técnicos, erro de transcrição comparado com a faber, pior semelhança abaixo de 0,90, teste cego e hash.

### Voz própria (26/12/2026)

O titular determinou retomar o treino de uma voz do canal. A base com deputados continua suspensa; esta usa outra base e outro método.

- **Base:** Common Voice 22, CC0-1.0, gravado por voluntários que doaram a voz ao domínio público. É licença ampla, inclusive comercial, mas não um termo específico para voz sintética; por isso a voz final não pode parecer com nenhum doador. Medido: homens com sotaque nordestino declarado somam menos de 1 h, a maior parte ainda não validada pela comunidade (o caderno confere pela transcrição).
- **Método** (`kaggle/voz-propria`): Piper com vários falantes a partir da faber. Os nordestinos formam um grupo só; os outros brasileiros entram separados, até 20 min cada. A voz do canal é a média dos vetores, com 60% no grupo nordestino.
- **Avaliação:** 60 falas do canal fora do treino, erro de transcrição contra a faber e pior semelhança com qualquer doador. Depois, teste cego e `src/ei/homologacao_voz.py`. A produção segue com a faber.
- **Privacidade:** áudio e checkpoint ficam no Kaggle privado; aqui só sai o relatório agregado.

### Voz suspensa e rotas fechadas (26/12/2026, depois do QA independente)

**Não há voz nova homologada nem treino liberado.** A produção segue com a Piper faber.

- **Execução 51898364924:** não será promovida, distribuída nem repetida. A base tem licença CC0, mas não traz autorização específica de adulto para voz sintética comercial.
- **Rotas removidas do Actions:** envio de caderno, coleta de falas, preparo da base, publicação de dataset, cópia de checkpoint e download de amostras ou logs. Sobrou `voz-propria.yml`, que só consulta o estado e mostra números agregados por lista fechada. Um teste reprova qualquer workflow que reabra essas rotas.
- **Cadernos:** os três param antes do primeiro download.
- **Os cinco artefatos antigos continuam no GitHub**, públicos, até o titular decidir.

**O que o código confere** (`src/ei/homologacao_voz.py`): registro por pessoa com hash do material e da evidência; o material usado é o registrado (`conferir_entrada`, antes e depois de baixar); 60 frases diferentes; 20 termos dentro delas; semelhança medida para cada pessoa do registro; falantes de teste separados; hash do modelo real.

**O que o código não prova:** que a pessoa existe, é adulta e autorizou. Passar no portão não homologa. Antes de qualquer treino novo faltam: autorização de cada adulto conferida por pessoa e guardada fora do repositório, caderno redesenhado (avaliação por pessoa, modelo final sem vetores individuais, retomada provada) e revisão independente dos dois.

### Treino retomado pelo titular (26/12/2026, à noite)

O titular viu a medição do PR 91 e mandou retomar o treino, para esta voz narrar o Engenharia Invisível. Vale sobre as suspensões acima só para este caderno, neste ramo.

- **Medição (PR 91):** o limite de 0,90 no WavLM reprovaria 89% das falas de quem é de fora e 4 de 5 frases da própria faber. Em duas medidas melhores, a voz de 14/12 fica, no conjunto, tão longe do deputado mais parecido quanto duas pessoas diferentes ficam entre si. Falha real: o timbre muda de frase para frase.
- **Método** (`kaggle/voz-pe-timbre`): a mesma base de 3 h, agora com o modelo sabendo quem fala. No fim, todos os vetores viram a média; o modelo final não guarda vetor individual. Dois pontos de partida na mesma sessão: faber e sessão 2.
- **Avaliação:** 50 falas do canal, erro de transcrição contra a faber e a voz antiga, semelhança em três medidas e estabilidade do timbre.
- **O que a licença não resolve:** a CC BY da Câmara cobre o áudio, não o direito de voz de cada pessoa. A voz só entra em vídeo depois de ouvida e aprovada pelo titular, com o crédito "Arquivo da Câmara dos Deputados".
- **Falha de `ei-voz-propria`:** o caderno passava `--data.num_speakers`, que o Piper já liga a `--model.num_speakers`, e parava antes de treinar. Gastou 0,29 h.

## Adendo 30/dez/2026 — Version 4 concluída, voz em avaliação, não adotada

- Treino Kaggle `ei-voz-pe-treino` Version 4 concluído: época 535, passo
  137.974, 2.317 frases, 17 falantes, maior fatia 9,4%. Outputs baixados
  em 30/dez (amostras frase0–4, ONNX `pt_BR-ei_pe-medium`, relatório);
  checkpoints não extraídos. Modelo e áudios ficam fora do repo
  (`~/workspace/engenharia-invisivel-post/voz-escuta/`).
- Análise corrigida: cada amostra tem falante mais parecido DIFERENTE
  (5 nomes em 5 amostras, cossenos 0,959–0,978) — assinatura de média de
  grupo, não cópia de indivíduo. Linha de base faber×faber média 0,949:
  o limiar antigo de 0,90 reprovaria a própria faber. Limite: sem
  `centroides.npz`, distribuição completa e margem 1º–2º não mensuráveis.
- Escuta do Osvaldo (30/dez): sotaque presente, mas acústica/captação da
  Câmara e tom oscilante entre frases. Voz NÃO adotada; produção segue faber.
- Em avaliação: (1) tratamento do áudio gerado (EQ, redução de
  reverberação, uniformização de tom); (2) Chatterbox com referência
  construída da base de treino. Adoção só após escuta e decisão dele.

### Rodada 1 do timbre único: resultado (27/12/2026, lido em 01/01/2027)

Treino diferente do Version 4 acima: o modelo sabe quem fala, e a voz final é a média dos falantes. 9,57 h de sessão, 50 falas do canal.

| Voz | Palavras erradas (transcritor) | Timbre estável, ResNet293 / TitaNet | Deputado mais parecido, no conjunto |
|---|---|---|---|
| a (parte da faber) | 20,7% | 0,843 / 0,828 | 0,505 / 0,555 |
| b (parte da sessão 2) | 15,0% | 0,818 / 0,809 | 0,533 / 0,563 |
| de 14/12 | 17,9% | 0,770 / 0,767 | 0,481 / 0,545 |
| faber | 9,0% | 0,908 / 0,921 | 0,373 / 0,328 |
| pessoas reais | | 0,867 / 0,845 | mesma pessoa 0,832 / 0,798; outra pessoa 0,419 / 0,425 |

- O timbre ficou mais firme. A pronúncia melhorou pouco e ainda perde da faber.
- **Corrige o PR 91:** com 50 falas, as vozes treinadas ficam acima do que é comum entre duas pessoas diferentes, e bem abaixo de "mesma pessoa". Quase empatam entre vários deputados: lembram o grupo, não uma pessoa.
- **Rodada 2** (`kaggle/voz-pe-timbre-2`), pedida pelo titular em 01/01/2027 ("Rodar o treino"): a faber entra como mais um falante para segurar a pronúncia, e a voz final sai em misturas de 100, 70 e 50% de PE. São dois treinos iguais, e num deles as falas passam antes por limpeza de eco e ruído, por causa da escuta de 30/12.
  - Primeiro envio (01/01/2027, 21h12): caiu antes de treinar, com 1 h de cota gasta. A `jsonargparse` 5.0.0, de 31/12/2026, tirou uma função que o `lightning` usa, e a instalação pegou a versão nova. Correção: versões fixas, conferência no primeiro minuto e uma prova de uma época antes da limpeza. Ensaio completo em CPU passou, e a falha imitada para na prova. A mesma sessão mediu a síntese mais calma: não melhora a pronúncia (voz `b`: 15,3% contra 15,8% de erro de palavra; faber: 10,4% contra 9,7%).
