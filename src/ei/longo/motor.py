"""Monta o vídeo longo: voz por fala, estado do mundo interpolado, câmera contínua, capítulos, legenda e QA.

Uso: PYTHONPATH=src python -m ei.longo.motor longos/el-001-….json --saida saida [--rascunho] [--folha folha.png]
"""
import argparse
import hashlib
import json
import math
import multiprocessing as mp
import re
import shutil
import subprocess
from pathlib import Path

import cairocffi as cairo
import numpy as np

from ..producao.desenho import clamp, cor, ease_in_out, ease_out_back, largura_texto, preencher, ret_arredondado, set_cor, texto
from . import FPS, H, W
from . import brooklyn, rio
from .insets import INSETS

FOLGA, FOLGA_CAP, CY = .30, .85, 470      # respiro entre falas, respiro ao abrir capítulo e altura do centro da câmera
ZERO = dict.fromkeys(('ponte pilar bloco estacas tampao escavado corrente navio enchente cova redemoinho pedras balsa despejo lavado tubo monte fluxo chapa_e chapas '
                      'bomba nivel setas amassa escoras percola ferve sub puxa flutua camisa gaiola enche gente forma carros fantasma sonda testemunho torre afunda ar sobe luto cabos').split(), 0.0)
ZERO['corrente'] = .5
RECOLHE = {'escoras', 'sonda', 'testemunho'}      # saem de cena depressa
LENTOS = {'nivel', 'lavado', 'monte', 'tampao', 'estacas', 'camisa', 'pilar', 'ponte', 'cova', 'afunda', 'navio', 'torre', 'chapa_e', 'gaiola', 'enche', 'pedras', 'escoras', 'cabos', 'sonda', 'testemunho'}


def validar(r):
    """Erros do roteiro. Estado desconhecido, detalhe inexistente ou conta que não fecha param aqui."""
    erros = []; e = dict(r['calculos']['entradas'])
    for i, c in enumerate(r['cenas']):
        erros += [f'cena {i}: estado desconhecido {k}' for k in c.get('set', {}) if k not in ZERO]
        if c.get('inset') and c['inset'] not in INSETS:
            erros.append(f"cena {i}: detalhe desconhecido {c['inset']}")
        if not c.get('cam') or len(c['cam']) != 3:
            erros.append(f'cena {i}: sem câmera')
        if len(c['fala'].split()) > 34:
            erros.append(f'cena {i}: fala longa demais para uma imagem só')
    for k, f in r['calculos']['resultados'].items():
        if not re.fullmatch(r'[\w\s.+*/()-]+', f):
            erros.append(f'conta {k}: fórmula inválida'); continue
        try:
            eval(f, {'__builtins__': {}}, e)
        except Exception as x:
            erros.append(f'conta {k}: {x}')
    if not r['cenas'][0].get('capitulo'):
        erros.append('a primeira cena precisa abrir um capítulo')
    return erros


def planejar(r, voz):
    from ..audiovisual import RATE
    from ..producao import legenda
    from ..producao import entonacao
    out, t, est, cam, mundo = [], 0.0, dict(ZERO), [0, 0, .7], 'rio'
    for i, c in enumerate(r['cenas']):
        pcm, (pal, _) = voz.falar(c['fala'], {})
        pre = FOLGA_CAP if c.get('capitulo') and i else 0.0
        pcm = b'\0\0' * round(pre * RATE) + pcm; pal = [(p, a + pre, b + pre) for p, a, b in pal]
        dur = len(pcm) / 2 / RATE + FOLGA; novo = {**est, **c.get('set', {})}; mundo2 = c.get('mundo', mundo)
        if mundo2 != mundo and mundo2 == 'rio':       # volta ao rio como ele estava antes do parêntese
            novo = {**guardado, **c.get('set', {})}
        if mundo2 != mundo and mundo2 != 'rio':
            guardado = dict(est); novo = {**ZERO, **c.get('set', {})}
        corte = bool(c.get('corte')) or i == 0
        out.append({'i': i, 'inicio': t, 'dur': dur, 'pcm': pcm, 'palavras': pal, 'grupos': legenda.blocos(pal), 'c': c, 'de': novo if corte else est, 'para': novo,
                    'cam0': c['cam'] if corte else cam, 'cam1': c['cam'], 'mundo': mundo2, 'som': c.get('som', []), 'pre': pre})
        est, cam, mundo = novo, c['cam'], mundo2; t += dur
    return out, t


