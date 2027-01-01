# Fase 3 — Facebook e TikTok na mesma cadência (item 3.3)

27/12/2026. Gerador: `scripts/pacote_fb_tiktok.py`. Este documento é o passo
manual que sobra depois do pacote pronto — meta: **1 minuto por episódio**,
sem decisão nova na hora de postar.

Por que manual: o Facebook depende do consentimento profissional da Página
(abaixo, uma vez só) e o TikTok não tem rota pública automática própria — a
Content Posting API exige auditoria para post público e app de uso pessoal
pode ser recusado (pesquisa de 27/12/2026, seção 5). Recomendação registrada:
Facebook sim; TikTok manual por enquanto, sem pagar scheduler antes de haver
audiência. Nada aqui publica sozinho.

## Gerar o pacote (automático, antes do checklist)

```bash
python scripts/pacote_fb_tiktok.py \
  --episodio ei-003-ciclovia-tim-maia=/caminho/ei-003.mp4 \
  --saida ~/workspace/engenharia-invisivel-post/pacotes
```

Saída em `pacotes/<id>/`: MP4, `capa.jpg` (quadro de 1,5 s),
`legenda_facebook.txt`, `legenda_tiktok.txt`, `pacote.json` (hashes,
declaração de IA, campos de registro) e `metadados.md`.

## Uma vez só — consentimento profissional do Facebook (titular)

Sem este consentimento, nenhuma ferramenta posta na Página por ele; com ele,
o upload manual abaixo continua valendo e uma futura automação via API de
Reels de Página (agendamento nativo `SCHEDULED`, pesquisa seção 5) fica
desbloqueada. Passo exato no app/site do Facebook, logado como administrador
da Página do Engenharia Invisível:

1. Abrir a Página → **Configurações** (engrenagem) → **Configurações da Página**.
2. **Permissões** → **Acesso à Página** (ou **Funções da Página**, conforme a
   versão da interface): confirmar que a conta do titular está como
   administrador com controle total.
3. Em **Configurações** → **Privacidade**/contas vinculadas, confirmar a
   Página vinculada à conta profissional do Instagram
   `@engenhariainvisivelraiox` (mesma Central de Contas).
4. No **Painel Profissional** da Página, abrir **Monetização** só para
   conferir o que a tela mostra (elegibilidade/convite) — sem aceitar nada
   nesta etapa; o que aparecer ali é a fonte, não este documento.
5. Registrar a data do consentimento em `dados/publicacoes.json`
   (campo de notas da plataforma `facebook` do primeiro episódio postado).

Se algum rótulo de menu diferir na tela, vale a tela: anotar o caminho real
neste arquivo na primeira execução. Este passo é do titular — senha e
confirmações não passam por agente.

## Por episódio — upload TikTok (manual, ~1 minuto)

1. Abrir `tiktok.com/upload` logado na conta do canal (ou app → **+** →
   **Carregar**).
2. Selecionar `pacotes/<id>/<id>.mp4`.
3. Colar o conteúdo de `legenda_tiktok.txt` na descrição (título, declaração
   curta e hashtags já vêm prontos; não editar na hora).
4. Em **Capa**, escolher `capa.jpg` do pacote (ou o quadro de ~1,5 s).
5. Ativar o rótulo **Conteúdo gerado por IA** (declaração registrada em
   `dados/publicacoes.json`: provavelmente não obrigatório para animação
   estilizada + TTS genérico, mas incentivado e sem custo de distribuição
   declarado — pesquisa seção 1.4).
6. **Publicar**. Copiar a URL do vídeo publicado.

## Por episódio — Facebook (manual, ~1 minuto)

1. Abrir a Página → **Criar reel** (ou Meta Business Suite → **Criar post** →
   Reel).
2. Enviar `pacotes/<id>/<id>.mp4`; colar `legenda_facebook.txt` inteira.
3. Capa: `capa.jpg` do pacote.
4. Marcar o selo de IA (`ai_info`) quando a tela oferecer — mesma regra do
   Instagram: áudio que soa real sem rótulo perde recomendação; na dúvida,
   rotular (pesquisa seção 1.3).
5. **Publicar** (ou agendar na mesma cadência do Instagram, se preferir).
   Copiar a URL.

## Depois de postar — registro D+1/D+7

Sem registro, Facebook/TikTok viram superfície sem medição e a Fase 1
(medir) não fecha. Para cada episódio postado:

1. Preencher `pacotes/<id>/pacote.json` → `registro.facebook` /
   `registro.tiktok`: `publicado_em` (ISO com fuso), `url`.
2. Espelhar em `dados/publicacoes.json` →
   `plataformas.<id>.facebook` / `.tiktok`, no mesmo formato do Instagram
   (conta, url, publicado_em, declaracao_ia, observações).
3. **D+1** (24 h depois) e **D+7** (7 dias depois): anotar as views que a
   plataforma mostrar em `views_d1` / `views_d7` nos dois lugares. Se a
   plataforma não mostrar, registrar `null` com nota — não estimar.
4. TikTok só expõe contadores lifetime pela Display API (sem retenção);
   a série temporal é construída com esses snapshots (pesquisa seção 5).

## Limites honestos

- O pacote não homologa episódio: só entra episódio já postado/aprovado.
- Hashtags: teto de 5 (comportamento do app do Instagram desde dez/2025);
  o mesmo bloco serve às três superfícies sem edição.
- Legenda do TikTok é curta por desenho (título + 1ª frase + declaração);
  a descrição completa do roteiro vai no Facebook.
- Nenhum número de alcance/receita é prometido por estar em mais superfícies.
