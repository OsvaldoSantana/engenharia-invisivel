# P&D: sotaque da Bahia e do Ceará

26/12/2026. Protocolo congelado antes de qualquer ensaio. Só papel: nada foi baixado, treinado ou sintetizado. R$ 0, CPU. A produção continua com a Faber.

**Objetivo:** narração com traços regionais de grupo, sem imitar ninguém. Sotaque e timbre são perguntas separadas. A medida de semelhança de voz (PR 88) não entra aqui, e nada daqui serve para reconhecer pessoas.

## Hipóteses de pronúncia, a confirmar na fonte inteira
| Traço | O que a literatura indica | Cuidado |
|---|---|---|
| "tia", "dia" | Em Fortaleza predomina o som de "tch/dj"; no estado há contraste com a pronúncia de "t/d" puro, que o fortalezense percebe como mais nordestina e "cantada" (Freitas, 2025) | "Ceará" não é um sotaque só: capital e interior ficam em grupos separados |
| Vogal aberta antes da tônica ("còração", "mèlhor") | Traço clássico da divisão Norte/Sul de Nascentes (1953), em revisão com dados do ALiB | Varia por palavra; em Salvador também há estudo de "i/u" no lugar de "e/o" (Paim e Anjos) |
| "s" no fim de sílaba, "r", melodia | Sem fonte lida ainda | Não usar até ter |

Só li resumos e trechos de busca. Nenhuma linha vira regra de produção antes da leitura integral.

Fontes: [Freitas 2025](https://periodicos.ufpb.br/index.php/prolingua/article/view/76126/43723) · [vogais pretônicas, ALiB, capitais](https://revistas.usc.gal/index.php/elg/article/view/3480/4958) · [Salvador](https://periodicos.ufpel.edu.br/index.php/cadernodeletras/article/download/7297/5110) · [Nordeste, ALiB](https://openaccess.blucher.com.br/download-pdf/330/20309)

## Bases: só metadados, conferidos pelo QA R02
| Base | Direito declarado | BA/CE | Situação |
|---|---|---|---|
| Projeto SOTAQUE | CDLA-Permissive-2.0; adultos, autorização expressa para síntese | não conferido | **Primeira a conferir:** existe versão pública? quantas pessoas? |
| Common Voice 26 pt-BR | CC0; proibido identificar falantes | rótulo existe, sem contagem | Só estatística de grupo; menor e idade desconhecida ficam fora |
| Zenodo 21251709 | CC BY 4.0, mistura de origens | não conferido | Não usar: falta a cadeia de direitos de cada origem |

Entra no inventário: versão, licença, termo, estado declarado pela própria pessoa (com "misto" e "não sei"), adultos únicos, minutos, gênero, tipo de fala, canal e máximo por pessoa. "Nordeste" genérico não conta como BA nem CE.

## Ensaio
1. **Texto primeiro.** 40 frases autorais por traço, metade com o traço possível e metade de controle, mais 20 frases neutras. Famílias de frase não se repetem entre ajuste e teste.
2. **Mesma voz-base nos dois lados.** Muda só pronúncia e melodia, por regra escrita (fonemas do Piper). O timbre não muda, então a diferença ouvida é de sotaque.
3. **Escuta cega.** Três versões por frase: neutra, regional e "regional errada" (regra trocada), em ordem sorteada. Juízes adultos de cada recorte, com autorização por escrito. Perguntas: parece daqui? é natural? parece caricatura?
4. **Medida automática, só se houver base com direito e 20 ou mais adultos por recorte.** Comparar com o chute da classe maior. Mostrar macro-F1, acerto por estado, confusão BA/CE e intervalo por pessoa. Nenhuma pessoa em treino e teste ao mesmo tempo.

## Critério
**Avança** se a regional ganhar da neutra e da "errada" em "parece daqui" (intervalo de 95% acima de 50%), sem perder em naturalidade e com caricatura em 10% ou menos.
**Para** se faltar juiz da região, se a "errada" empatar com a certa, ou se só der certo copiando o jeito de uma pessoa.
Sem 20 pessoas por recorte, fica em texto e regra: uma ou duas pessoas não representam um estado.

## Próxima ação
Ler Freitas (2025) e a carta de pretônicas do ALiB por inteiro, fechar as regras e escrever as 40 frases. Não depende de áudio, de modelo novo nem de gasto.