def estado(c, t):
    """Estado e câmera no instante t da cena. O que é obra anda devagar; o que é efeito entra logo."""
    d = max(.1, c['dur'] - c['pre']); u = max(0, t - c['pre'])
    lento, rapido = ease_in_out(clamp(u / (d * .82))), ease_in_out(clamp(u / min(.9, d * .5)))
    s = {k: a + (b - a) * (lento if k in LENTOS and not (k in RECOLHE and b < a) else rapido) for k, a, b in ((k, c['de'][k], c['para'][k]) for k in ZERO)}
    q = ease_in_out(clamp(t / max(1.1, min(2.6, d * .6)))); a, b = c['cam0'], c['cam1']; deriva = .035 * clamp(t / c['dur'])
    return s, (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * q) * (1 + deriva))


def _legenda(ctx, grupos, t):
    """Uma linha embaixo, com a palavra falada em destaque."""
    ativo = next((g for g in grupos if g[0][1] - .05 <= t < g[-1][2] + .06), None)
    if ativo is None:
        ant = [g for g in grupos if g[0][1] <= t]
        if not ant:
            return
        ativo = ant[-1]
    pal = [w[0] for w in ativo]; T = 62; lg = [largura_texto(ctx, p, T) for p in pal]; esp = 24; tot = sum(lg) + esp * (len(pal) - 1); x = W / 2 - tot / 2
    ret_arredondado(ctx, x - 34, 964 - 50, tot + 68, 96, 26); set_cor(ctx, (.06, .05, .13, .78)); ctx.fill()
    for p, w, (_, a, b) in zip(pal, lg, ativo):
        texto(ctx, p, x + w / 2, 962, T, 'amarelo' if a <= t < b + .04 else 'branco', contorno=0); x += w + esp


def _capitulo(ctx, nome, n, t, abre):
    k = 1 - ease_in_out(clamp((t - 2.2) / .6)) if abre else 0; w0 = largura_texto(ctx, nome, 40) + 130; esc = 1 + .55 * k
    ctx.save(); ctx.translate(56, 54); ctx.scale(esc, esc)
    if abre:
        ctx.translate(-(1 - ease_out_back(clamp(t / .45), 1.1)) * 700, 0)
    ret_arredondado(ctx, 0, 0, w0, 66, 20); set_cor(ctx, (.10, .07, .25, .88)); ctx.fill(); ret_arredondado(ctx, 0, 0, 74, 66, 20); set_cor(ctx, 'amarelo'); ctx.fill()
    texto(ctx, str(n), 37, 33, 42, '#1B1340', contorno=0); texto(ctx, nome, 94, 33, 40, 'branco', ancora='esquerda', contorno=0); ctx.restore()


def quadro(ctx, c, t, cap):
    v = c['c']; s, (cx, cy, z) = estado(c, t)
    tremor = 7 * math.sin(t * 61) * (1 - clamp((t - c['pre']) / .5)) if 'boom' in c['som'] and t > c['pre'] else 0
    ctx.save(); ctx.translate(W / 2, CY + tremor); ctx.scale(z, z); ctx.translate(-cx, -cy); (brooklyn if c['mundo'] == 'brooklyn' else rio).desenhar(ctx, t + c['inicio'], s)
    u = t - c['pre'] - .5
    ctx.restore()
    for k, (rot, x, y, dx, dy, *espera) in enumerate(v.get('rotulos', [])):
        q = clamp((u - k * .3 - sum(espera)) / .35)
        if q > 0:
            px, py = W / 2 + (x - cx) * z, CY + (y - cy) * z; qx, qy = px + dx * .9 * q, py + dy * .9 * q; lw = largura_texto(ctx, rot, 42) + 48
            if abs(dx) + abs(dy) > 60:
                ctx.move_to(px, py); ctx.line_to(qx, qy); set_cor(ctx, (.08, .07, .16)); ctx.set_line_width(13); ctx.stroke_preserve(); set_cor(ctx, 'amarelo'); ctx.set_line_width(7); ctx.stroke(); ctx.arc(px, py, 11, 0, 7); preencher(ctx, 'amarelo', lw=5)
            bx = min(max(qx - lw / 2 + (lw / 2 if dx > 60 else -lw / 2 if dx < -60 else 0), 30), W - lw - 30); by = min(max(qy - 34, 140), 840)
            ret_arredondado(ctx, bx, by, lw, 68, 18); preencher(ctx, '#1B1340', lw=6, stroke=cor('amarelo')); texto(ctx, rot, bx + lw / 2, by + 34, 42 * max(.05, q), 'branco', contorno=0)
    if v.get('cota') and u > 0:
        x0, x1, y, rot = v['cota']; q = ease_in_out(clamp(u / .6)); a, b, yy = W / 2 + (x0 - cx) * z, W / 2 + (x1 - cx) * z, CY + (y - cy) * z; m = (a + b) / 2; a, b = m + (a - m) * q, m + (b - m) * q
        for lw, tom in ((20, (.08, .07, .16)), (11, cor('amarelo'))):
            ctx.move_to(a, yy); ctx.line_to(b, yy)
            for x in (a, b):
                ctx.move_to(x, yy - 26); ctx.line_to(x, yy + 26)
            set_cor(ctx, tom); ctx.set_line_width(lw); ctx.stroke()
        texto(ctx, rot, m, yy - 62, 76 * max(.05, q), 'amarelo', contorno=20)
    if v.get('volta') and t < c['pre'] + 1.5:
        a = 1 - clamp((t - c['pre'] - .9) / .6)
        for i in range(9):
            ctx.rectangle(0, (i * 190 - t * 1500) % H, W, 10 + 9 * (i % 3)); set_cor(ctx, (1, 1, 1, .26 * a)); ctx.fill()
        for i in range(2):
            x = W / 2 + 20 + i * 130 - 14 * math.sin(t * 9); ctx.move_to(x - 130, CY); ctx.line_to(x, CY - 92); ctx.line_to(x, CY + 92); ctx.close_path(); preencher(ctx, (1, 1, 1, a), lw=0)
    if v.get('inset'):
        INSETS[v['inset']](ctx, max(0, t - c['pre'] - .25), c['dur'] - c['pre']) if t - c['pre'] > .25 else None
    if v.get('numero') and u > 0:
        q = ease_out_back(clamp(u / .4)); texto(ctx, v['numero'], 1440, 300, 190 * q, 'amarelo', contorno=26, largura_max=860); texto(ctx, v.get('rotulo', ''), 1440, 430, 56 * q, 'branco', contorno=16, largura_max=860)
    if v.get('tela') and u > -.2:
        texto(ctx, v['tela'], W / 2, 226, 118 * ease_out_back(clamp((u + .2) / .35)), 'branco', contorno=26, largura_max=1500)
    _capitulo(ctx, cap[1], cap[0], t, bool(v.get('capitulo')))
    _legenda(ctx, c['grupos'], t)


