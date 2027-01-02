#!/usr/bin/env python3
"""Render EI-011 (torneira pingando) na direção prova-rigor.

Render local completo: voz/mix/QA da montagem do repo, desenho em
``ei.producao.rigor_011`` (torneira de pia cromada pela geometria
real, Capitão Prancheta Viva, assinatura completa), capa-cartaz via
``ei.producao.capa_cartaz``. Gera MP4 1080x1920 + capa.jpg (cartaz) +
folha.jpg + legenda.txt + relatorio.json (QA 16 itens) + metadados.md.
Não publica, não homologa, não mexe na fila.

Uso: .venv/bin/python scripts/render_rigor_011.py [--quadros]
     [--saida ~/workspace/engenharia-invisivel-post/ei-011]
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

from ei.producao import capa_cartaz, montagem, rigor_011, som  # noqa: E402
from ei.producao.roteiro import carregar  # noqa: E402
from ei.producao.voz import Voz  # noqa: E402

W, H, FPS = 1080, 1920, 30

LEGENDA = """Quanta água uma torneira pingando joga fora? 🚰

Spoiler: dá pra encher caixa-d'água com isso. A conta: o USGS estima a gota de torneira em 0,25 mL (um quarto de mililitro). Pingando 1 gota por segundo, são 86.400 gotas num dia: 0,25 mL × 86.400 = 21,6 litros por dia — mais que dois baldes de 10 litros, todo dia, direto pro ralo. Deixando o ano todo (365 dias), passa de 7.800 litros: 7.884 L, quase 8 caixas-d'água de 1.000 litros, por uma torneira só. Mesmo na metade desse ritmo, ainda seriam uns 4 mil litros por ano. O truque não é o tamanho da gota: é que ela não para. E por que pinga? Muitas vezes é a peça de vedação gasta lá dentro, a pecinha de borracha ou cerâmica que fecha a passagem da água.

Ressalvas: 0,25 mL é a estimativa do USGS para a gota de torneira; na sua torneira, o tamanho da gota e o ritmo do pingo mudam, e o total muda junto — há contas oficiais que dão mais. A vedação gasta é causa comum do pingo, não a única. O desenho é esquemático, sem escala.

Animação feita em código, com voz sintética. Engenharia do dia a dia, sem fórmula decorada: só a conta e o desenho.

Aí em casa: torneira pingando ou tudo seco?

