# Termo de abertura — v0.2

Versão 0.2.0 | 12/12/2026 | Titular: Osvaldo Santana | Gerente e implementador: Claude. Substitui a v0.1.0 de 07/12/2026, que está no histórico do Git.

## Objetivo
Pôr no ar um canal de Shorts em português sobre engenharia e ciência do cotidiano, com animação procedural em código (VTK), voz neural local e nenhuma imagem gerada por IA. Tudo roda sozinho: pauta, roteiro, render, publicação e métricas. O canal é um experimento econômico. A pergunta é se a animação por código derruba o custo por vídeo a ponto de um canal dark dar margem, já que as imagens são o principal custo da Tronqueira.

## O que mudou em relação à v0.1 (decisões do titular em 12/12)
- **Canal real e 100% automatizado.** Criar o canal, publicar e coletar métricas entram no escopo. Nenhum vídeo espera aprovação manual.
- **Portões humanos saem.** Revisor independente, especialista, painel de espectadores e avaliação cega por pessoas são trocados por QA automático (seção abaixo).
- **Reuso permitido.** Pode reaproveitar código e infraestrutura da Tronqueira. Contas, chaves, orçamento e dados continuam separados.
- **Implementação pelo Claude.** O ChatGPT está pausado no repositório.

## Premissas mantidas
Sem API de imagem generativa. Afirmação técnica só com fonte vinculada. Ativos próprios. Rastreabilidade por hash. Gasto pago só depois de reservado dentro do teto. Nenhum código gerado por IA é executado em produção: o manifesto de cenas é declarativo e usa lista fechada de ações. Nenhum segredo no Git.

## Parâmetros
- PT-BR. Shorts verticais 1080×1920 a 30 fps com animação atualizada a 30 Hz. Duração de 60 a 150 s ([estratégia de conteúdo](ESTRATEGIA_CONTEUDO.md)).
- YouTube primeiro; outras redes depois do portão P2.
- Ritmo inicial de 1 Short por dia. Sobe para 2 quando houver estoque de 14 dias.
- Custo marginal alvo abaixo de R$ 0,50 por Short. O único custo variável previsto é o roteiro por API: render e voz rodam de graça.
- O teto mensal fica em `config/policy.json`. Enquanto não houver aprovação, vale R$ 0.

## QA automático (substitui os portões humanos)
Todo vídeo precisa passar por todos os itens antes de publicar. Um item reprovado bloqueia a publicação e manda o vídeo para nova geração, nunca para uma pessoa.
1. Cada afirmação técnica do roteiro tem fonte vinculada no knowledge pack. Fórmulas são recalculadas pelo código e os limites declarados aparecem.
2. O roteiro não traz instrução de execução perigosa (eletricidade, carga suspensa, pressão, gás), nem receita de explosivo, arma ou veneno, nem desafio imitável, nem personagem com direitos autorais (lista de bloqueio da [estratégia](ESTRATEGIA_CONTEUDO.md)). Os modelos físicos usados são verificados.
3. Funil de viralidade da [estratégia](ESTRATEGIA_CONTEUDO.md): gancho no 1º segundo, uma pergunta, revelação no final e final em loop.
4. Originalidade: o vídeo não repete pauta, gancho nem descoberta de outro já publicado (deduplicação do EI-02.4).
5. Mídia: duração entre 60 e 150 s, 30 fps reais, áudio entre −18 e −14 LUFS com pico até −1,5 dBTP, legenda sincronizada e nenhum quadro preto ou congelado acima de 1 s.
6. Segunda leitura por um modelo diferente do que escreveu o roteiro, só para checar fatos contra as fontes. É um parecer: não decide sozinho, mas uma reprovação bloqueia.

## Portões
- **P1 — primeiro Short publicado sozinho.** O Actions gera, passa no QA e publica sem intervenção.
- **P2 — 14 dias de operação contínua.** Sem falha manual, custo por Short medido e estoque de 14 dias.
- **P3 — tração, 28 dias depois do P2.** Algum Short com 5.000 views, ou 100 inscritos. Se não passar, formato, temas e ritmo são revistos com o titular.
- **P4 — escala.** Ritmo de 2 por dia e outras redes, com custo e receita conciliados.

## Fora do escopo por enquanto
Anúncios pagos, infraestrutura paga, uso do notebook da Volga para render (o render roda no Actions), treinamento de modelos e outras redes antes do P2.

## Adendo — 27/12/2026 (Fase 0; não apaga o texto acima)

- **Governança:** Claude ficou sem cota em 27/12/2026; Muse assumiu operação, postagens e revisão. Produtor e revisor são papéis separados e auto-homologação continua proibida. Revisão por outra IA não é auditoria humana independente; se produtor e revisor forem do mesmo fornecedor/família de modelo, a limitação é declarada no parecer. Nomear o revisor independente viável segue pendente do titular.
- **Cadência:** substitui o "ritmo inicial de 1 Short por dia" dos Parâmetros. Regra final do titular: postar o próximo a cada 1.000 Views do vídeo anterior ou 24h após ele, o que vier primeiro, **sem limite diário** (`config/canal.json`, bloco `cadencia`).
- **Plataformas:** o canal já publica também no Instagram (@engenhariainvisivelraiox), além do YouTube; o registro por episódio × plataforma vive em `dados/publicacoes.json` (`plataformas`). Facebook/TikTok entram quando houver rota e consentimento, já com declaração de IA definida (ver `docs/M4_PUBLICACAO.md`).