def capitulos(cenas):
    out = []; n = 0; nome = ''; lista = []
    for c in cenas:
        if c['c'].get('capitulo'):
            n += 1; nome = c['c']['capitulo']; lista.append((c['inicio'], nome))
        out.append((n, nome))
    return out, lista


def _trecho(a):
    """Renderiza um pedaço do vídeo num processo só. Sem áudio: a junção é depois."""
    cenas, caps, q0, q1, esc, saida = a
    ow, oh = int(W * esc), int(H * esc); ff = shutil.which('ffmpeg')
    p = subprocess.Popen([ff, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{ow}x{oh}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '25',
                          '-pix_fmt', 'yuv420p', '-g', '60', str(saida)], stdin=subprocess.PIPE)
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, ow, oh); ctx = cairo.Context(sf); ci = 0
    for q in range(q0, q1):
        tq = q / FPS
        while ci + 1 < len(cenas) and tq >= cenas[ci + 1]['inicio']:
            ci += 1
        ctx.save(); ctx.scale(esc, esc); quadro(ctx, cenas[ci], tq - cenas[ci]['inicio'], caps[ci]); ctx.restore(); sf.flush(); p.stdin.write(bytes(sf.get_data()))
    p.stdin.close()
    if p.wait():
        raise RuntimeError('ffmpeg falhou')
    return str(saida)


