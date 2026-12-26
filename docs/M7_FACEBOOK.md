# M7 — Facebook

26/12/2026. O titular incluiu o Facebook, com Página da marca, rota oficial e gasto zero. **Nada publica:** `ligada` é falso em `config/facebook.json` e o código só lê.

- **Página:** própria deste canal, administrada pelo perfil do titular. Não entra no portfólio da Tronqueira nem usa o app ou os segredos dela.
- **Criada em 26/12, 11h27**, com ícone, capa, bio, link e categorias. O Facebook recusou a barra: o nome lá é `Engenharia Invisível Raio X`. O endereço usa o ID do perfil (61597729216876); a API usa o ID da Página (1467939553077469), lido na própria Página e a confirmar na primeira conferência com token.
- **Rota:** Reels Publishing API. Permissões `pages_show_list`, `pages_read_engagement` e `pages_manage_posts`, com token da Página de quem pode criar conteúdo nela. Teto de 30 Reels por API em 24 h.
- **Envio do arquivo:** aceita o MP4 direto, sem endereço público.
- **Arquivo:** 9:16, 1080x1920, 24 a 60 qps fixos, H.264, 4:2:0, GOP fechado de 2 a 5 s, AAC LC a 128 kbps ou mais, estéreo, 48 kHz.
- **Duração: 3 a 90 s.** `python -m ei.redes.facebook estoque` mostra quem passa. Em 26/12, EI-001 (90,7 s) e EI-004 (104,3 s) ficam de fora.
- **Medido em três MP4 do estoque (EI-005, EI-006 e EI-009):** áudio mono e um quadro-chave a cada 8,3 s. A especificação pede estéreo e GOP fechado de 2 a 5 s, então o arquivo do YouTube não serve direto. Não precisa redesenhar: uma cópia só para o Facebook, recodificada do MP4 homologado (`-g 60 -keyint_min 60 -sc_threshold 0 -flags +cgop -ac 2`). A cópia tem outro hash e precisa de homologação própria. Não testado na API.
- **Legenda:** a mesma do Instagram, de `config/redes.json` (PR 82). MP4 original, sem marca d'água de outra rede.
- **Identidade:** nome de Página se repete. Antes de qualquer leitura, `config/facebook.json` precisa do ID, do endereço e de quem confirmou os dois na própria Página (`confirmado`: por, em, evidencia). A conferência exige os três iguais: ID, endereço e nome. A Dot leu a Página em público em 26/12, 11h47 (`leitura_publica`): confirma endereço, capa, bio e link, não o ID da API nem quem administra. Por isso `confirmado` segue vazio. O número do endereço e o ID da API são diferentes e um não substitui o outro.
- **Conferir o Facebook (dry-run)** reprova token pessoal, de outra Página ou de Página fora do ar. Não segue redirecionamento e mostra só o código numérico do erro.
- **EI-001 e EI-004** precisam de versão editorial própria de até 90 s, com roteiro e homologação próprios. Não truncar.

Falta: preencher `confirmado` em `config/facebook.json` (quem leu o ID e o endereço na Página, quando e a evidência; até lá a conferência para antes de chamar a API), endereço curto (`engenhariainvisivelraiox`, espera a senha do titular), app da Meta e token do canal, conferência verde, homologação própria e reserva antes do envio.

Fonte: https://developers.facebook.com/documentation/video-api/guides/reels-publishing (atualizada em 30/07/2026).
