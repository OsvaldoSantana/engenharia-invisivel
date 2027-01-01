#!/usr/bin/env python3
"""Render EI-005 (fresta da ponte) na direção prova-rigor (30/dez/2026).

Render local completo: voz/mix/QA da montagem do repo, desenho em
``ei.producao.rigor_005`` (tabuleiro com junta de dilatação pela
geometria real, Capitão Prancheta Viva, assinatura completa).
Gera MP4 1080x1920 + capa.jpg + folha.jpg + legenda.txt +
relatorio.json (QA 16 itens) + metadados.md. Não publica, não
homologa, não mexe na fila nem em dados/publicacoes.json.

Uso: ei-venv/bin/python scripts/render_rigor_005.py [--quadros]
     [--saida ~/workspace/engenharia-invisivel-post/ei-005]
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

from ei.producao import montagem, rigor_005, som  # noqa: E402
from ei.producao.roteiro import carregar  # noqa: E402
from ei.producao.voz import Voz  # noqa: E402

W, H, FPS = 1080, 1920, 30

LEGENDA = """Por que a ponte tem um rasgo no asfalto? 🌉

Spoiler: nessa ponte, ele foi projetado pra estar aí. É a junta de dilatação: ali acaba um pedaço da ponte e começa outro, e eles não se encostam — por isso o carro faz tum-tum ao passar. O motivo é o sol: no calor, o concreto estica. A conta: num trecho de exemplo de cem metros, com trinta graus a mais, o alongamento é de uns três centímetros (ΔL = α·L·ΔT, com α = 1×10⁻⁵ por grau, o coeficiente do concreto armado da NBR 6118). Parece quase nada, mas tenta segurar: no raio-x, sem espaço nenhum, um pedaço empurra o outro e, se nada pudesse ceder, a conta passa de setenta quilos de força em cada centímetro quadrado — um adulto inteiro em pé em cima da sua unha. De noite esfria, a ponte encolhe e a fresta abre de novo. Em ponte grande, a fresta pode ganhar dentes de aço, que nem dois pentes encaixados, e embaixo pode ter apoio de borracha pra ponte se mexer. E existe ponte projetada sem junta nenhuma, em que as pontas e as estacas acompanham o movimento.

Ressalvas: os cem metros e os trinta graus são um exemplo; o valor muda com o concreto e com o clima. Os setenta e poucos quilos por centímetro quadrado são o teto do modelo ideal (expansão totalmente impedida, sem fluência nem fissura), não a tensão de uma ponte real — na ponte de verdade, alguma coisa costuma ceder antes. Dentes de aço e apoio de borracha são tipos comuns, não obrigatórios, e as frestas do desenho não estão em escala. Junta projetada não é trinca; mas vão que abriu demais, borda gasta, entupimento ou barulho novo pedem inspeção de quem cuida da ponte.

Animação feita em código, com voz sintética. Engenharia do dia a dia, sem fórmula decorada: só a conta e o desenho.

O rasgo da ponte: defeito ou projeto?