def render(r, saida, rascunho=False, processos=2):
    from ..audiovisual import RATE
    from ..producao import montagem, som
    from ..producao.voz import Voz
    erros = validar(r)
    if erros:
        raise SystemExit('\n'.join(erros))
    saida = Path(saida); saida.mkdir(parents=True, exist_ok=True); cenas, total = planejar(r, Voz()); caps, lista = capitulos(cenas)
    efeitos = [(c['inicio'] + c['pre'] + .05 + k * .28, n) for c in cenas for k, n in enumerate(c['som'])] + [(c['inicio'] + .05, 'whoosh') for c in cenas if c['pre']]
    mix = som.mixar(total, [(c['inicio'], som.reamostrar(c['pcm'], RATE)) for c in cenas], efeitos, estilo='animada', trilha_ganho=.07)
    wav = saida / 'audio_mix.wav'; montagem.escrever_wav(wav, mix, som.SR)
    for c in cenas:
        c.pop('pcm')
    n = int(round(total * FPS)); esc = .5 if rascunho else 1.0; k = processos * 4; cortes = [round(n * i / k) for i in range(k + 1)]
    with mp.Pool(processos) as pool:
        partes = pool.map(_trecho, [(cenas, caps, a, b, esc, saida / f'parte{i:02d}.mp4') for i, (a, b) in enumerate(zip(cortes, cortes[1:]))], chunksize=1)
    lst = saida / 'partes.txt'; lst.write_text(''.join(f"file '{Path(p).name}'\n" for p in partes)); ff = shutil.which('ffmpeg'); mp4 = saida / f"{r['id']}.mp4"; af, info = montagem.filtro_audio(wav, ff)
    subprocess.run([ff, '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'{af},apad,atrim=end={n / FPS:.6f}', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', str(mp4)], check=True)
    info['ajuste_db'] = montagem.segurar_pico(mp4, wav, af, ff)
    for p in partes:
        Path(p).unlink()
    med = montagem.medir(mp4); son = montagem.sondar(mp4); vtt = saida / f"{r['id']}.vtt"; vtt.write_text(montagem.vtt(cenas), encoding='utf-8')
    hms = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}'
    qa = {'oito_minutos_ou_mais': total >= 480, 'lufs_-18_-14': -18 <= (med['lufs_integrado'] or 0) <= -14, 'pico_ate_-1.5dBTP': (med['pico_dbtp'] or 0) <= -1.5, 'decodifica_inteiro': med['decodificou'], 'sem_trecho_preto': not med['trechos_pretos'],
          'sem_congelamento': not med['congelamentos'], 'h264_aac_1920x1080': (son['video'], son['audio'], son['largura'], son['altura']) == ('h264', 'aac', int(W * esc), int(H * esc)), 'quadros_completos': abs(son['quadros'] - n) <= 1,
          'audio_e_video_juntos': abs(son['duracao_video_s'] - son['duracao_audio_s']) < .06, 'legenda_igual_a_fala': [p for c in cenas for p, _, _ in c['palavras']] == [w for c in r['cenas'] for w in c['fala'].split()],
          'capitulos_validos': lista[0][0] == 0 and len(lista) >= 3 and all(b[0] - a[0] >= 10 for a, b in zip(lista, lista[1:]))}
    rel = {'id': r['id'], 'duracao_s': round(total, 2), 'cenas': len(cenas), 'qa': qa, 'aprovado': all(qa.values()), 'medicoes': med, 'arquivo': son, 'audio': info, 'capitulos': [f'{hms(a)} {b}' for a, b in lista],
           'linha_do_tempo': [{'inicio': round(c['inicio'], 2), 'dur': round(c['dur'], 2), 'fala': c['c']['fala']} for c in cenas], 'sha256': hashlib.sha256(mp4.read_bytes()).hexdigest(), 'contas': {k: eval(f, {'__builtins__': {}}, dict(r['calculos']['entradas'])) for k, f in r['calculos']['resultados'].items()}, 'rascunho': rascunho}
    (saida / 'relatorio.json').write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding='utf-8'); return mp4, rel


class VozMuda:
    """Para a folha de prévia: tempo estimado por palavra, sem sintetizar nada."""
    def falar(self, fala, _):
        from ..audiovisual import RATE
        p = fala.split(); d = .36; return b'\0\0' * int(RATE * d * len(p)), ([(w, i * d, (i + 1) * d - .02) for i, w in enumerate(p)], True)


def folha(r, destino, cenas_sel=None, frac=.8, cols=5, esc=.25):
    cenas, _ = planejar(r, VozMuda()); caps, _ = capitulos(cenas); sel = cenas_sel or range(len(cenas)); w, h = int(W * esc), int(H * esc); lin = -(-len(sel) // cols)
    S = cairo.ImageSurface(cairo.FORMAT_RGB24, w * cols, h * lin); g = cairo.Context(S)
    for n, i in enumerate(sel):
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); x = cairo.Context(sf); quadro(x, cenas[i], cenas[i]['dur'] * frac, caps[i]); g.save(); g.translate(n % cols * w, n // cols * h); g.scale(esc, esc); g.set_source_surface(sf); g.paint(); g.restore()
    S.write_to_png(str(destino))


def main():
    p = argparse.ArgumentParser(); p.add_argument('roteiro'); p.add_argument('--saida', default='saida'); p.add_argument('--rascunho', action='store_true'); p.add_argument('--folha'); p.add_argument('--cenas'); p.add_argument('--frac', type=float, default=.8); p.add_argument('--cols', type=int, default=5); p.add_argument('--esc', type=float, default=.25)
    a = p.parse_args(); r = json.loads(Path(a.roteiro).read_text(encoding='utf-8'))
    if a.folha:
        e = validar(r); print('\n'.join(e) or 'roteiro ok'); sel = None
        if a.cenas:
            x, _, y = a.cenas.partition('-'); sel = range(int(x), int(y or x) + 1)
        return folha(r, a.folha, sel, a.frac, a.cols, a.esc)
    mp4, rel = render(r, Path(a.saida) / r['id'], a.rascunho); print(mp4, rel['duracao_s'], rel['aprovado'], [k for k, v in rel['qa'].items() if not v], rel['medicoes'], '\n'.join(rel['capitulos'])); raise SystemExit(0 if rel['aprovado'] else 1)


if __name__ == '__main__':
    main()
