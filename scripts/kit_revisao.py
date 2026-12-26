"""Monta o que um revisor precisa ver do MP4 pronto, sem baixar o vídeo: folhas de quadros tirados do próprio arquivo, relatório e legenda.

    python scripts/kit_revisao.py saida kit      # kit/ID/{folha-1.jpg,...,relatorio.json,ID.vtt,mp4.sha256}

Cada cena tem três quadros (15%, 50% e 90% do tempo dela), em ordem. Não homologa nada: é apoio ao parecer.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FONTE = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'


def folhas(mp4, linha, destino, colunas=9, linhas=6, largura=300):
    por = colunas * linhas
    with tempfile.TemporaryDirectory() as d:
        n = 0
        for i, c in enumerate(linha):
            for f in (.15, .5, .9):
                t = c['inicio'] + c['dur'] * f
                rotulo = f"drawtext=text='{i}':x=8:y=6:fontsize=26:fontcolor=white:borderw=3:bordercolor=black" + (f':fontfile={FONTE}' if Path(FONTE).is_file() else '')
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(mp4), '-frames:v', '1', '-vf', f'scale={largura}:-2,{rotulo}', f'{d}/{n:03d}.png'], check=True); n += 1
        for k in range(0, n, por):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-start_number', str(k), '-i', f'{d}/%03d.png', '-frames:v', '1', '-vf', f'tile={colunas}x{linhas}:nb_frames={min(por, n - k)}:padding=4', '-q:v', '4', str(destino / f'folha-{k // por + 1}.jpg')], check=True)


def main():
    saida, kit = map(Path, sys.argv[1:3])
    for rel in sorted(saida.rglob('relatorio.json')):
        r = json.loads(rel.read_text(encoding='utf-8')); mp4 = rel.parent / f"{r['id']}.mp4"; d = kit / r['id']; d.mkdir(parents=True, exist_ok=True)
        folhas(mp4, r['linha_do_tempo'], d)
        (d / 'mp4.sha256').write_text(hashlib.sha256(mp4.read_bytes()).hexdigest() + '\n'); shutil.copy(rel, d / 'relatorio.json')
        for nome in (f"{r['id']}.vtt", 'escuta.json'):
            if (rel.parent / nome).is_file():
                shutil.copy(rel.parent / nome, d / nome)
        print('kit:', r['id'])


if __name__ == '__main__':
    main()
