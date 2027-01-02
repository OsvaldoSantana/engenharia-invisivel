# Parecer: ei-063-tunel-sem-a-rua-afundar

- Revisor: auditoria-independente (agente Claude em contexto separado, que não viu a produção)
- Produtor: claude-gestor
- Data (UTC): 2027-01-02T03:41:21Z
- MP4 (sha256): `dd8b954cd345c3badf1da6829a6929fa143d55ab935b0deeb42ea34339ff9d27`
- Roteiro (sha256): `005d04838775fe3d12215d56cfeb04aad45e2a5e0ae01175861d22c5680211c3`
- Relatório (sha256): `7da07306a3aabfdb4e55ba820685d5d3d22a3aed214259004c420c75bcdd77f4`
- Artefato: estoque-63
- Execução: 53240977345
- Os três hashes foram recalculados por mim e conferem.

**Limitação declarada.** Revisor e produtor são da mesma família de modelo; erros correlacionados são possíveis. Esta não é uma auditoria humana. O áudio foi medido, não ouvido: não posso atestar pronúncia, entonação nem ruído.

## Fatos

**Segunda revisão.** A primeira reprovou o MP4 `58944ba1…`. Comparei os roteiros: mudaram só o modo visual da cena 15 (agora "remonta") e a fala da cena 18. Cálculos, fontes e descrição são os mesmos.

- Conta refeita: (7,1 − 6,8) ÷ 2 = 0,15 m. Fala "uns quinze centímetros"; tela "15 cm". Confere.
- Cena 18, "dentro do túnel que ela deixou": correto. Não sugere mais que o metrô passa por dentro da casca enterrada.
- Pressão da terra na frente, rosca que controla a saída e macacos apoiados no revestimento: conferem com o resumo da página da ITA-AITES, obtido por ferramenta de leitura na primeira revisão. https://tunnel.ita-aites.org/en/how-to-go-underground/construction-methods/mechanized-tunnelling/epbs-shield
- "Tem obra em que a casca de aço fica enterrada": confere com o resumo da página do Crossrail, obtido do mesmo modo (duas máquinas de 7,1 m, cascas enterradas fora do traçado definitivo). https://learninglegacy.crossrail.co.uk/documents/c300-western-running-tunnels-caverns-project-tbm-shield-burial-backup-removal-2/
- Vão da cauda e injeção na mesma hora: corretos por conhecimento técnico próprio. Não li Dias e Bezuijen nem a página da Herrenknecht. O anel de 6,8 m é hipótese do roteiro.
- "Pra trás, não passa": correto para a casca inteira, que é mais larga que o anel.

## Audiovisual

- Vi 78 quadros do arquivo novo: 10 da cena 13, 12 da cena 14, 16 da cena 15 e dois por cena nas 20 cenas.
- **Casca sobre o último anel:** medi por cor os 394 quadros das cenas 13 a 15. O anel destacado nunca começa atrás da cauda. Foi lido em 381 quadros; nos demais ele não está colorido ou não foi detectado. No fim de cada avanço a cauda fica rente ao começo do último anel, que continua inteiro dentro dela.
- **Argamassa:** nos 394 quadros, o azul termina a 9 a 11 px da casca, que é a espessura do contorno preto. Não há trecho de terra exposta.
- O código lido diz o mesmo: sobra mínima de 1 px nos dois modos.
- Cena 15: primeiro avanço, recolhimento, anel verde e segundo avanço aparecem nessa ordem. Os macacos não atravessam mais terra.
- Nenhum texto cortado e nenhuma piora nas cenas que não mudaram.
- Medição própria: −16,1 LUFS, LRA 3,8 LU, pico −2,3 dBTP. Sem trecho preto, sem congelamento de 1,5 s ou mais e sem silêncio de 0,7 s ou mais abaixo de −45 dB. Duração 80,33 s.
- O texto do .vtt é idêntico ao do roteiro (254 palavras).

## Direitos

O roteiro não tem campo de imagem ou foto. O relatório declara desenho e som por código próprio, voz Piper pt_BR faber (dataset CC0 segundo o model card, com a ressalva de que isso não prova autorização pessoal da voz) e fonte Inter (OFL 1.1). `creditos_fotos` está vazio. Nos quadros vistos não há foto, logotipo nem marca de terceiros. Não conferi as licenças na origem.

## Ressalvas (não impedem a publicação)

- Cena 15 (59,2 a 64,6 s): **o desenho corre à frente da fala.** O anel verde entra de 60,8 a 61,9 s, enquanto a voz diz "e ela vai pra frente". Quando a voz diz "Monta outro" (62,7 s), o segundo avanço já começou. A ordem está certa e o anel verde segue destacado, por isso não reprovei. Para alinhar: primeiro avanço até cerca de 62,2 s, anel de 62,7 a 63,4 s e segundo avanço depois.
- Passagem da cena 14 para a 15 (59,2 s): a máquina volta um anel de uma vez e refaz o mesmo avanço.
- Cena 15 (60,9 a 61,4 s): as peças verdes nascem entre os macacos e passam por trás das sapatas. Na obra, o macaco recolhe antes e a peça vem por dentro do túnel.
- Cena 9 (39,4 s): há uma fresta entre o anel amarelo e o anterior, dentro da casca.
- Cena 10 (40 a 45 s): 15 cm é exemplo (7,1 m e 6,8 m) e o vão está exagerado. A descrição avisa; a tela, não.
- O título encosta nos telhados em várias cenas, sem perder leitura.

## Conclusão

APROVADO para o MP4 `dd8b954c…`. Os dois defeitos que causaram a reprovação foram corrigidos: nada fica sem escora e o anel novo é montado. O adiantamento do desenho na cena 15 é o ponto a acertar num próximo render.
