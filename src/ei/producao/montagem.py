"""Monta o Short: voz por cena → mixagem → quadros em cairo → FFmpeg → QA.

Uso: python -m ei.producao.montagem roteiros/ei-001-pum-mundial.json --saida saida/ei-001 [--rascunho]
"""
import argparse
import hashlib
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
    # entonacao-opt-in:inicio (item 7; fora do hash de quem não usa)
    from . import entonacao
    # entonacao-opt-in:fim
    cenas, t = [], 0.0
    for i, c in enumerate(roteiro['cenas']):
        pcm, (palavras, aprox) = voz.falar(c['fala'], entonacao.cena_efetiva(roteiro, i, c))  # entonacao-opt-in: pcm, (palavras, aprox) = voz.falar(c['fala'])
        # capitao-opt-in:inicio (entrada ritual: a assinatura sonora toca
        # e SÓ ENTÃO a voz do bordão entra; o hook visual já está na tela
        # desde t=0, então o gancho não atrasa — quem espera é a voz)
        # Abertura limpa: sem espera, a pergunta é dita no quadro zero.
        if i == 0 and roteiro.get('capitao') and c['visual'].get('abertura') != 'limpa':
            atraso = 0.55
            pcm = b'\0\0' * round(atraso * RATE) + pcm
            palavras = [(p_, a + atraso, b + atraso) for p_, a, b in palavras]
        # capitao-opt-in:fim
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


def palavras_no_tempo(cenas):
    """Cada palavra da legenda com início e fim no vídeo: serve para conferir a sincronia sem confiar no produtor."""
    return [{'cena': c['i'], 'palavra': p, 'inicio': round(c['inicio'] + a, 3), 'fim': round(c['inicio'] + b, 3)} for c in cenas for p, a, b in c['palavras']]


def conferir_tempos(palavras, roteiro, total):
    """A legenda tem todas as palavras da narração, na ordem, sem tempo vazio, invertido ou fora do vídeo."""
    erros = [] if [p['palavra'] for p in palavras] == [w for c in roteiro['cenas'] for w in c['fala'].split()] else ['palavras diferentes da narração']
    ant = 0
    for p in palavras:
        if not ant - .01 <= p['inicio'] < p['fim'] <= total + .05:
            erros.append(f"{p['palavra']} aos {p['inicio']} s: tempo vazio, invertido ou fora do vídeo")
        ant = p['inicio']
    return erros


def vtt(cenas):
    def hms(s):
        ms = round(s * 1000); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}'
    blocos = [(c['inicio'] + g[0][1], c['inicio'] + g[-1][2], ' '.join(p for p, _, _ in g)) for c in cenas for g in c['grupos']]
    return 'WEBVTT\n\n' + '\n'.join(f'{hms(a)} --> {hms(b)}\n{x}\n' for a, b, x in blocos)


def procedencia(creditos=()):
    """De onde vem cada coisa que aparece ou soa no vídeo, com hash. Não substitui a revisão de direitos."""
    from ..audiovisual import PIPER_CONFIG_SHA256, PIPER_MODEL_SHA256, ROOT
    f = subprocess.run(['fc-match', '-f', '%{file}', 'Inter:bold'], capture_output=True, text=True).stdout if shutil.which('fc-match') else ''
    fonte = Path(f) if f and 'inter' in Path(f).name.lower() else None
    return {**json.loads((ROOT / 'config' / 'procedencia.json').read_text(encoding='utf-8')), 'voz_modelo_sha256': PIPER_MODEL_SHA256, 'voz_config_sha256': PIPER_CONFIG_SHA256,
            'fonte_arquivo': fonte.name if fonte else None, 'fonte_sha256': hashlib.sha256(fonte.read_bytes()).hexdigest() if fonte else None, 'fotos': list(creditos)}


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


AUDIO_I, AUDIO_TP, AUDIO_LRA = -15, -3, 11   # alvo de loudness e teto de pico real (QA exige pico <= -1.5 dBTP)


