# Política econômica

A política efetiva `config/policy.json` mantém o teto mensal em zero, sem operações externas. R$50 (15 PoC, 25 pesquisa/roteiro, 10 reserva) é proposta anterior, não despesa autorizada; não contempla piloto público ou remuneração de participantes. R$1,50 por Short é meta experimental. Orçamento recorrente a definir com custos reais.

EI-01: em transação, reservar custo máximo por operação e episódio antes de efeito externo. Realizado + reservas ativas + nova reserva <= teto por janela e episódio. Centavos inteiros; não contar duas vezes a reserva conciliada. Operações estimated/reserved/charged/reconciled/released/unknown; desconhecido permanece reservado até conciliar. Não reexecutar chamada potencialmente cobrada sem comprovação. Cota esgotada bloqueia, sem bypass.

Custo variável: roteiro + voz + render/energia + revisão + armazenamento/distribuição. Registrar reprocessamentos e falhas. Custo total inclui desenvolvimento, manutenção, licenças e trabalho humano. Receita atribuída líquida de taxas/estornos, não views ou cliques; margem de contribuição = receita líquida - custos incrementais. Primeiro obter evidência por real investido, depois otimizar margem sob portões de qualidade.
