"""Junta os quadros do Blender com legenda, cotas, título do plano e som. Uso: python -m ei.tresd.acabamento DIR [--quadros DIR/quadros]"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

import cairocffi as cairo
from PIL import Image

from ..producao import montagem
from ..producao.desenho import clamp, ease_out_back, largura_texto, ret_arredondado, set_cor, texto
from . import FPS, H, W


def _tag(ctx, s, t):
    k = ease_out_back(clamp(t / .28)); tam = min(118, 118 * 940 / max(1, largura_texto(ctx, s, 118)))
    ctx.save(); ctx.translate(W / 2, 330); ctx.rotate(-.035); ctx.scale(k, k); texto(ctx, s, 0, 0, tam, 'amarelo', contorno=22); ctx.restore()


def _marca(ctx, s, p, t):
    if not (0 < p[0] < 1 and 0 < p[1] < 1 and p[2] > 0):
        return
    k = ease_out_back(clamp((t - .12) / .28)); T = 62; lg = largura_texto(ctx, s, T) + 76; x = min(W - lg / 2 - 30, max(lg / 2 + 30, p[0] * W)); y = min((1 - p[1]) * H, H - 260)
    if 1260 < y < 1530:        # a faixa da legenda é da legenda
        y = 1260 if y < 1440 else 1530
    if k <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ret_arredondado(ctx, -lg / 2 + 5, -50 + 7, lg, 100, 50); set_cor(ctx, (.05, .06, .14, .45)); ctx.fill(); ret_arredondado(ctx, -lg / 2, -50, lg, 100, 50); set_cor(ctx, (1, 1, 1, 1)); ctx.fill(); texto(ctx, s, 0, 0, T, '#14182A', contorno=0); ctx.restore()


def _legenda(ctx, grupos, t):
    g = next((g for g in grupos if g[0][1] - .04 <= t < g[-1][2] + .10), None)
    if not g:
        return
    T = 92; esp = 26; lg = [largura_texto(ctx, w[0], T) for w in g]; tot = sum(lg) + esp * (len(g) - 1); f = min(1, 960 / tot); x = -tot / 2
    ctx.save(); ctx.translate(W / 2, 1400); ctx.scale(f, f)
    for (p, a, b), l in zip(g, lg):
        texto(ctx, p, x + l / 2, 0, T, 'amarelo' if a <= t < b + .04 else 'branco', contorno=20); x += l + esp
    ctx.restore()


def main():
    a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('--quadros'); a = a.parse_args(); d = Path(a.dir); qd = Path(a.quadros or d / 'quadros')
    P = json.loads((d / 'plano.json').read_text(encoding='utf-8')); pts = {}
    for f in qd.glob('pontos-*.json'):
        pts.update(json.loads(f.read_text()))
    n = len(P['quadros']); falta = [i for i in range(n) if not (qd / f'{i:05d}.jpg').is_file()]
    if falta:
        raise SystemExit(f'faltam {len(falta)} quadros, a começar por {falta[:5]}')
    ff = shutil.which('ffmpeg'); wav = d / 'audio_mix.wav'; mp4 = d / f"{P['id']}.mp4"; mudo = d / 'video.mp4'
    pr = subprocess.Popen([ff, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', str(mudo)], stdin=subprocess.PIPE)
    for i, q in enumerate(P['quadros']):
        im = Image.open(qd / f'{i:05d}.jpg').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA'); r, g, b, al = im.split(); buf = bytearray(Image.merge('RGBA', (b, g, r, al)).tobytes()); sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H, buf); ctx = cairo.Context(sf)
        pl = P['planos'][q['plano']]; u = (i - pl['q0']) / FPS
        for m, p in zip(pl['marcas'], pts[str(i)]):
            _marca(ctx, m[0], p, u)
        if pl['tag']:
            _tag(ctx, pl['tag'], u)
        _legenda(ctx, P['legenda'], i / FPS); sf.flush(); pr.stdin.write(bytes(buf))
    pr.stdin.close()
    if pr.wait():
        raise SystemExit('ffmpeg falhou')
    af, info = montagem.filtro_audio(wav, ff)
    subprocess.run([ff, '-y', '-v', 'error', '-i', str(mudo), '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'{af},apad,atrim=end={n / FPS:.6f}', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', str(mp4)], check=True); montagem.segurar_pico(mp4, wav, af, ff)
    med = montagem.medir(mp4); son = montagem.sondar(mp4); print(json.dumps({'mp4': str(mp4), 'medicoes': med, 'arquivo': son}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
