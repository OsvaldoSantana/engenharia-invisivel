# M7 — Instagram e TikTok

26/12/2026. O titular pediu os dois canais, com contas próprias, rotas oficiais e gasto zero. **Nada publica ainda:** `ligada` é falso nas duas redes em `config/redes.json`, e o código só lê.

## Instagram
- API do Instagram com Login do Instagram. Conta profissional; permissões `instagram_business_basic` e `instagram_business_content_publish`. Para conta própria, o acesso padrão basta.
- App da Meta só deste canal. O token vai direto para o segredo `IG_TOKEN`, dura 60 dias e precisa ser renovado antes.
- **Conferir o Instagram (dry-run)** exige o @ do canal, conta profissional, cota visível e o ID registrado. Token de outra conta reprova. A leitura não segue redirecionamento, manda o token só no cabeçalho e mostra só o código numérico do erro. Cota: janela de 24 h e total lidos da API; cota cheia é leitura válida, mas sem vaga. Vídeo com foto só tem legenda pronta com autor, licença com versão, endereços e aviso de alteração.
- Teto: a documentação fala em 50 publicações em 24 h numa página e 100 em outra. Tratar 50 como teto.

## TikTok
- As diretrizes (30/11/2026) não aceitam ferramenta para subir vídeo só nas próprias contas. Não construir uploader: usar o agendador do TikTok Studio ou um agendador parceiro.

## Legendas
Cada legenda guarda o hash do roteiro para o qual foi escrita. Se o roteiro muda, ela é recusada até alguém revisar o texto e trocar o hash. `python -m ei.redes.instagram legendas` mostra a situação.

## Falta para publicar
1. Contas criadas pelo titular; ID em `config/redes.json`; `IG_TOKEN` gravado; conferência verde.
2. Arquivo: a especificação do Reels pede AAC a 128 kbps e MP4 sem lista de edição. O render usa 160 kbps e, num clipe de teste com os mesmos parâmetros, saiu com a lista. `-b:a 128k -bf 0 -flags +cgop -use_editlist 0` resolveu no clipe. Não testado na API.
3. Endereço público do MP4 na hora do envio, exigido pela API nesta forma de login.
4. Homologação própria de cada rede, reserva antes do envio e resposta perdida como `INCERTO`, como no YouTube.

O código fica em `src/ei/redes/`, fora de `producao/`: mudar aqui não refaz MP4 nem invalida homologação.