#engenharia #ponte #juntadedilatacao #concreto #dilatacao #curiosidades #conta
"""


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def quadro_png(cenas, tg, destino):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    rigor_005.quadro(ctx, cenas, tg)
    surf.flush()
    surf.write_to_png(str(destino))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--saida', default=str(
        Path.home() / 'workspace/engenharia-invisivel-post/ei-005'))
    ap.add_argument('--quadros', action='store_true',
                    help='só folha de prévia (sem voz/render completo)')
    a = ap.parse_args()
    saida = Path(a.saida).expanduser()
    saida.mkdir(parents=True, exist_ok=True)
    roteiro_path = ROOT / 'roteiros/ei-005-fresta-da-ponte.json'
    roteiro = carregar(str(roteiro_path))
    assert len(roteiro['cenas']) == len(rigor_005.CENAS) == 21
    t0 = time.time()
    cenas, total = montagem.planejar(roteiro, Voz())
    print(f"{len(cenas)} cenas, {total:.2f}s", flush=True)

    if a.quadros:
        from PIL import Image
        cols, rows, tw, th = 5, 5, 360, 640
        folha = Image.new('RGB', (cols * tw, rows * th), 'white')
        for i, c in enumerate(cenas):
            p = saida / f'_previa{i}.png'
            quadro_png(cenas, c['inicio'] + c['dur'] * .62, p)
            im = Image.open(p).convert('RGB')
            im.thumbnail((tw, th))
            folha.paste(im, ((i % cols) * tw, (i // cols) * th))
            p.unlink()
        folha.save(saida / 'folha-previa.jpg', quality=86)
        print(saida / 'folha-previa.jpg')
        return

    from ei.audiovisual import RATE
    blocos = [(c['inicio'], som.reamostrar(c['pcm'], RATE)) for c in cenas]
    efeitos = [e for c in cenas for e in montagem.efeitos_da_cena(c)]
    mix = som.mixar(total, blocos, efeitos,
                    estilo=roteiro.get('trilha', 'animada'))
    wav = saida / 'audio_mix.wav'
    montagem.escrever_wav(wav, mix, som.SR)
    af, audio_info = montagem.filtro_audio(wav)
    mp4 = saida / 'ei-005.mp4'
    ff = shutil.which('ffmpeg')
    cmd = [ff, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(wav),
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
           '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-af', af, '-bf', '0', '-flags', '+cgop',
           '-c:a', 'aac', '-b:a', '128k', '-ar', '48000',
           '-use_editlist', '0', '-movflags', '+faststart', '-shortest',
           str(mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    n = int(round(total * FPS))
    for q in range(n):
        rigor_005.quadro(ctx, cenas, q / FPS)
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError('ffmpeg falhou')
    wav.unlink()

    from PIL import Image
    capa_png = saida / 'capa.png'
    quadro_png(cenas, 1.5, capa_png)
    Image.open(capa_png).convert('RGB').save(saida / 'capa.jpg', quality=90)
    capa_png.unlink()
    cols, rows, tw, th = 5, 5, 360, 640
    folha = Image.new('RGB', (cols * tw, rows * th), 'white')
    for i, c in enumerate(cenas):
        p = saida / f'_folha{i}.png'
        quadro_png(cenas, c['inicio'] + c['dur'] * .62, p)
        im = Image.open(p).convert('RGB')
        im.thumbnail((tw, th))
        folha.paste(im, ((i % cols) * tw, (i // cols) * th))
        p.unlink()
    folha.save(saida / 'folha.jpg', quality=86)
    (saida / 'legenda.txt').write_text(LEGENDA, encoding='utf-8')
    assert len(LEGENDA) <= 2200, len(LEGENDA)

    rel = montagem.qa(roteiro, cenas, total, mp4)
    rel['audio'] = audio_info
    rel['creditos_fotos'] = []
    rel['linha_do_tempo'] = montagem.linha_do_tempo(roteiro, cenas)
    rel['palavras'] = montagem.palavras_no_tempo(cenas)
    rel['procedencia'] = montagem.procedencia([])
    rel['procedencia']['desenho'] = (
        'Procedural, código próprio (src/ei/producao/rigor_005.py, '
        'direção prova-rigor sobre ei.producao.rigor). Sem imagem '
        'gerada por IA, sem banco de imagens')
    vtt = saida / 'ei-005-fresta-da-ponte.vtt'
    vtt.write_text(montagem.vtt(cenas), encoding='utf-8')
    rel['vtt_sha256'] = sha(vtt)
    problemas = montagem.conferir_tempos(rel['palavras'], roteiro, total)
    rel['qa']['legenda_completa_e_em_ordem'] = not problemas
    rel['problemas_de_legenda'] = problemas
    rel['aprovado'] = all(rel['qa'].values())
    rel['segundos_de_render'] = round(time.time() - t0, 1)
    rel['rascunho'] = False
    rel['roteiro_sha256'] = sha(roteiro_path)
    rel['direcao_arte'] = (
        'prova-rigor 30/dez/2026: objeto pela geometria real, faixa '
        'tinta/grade/Capitão Prancheta Viva/carimbo, fundo claro '
        'quente, placas, palavra gigante, cena numerada')
    rel['mp4_sha256'] = sha(mp4)
    (saida / 'relatorio.json').write_text(
        json.dumps(rel, ensure_ascii=False, indent=2), encoding='utf-8')
    m = rel['medicoes']
    (saida / 'metadados.md').write_text(
        f"# EI-005 — {roteiro['titulo']}\n\n"
        f"- Arquivo: `ei-005.mp4` (1080×1920, {total:.2f} s, h264/aac, "
        f"30 fps)\n"
        f"- sha256 do MP4: {rel['mp4_sha256']}\n"
        f"- Render local na direção prova-rigor (aprovada 30/dez/2026): "
        f"tabuleiro de ponte com junta de dilatação pela geometria real "
        f"(asfalto com faixa, defensa ondulada, laje/longarinas, dentes "
        f"de aço, apoio de neoprene fretado), Capitão Prancheta Viva, "
        f"assinatura completa. Código: `src/ei/producao/rigor_005.py` + "
        f"`scripts/render_rigor_005.py` (branch rigor/ei-005).\n"
        f"- QA técnico: "
        f"{'aprovado nos 16 itens' if rel['aprovado'] else 'REPROVADO — ver relatorio.json'} "
        f"(LUFS {m['lufs_integrado']}, pico {m['pico_dbtp']} dBTP, "
        f"{m['trechos_pretos']} trechos pretos, "
        f"{m['congelamentos']} congelamentos).\n"
        f"- Capa: `capa.jpg`; folha de quadros: `folha.jpg`; legenda: "
        f"`legenda.txt` ({len(LEGENDA)} caracteres).\n"
        f"- Preparado para publicação, aguardando homologação "
        f"independente sobre este MP4 exato. Nada publicado por este "
        f"render; fila intercalada intocada. Próximo da intercalação "
        f"após EI-005: EI-052 (lote 5).\n",
        encoding='utf-8')
    print(mp4)
    print('sha256', rel['mp4_sha256'])
    print('aprovado', rel['aprovado'], rel['qa'])
    print('medicoes', m, 'duracao', total)
    raise SystemExit(0 if rel['aprovado'] else 1)


if __name__ == '__main__':
    main()
