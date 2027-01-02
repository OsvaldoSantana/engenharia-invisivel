"""Motor 3D de teste: casa e terreno feitos em código no Blender (bpy), sem imagem gerada.

Três passos separados, porque só o do meio precisa do Blender:
  python -m ei.tresd.plano ROTEIRO --saida DIR        fala, tempos e estado de cada quadro
  python src/ei/tresd/cena.py DIR/plano.json --saida DIR/quadros [--parte K/N] [--escala .5]
  python -m ei.tresd.acabamento DIR                   legenda, cotas, som e MP4
"""
FPS, W, H = 24, 1080, 1920
