"""Compilado longo 16:9 (Fase 3, item 3.5): episódios já postados viram vídeo longo.

Uso:
    python scripts/compilado.py \
        --episodio ei-003-ciclovia-tim-maia=/caminho/ei-003.mp4 \
        --episodio ei-014-elefante-ou-salto-fino=/caminho/ei-014.mp4 \
        --episodio ei-001-pum-mundial=/caminho/ei-001.mp4 \
        --saida ~/workspace/engenharia-invisivel-post/compilado-01 --numero 1

Cada episódio entra inteiro, sem corte nem renarração: cartela de capítulo
(2,5 s, silenciosa) + vídeo vertical centralizado em canvas 1920x1080 com
fundo desfocado do próprio quadro. Título, descrição e capítulos saem do
roteiro (roteiros/<id>.json); nada é inventado aqui. Saída: compilado-NN.mp4,
metadados.md (título/descrição/capítulos prontos para colar) e relatorio.json
(QA básico: resolução, duração esperada x medida, áudio presente e nível).

Fora de src/ei/producao/ de propósito (como scripts/variantes.py): montagem
de compilado não desenha episódio, então não pode mudar a versão de estoque
nem invalidar MP4 aprovado. Não publica nada; upload é ato do titular.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import textwrap
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

LARGURA, ALTURA, FPS = 1920, 1080, 30
CARTELA_S = 2.5
DECLARACAO = ('Animação feita em código, com voz sintética. Engenharia do dia a dia, '
              'sem fórmula decorada: só a conta e o desenho.')


def timestamp(segundos):
    """Segundos -> 'MM:SS' (ou 'H:MM:SS' a partir de 1 h), formato de capítulo do YouTube."""
    s = int(round(segundos))
    h, resto = divmod(s, 3600)
    m, seg = divmod(resto, 60)
    return f'{h}:{m:02d}:{seg:02d}' if h else f'{m:02d}:{seg:02d}'


def titulo_curto(titulo):
    """Título do roteiro sem emoji, para cartela e capítulo (emoji vira tofu no drawtext)."""
    limpo = ''.join(c for c in titulo
                    if unicodedata.category(c)[0] in 'LMN' or c in ' .,;:?!()-/')
    return re.sub(r'\s+', ' ', limpo).strip()


def capitulos(episodios, cartela_s=CARTELA_S):
    """episodios: [(id, titulo, duracao_s)] -> [(inicio_s, rotulo)] com a cartela no início de cada um."""
    out, t = [], 0.0
    for i, (_id, titulo, duracao) in enumerate(episodios, 1):
        out.append((t, f'{i}. {titulo_curto(titulo)}'))
        t += cartela_s + duracao
    return out


def duracao_esperada(episodios, cartela_s=CARTELA_S):
    return sum(cartela_s + d for _i, _t, d in episodios)


def titulo_compilado(numero, episodios):
    temas = [titulo_curto(t).split('?')[0].split(':')[0].strip() for _i, t, _d in episodios]
    base = f'Engenharia Invisível — Compilado #{numero:02d}'
    while temas:
        titulo = f"{base}: {' · '.join(temas)}"
        if len(titulo) <= 100:
            return titulo
        temas.pop()  # tema inteiro sai; nunca corta no meio de uma palavra
    return base


def descricao_compilado(numero, roteiros, caps):
    linhas = [f'Compilado #{numero:02d} do Engenharia Invisível: {len(roteiros)} episódios '
              'já publicados em formato curto, reunidos em vídeo longo, sem corte.',
              '', 'Capítulos:']
    linhas += [f'{timestamp(t)} {rotulo}' for t, rotulo in caps]
    linhas += ['', 'Sobre cada episódio:']
    for (t, rotulo), r in zip(caps, roteiros):
        linhas += [f'{rotulo} ({timestamp(t)})', r['descricao'].strip(), '']
    linhas += [DECLARACAO, '',
               'Declaração de IA: animação procedural feita em código e narração por voz '
               'sintética (TTS genérico, não imita pessoa real). Declarar no upload conforme '
               'dados/publicacoes.json (declaracao_ia).']
    return '\n'.join(linhas).strip() + '\n'


def sondar(mp4):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                          'stream=codec_type,width,height,codec_name,sample_rate,channels',
                          '-show_entries', 'format=duration', '-of', 'json', str(mp4)],
                         capture_output=True, text=True, check=True).stdout
    dados = json.loads(out)
    video = next((s for s in dados['streams'] if s['codec_type'] == 'video'), {})
    audio = next((s for s in dados['streams'] if s['codec_type'] == 'audio'), None)
    return {'duracao_s': float(dados['format']['duration']),
            'largura': video.get('width'), 'altura': video.get('height'),
            'video_codec': video.get('codec_name'),
            'audio_codec': (audio or {}).get('codec_name'),
            'audio_canais': (audio or {}).get('channels')}


def nivel_audio(mp4):
    """loudnorm em modo medição: LUFS integrado e pico verdadeiro do arquivo pronto."""
    p = subprocess.run(['ffmpeg', '-i', str(mp4), '-vn', '-af',
                        'loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = re.search(r'\{\s*"input_i".*?\}', p.stderr, re.S)
    if not m:
        return {'lufs_integrado': None, 'pico_dbtp': None}
    d = json.loads(m.group(0))
    return {'lufs_integrado': float(d['input_i']), 'pico_dbtp': float(d['input_tp'])}


def _fonte():
    for cand in ('/usr/share/fonts/truetype/inter/Inter-Bold.ttf',
                 str(Path.home() / '.local/share/fonts/Inter-Bold.ttf'),
                 '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if Path(cand).exists():
            return cand
    return None


def _escapar_drawtext(texto):
    return texto.replace('\\', '\\\\').replace(':', '\\:').replace("'", "\\'").replace('%', '\\%')


def _cartela(titulo, numero_cap, destino):
    fonte = _fonte()
    linhas = textwrap.wrap(titulo_curto(titulo).upper(), width=34)[:3]
    desenhos = []
    y = ALTURA // 2 - 60 * len(linhas)
    for linha in linhas:
        desenhos.append(
            f"drawtext=text='{_escapar_drawtext(linha)}':fontsize=64:fontcolor=white:"
            f"x=(w-text_w)/2:y={y}" + (f":fontfile={fonte}" if fonte else ''))
        y += 84
    desenhos.append(
        f"drawtext=text='ENGENHARIA INVISÍVEL · CAPÍTULO {numero_cap}':fontsize=36:"
        f"fontcolor=0xFFD23F:x=(w-text_w)/2:y={ALTURA // 2 + 60 * len(linhas) + 30}"
        + (f":fontfile={fonte}" if fonte else ''))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi',
                    '-i', f'color=c=0x0B1D2A:s={LARGURA}x{ALTURA}:r={FPS}:d={CARTELA_S}',
                    '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=48000',
                    '-t', str(CARTELA_S), '-vf', ','.join(desenhos),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest',
                    str(destino)], check=True)
    return destino


def _normalizar(mp4, destino):
    """Vídeo vertical centralizado em 1920x1080, fundo desfocado do próprio quadro."""
    filtro = (f'[0:v]split=2[bg][fg];'
              f'[bg]scale={LARGURA}:{ALTURA}:force_original_aspect_ratio=increase,'
              f'crop={LARGURA}:{ALTURA},gblur=sigma=40,eq=brightness=-0.25[bgb];'
              f'[fg]scale=-2:{ALTURA}[fgs];'
              f'[bgb][fgs]overlay=(W-w)/2:0,fps={FPS},format=yuv420p[v];'
              f'[0:a]aresample=48000,aformat=channel_layouts=stereo[a]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(mp4),
                    '-filter_complex', filtro, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                    '-c:a', 'aac', '-b:a', '160k', str(destino)], check=True)
    return destino


def sha256(arquivo):
    h = hashlib.sha256()
    with open(arquivo, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def montar(episodios_mp4, saida, numero=1):
    """episodios_mp4: [(id, caminho_mp4)] na ordem do compilado. Devolve o relatório QA."""
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    roteiros, infos = [], []
    for id_, mp4 in episodios_mp4:
        roteiro = json.loads((RAIZ / 'roteiros' / f'{id_}.json').read_text(encoding='utf-8'))
        if not Path(mp4).exists():
            raise FileNotFoundError(f'MP4 do episódio {id_} não encontrado: {mp4}')
        roteiros.append(roteiro)
        infos.append((id_, roteiro['titulo'], sondar(mp4)['duracao_s']))

    partes = []
    tmp = saida / '_partes'
    tmp.mkdir(exist_ok=True)
    for i, ((id_, titulo, _d), (_id2, mp4)) in enumerate(zip(infos, episodios_mp4), 1):
        partes.append(_cartela(titulo, i, tmp / f'{i:02d}-cartela.mp4'))
        partes.append(_normalizar(mp4, tmp / f'{i:02d}-{id_}.mp4'))

    lista = tmp / 'lista.txt'
    lista.write_text(''.join(f"file '{p.resolve()}'\n" for p in partes), encoding='utf-8')
    destino = saida / f'compilado-{numero:02d}.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                    '-i', str(lista), '-c', 'copy', str(destino)], check=True)

    caps = capitulos(infos)
    esperado = duracao_esperada(infos)
    medido = sondar(destino)
    nivel = nivel_audio(destino)
    qa = {
        'resolucao_1920x1080': (medido['largura'], medido['altura']) == (LARGURA, ALTURA),
        'duracao_confere': abs(medido['duracao_s'] - esperado) <= 1.0,
        'audio_presente': medido['audio_codec'] is not None,
        'pico_ate_-1.5dBTP': nivel['pico_dbtp'] is not None and nivel['pico_dbtp'] <= -1.5,
    }
    relatorio = {
        'compilado': numero,
        'arquivo': destino.name,
        'sha256': sha256(destino),
        'episodios': [{'id': i, 'titulo': t, 'duracao_s': round(d, 2),
                       'mp4_origem': str(Path(m).resolve()), 'mp4_sha256': sha256(m)}
                      for (i, t, d), (_i, m) in zip(infos, episodios_mp4)],
        'cartela_s': CARTELA_S,
        'capitulos': [{'inicio_s': round(t, 2), 'timestamp': timestamp(t), 'rotulo': r}
                      for t, r in caps],
        'duracao_esperada_s': round(esperado, 2),
        'medido': {**medido, 'duracao_s': round(medido['duracao_s'], 2)},
        'audio': nivel,
        'qa': qa,
        'aprovado': all(qa.values()),
        'nota': 'Compilado local para revisão do titular; nada foi publicado. '
                'Horas qualificadas do YPP vêm de vídeo longo (pesquisa 27/dez/2026, item 3.5); '
                'publicação e declaração de IA são decisão do titular.',
    }
    titulo = titulo_compilado(numero, infos)
    descricao = descricao_compilado(numero, roteiros, caps)
    (saida / 'metadados.md').write_text(
        f'# Compilado #{numero:02d} — metadados (não publicado)\n\n'
        f'- Arquivo: `{destino.name}` ({medido["largura"]}×{medido["altura"]}, '
        f'{medido["duracao_s"]:.1f} s, sha256 `{relatorio["sha256"]}`)\n'
        f'- QA básico: {"aprovado" if relatorio["aprovado"] else "REPROVADO"} '
        f'({json.dumps(qa, ensure_ascii=False)}); LUFS {nivel["lufs_integrado"]}, '
        f'pico {nivel["pico_dbtp"]} dBTP\n\n'
        f'## Título\n{titulo}\n\n## Descrição\n{descricao}\n'
        f'## Capítulos\n' + '\n'.join(f'{timestamp(t)} {r}' for t, r in caps) + '\n',
        encoding='utf-8')
    (saida / 'relatorio.json').write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=2), encoding='utf-8')
    return relatorio


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--episodio', action='append', required=True,
                   help='id_do_roteiro=/caminho/do.mp4 (repetir, na ordem do compilado)')
    p.add_argument('--saida', required=True)
    p.add_argument('--numero', type=int, default=1)
    a = p.parse_args(argv)
    episodios = []
    for item in a.episodio:
        if '=' not in item:
            p.error(f'--episodio espera id=/caminho.mp4, veio: {item}')
        id_, mp4 = item.split('=', 1)
        episodios.append((id_, Path(mp4).expanduser()))
    rel = montar(episodios, Path(a.saida).expanduser(), a.numero)
    print(json.dumps(rel, ensure_ascii=False, indent=2))
    return 0 if rel['aprovado'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
