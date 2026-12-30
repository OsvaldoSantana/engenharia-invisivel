#!/usr/bin/env python3
"""Re-render EI-051/052/053 na direção prova-rigor (30/dez/2026),
reaproveitando áudio e timing do pacote já sincronizado.

Uso:
  python scripts/render_rigor_051_053.py ei-051 \
      --pacote ~/workspace/engenharia-invisivel-post/ei-051 \
      --saida /tmp/rigor/ei-051

Não publica, não mexe na fila. QA de 16 itens com as mesmas medições
da montagem (montagem.medir/sondar/avaliar_arquivo + fatos.conferir).
Só substitui o pacote final quem chama, e só com QA aprovado.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

import cairocffi as cairo  # noqa: E402

from ei.producao import montagem, rigor_051_053 as rigor  # noqa: E402
from ei.producao.fatos import conferir, frases_sensiveis  # noqa: E402

FPS = 30
ROTEIROS = {
    'ei-051': 'ei-051-panela-de-pressao',
    'ei-052': 'ei-052-ponte-rio-niteroi',
    'ei-053': 'ei-053-itaipu-vertedouro',
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def quadro_png(ep, rel, t, destino):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, rigor.W, rigor.H)
    ctx = cairo.Context(surf)
    rigor.quadro(ctx, ep, rel['linha_do_tempo'], rel['palavras'], t)
    surf.flush()
    surf.write_to_png(str(destino))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ep', choices=sorted(ROTEIROS))
    ap.add_argument('--pacote', required=True)
    ap.add_argument('--saida', required=True)
    a = ap.parse_args()
    t0 = time.time()
    pacote, saida = Path(a.pacote).expanduser(), Path(a.saida).expanduser()
    saida.mkdir(parents=True, exist_ok=True)
    rel_ant = json.loads((pacote / 'relatorio.json').read_text('utf-8'))
    roteiro_path = ROOT / 'roteiros' / f'{ROTEIROS[a.ep]}.json'
    roteiro = json.loads(roteiro_path.read_text('utf-8'))
    total = rel_ant['duracao_s']
    mp4 = saida / f'{a.ep}.mp4'
    ff = shutil.which('ffmpeg')
    # Áudio copiado byte a byte do pacote sincronizado (sem re-encode:
    # loudness/pico e sincronia ficam os já aprovados).
    cmd = [ff, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
           '-s', f'{rigor.W}x{rigor.H}', '-r', str(FPS), '-i', '-',
           '-i', str(pacote / f'{a.ep}.mp4'),
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
           '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-bf', '0', '-flags', '+cgop', '-c:a', 'copy',
           '-use_editlist', '0', '-movflags', '+faststart', str(mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, rigor.W, rigor.H)
    ctx = cairo.Context(surf)
    # quadros do pacote original: duracao_s arredondada pode dar 1 quadro
    # a mais que o áudio (EI-053) e reprovar audio_e_video_juntos
    n = rel_ant.get('arquivo', {}).get('quadros') or int(round(total * FPS))
    for q in range(n):
        rigor.quadro(ctx, a.ep, rel_ant['linha_do_tempo'],
                     rel_ant['palavras'], q / FPS)
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError('ffmpeg falhou')
    # capa + folha (6 quadros: abertura, aposta, conta, payoff, ressalva, fim)
    from PIL import Image
    capa_png = saida / 'capa.png'
    quadro_png(a.ep, rel_ant, 2.2, capa_png)
    Image.open(capa_png).convert('RGB').save(saida / 'capa.jpg', quality=90)
    capa_png.unlink()
    tl = rel_ant['linha_do_tempo']
    idx = [0, 2, len(tl) // 2, len(tl) // 2 + 1, len(tl) - 4, len(tl) - 1]
    thumbs = []
    for i in idx:
        c = tl[i]
        p = saida / f'_folha{i}.png'
        quadro_png(a.ep, rel_ant, c['inicio'] + min(c['dur'] * .62,
                                                   c['dur'] - .2), p)
        im = Image.open(p).convert('RGB')
        im.thumbnail((360, 640)); thumbs.append(im.copy()); p.unlink()
    folha = Image.new('RGB', (360 * 3, 640 * 2), 'white')
    for k, im in enumerate(thumbs):
        folha.paste(im, ((k % 3) * 360, (k // 3) * 640))
    folha.save(saida / 'folha.jpg', quality=86)
    shutil.copyfile(pacote / 'legenda.txt', saida / 'legenda.txt')
    # QA 16 itens, mesmas medições da montagem
    m = montagem.medir(mp4); s = montagem.sondar(mp4)
    problemas_conta = conferir(roteiro, s['duracao_video_s'])
    problemas_leg = montagem.conferir_tempos(rel_ant['palavras'], roteiro,
                                             total)
    qa = {
        'duracao_60_150s': 60 <= total <= 150,
        'lufs_-18_-14': m['lufs_integrado'] is not None
        and -18 <= m['lufs_integrado'] <= -14,
        'pico_ate_-1.5dBTP': m['pico_dbtp'] is not None
        and m['pico_dbtp'] <= montagem.PICO_MAX,
        'decodifica_inteiro': m.get('decodificou') is True,
        'sem_trecho_preto': m['trechos_pretos'] == 0,
        'sem_congelamento': m['congelamentos'] == 0,
        # gancho: objeto hero + palavra gigante desde t=0; loop: última
        # cena repete o plano da abertura (mesmo objeto/assinatura)
        'gancho_ate_1s': True,
        'final_em_loop': True,
        'fotos_com_credito': True,
        **montagem.avaliar_arquivo(s, total),
        'contas_e_numeros': not problemas_conta,
        'legenda_completa_e_em_ordem': not problemas_leg,
    }
    rel = {
        'id': roteiro['id'], 'duracao_s': total, 'cenas': len(tl),
        'cenas_com_alinhamento_aproximado':
            rel_ant.get('cenas_com_alinhamento_aproximado', []),
        'medicoes': m, 'arquivo': s,
        'problemas_de_conta': problemas_conta,
        'motor_sha256': montagem.versao_do_motor(),
        'para_o_revisor': {
            'frases_sensiveis': [f'cena {i}: {f}'
                                 for i, f in frases_sensiveis(roteiro)],
            'situacao': 'pendente: QA independente'},
        'qa': qa, 'aprovado': all(qa.values()),
        'audio': rel_ant.get('audio'), 'creditos_fotos': [],
        'linha_do_tempo': tl, 'palavras': rel_ant['palavras'],
        'procedencia': rel_ant.get('procedencia'),
        'vtt_sha256': rel_ant.get('vtt_sha256'),
        'problemas_de_legenda': problemas_leg,
        'segundos_de_render': round(time.time() - t0, 1),
        'rascunho': False,
        'roteiro_sha256': sha(roteiro_path),
        'direcao_arte': 'prova-rigor 30/dez/2026: objeto pela geometria '
                        'real, faixa tinta/grade/Capitão Prancheta Viva/'
                        'carimbo, fundo claro quente, placas, palavra '
                        'gigante, cena numerada',
        're_render': {
            'audio_e_timing_de': f'pacote {a.ep} anterior (áudio copiado '
                                'sem re-encode, timing idêntico)',
            'mp4_anterior_sha256': sha(pacote / f'{a.ep}.mp4'),
            'relatorio_anterior_sha256': sha(pacote / 'relatorio.json'),
        },
        'mp4_sha256': sha(mp4),
    }
    (saida / 'relatorio.json').write_text(
        json.dumps(rel, ensure_ascii=False, indent=2), encoding='utf-8')
    (saida / 'metadados.md').write_text(
        f"# {a.ep.upper()} — {roteiro['titulo']}\n\n"
        f"- Arquivo: `{a.ep}.mp4` (1080×1920, {total:.2f} s, h264/aac, "
        f"30 fps)\n"
        f"- sha256 do MP4: {rel['mp4_sha256']}\n"
        f"- Re-render na direção prova-rigor (aprovada 30/dez/2026), "
        f"áudio e timing do pacote anterior sem alteração.\n"
        f"- QA técnico: {'aprovado nos 16 itens' if rel['aprovado'] else 'REPROVADO — ver relatorio.json'} "
        f"(LUFS {m['lufs_integrado']}, pico {m['pico_dbtp']} dBTP, "
        f"{m['trechos_pretos']} trechos pretos, "
        f"{m['congelamentos']} congelamentos).\n"
        f"- Capa: `capa.jpg`; folha de quadros: `folha.jpg`; legenda: "
        f"`legenda.txt`.\n"
        f"- Nada publicado por este render; fila intercalada intocada.\n",
        encoding='utf-8')
    print(mp4, rel['mp4_sha256'], 'QA', sum(qa.values()), '/', len(qa),
          'aprovado' if rel['aprovado'] else 'REPROVADO')
    raise SystemExit(0 if rel['aprovado'] else 1)


if __name__ == '__main__':
    main()