#engenharia #torneira #desperdiciodeagua #agua #casa #curiosidades #conta
"""


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def quadro_png(cenas, tg, destino):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    rigor_011.quadro(ctx, cenas, tg)
    surf.flush()
    surf.write_to_png(str(destino))


def folha(cenas, saida, nome):
    from PIL import Image
    cols, rows, tw, th = 5, 4, 360, 640
    img = Image.new('RGB', (cols * tw, rows * th), 'white')
    for i, c in enumerate(cenas):
        p = saida / f'_folha{i}.png'
        quadro_png(cenas, c['inicio'] + c['dur'] * .62, p)
        im = Image.open(p).convert('RGB')
        im.thumbnail((tw, th))
        img.paste(im, ((i % cols) * tw, (i // cols) * th))
        p.unlink()
    img.save(saida / nome, quality=86)
    return saida / nome


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--saida', default=str(
        Path.home() / 'workspace/engenharia-invisivel-post/ei-011'))
    ap.add_argument('--quadros', action='store_true',
                    help='só folha de prévia + capa (sem voz/render)')
    a = ap.parse_args()
    saida = Path(a.saida).expanduser()
    saida.mkdir(parents=True, exist_ok=True)
    roteiro_path = ROOT / 'roteiros/ei-011-torneira-pingando.json'
    roteiro = carregar(str(roteiro_path))
    assert len(roteiro['cenas']) == len(rigor_011.CENAS) == 20
    assert len(LEGENDA) <= 2200, len(LEGENDA)
    t0 = time.time()
    cenas, total = montagem.planejar(roteiro, Voz())
    print(f"{len(cenas)} cenas, {total:.2f}s", flush=True)

    if a.quadros:
        print(folha(cenas, saida, 'folha-previa.jpg'))
        capa_png = saida / 'capa-previa.png'
        capa_cartaz.gerar_capa(roteiro, capa_png)
        print(capa_png)
        return

    from ei.audiovisual import RATE
    blocos = [(c['inicio'], som.reamostrar(c['pcm'], RATE)) for c in cenas]
    efeitos = [e for c in cenas for e in montagem.efeitos_da_cena(c)]
    mix = som.mixar(total, blocos, efeitos,
                    estilo=roteiro.get('trilha', 'animada'))
    wav = saida / 'audio_mix.wav'
    montagem.escrever_wav(wav, mix, som.SR)
    af, audio_info = montagem.filtro_audio(wav)
    mp4 = saida / 'ei-011.mp4'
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
        rigor_011.quadro(ctx, cenas, q / FPS)
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError('ffmpeg falhou')
    wav.unlink()

    from PIL import Image
    capa_png = saida / 'capa.png'
    capa_cartaz.gerar_capa(roteiro, capa_png)
    Image.open(capa_png).convert('RGB').save(saida / 'capa.jpg', quality=90)
    capa_png.unlink()
    folha(cenas, saida, 'folha.jpg')
    (saida / 'legenda.txt').write_text(LEGENDA, encoding='utf-8')

    rel = montagem.qa(roteiro, cenas, total, mp4)
    rel['audio'] = audio_info
    rel['creditos_fotos'] = []
    rel['linha_do_tempo'] = montagem.linha_do_tempo(roteiro, cenas)
    rel['palavras'] = montagem.palavras_no_tempo(cenas)
    rel['procedencia'] = montagem.procedencia([])
    rel['procedencia']['desenho'] = (
        'Procedural, código próprio (src/ei/producao/rigor_011.py, '
        'direção prova-rigor sobre ei.producao.rigor; capa-cartaz '
        'src/ei/producao/capa_cartaz.py). Sem imagem gerada por IA, '
        'sem banco de imagens')
    vtt = saida / 'ei-011-torneira-pingando.vtt'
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
        'quente, placas, palavra gigante, cena numerada, capa-cartaz')
    rel['capa_sha256'] = sha(saida / 'capa.jpg')
    rel['legenda_caracteres'] = len(LEGENDA)
    rel['mp4_sha256'] = sha(mp4)
    (saida / 'relatorio.json').write_text(
        json.dumps(rel, ensure_ascii=False, indent=2), encoding='utf-8')
    m = rel['medicoes']
    (saida / 'metadados.md').write_text(
        f"# EI-011 — {roteiro['titulo']}\n\n"
        f"- Arquivo: `ei-011.mp4` (1080×1920, {total:.2f} s, h264/aac, "
        f"30 fps)\n"
        f"- sha256 do MP4: {rel['mp4_sha256']}\n"
        f"- Render local na direção prova-rigor (aprovada 30/dez/2026): "
        f"torneira de pia cromada pela geometria real (corpo, bica em "
        f"arco, arejador, volante de cruzeta, pia com cuba e ralo, "
        f"parede de azulejos), gota se formando e caindo a 1/s, "
        f"raio-x da vedação gasta, baldes e caixas de 1.000 L, Capitão "
        f"Prancheta Viva, assinatura completa, capa-cartaz. Código: "
        f"`src/ei/producao/rigor_011.py` + "
        f"`scripts/render_rigor_011.py` (branch rigor/ei-011).\n"
        f"- QA técnico: "
        f"{'aprovado nos 16 itens' if rel['aprovado'] else 'REPROVADO — ver relatorio.json'} "
        f"(LUFS {m['lufs_integrado']}, pico {m['pico_dbtp']} dBTP, "
        f"{m['trechos_pretos']} trechos pretos, "
        f"{m['congelamentos']} congelamentos).\n"
        f"- Capa-cartaz: `capa.jpg` (sha256 {rel['capa_sha256']}); "
        f"folha de quadros: `folha.jpg`; legenda: `legenda.txt` "
        f"({len(LEGENDA)} caracteres).\n"
        f"- Preparado para publicação (fila normal da intercalação E7, "
        f"após EI-053 de 01/jan/2027 00h30 BRT; slot ~03h30 BRT), "
        f"aguardando homologação independente sobre este MP4 exato. "
        f"Nada publicado por este render.\n",
        encoding='utf-8')
    print(mp4)
    print('sha256', rel['mp4_sha256'])
    print('aprovado', rel['aprovado'], rel['qa'])
    print('medicoes', m, 'duracao', total)
    raise SystemExit(0 if rel['aprovado'] else 1)


if __name__ == '__main__':
    main()
