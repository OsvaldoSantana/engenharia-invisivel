# Carisma, item 1 de 7 — personagem-assinatura, 27/12/2026

Autorizado pelo titular em 27/12/2026 ("monte um plano com muita pesquisa e
implemente item a item individualmente"). Nada publicado, nenhum episódio
existente alterado: o mascote é **opt-in por roteiro** e nenhum roteiro ou
cena atual o usa. Este item entrega o personagem e as regras; colocá-lo num
episódio é decisão posterior (item seguinte do plano / titular).

## Decisão

- **Nome: "Capitão Prancheta"** — escolhido pelo titular em 27/12/2026.
  A prancheta já é o segundo item-assinatura do visual; o nome a promove a
  identidade do conferente que checa a conta antes do veredito. Registro
  histórico das opções consideradas (o código não depende do nome):
  1. Zé Prumo (provisório até 27/12/2026, usado na prova visual)
  2. **Capitão Prancheta** (escolhido)
  3. Mestre Arco
- **Visual:** capacete amarelo grande (item-assinatura, lê em 1 segundo em
  miniatura), prancheta na mão (segundo item-assinatura), camisa azul,
  acentos verde/vermelho mínimos. Paleta da bandeira de Pernambuco:
  azul `#3155A4`, amarelo `#FFB511`, vermelho `#C34342`, verde `#00AD4A`.
- **Sem fantasia regional:** nada de chapéu de cangaceiro, alpercata, gibão
  ou qualquer marcador de "nordestino típico". O sotaque já está na voz; o
  personagem é um engenheiro/conferente, não um estereótipo.
- **Expressões (5, fechadas):** `neutro`, `espanto`, `ironia`, `veredito`,
  `aposta` — sobrancelha, olho, boca, gesto e prancheta mudam juntos
  (veredito = dedo para cima + check verde na prancheta; aposta = palma
  aberta + "?" na prancheta).

## Pesquisa — fato, hipótese, não verificado

Fontes levantadas na pesquisa do plano de carisma (27/12/2026):

| Afirmação | Estado | Fonte |
|---|---|---|
| Mascote reconhecível rápido pede silhueta simples, 2–3 cores, um item-assinatura e uso consistente | Guia prático de design de mascote para canais (não é estudo controlado) | cartoon-ai.studio/blog/youtube-channel-mascot; versely.studio/blog/building-a-faceless-brand-channel |
| "Persona effect" (personagem/persona aumenta engajamento/aprendizado) é pequeno e condicional, não garantido | Fato da literatura revisada; efeito depende de contexto | Gamage & Ennis (2018) |
| Representação do Nordeste como seca, atraso e caricatura é estereótipo a evitar | Fato (debate público/documentado) | Intercom Nordeste 2025; Instituto Claro, 15/12/2026 |
| Paleta azul/amarelo/vermelho/verde acima | Fato (cores da bandeira de PE) | bandeira de Pernambuco |
| "Mascote aumenta retenção em X% / seguidores em Y%" (números de marketing que circulam em blogs) | **Não verificado** — sem fonte primária; não usar em decisão nem em promessa | — |
| O mascote vai aumentar retenção/comentários deste canal | **Hipótese** a testar com os dados do canal (Fase 1: medir), não premissa | — |

Leitura honesta: a literatura não promete ganho; o que o personagem compra é
**reconhecimento e consistência** (o espectador sabe em 1 segundo que é o
Engenharia Invisível) e um veículo para os rituais dos próximos itens
(aposta, veredito). Se funciona aqui, quem diz é a medição, não o blog.

## Regras de uso (editorial)

1. **Posição consistente:** canto inferior esquerdo, fora da legenda e da
   área central (`POSICAO_PADRAO = (215, 1180, 430)` em 1080×1920). Mesma
   posição episódio após episódio é o que constrói reconhecimento.
2. **Nunca substitui conta nem fonte:** o mascote reage; quem prova é o
   cálculo na tela com fonte, como hoje. Ele não "diz" número nenhum.
3. **Ironia só sobre a intuição errada** ("achou que aguentava, né?"), nunca
   sobre pessoa, região, sotaque ou profissão.
4. **Opt-in por roteiro:** episódio novo declara o uso; episódio existente e
   homologado não ganha mascote retroativamente.
5. Nome definitivo por decisão do titular em 27/12/2026: Capitão
   Prancheta. Visual segue pendente de aprovação; nada vira marca em
   capa/bio antes da estreia decidida pelo titular.

## Implementação

- `src/ei/producao/mascote.py` (novo, ao lado de `componentes.py`):
  `mascote(ctx, x, y, s, t, expressao='neutro', vira=1, entrada=True)` —
  procedural (cairo, primitivas de `desenho.py`), parametrizável por
  expressão/posição/escala/espelho, com movimento contínuo (respiração,
  piscar, prancheta balançando) para o QA de congelamento. Expressão fora
  da lista levanta `ValueError`. Os 14 componentes existentes e o
  `componentes.personagem()` genérico **não foram alterados**.
- `src/ei/producao/estoque.py`: `mascote.py` entra no hash de
  `estoque.versao()` só para quem o importa — mesmo tratamento que
  `componentes.py` recebeu na Fase 3. Sem isso, um arquivo novo em
  `producao/` mudaria a versão de todos os vídeos não homologados e
  forçaria re-render do estoque. Com isso, hash de quem não usa não muda
  (conferido por teste com o pino do EI-006).
- `tests/test_carisma_personagem.py`: 5 expressões em vários instantes,
  expressões visualmente distintas, posição/escala/vira, paleta, expressão
  inválida, opt-in (nenhuma cena/roteiro existente cita o mascote) e hash
  de estoque inalterado.
- Prova visual (fora do repo, em
  `~/workspace/engenharia-invisivel-post/carisma/item1-personagem/`):
  `neutro.png`, `espanto.png`, `ironia.png`, `veredito.png`, `aposta.png`
  (1080×1920) e `folha-5-expressoes.png`, conferidas visualmente.

## Pendências do titular

1. ~~Escolher o nome definitivo~~ — feito em 27/12/2026: Capitão
   Prancheta (opções eram Zé Prumo e Mestre Arco).
2. Aprovar o visual da prova ou pedir ajuste (capacete, prancheta, cores).
3. Decidir em qual episódio o mascote estreia (opt-in); nada foi publicado
   nem agendado neste item.
