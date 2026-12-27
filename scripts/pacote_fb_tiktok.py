"""Pacote Facebook/TikTok por episódio (Fase 3, item 3.3): gerador automático.

Uso:
    python scripts/pacote_fb_tiktok.py \
        --episodio ei-003-ciclovia-tim-maia=/caminho/ei-003.mp4 \
        --episodio ei-014-elefante-ou-salto-fino=/caminho/ei-014.mp4 \
        --saida ~/workspace/engenharia-invisivel-post/pacotes

Para cada episódio, monta <saida>/<id>/ com:
  - <id>.mp4          cópia do MP4 pronto (mesmo arquivo do Instagram/YouTube)
  - capa.jpg          quadro de 1,5 s (gancho), para capa do Reel/TikTok
  - legenda_facebook.txt   título + descrição do roteiro + declaração + hashtags
  - legenda_tiktok.txt     título + 1ª frase da descrição + declaração curta + hashtags
  - pacote.json       manifesto: hashes, declaração de IA por plataforma
                      (de dados/publicacoes.json), campos de registro D+1/D+7
                      vazios para preencher depois da postagem manual
  - metadados.md      resumo legível + checklist de 1 minuto
  - (com reciprocidade, Carisma item 6) comentario_fixado.txt,
    stories_enquete.txt e reciprocidade.json: textos prontos p/ fixar/
    enquete e registro de origem/consentimento do episódio-resposta.
    Roteiro sem o campo gera pacote idêntico ao de antes.

O gerador NÃO posta: Facebook depende do consentimento profissional da Página
e o TikTok não tem rota pública automática própria (auditoria da Content
Posting API pode recusar app de uso pessoal — pesquisa de 27/dez/2026, seção
5). O passo manual está em docs/FASE3_FACEBOOK_TIKTOK.md. Fora de
src/ei/producao/ de propósito: pacote é ato de postagem, não muda o hash de
estoque nem invalida MP4 aprovado.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

DECLARACAO = ('Animação feita em código, com voz sintética. Engenharia do dia a dia, '
              'sem fórmula decorada: só a conta e o desenho.')
DECLARACAO_CURTA = 'Animação em código, voz sintética.'
BASE_HASHTAGS = ['#engenharia', '#curiosidades', '#engenhariainvisivel']


def _slug_hashtag(tag):
    sem_acento = ''.join(c for c in unicodedata.normalize('NFKD', tag)
                         if not unicodedata.combining(c))
    limpo = re.sub(r'[^a-z0-9]', '', sem_acento.lower())
    return f'#{limpo}' if limpo else None


def hashtags(roteiro, maximo=5):
    """Até 5 hashtags: base do canal + tags do roteiro normalizadas, sem repetir.

    O teto de 5 segue o comportamento do app do Instagram desde dez/2025
    (pesquisa 27/dez/2026, seção 5); Facebook/TikTok aceitam mais, mas o mesmo
    bloco serve às três superfícies sem edição manual.
    """
    out = list(BASE_HASHTAGS)
    for tag in roteiro.get('tags', []):
        h = _slug_hashtag(tag)
        if h and h not in out:
            out.append(h)
    return out[:maximo]


def primeira_frase(texto):
    m = re.match(r'\s*(.+?[.!?])(\s|$)', texto.strip(), re.S)
    return (m.group(1) if m else texto.strip()).strip()


def _reciprocidade(roteiro):
    # Import tardio: pacote de legado não depende do módulo novo.
    if not roteiro.get('reciprocidade'):
        return None
    from ei.producao import reciprocidade
    return reciprocidade.textos(roteiro)


def legenda_facebook(roteiro):
    partes = [roteiro['titulo'].strip(), roteiro['descricao'].strip()]
    rec = _reciprocidade(roteiro)
    if rec:
        if rec.get('credito'):
            partes.append(rec['credito'])
        if rec.get('legenda_pauta'):
            partes.append(rec['legenda_pauta'])
    partes += [DECLARACAO, ' '.join(hashtags(roteiro))]
    return '\n\n'.join(partes) + '\n'


def legenda_tiktok(roteiro):
    partes = [roteiro['titulo'].strip(),
              primeira_frase(roteiro['descricao'])]
    rec = _reciprocidade(roteiro)
    if rec and rec.get('fechamento'):
        partes.append(rec['fechamento'])
    partes += [DECLARACAO_CURTA, ' '.join(hashtags(roteiro))]
    return '\n\n'.join(partes) + '\n'


def declaracao_ia():
    dados = json.loads((RAIZ / 'dados' / 'publicacoes.json').read_text(encoding='utf-8'))
    decl = dados.get('declaracao_ia', {})
    return {plat: decl.get(plat, {}) for plat in ('facebook', 'tiktok')}


def sha256(arquivo):
    h = hashlib.sha256()
    with open(arquivo, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def _ler_roteiro(id_):
    for pasta in ('roteiros', 'roteiros/demo', 'roteiros/variantes'):
        arq = RAIZ / pasta / f'{id_}.json'
        if arq.exists():
            return json.loads(arq.read_text(encoding='utf-8'))
    raise FileNotFoundError(f'roteiro {id_} não encontrado em roteiros/, '
                            'roteiros/demo/ nem roteiros/variantes/')


def gerar_pacote(id_, mp4, saida):
    roteiro = _ler_roteiro(id_)
    mp4 = Path(mp4)
    if not mp4.exists():
        raise FileNotFoundError(f'MP4 do episódio {id_} não encontrado: {mp4}')
    pasta = Path(saida) / id_
    pasta.mkdir(parents=True, exist_ok=True)

    destino_mp4 = pasta / f'{id_}.mp4'
    if mp4.resolve() != destino_mp4.resolve():
        shutil.copyfile(mp4, destino_mp4)
    capa = pasta / 'capa.jpg'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '1.5', '-i', str(destino_mp4),
                    '-frames:v', '1', '-q:v', '3', str(capa)], check=True)
    (pasta / 'legenda_facebook.txt').write_text(legenda_facebook(roteiro), encoding='utf-8')
    (pasta / 'legenda_tiktok.txt').write_text(legenda_tiktok(roteiro), encoding='utf-8')

    rec = _reciprocidade(roteiro)
    if rec:
        if rec.get('comentario_fixado'):
            (pasta / 'comentario_fixado.txt').write_text(
                rec['comentario_fixado'] + '\n', encoding='utf-8')
        if rec.get('stories_enquete'):
            (pasta / 'stories_enquete.txt').write_text(
                rec['stories_enquete']['texto'] + '\n', encoding='utf-8')
        (pasta / 'reciprocidade.json').write_text(
            json.dumps(rec, ensure_ascii=False, indent=2), encoding='utf-8')

    decl = declaracao_ia()
    pacote = {
        'id': id_,
        'titulo': roteiro['titulo'],
        'mp4': destino_mp4.name,
        'mp4_sha256': sha256(destino_mp4),
        'capa': capa.name,
        'hashtags': hashtags(roteiro),
        'declaracao_ia': decl,
        'registro': {
            'facebook': {'publicado_em': None, 'url': None, 'views_d1': None, 'views_d7': None},
            'tiktok': {'publicado_em': None, 'url': None, 'views_d1': None, 'views_d7': None},
        },
        **({'reciprocidade': rec} if rec else {}),
        'nota': 'Pacote gerado localmente; nada foi publicado. Postagem manual conforme '
                'docs/FASE3_FACEBOOK_TIKTOK.md; depois registrar URL e views D+1/D+7 em '
                'dados/publicacoes.json (plataformas.<id>.facebook/tiktok).',
    }
    (pasta / 'pacote.json').write_text(
        json.dumps(pacote, ensure_ascii=False, indent=2), encoding='utf-8')
    (pasta / 'metadados.md').write_text(
        f'# Pacote FB/TikTok — {id_} (não publicado)\n\n'
        f'- Título: {roteiro["titulo"]}\n'
        f'- MP4: `{destino_mp4.name}` (sha256 `{pacote["mp4_sha256"]}`)\n'
        f'- Capa: `capa.jpg` (quadro de 1,5 s)\n'
        f'- Declaração de IA: Facebook — {decl["facebook"].get("campo", "?")} '
        f'(declarar: {decl["facebook"].get("declarar")}); '
        f'TikTok — {decl["tiktok"].get("campo", "?")} '
        f'(declarar: {decl["tiktok"].get("declarar")})\n\n'
        f'## Legenda Facebook\n{legenda_facebook(roteiro)}\n'
        f'## Legenda TikTok\n{legenda_tiktok(roteiro)}\n'
        + (('## Reciprocidade (manual, nada postado)\n'
            + (f"- Comentário fixado: `comentario_fixado.txt`\n"
               if rec.get('comentario_fixado') else '')
            + (f"- Enquete de Stories: `stories_enquete.txt`\n"
               if rec.get('stories_enquete') else '')
            + (f"- Crédito: {rec['credito']}\n" if rec.get('credito') else '')
            + '\n'.join(f'- Moderação: {item}'
                         for item in rec['checklist_moderacao']) + '\n\n')
           if rec else '')
        + '## Checklist de 1 minuto\n'
        'Ver docs/FASE3_FACEBOOK_TIKTOK.md (consentimento FB, upload TikTok, registro D+1/D+7).\n',
        encoding='utf-8')
    return pacote


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--episodio', action='append', required=True,
                   help='id_do_roteiro=/caminho/do.mp4 (repetir)')
    p.add_argument('--saida', required=True)
    a = p.parse_args(argv)
    for item in a.episodio:
        if '=' not in item:
            p.error(f'--episodio espera id=/caminho.mp4, veio: {item}')
        id_, mp4 = item.split('=', 1)
        pacote = gerar_pacote(id_, Path(mp4).expanduser(), Path(a.saida).expanduser())
        print(f"{pacote['id']}: pacote em {Path(a.saida).expanduser() / id_} "
              f"(mp4 sha256 {pacote['mp4_sha256'][:12]}…, hashtags {' '.join(pacote['hashtags'])})")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
