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
