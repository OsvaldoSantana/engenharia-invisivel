"""Publicação automática: escolhe o próximo da fila, reserva, envia agendado e registra o recibo.

    python -m ei.producao.publicacao planejar            # escreve id=... em GITHUB_OUTPUT (vazio = nada a fazer)
    python -m ei.producao.publicacao conferir            # dry-run: lê o canal e o Analytics, não grava nem envia
    python -m ei.producao.publicacao reservar ID         # grava a intenção antes do envio
    python -m ei.producao.publicacao enviar ID --saida saida

Registro: dados/publicacoes.json. A reserva entra na main antes do envio. Se o envio cair no meio, o resultado é
incerto: o vídeo não é reenviado até ser achado no canal pela etiqueta (tag) com o ID do roteiro.
"""
import argparse
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import youtube
from .roteiro import carregar

RAIZ = Path(__file__).resolve().parents[3]
CONFIG = RAIZ / 'config' / 'canal.json'
REGISTRO = RAIZ / 'dados' / 'publicacoes.json'
FICHAS = RAIZ / 'dados' / 'fichas'
FOLGA = timedelta(hours=1)


def ler(p, padrao=None):
    return json.loads(Path(p).read_text(encoding='utf-8')) if Path(p).exists() else padrao


def gravar(p, d):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')


def iso(dt):
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def conciliar(reg, videos):
    """Põe no registro o que o canal já tem. Devolve os IDs cujo envio segue incerto."""
    for v in videos:
        for tag in v['snippet'].get('tags') or []:
            if tag.startswith('ei-') and v['status'].get('uploadStatus') not in ('rejected', 'failed', 'deleted'):
                e = reg['videos'].setdefault(tag, {})
                e.update(estado='enviado', video_id=v['id'])
                if v['status'].get('privacyStatus') == 'public':
                    e.setdefault('publico_em', v['snippet']['publishedAt'])
                e['publicar_em'] = v['status'].get('publishAt') or e.get('publicar_em') or v['snippet']['publishedAt']
    return sorted(k for k, e in reg['videos'].items() if e['estado'] == 'enviando')


def proxima_vaga(reg, agora, hora_utc, por_dia=1):
    ocupadas = [e['publicar_em'][:10] for e in reg['videos'].values() if e.get('publicar_em')]
    dia = agora.astimezone(timezone.utc).replace(hour=hora_utc, minute=0, second=0, microsecond=0)
    while dia < agora + FOLGA or ocupadas.count(dia.strftime('%Y-%m-%d')) >= por_dia:
        dia += timedelta(days=1)
    return dia


def versao_do_roteiro(i):
    return hashlib.sha256((RAIZ / 'roteiros' / f'{i}.json').read_bytes()).hexdigest()[:16]


def situacao(e, agora):
    """Agendado não é publicado: só vira PUBLICADO quando o canal confirma que o vídeo está público."""
    if e.get('publico_em'):
        return 'PUBLICADO'
    if e['estado'] == 'enviando':
        return 'INCERTO'
    return 'AGENDADO' if datetime.fromisoformat(e['publicar_em'].replace('Z', '+00:00')) > agora else 'A_CONFERIR'


def escolher(reg, fila, agora, hora_utc, por_dia=1):
    """Próximo da fila, ou None. Envia no máximo um dia à frente, para o aprendizado ainda poder mudar a fila."""
    if proxima_vaga(reg, agora, hora_utc, por_dia) > agora + timedelta(hours=36):
        return None
    return next((i for i in fila if i not in reg['videos']), None)


def corpo_do_video(roteiro, creditos, publicar_em):
    desc = roteiro['descricao'].strip()
    if creditos:
        desc += '\n\nCréditos das fotos:\n' + '\n'.join(creditos)
    desc += '\n\nAnimação feita em código, com narração por voz sintética.'
    if len(roteiro['titulo']) > 100:
        raise ValueError('título com mais de 100 caracteres')
    return {'snippet': {'title': roteiro['titulo'], 'description': desc[:4900],
                        'tags': [roteiro['id'], *(roteiro.get('tags') or [])], 'categoryId': '27',
                        'defaultLanguage': 'pt-BR', 'defaultAudioLanguage': 'pt-BR'},
            # Desenho animado não é conteúdo sintético realista; as fotos entram sem alteração do fato.
            'status': {'privacyStatus': 'private', 'publishAt': iso(publicar_em), 'selfDeclaredMadeForKids': False,
                       'containsSyntheticMedia': False, 'embeddable': True, 'license': 'youtube'}}


def _saida(chave, valor):
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
            f.write(f'{chave}={valor}\n')
    print(f'{chave}={valor}')


def candidatos(cfg, reg):
    """O que falta da fila e, disso, o que está liberado (com aprovação por versão, só a versão aprovada)."""
    pub = cfg['publicacao']; faltam = [i for i in cfg['fila'] if i not in reg['videos']]
    if not pub.get('exige_aprovacao_da_versao'):
        return faltam, faltam
    ok = pub.get('versoes_aprovadas') or {}
    return faltam, [i for i in faltam if ok.get(i) == versao_do_roteiro(i)]


