"""Os vídeos do canal estão ficando iguais? Compara um quadro do fim de cada cena entre episódios. CPU, sem modelo.

    python scripts/pd/repeticao_visual.py pasta1 pasta2 ...      # pastas com o MP4 e o relatorio.json

Só aponta candidatos para o editor olhar. Não reprova, não exclui e não muda portão.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

L, A = 36, 48          # quadro reduzido, sem a faixa da legenda
PERTO = .90


def assinatura(q):
    """Contornos + cor grossa. O contorno pega a composição; a cor separa cenas de fundo diferente."""
    q = q.astype(np.float32) / 255; c = q.mean(2); gy, gx = np.gradient(c); b = np.hypot(gx, gy); b = np.minimum(b, .15)
    b = b + np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)      # tolera um ponto de deslocamento
    b = b.ravel() - b.mean(); cor = q.reshape(A // 12, 12, L // 12, 12, 3).mean((1, 3)).ravel(); return b / (np.linalg.norm(b) + 1e-6), cor


def parecido(a, b):
    return float(a[0] @ b[0]) * float(1 - min(1, 2 * np.abs(a[1] - b[1]).mean()))


def quadros(pasta):
    pasta = Path(pasta); r = json.loads((pasta / 'relatorio.json').read_text(encoding='utf-8')); lt = r['linha_do_tempo']
    fins = [int((c['inicio'] + c['dur'] - .45) * 30) for c in lt]
    sel = '+'.join(f'eq(n,{f})' for f in fins)
    v = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(next(pasta.glob('*.mp4'))), '-vf', f"select='{sel}',crop=1080:1240:0:0,scale={L}:{A}:flags=area", '-fps_mode', 'vfr', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    q = np.frombuffer(v, np.uint8).reshape(-1, A, L, 3)
    if len(q) != len(lt):
        raise ValueError(f"{r['id']}: {len(q)} quadros para {len(lt)} cenas")
    return r['id'], [(c['tipo'], c.get('modo'), assinatura(x)) for c, x in zip(lt, q)]


def main(pastas):
    eps = [quadros(p) for p in pastas]; linhas = []
    for i, cs in eps:
        achados = []
        for k, (t, m, s) in enumerate(cs):
            nota, onde = max((parecido(s, s2), f'{j[:6]} cena {n + 1}') for j, cs2 in eps if j != i for n, (_, _, s2) in enumerate(cs2))
            if nota >= PERTO:
                achados.append((k + 1, t, round(nota, 3), onde))
        linhas.append((i, len(achados) / len(cs), achados))
    for i, f, a in sorted(linhas, key=lambda x: -x[1]):
        print(f'{i}: {f:.0%} das cenas têm sósia em outro episódio'); [print(f'   cena {k} ({t}) ~ {o}: {n}') for k, t, n, o in a]


if __name__ == '__main__':
    main(sys.argv[1:])
