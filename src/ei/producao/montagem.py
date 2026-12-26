"""Monta o Short: voz por cena → mixagem → quadros em cairo → FFmpeg → QA.

Uso: python -m ei.producao.montagem roteiros/ei-001-pum-mundial.json --saida saida/ei-001 [--rascunho]
"""
import argparse
import json
import re
import shutil
import subprocess
import time
import wave
from pathlib import Path

import numpy as np

from . import FPS, H, W
from .roteiro import DUR_MAX, DUR_MIN, carregar

FOLGA_CENA = 0.12      # respiro depois da fala de cada cena
CENA_MIN = 1.2
PUNCH = 0.14           # "soco" de zoom no começo de cada cena


def planejar(roteiro, voz):
    """Sintetiza a voz de cada cena e calcula a linha do tempo."""
    from ..audiovisual import RATE
    from . import legenda, som
    cenas, t = [], 0.0
    for i, c in enumerate(roteiro['cenas']):
        pcm, (palavras, aprox) = voz.falar(c['fala'])
        dur = max(CENA_MIN, len(pcm) / 2 / RATE + FOLGA_CENA)
        cenas.append({'i': i, 'inicio': t, 'dur': dur, 'pcm': pcm, 'palavras': palavras, 'alinhamento_aproximado': aprox,
                      'grupos': legenda.blocos(palavras), 'visual': c['visual'], 'som': c.get('som', [])})
        t += dur
    return cenas, t


def efeitos_da_cena(c):
    out = []
    for k, nome in enumerate(c['som']):
        if nome == 'ding':
            out.append((c['inicio'] + min(c['dur'] - .3, max(.6, c['dur'] * .7)), nome))
        elif nome == 'tique':
            out.append((c['inicio'] + .05, nome))
        else:
            out.append((c['inicio'] + k * .22 + .02, nome))
    return out


def linha_do_tempo(roteiro, cenas):
    """O que aparece em cada instante: é o que permite ligar a curva de retenção à cena que perdeu gente."""
    from .girias import achar, carregar_banco
    banco = carregar_banco(); out = []
    for c, r in zip(cenas, roteiro['cenas']):
        v = r['visual']
        out.append({'inicio': round(c['inicio'], 2), 'dur': round(c['dur'], 2), 'tipo': v['tipo'], 'modo': v.get('modo'),
                    'fala': r['fala'], 'giria': bool(achar(r['fala'], banco))})
    return out


def escrever_wav(caminho, x, sr):
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()
    with wave.open(str(caminho), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm)


def preparar_fotos(roteiro, fotos_dir):
    """Liga cada cena de foto ao PNG local e ao crédito. Sem foto ou sem crédito, falha: nada vai ao ar sem direito."""
    cenas_foto = [c for c in roteiro['cenas'] if c['visual'].get('tipo') == 'foto']
    if not cenas_foto:
        return []
    if not fotos_dir:
        raise RuntimeError('roteiro com foto real: rode scripts/fotos_commons.py roteiro e passe --fotos')
    fotos_dir = Path(fotos_dir)
    cred = json.loads((fotos_dir / 'creditos.json').read_text(encoding='utf-8'))
    usados = []
    for c in cenas_foto:
        v = c['visual']; f = cred.get(v['arquivo'])
        if not f or not f.get('local') or not f.get('autor'):
            raise RuntimeError(f"foto sem crédito ou sem arquivo local: {v['arquivo']}")
        origem = fotos_dir / f['local']
        png = origem if origem.suffix.lower() == '.png' else origem.with_suffix('.render.png')
        if not png.exists():
            subprocess.run([shutil.which('ffmpeg'), '-y', '-v', 'error', '-i', str(origem), str(png)], check=True)
        v['_png'] = str(png)
        v['_credito'] = f"Foto: {f['autor']} · {f.get('licenca_nome') or f['licenca']}"
        if v['_credito'] not in usados:
            usados.append(v['_credito'])
    return usados


def render(roteiro, saida, rascunho=False, voz=None, fotos_dir=None):
    import cairocffi as cairo
    from ..audiovisual import RATE
    from . import legenda, som
    from .cenas import CENAS
    from .voz import Voz
    saida = Path(saida); saida.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    creditos = preparar_fotos(roteiro, fotos_dir)
    voz = voz or Voz()
    cenas, total = planejar(roteiro, voz)
    # áudio
    blocos = [(c['inicio'], som.reamostrar(c['pcm'], RATE)) for c in cenas]
    efeitos = [e for c in cenas for e in efeitos_da_cena(c)]
    mix = som.mixar(total, blocos, efeitos, estilo=roteiro.get('trilha', 'animada'))
    wav = saida / 'audio_mix.wav'; escrever_wav(wav, mix, som.SR)
    # vídeo
    escala = .5 if rascunho else 1.0
    ow, oh = int(W * escala), int(H * escala)
    mp4 = saida / f"{roteiro['id']}{'-rascunho' if rascunho else ''}.mp4"
    ff = shutil.which('ffmpeg')
    if not ff:
        raise RuntimeError('ffmpeg não encontrado')
    cmd = [ff, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{ow}x{oh}', '-r', str(FPS), '-i', '-',
           '-i', str(wav), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p',
           '-af', 'loudnorm=I=-15:TP=-2:LRA=11,alimiter=limit=0.75:attack=1:release=50:level=false', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000',
           '-movflags', '+faststart', '-shortest', str(mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, ow, oh)
    ctx = cairo.Context(surf)
    n_quadros = int(round(total * FPS))
    ci = 0
    for q in range(n_quadros):
        tq = q / FPS
        while ci + 1 < len(cenas) and tq >= cenas[ci + 1]['inicio']:
            ci += 1
        c = cenas[ci]; t = tq - c['inicio']
        ctx.save(); ctx.scale(escala, escala)
        # câmera: soco de zoom na entrada + aproximação lenta durante a cena
        z = 1 + .06 * max(0, 1 - t / PUNCH) + .035 * min(1, t / max(c['dur'], .1))
        ctx.translate(W / 2, H * .42); ctx.scale(z, z); ctx.translate(-W / 2, -H * .42)
        CENAS[c['visual']['tipo']](ctx, t, c['dur'], c['visual'])
        ctx.restore()
        ctx.save(); ctx.scale(escala, escala)
        legenda.desenhar(ctx, c['grupos'], t, W)
        ctx.restore()
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError('ffmpeg falhou')
    relatorio = qa(roteiro, cenas, total, mp4, rascunho)
    relatorio['creditos_fotos'] = creditos
    relatorio['linha_do_tempo'] = linha_do_tempo(roteiro, cenas)
    if creditos:
        (saida / 'creditos.txt').write_text('\n'.join(creditos) + '\n', encoding='utf-8')
    relatorio['segundos_de_render'] = round(time.time() - t0, 1)
    relatorio['rascunho'] = rascunho
    (saida / 'relatorio.json').write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding='utf-8')
    return mp4, relatorio


