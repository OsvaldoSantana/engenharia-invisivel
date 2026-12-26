"""Os vídeos do canal estão ficando iguais? Compara começo, meio e fim de cada cena entre episódios. CPU, sem modelo.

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
MOMENTOS = (.15, .5, .9)      # começo, meio e fim da cena
FORMATO = {'width': 1080, 'height': 1920, 'r_frame_rate': '30/1'}


def assinatura(q):
    """(contornos, cor grossa, tem_desenho). Quadro liso não tem contorno: nele só a cor diz alguma coisa."""
    q = q.astype(np.float32) / 255; c = q.mean(2); gy, gx = np.gradient(c); b = np.minimum(np.hypot(gx, gy), .15); liso = float((b > .02).mean()) < .01
    b = b + np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)      # tolera um ponto de deslocamento
    b = b.ravel() - b.mean(); cor = q.reshape(A // 12, 12, L // 12, 12, 3).mean((1, 3)).ravel(); return b / (np.linalg.norm(b) + 1e-6), cor, not liso


def parecido(a, b):
    """0 a 1. Dois quadros lisos: só a cor. Um liso e um com desenho: não se parecem."""
    cor = float(1 - min(1, 2 * np.abs(a[1] - b[1]).mean()))
    return cor if not a[2] and not b[2] else 0. if a[2] != b[2] else max(0., float(a[0] @ b[0])) * cor


def quadros(pasta):
    pasta = Path(pasta); r = json.loads((pasta / 'relatorio.json').read_text(encoding='utf-8')); lt = r['linha_do_tempo']; mp4s = list(pasta.glob('*.mp4'))
    if len(mp4s) != 1:
        raise ValueError(f"{r['id']}: esperava um MP4, achei {len(mp4s)}")
    st = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', str(mp4s[0])], capture_output=True, check=True).stdout)['streams'][0]
    if any(st.get(k) != v for k, v in FORMATO.items()):
        raise ValueError(f"{r['id']}: formato {st}, esperado {FORMATO}")
    ns = [int((c['inicio'] + c['dur'] * m) * 30) for c in lt for m in MOMENTOS]
    if len(set(ns)) != len(ns):
        raise ValueError(f"{r['id']}: cena curta demais para três momentos")
    sel = '+'.join(f'eq(n,{f})' for f in ns)
    v = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp4s[0]), '-vf', f"select='{sel}',crop=1080:1240:0:0,scale={L}:{A}:flags=area", '-fps_mode', 'vfr', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    q = np.frombuffer(v, np.uint8).reshape(-1, A, L, 3); k = len(MOMENTOS)
    if len(q) != len(ns):
        raise ValueError(f"{r['id']}: {len(q)} quadros, esperados {len(ns)}")
    return r['id'], [(c['tipo'], c.get('modo'), [assinatura(x) for x in q[i * k:(i + 1) * k]]) for i, c in enumerate(lt)]


def cena_parecida(a, b):
    """Média dos três momentos: a cena inteira precisa se parecer, não só um quadro."""
    return sum(map(parecido, a, b)) / len(a)


def main(pastas):
    eps = [quadros(p) for p in pastas]; linhas = []
    if len({i for i, _ in eps}) < 2 or len({i for i, _ in eps}) != len(eps):
        raise SystemExit('precisa de dois episódios diferentes ou mais, sem repetir')
    for i, cs in eps:
        achados = []
        for k, (t, m, s) in enumerate(cs):
            nota, onde = max((cena_parecida(s, s2), f'{j[:6]} cena {n + 1}') for j, cs2 in eps if j != i for n, (_, _, s2) in enumerate(cs2))
            if nota >= PERTO:
                achados.append((k + 1, t, round(nota, 3), onde))
        linhas.append((i, len(achados) / len(cs), achados))
    for i, f, a in sorted(linhas, key=lambda x: -x[1]):
        print(f'{i}: {f:.0%} das cenas têm sósia em outro episódio'); [print(f'   cena {k} ({t}) ~ {o}: {n}') for k, t, n, o in a]


if __name__ == '__main__':
    main(sys.argv[1:])
