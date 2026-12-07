# Especificação gráfica

## Contrato

EI-DIRECTOR compila roteiro, duração do áudio real, catálogo versionado e modelo físico em manifesto de frames. `start_frame` inclusivo, `end_frame` exclusivo; cobertura sem lacunas/sobreposições. Ações iniciais de contrato (não implementadas): reveal_cutaway, highlight_component, show_measurement. Expansão para animate_flow, rotate_camera, explode_assembly, apply_force, compare_states, animate_rotation, assemble_parts após testes de parâmetros. Nenhuma expressão arbitrária ou caminho executável em manifestos.

## Física e ativos

Separar estado físico de apresentação; p=rho*g*h para líquido em equilíbrio, engrenagens externas ideais com relação angular negativa por número de dentes. Simulações ilustrativas identificadas como tais. Catálogo de ativos com origem, licença, versão, dimensões, materiais e hash; glTF/GLB candidato a intercâmbio, não garantia de equivalência. Cache inclui versões, backend, parâmetros físicos, fps, resolução e qualidade; conteúdo só reutilizado se entrada idêntica. Composição 2D, voz e legendas alinhadas; codificação e inspeção por FFmpeg/ffprobe.

## Benchmark EI-05

Comparar VTK, Three.js e Blender EEVEE quando suportado, mesmas cenas, câmera, duração, resolução, 30 fps; três repetições após aquecimento. Cenários: corte hidráulico, mecanismo articulado, objeto/personagem estilizado. Registrar tempo total, p95 por frame, RAM/VRAM, consumo quando medido, fidelidade física, qualidade cega e esforço de criação. Usar Dell Latitude 3550 i7-1355U/16 GB somente se autorizado; GPU ainda não identificada. Propostas: 1 render simultâneo, RAM gráfica até 6 GB, disco livre >=10 GB, Short <=20 min; não homologado. Não extrapolar EI-P0 de 6 s para cenas reais.

## Aceite da PoC

3 vídeos 45–90 s, 1080x1920/30 fps, áudio e legendas, originalidade, precisão científica, ausência de chamadas de imagem, custo e tempo registrados, portão QA e manifesto reproduzível. Temas: pressão de caixa-d'água, fecho hídrico, engrenagens. Não publicar sem autorização independente.
