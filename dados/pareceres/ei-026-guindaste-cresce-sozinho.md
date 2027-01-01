# Parecer de homologação — ei-026-guindaste-cresce-sozinho

- Revisor: muse (autorizado pelo titular em 27/12/2026, Fase 0 item 0.4)
- Produtor: render local preparado na rodada anterior (sem auto-homologação:
  quem preparou o MP4 não o homologou; esta revisão é da rodada seguinte)
- Data da revisão: 2026-12-29T17:30:38Z
- Fórmula: F5 · Título: O guindaste que levanta a si mesmo 🏗️
- MP4 homologado (sha256): d72a89c0444edb2f1a6e17639d399593fc726118cab2c7c754b8bb37f4980405
- Roteiro (sha256): 87916cb3cd7a0312fd6b053822149687354349bbc05bf2d3537f9fa276c096de — conferido: o arquivo em `roteiros/ei-026-guindaste-cresce-sozinho.json` tem este hash
- Relatório do render local (sha256): 48332f275e7da05674d1150833a73d492adba19b49cc2fe6ea930889cde6b37b
- Origem do MP4: render local em 29/12/2026 do roteiro da fila.
- QA técnico do render local: aprovado nos 16 itens, sem reprovas

Limitação declarada: revisor (muse) e produtor são do mesmo fornecedor de
modelo. Esta revisão é independente do produtor no processo — quem preparou
não homologou — mas não é auditoria externa de outro fornecedor nem revisão
humana. O código confere existência e hash deste parecer; a autoria se
confere no PR, conforme `docs/M4_PUBLICACAO.md`.

## Fatos — aprovado

Conta refeita: módulo de exemplo de 6 m ÷ andar suposto de 3 m = 2 andares
por módulo, com as hipóteses declaradas na fala e na legenda. Fontes no
roteiro: HowStuffWorks (How Tower Cranes Work), ficha técnica de grua com
módulo de 5,8 m, manual do dispositivo de subida, guia de segurança de
gruas, NR-18 itens 18.10.1.36 a 18.10.1.38 e casos de desmontagem com
guindaste menor no telhado. Ressalvas na fala e na legenda: é um dos métodos
de subida (externo com gaiola), existem outros, inclusive gruas que sobem
por dentro do prédio; os seis metros são exemplo e os tamanhos variam;
altura sem amarração, equilíbrio e ordem das etapas vêm do manual de cada
máquina, com equipe habilitada e projeto; depois de certa altura a torre é
ancorada no prédio. Não se ensina a executar a operação.

## Audiovisual — aprovado

Medições do QA sobre o MP4 exato acima: 1080×1920, h264/aac, 30 fps,
duração 80,7 s (formato 60–150 s), LUFS integrado -16,2, pico -3,2 dBTP,
trechos pretos 0, congelamentos 0, decodificou inteiro. Folha de quadros
conferida visualmente nesta revisão: etapas numeradas legíveis, gaiola
identificada, sem promessa enganosa. Ressalva: não ouvi o áudio dos bytes
exatos; a aprovação se apoia nas medições do QA técnico e na leitura do
roteiro/cenas.

## Direitos — aprovado

Desenho procedural de código próprio (`src/ei/producao`), sem fotos nem
imagem de terceiros neste roteiro. Voz Piper pt_BR faber (dataset CC0
segundo o model card, repositório MIT, base Hi-Fi TTS CC BY 4.0), fonte
Inter (OFL 1.1), efeitos e trilha sintetizados por código próprio.
Procedência registrada em `config/procedencia.json`.

## Conclusão

Homologado para publicação, nas ressalvas acima. Revogar com `"revogada": true`
em `dados/homologacoes.json` se qualquer hash mudar.