def conferir(cfg, reg, agora, get=youtube.get):
    """Dry-run: só leitura. Exige o ID fixado do canal e não imprime métricas, porque o log do repositório é público."""
    if not reg.get('canal_id'):
        raise SystemExit('registro sem canal_id; nada conferido')
    tk = youtube.token(); canal = youtube.conferir_canal(tk, cfg['nome'], reg['canal_id'], get=get)
    print(f"canal: {canal['id']} conferido")
    videos = youtube.videos_do_canal(tk, canal, [e.get('video_id') for e in reg['videos'].values()], get=get)
    print(f'leitura dos vídeos: ok ({len(videos)})')
    copia = json.loads(json.dumps(reg)); conciliar(copia, videos)
    vistos = {v['id']: v['status'] for v in videos}
    for i, e in sorted(copia['videos'].items()):
        st = vistos.get(e.get('video_id'))
        print(f"{i}: {situacao(e, agora)}, " + (f"no canal como {st.get('privacyStatus')}, agenda {st.get('publishAt')}" if st else 'não achado no canal'))
    dia = str(agora.date())
    get(youtube.ANALYTICS, {'ids': 'channel==MINE', 'startDate': dia, 'endDate': dia, 'metrics': 'views'}, tk)
    print('leitura do Analytics: ok')
    pub = cfg['publicacao']; faltam, fila = candidatos(cfg, copia)
    alvo = escolher(copia, fila, agora, pub['hora_utc'], pub['por_dia'])
    print(f'::notice::DRY-RUN, nada gravado nem enviado. Na fila: {len(faltam)}; liberados: {len(fila)}. Agora iria: {alvo or "nada"}.')


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument('acao', choices=['planejar', 'conferir', 'reservar', 'enviar'])
    p.add_argument('id', nargs='?'); p.add_argument('--saida', default='saida')
    a = p.parse_args(argv)
    cfg = ler(CONFIG); reg = ler(REGISTRO, {'canal_id': None, 'videos': {}}); pub = cfg['publicacao']
    agora = datetime.now(timezone.utc)
    if a.acao == 'planejar':
        for i, e in sorted(reg['videos'].items()):
            print(f'{i}: {situacao(e, agora)} ({e.get("publicar_em")})')
        if not youtube.configurado():
            _saida('id', ''); _saida('estado', 'BLOQUEADO')
            print('::error title=Publicação bloqueada::Falta a autorização do YouTube (segredos YT_*). Nada foi publicado.')
            raise SystemExit(2)
        if not (pub['ligada'] and pub.get('aprovacao')):
            print('::warning::Publicação desligada em config/canal.json.')
            _saida('estado', 'DESLIGADO'); return _saida('id', '')
        tk = youtube.token(); canal = youtube.conferir_canal(tk, cfg['nome'], reg['canal_id'])
        reg['canal_id'] = canal['id']
        incertos = conciliar(reg, youtube.videos_do_canal(tk, canal, [e.get('video_id') for e in reg['videos'].values()]))
        for i in incertos:
            print(f'::warning::{i}: envio anterior incerto e vídeo não achado no canal; não será reenviado sem conferência.')
        gravar(REGISTRO, reg)
        faltam, fila = candidatos(cfg, reg)
        alvo = escolher(reg, fila, agora, pub['hora_utc'], pub['por_dia'])
        estado = ('PLANEJADO' if alvo else 'FILA_VAZIA' if not faltam else 'AGUARDA_APROVACAO' if not fila else 'EM_DIA')
        nivel = 'notice' if estado in ('PLANEJADO', 'EM_DIA') else 'warning'
        print(f'::{nivel}::{estado}. Na fila: {len(faltam)}. Agora: {alvo or "nada a enviar"}.')
        _saida('estado', estado)
        return _saida('id', alvo or '')
    if a.acao == 'conferir':
        if not youtube.configurado():
            print('::error title=Conferência bloqueada::Faltam os segredos YT_*. Nada foi lido.')
            raise SystemExit(2)
        return conferir(cfg, reg, agora)
    if a.acao == 'reservar':
        if a.id in reg['videos']:
            raise SystemExit(f'{a.id} já está no registro')
        reg['videos'][a.id] = {'estado': 'enviando', 'reservado_em': iso(agora),
                               'publicar_em': iso(proxima_vaga(reg, agora, pub['hora_utc'], pub['por_dia']))}
        return gravar(REGISTRO, reg)
    e = reg['videos'].get(a.id) or {}
    if e.get('estado') != 'enviando' or e.get('tentado'):
        raise SystemExit(f'{a.id}: sem reserva nova; nada enviado')
    pasta = Path(a.saida) / a.id; rel = ler(pasta / 'relatorio.json'); mp4 = pasta / f'{a.id}.mp4'
    if not rel or rel['id'] != a.id or not rel['aprovado'] or rel['rascunho']:
        raise SystemExit(f'{a.id}: QA não aprovado; nada enviado')
    roteiro = carregar(RAIZ / 'roteiros' / f'{a.id}.json')
    quando = datetime.fromisoformat(e['publicar_em'].replace('Z', '+00:00'))
    try:
        corpo = corpo_do_video(roteiro, rel.get('creditos_fotos'), quando)
        tk = youtube.token(); youtube.conferir_canal(tk, cfg['nome'], reg['canal_id'])
        vid = youtube.enviar_video(tk, mp4, corpo)
    except (youtube.EnvioRecusado, youtube.CanalErrado, ValueError):
        del reg['videos'][a.id]; gravar(REGISTRO, reg)   # certeza de que nada subiu: libera a reserva
        raise
    except Exception:
        e['tentado'] = True; gravar(REGISTRO, reg)
        raise
    e.update(estado='enviado', video_id=vid, sha256=hashlib.sha256(mp4.read_bytes()).hexdigest())
    gravar(REGISTRO, reg)
    gravar(FICHAS / f'{a.id}.json', {'id': a.id, 'video_id': vid, 'formula': roteiro['formula'], 'titulo': roteiro['titulo'],
                                     'trilha': roteiro.get('trilha', 'animada'), 'duracao_s': rel['duracao_s'],
                                     'segundos_de_render': rel['segundos_de_render'], 'linha_do_tempo': rel['linha_do_tempo']})
    print(f'::notice::{a.id} agendado para {e["publicar_em"]}: https://youtu.be/{vid}')


if __name__ == '__main__':
    main()