def medir(mp4):
    ff = shutil.which('ffmpeg')
    out = subprocess.run([ff, '-hide_banner', '-nostats', '-i', str(mp4), '-vf', 'blackdetect=d=0.5:pix_th=0.05,freezedetect=n=0.001:d=1.5',
                          '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', out)
    pico = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', out)
    return {'lufs_integrado': float(lufs[-1]) if lufs else None, 'pico_dbtp': float(pico[-1]) if pico else None,
            'trechos_pretos': out.count('black_start'), 'congelamentos': out.count('freeze_start')}


PICO_MAX = -1.5     # termo de abertura, critério 5


def avaliar(m, total, cenas):
    """Critérios do termo de abertura sobre as medições do MP4 pronto."""
    return {
        'duracao_60_150s': DUR_MIN <= total <= DUR_MAX,
        'lufs_-18_-14': m['lufs_integrado'] is not None and -18 <= m['lufs_integrado'] <= -14,
        'pico_ate_-1.5dBTP': m['pico_dbtp'] is not None and m['pico_dbtp'] <= PICO_MAX,
        'sem_trecho_preto': m['trechos_pretos'] == 0,
        'sem_congelamento': m['congelamentos'] == 0,
        'gancho_ate_1s': cenas[0]['visual']['tipo'] in ('gancho_terra', 'virada') or bool(cenas[0]['visual'].get('tela')),
        'final_em_loop': cenas[-1]['visual'].get('tipo') == cenas[0]['visual'].get('tipo'),
        'fotos_com_credito': all(c['visual'].get('_png') and c['visual'].get('_credito')
                                 for c in cenas if c['visual'].get('tipo') == 'foto'),
    }


def sondar(mp4):
    """O que o FFprobe lê do arquivo pronto, não o que o código pediu."""
    o = json.loads(subprocess.run([shutil.which('ffprobe'), '-v', 'error', '-show_streams', '-of', 'json', str(mp4)],
                                  capture_output=True, text=True, check=True).stdout)['streams']
    v = next(x for x in o if x['codec_type'] == 'video'); a = next(x for x in o if x['codec_type'] == 'audio')
    return {'video': v['codec_name'], 'audio': a['codec_name'], 'largura': v['width'], 'altura': v['height'], 'fps': v['avg_frame_rate'],
            'fps_nominal': v['r_frame_rate'], 'duracao_video_s': float(v['duration']), 'duracao_audio_s': float(a['duration'])}


def avaliar_arquivo(s, total, rascunho=False):
    e = 2 if rascunho else 1
    return {'h264_aac_1080x1920': (s['video'], s['audio'], s['largura'], s['altura']) == ('h264', 'aac', W // e, H // e),
            'fps_30_constante': s['fps'] == s['fps_nominal'] == f'{FPS}/1',
            'audio_e_video_juntos': abs(s['duracao_video_s'] - s['duracao_audio_s']) <= .1 and abs(s['duracao_video_s'] - total) <= .1}


def qa(roteiro, cenas, total, mp4, rascunho=False):
    from .fatos import conferir
    m = medir(mp4); s = sondar(mp4); problemas = conferir(roteiro, s['duracao_video_s'])
    itens = {**avaliar(m, total, cenas), **avaliar_arquivo(s, total, rascunho), 'fatos_conferidos': not problemas}
    return {'id': roteiro['id'], 'duracao_s': round(total, 2), 'cenas': len(cenas),
            'cenas_com_alinhamento_aproximado': [c['i'] for c in cenas if c['alinhamento_aproximado']],
            'medicoes': m, 'arquivo': s, 'problemas_de_fato': problemas, 'qa': itens, 'aprovado': all(itens.values())}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('roteiro'); p.add_argument('--saida', default='saida'); p.add_argument('--rascunho', action='store_true')
    p.add_argument('--fotos', help='pasta com creditos.json de scripts/fotos_commons.py roteiro')
    a = p.parse_args()
    r = carregar(a.roteiro)
    mp4, rel = render(r, Path(a.saida) / r['id'], a.rascunho, fotos_dir=a.fotos)
    print(mp4); print(json.dumps(rel, ensure_ascii=False, indent=2))
    raise SystemExit(0 if rel['aprovado'] else 1)


if __name__ == '__main__':
    main()