def filtro_audio(wav, ff=None):
    """Cadeia de áudio do encode: loudnorm em duas passadas + limiter final já a 48 kHz.

    EI-005/EI-021 reprovaram no QA de estoque com pico de -0.8 dBTP: o loudnorm de passada
    única (dinâmico, TP=-2) seguido de limiter a 192 kHz e downsample para 48 kHz deixava
    transiente de efeito (boom/suspense sobre a voz) escapar acima do teto depois do AAC —
    e o resultado variava com a versão do FFmpeg (local passava, no CI reprovava). Medir o
    mix antes (1ª passada) e normalizar com os valores medidos (2ª passada, TP=-3) torna o
    ganho determinístico; o limiter a 48 kHz, depois do resample, segura o overshoot do AAC.
    O QA (medir) continua medindo o MP4 pronto, depois do encode.
    """
    ff = ff or shutil.which('ffmpeg')
    if not ff:
        raise RuntimeError('ffmpeg não encontrado')
    r = subprocess.run([ff, '-hide_banner', '-nostats', '-i', str(wav), '-af',
                        f'loudnorm=I={AUDIO_I}:TP={AUDIO_TP}:LRA={AUDIO_LRA}:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    try:
        medido = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
        params = ':'.join(f'{k}={medido[v]}' for k, v in
                          [('measured_I', 'input_i'), ('measured_TP', 'input_tp'), ('measured_LRA', 'input_lra'),
                           ('measured_thresh', 'input_thresh'), ('offset', 'target_offset')])
    except (ValueError, KeyError) as e:
        raise RuntimeError(f'medição loudnorm falhou: {r.stderr[-500:]}') from e
    filtro = (f'loudnorm=I={AUDIO_I}:TP={AUDIO_TP}:LRA={AUDIO_LRA}:{params}:linear=true,'
              'aresample=48000,alimiter=limit=0.63:attack=1:release=50:level=false,atrim=start_sample=1024')
    return filtro, {'alvo_lufs': AUDIO_I, 'alvo_pico_dbtp': AUDIO_TP,
                    'mix_lufs': float(medido['input_i']), 'mix_pico_dbtp': float(medido['input_tp'])}


def segurar_pico(mp4, wav, af, ff, alvo=-2.0, tentativas=3):
    """Mede o pico no MP4 pronto e, se passar do teto, refaz só o áudio com menos volume.

    O AAC devolve picos acima do limiter, e quanto devolve depende da versão do FFmpeg: 23 de 54 vídeos
    reprovaram no CI entre -0,8 e -1,2 dBTP. Aqui a decisão sai do arquivo final, não do sinal de antes.
    A imagem é copiada sem recodificar e sem -shortest, que tirava o último quadro. Quem já está dentro do teto não é tocado.
    """
    mp4 = Path(mp4); ganho = 0.0; fim = None
    for _ in range(tentativas):
        pico = medir(mp4)['pico_dbtp']
        if pico is None or pico <= PICO_MAX:
            break
        ganho -= round(pico - alvo, 2)
        fim = fim or sondar(mp4)['duracao_video_s']     # o som acaba junto com a imagem, sem cortar quadro
        novo = mp4.with_suffix('.ajuste.mp4')
        subprocess.run([ff, '-y', '-v', 'error', '-i', str(mp4), '-i', str(wav), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                        '-af', f'{af},volume={ganho:.2f}dB,apad,atrim=end={fim:.6f}', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000',
                        '-use_editlist', '0', '-movflags', '+faststart', str(novo)], check=True)
        novo.replace(mp4)
    return round(ganho, 2)


# capitao-opt-in:inicio (fica entre marcadores para não refazer o estoque dos vídeos que não usam)
def trocar_codificador(mp4, wav, af, ff):
    """Pico acima do teto: refaz só o áudio com o outro codificador AAC do FFmpeg, sem mexer no volume.

    O padrão (twoloop) devolve até 4,6 dB a mais quando o arquivo começa com a batida grave. segurar_pico então
    abaixava o vídeo inteiro por causa do primeiro décimo de segundo, e EI-054 e EI-057 reprovaram em -18,5 e
    -18,4 LUFS. Com 'fast', 48 misturas de teste ficaram abaixo do teto (20 passavam dele) e a fidelidade não caiu.
    Devolve True se trocou. Quem já está dentro do teto não é tocado; quem ainda passar segue para segurar_pico."""
    mp4 = Path(mp4); pico = medir(mp4)['pico_dbtp']
    if pico is None or pico <= PICO_MAX:
        return False
    fim = sondar(mp4)['duracao_video_s']; novo = mp4.with_suffix('.ajuste.mp4')
    subprocess.run([ff, '-y', '-v', 'error', '-i', str(mp4), '-i', str(wav), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                    '-af', f'{af},apad,atrim=end={fim:.6f}', '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '128k', '-ar', '48000',
                    '-use_editlist', '0', '-movflags', '+faststart', str(novo)], check=True)
    novo.replace(mp4)
    return True


# capitao-opt-in:fim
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
    # capitao-opt-in:inicio (assinatura sonora do ritual: abertura em
    # t=0 sob o bordão falado e fechamento na última cena; até aqui a
    # assinatura existia em ritual.py mas nunca entrava num vídeo)
    if roteiro.get('capitao', {}).get('assinatura'):
        from . import ritual as _ritual
        if roteiro['cenas'][0]['visual'].get('abertura') != 'limpa':
            mix = _ritual.mixar_assinatura(mix, 0.0, 'abertura', ganho=.85)
        mix = _ritual.mixar_assinatura(mix, cenas[-1]['inicio'], 'fechamento', ganho=.7)
        mix = mix / max(1.0, float(abs(mix).max()) / .95)
    # capitao-opt-in:fim
    wav = saida / 'audio_mix.wav'; escrever_wav(wav, mix, som.SR)
    # vídeo
    escala = .5 if rascunho else 1.0
    ow, oh = int(W * escala), int(H * escala)
    mp4 = saida / f"{roteiro['id']}{'-rascunho' if rascunho else ''}.mp4"
    ff = shutil.which('ffmpeg')
    if not ff:
        raise RuntimeError('ffmpeg não encontrado')
    # Sem lista de edição e com áudio a 128 kbps, como o Instagram pede. O atrim deixa o começo do AAC no lugar dos 21 ms cortados: sincronia igual.
    af, audio_info = filtro_audio(wav, ff)
    cmd = [ff, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{ow}x{oh}', '-r', str(FPS), '-i', '-',
           '-i', str(wav), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p',
           '-af', af, '-bf', '0', '-flags', '+cgop', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000',
           '-use_editlist', '0', '-movflags', '+faststart', '-shortest', str(mp4)]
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
    # capitao-opt-in:inicio (o bordão e a batida no começo são desses vídeos)
    if roteiro.get('capitao'):
        audio_info['codificador_trocado'] = trocar_codificador(mp4, wav, af, ff)
    # capitao-opt-in:fim
    audio_info['ajuste_db'] = segurar_pico(mp4, wav, af, ff)
    relatorio = qa(roteiro, cenas, total, mp4, rascunho)
    relatorio['audio'] = audio_info
    relatorio['creditos_fotos'] = creditos
    relatorio['linha_do_tempo'] = linha_do_tempo(roteiro, cenas)
    relatorio['palavras'] = palavras_no_tempo(cenas)
    relatorio['procedencia'] = procedencia(creditos)
    legendas = saida / f"{roteiro['id']}.vtt"; legendas.write_text(vtt(cenas), encoding='utf-8')
    relatorio['vtt_sha256'] = hashlib.sha256(legendas.read_bytes()).hexdigest(); problemas = conferir_tempos(relatorio['palavras'], roteiro, total)
    relatorio['qa']['legenda_completa_e_em_ordem'] = not problemas; relatorio['problemas_de_legenda'] = problemas; relatorio['aprovado'] = all(relatorio['qa'].values())
    if creditos:
        (saida / 'creditos.txt').write_text('\n'.join(creditos) + '\n', encoding='utf-8')
    relatorio['segundos_de_render'] = round(time.time() - t0, 1)
    relatorio['rascunho'] = rascunho
    (saida / 'relatorio.json').write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding='utf-8')
    return mp4, relatorio


def medir(mp4):
    """Decodifica o arquivo inteiro. Erro de decodificação não vira medida."""
    r = subprocess.run([shutil.which('ffmpeg'), '-hide_banner', '-nostats', '-xerror', '-i', str(mp4), '-vf',
                        f'blackdetect=d=0.5:pix_th=0.05,freezedetect=n=0.001:d={CONGELADO_MAX}', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    out = r.stderr
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', out)
    pico = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', out)
    return {'lufs_integrado': float(lufs[-1]) if lufs else None, 'pico_dbtp': float(pico[-1]) if pico else None,
            'trechos_pretos': out.count('black_start'), 'congelamentos': out.count('freeze_start'), 'decodificou': r.returncode == 0}


PICO_MAX, CONGELADO_MAX = -1.5, 1.0     # termo de abertura, critério 5


def avaliar(m, total, cenas):
    """Critérios do termo de abertura sobre as medições do MP4 pronto."""
    return {
        'duracao_60_150s': DUR_MIN <= total <= DUR_MAX,
        'lufs_-18_-14': m['lufs_integrado'] is not None and -18 <= m['lufs_integrado'] <= -14,
        'pico_ate_-1.5dBTP': m['pico_dbtp'] is not None and m['pico_dbtp'] <= PICO_MAX,
        'decodifica_inteiro': m.get('decodificou') is True,
        'sem_trecho_preto': m['trechos_pretos'] == 0,
        'sem_congelamento': m['congelamentos'] == 0,
        'gancho_ate_1s': cenas[0]['visual']['tipo'] in ('gancho_terra', 'virada') or bool(cenas[0]['visual'].get('tela')),
        'final_em_loop': cenas[-1]['visual'].get('tipo') == cenas[0]['visual'].get('tipo'),
        'fotos_com_credito': all(c['visual'].get('_png') and c['visual'].get('_credito')
                                 for c in cenas if c['visual'].get('tipo') == 'foto'),
    }


def sondar(mp4):
    """O que o FFprobe lê do arquivo pronto: conta os quadros decodificados e mede o intervalo entre eles."""
    fp = shutil.which('ffprobe')
    o = json.loads(subprocess.run([fp, '-v', 'error', '-count_frames', '-show_streams', '-of', 'json', str(mp4)], capture_output=True, text=True, check=True).stdout)['streams']
    v = next(x for x in o if x['codec_type'] == 'video'); a = next(x for x in o if x['codec_type'] == 'audio')
    pts = [float(x) for x in re.findall(r'[\d.]+', subprocess.run([fp, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', str(mp4)],
                                                                 capture_output=True, text=True, check=True).stdout)]
    pts.sort(); passo = [b - a_ for a_, b in zip(pts, pts[1:])]
    return {'video': v['codec_name'], 'audio': a['codec_name'], 'largura': v['width'], 'altura': v['height'], 'fps': v['avg_frame_rate'],
            'fps_nominal': v['r_frame_rate'], 'duracao_video_s': float(v['duration']), 'duracao_audio_s': float(a['duration']), 'faixas': len(o),
            'quadros': int(v['nb_read_frames']), 'desvio_max_ms': round(max((abs(p - 1 / FPS) for p in passo), default=9) * 1000, 3)}


def avaliar_arquivo(s, total, rascunho=False):
    e = 2 if rascunho else 1
    return {'h264_aac_1080x1920': (s['video'], s['audio'], s['largura'], s['altura'], s['faixas']) == ('h264', 'aac', W // e, H // e, 2),
            'fps_30_constante': s['fps'] == s['fps_nominal'] == f'{FPS}/1' and s['desvio_max_ms'] < 1,
            'quadros_completos': abs(s['quadros'] - total * FPS) <= 1.5,
            'duracao_do_arquivo': DUR_MIN <= s['duracao_video_s'] <= DUR_MAX and abs(s['duracao_video_s'] - total) <= 1.5 / FPS,
            'audio_e_video_juntos': abs(s['duracao_video_s'] - s['duracao_audio_s']) <= 1.5 / FPS}


def versao_do_motor():
    """Hash do código que desenha, fala e monta: liga o relatório ao programa que fez o vídeo."""
    import hashlib
    h = hashlib.sha256()
    for p in sorted(Path(__file__).parent.glob('*.py')):
        h.update(p.name.encode() + b'\0' + p.read_bytes())
    return h.hexdigest()


def qa(roteiro, cenas, total, mp4, rascunho=False):
    from .fatos import conferir, frases_sensiveis
    m = medir(mp4); s = sondar(mp4); problemas = conferir(roteiro, s['duracao_video_s'])
    itens = {**avaliar(m, total, cenas), **avaliar_arquivo(s, total, rascunho), 'contas_e_numeros': not problemas}
    return {'id': roteiro['id'], 'duracao_s': round(total, 2), 'cenas': len(cenas),
            'cenas_com_alinhamento_aproximado': [c['i'] for c in cenas if c['alinhamento_aproximado']],
            'medicoes': m, 'arquivo': s, 'problemas_de_conta': problemas, 'motor_sha256': versao_do_motor(),
            'para_o_revisor': {'frases_sensiveis': [f'cena {i}: {f}' for i, f in frases_sensiveis(roteiro)], 'situacao': 'pendente: QA independente'}, 'qa': itens, 'aprovado': all(itens.values())}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('roteiro'); p.add_argument('--saida', default='saida'); p.add_argument('--rascunho', action='store_true')
    p.add_argument('--fotos', help='pasta com creditos.json de scripts/fotos_commons.py roteiro')
    a = p.parse_args()
    r = carregar(a.roteiro)
    mp4, rel = render(r, Path(a.saida) / r['id'], a.rascunho, fotos_dir=a.fotos)
    import hashlib
    rel['roteiro_sha256'] = hashlib.sha256(Path(a.roteiro).read_bytes()).hexdigest()
    (mp4.parent / 'relatorio.json').write_text(json.dumps(rel, ensure_ascii=False, indent=2), encoding='utf-8')
    print(mp4); print(json.dumps(rel, ensure_ascii=False, indent=2))
    raise SystemExit(0 if rel['aprovado'] else 1)


if __name__ == '__main__':
    main()
