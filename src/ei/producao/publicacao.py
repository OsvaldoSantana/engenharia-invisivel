"""Publicação automática: escolhe o próximo da fila, reserva, envia agendado e registra o recibo.

    python -m ei.producao.publicacao planejar            # escreve id=... em GITHUB_OUTPUT (vazio = nada a fazer)
    python -m ei.producao.publicacao conferir            # dry-run: lê o canal e o Analytics, não grava nem envia
    python -m ei.producao.publicacao reservar ID --saida saida   # confere o MP4 homologado e grava a intenção
    python -m ei.producao.publicacao enviar ID --saida saida     # relê a main e só envia se nada mudou

O vídeo enviado é o MP4 do estoque que o QA independente homologou, conferido por hash: nada é renderizado aqui.
Registro: dados/publicacoes.json. A reserva entra na main antes do envio e só vale para a execução que a fez. Na hora
de enviar, a main é relida: publicação desligada, homologação revogada ou roteiro alterado cancelam o envio.
Se o envio cair no meio, o resultado é incerto: o vídeo não é reenviado até ser achado no canal pela etiqueta.
"""
import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import homologacao, youtube
from .roteiro import carregar

RAIZ = Path(__file__).resolve().parents[3]
CONFIG = RAIZ / 'config' / 'canal.json'
REGISTRO = RAIZ / 'dados' / 'publicacoes.json'
FICHAS = RAIZ / 'dados' / 'fichas'
MANIFESTO = RAIZ / 'dados' / 'estoque.json'
HOMOLOGACOES = RAIZ / 'dados' / 'homologacoes.json'
FOLGA = timedelta(hours=1)
MARGEM_ENVIO = timedelta(minutes=15)      # com a hora vencida, o YouTube publicaria na hora


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else Path(b).read_bytes()).hexdigest()


def execucao():
    """Identifica esta tentativa. Reserva de outra execução, ou de outra tentativa da mesma, não serve."""
    return f"{os.environ.get('GITHUB_RUN_ID', 'local')}-{os.environ.get('GITHUB_RUN_ATTEMPT', '1')}"


def buscar_main():
    subprocess.run(['git', 'fetch', '-q', 'origin', '+main:refs/remotes/origin/main'], cwd=RAIZ, check=True, timeout=60)


def da_main(caminho):
    """Conteúdo do arquivo na main do GitHub, não no checkout. Ausente = None."""
    r = subprocess.run(['git', 'show', f'origin/main:{caminho}'], cwd=RAIZ, capture_output=True, timeout=30)
    return r.stdout if r.returncode == 0 else None


def ler(p, padrao=None):
    return json.loads(Path(p).read_text(encoding='utf-8')) if Path(p).exists() else padrao


def gravar(p, d):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')


class ReciboDivergente(RuntimeError):
    """O canal e o registro se contradizem."""


class Recusado(RuntimeError):
    """Conferência final reprovada antes de qualquer byte sair: não há vídeo no canal."""


def iso(dt):
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _normal(x):
    return youtube._norm(x)


def conciliar(reg, videos, titulos=None):
    """Põe no registro o que o canal já tem. Devolve os IDs cujo envio segue incerto.

    Recibo manual (sem a etiqueta) só é confirmado se o título do vídeo for o do roteiro. Etiqueta de outro episódio
    no vídeo do recibo é erro: para tudo."""
    titulos = titulos or {}; dono = {e['video_id']: i for i, e in reg['videos'].items() if e.get('video_id')}
    for v in videos:
        tags = [x for x in v['snippet'].get('tags') or [] if x.startswith('ei-')]
        quem = dono.get(v['id'])
        if len(set(tags)) > 1 or (quem and tags and tags[0] != quem):
            raise ReciboDivergente(f'{quem or tags[0]}: a etiqueta do vídeo no canal não bate com o registro; nada foi enviado')
        i = tags[0] if tags else quem if quem and _normal(v['snippet'].get('title')) == _normal(titulos.get(quem) or '?') else None
        if not i or v['status'].get('uploadStatus') in ('rejected', 'failed', 'deleted'):
            continue
        e = reg['videos'].setdefault(i, {})
        if e.get('video_id') not in (None, v['id']):
            raise ReciboDivergente(f'{i}: há dois vídeos no canal com esta etiqueta; nada foi enviado')
        e.update(estado='enviado', video_id=v['id'])
        if v['status'].get('privacyStatus') == 'public':
            e.setdefault('publico_em', v['snippet']['publishedAt'])
        e['publicar_em'] = v['status'].get('publishAt') or e.get('publicar_em') or v['snippet']['publishedAt']
    return sorted(k for k, e in reg['videos'].items() if e['estado'] == 'enviando')


def titulos_do_registro(reg):
    ps = {i: RAIZ / 'roteiros' / f'{i}.json' for i in reg['videos']}
    return {i: ler(p)['titulo'] for i, p in ps.items() if p.exists()}


def proxima_vaga(reg, agora, hora_utc, por_dia=1):
    ocupadas = [e['publicar_em'][:10] for e in reg['videos'].values() if e.get('publicar_em')]
    dia = agora.astimezone(timezone.utc).replace(hour=hora_utc, minute=0, second=0, microsecond=0)
    while dia < agora + FOLGA or ocupadas.count(dia.strftime('%Y-%m-%d')) >= por_dia:
        dia += timedelta(days=1)
    return dia


def situacao(e, agora):
    """Agendado não é publicado: só vira PUBLICADO quando o canal confirma que o vídeo está público."""
    if e.get('publico_em'):
        return 'PUBLICADO'
    if e['estado'] == 'enviando':
        return 'INCERTO'
    if not e.get('publicar_em'):
        return 'A_CONFERIR'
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


def candidatos(cfg, reg, homologacoes, manifesto):
    """O que falta da fila e, disso, o que o QA independente homologou."""
    faltam = [i for i in cfg['fila'] if i not in reg['videos']]; revisores = cfg['publicacao']['revisores_independentes']
    return faltam, [i for i in faltam if not homologacao.motivos(homologacoes.get(i), manifesto.get(i), revisores)]


def conferir_pacote(i, saida, homologacoes, manifesto, revisores):
    """MP4, relatório e roteiro em disco são exatamente os homologados. Devolve (roteiro, relatório, mp4)."""
    pasta = Path(saida) / i; mp4 = pasta / f'{i}.mp4'; rel = pasta / 'relatorio.json'; rot = RAIZ / 'roteiros' / f'{i}.json'
    h = homologacoes.get(i); erros = homologacao.motivos(h, manifesto.get(i), revisores)
    if not erros:
        erros = [f'{k} em disco diferente do homologado' for k, p in (('sha256', mp4), ('relatorio_sha256', rel), ('roteiro_sha256', rot))
                 if not p.exists() or sha(p) != h[k]]
    if erros:
        raise Recusado(f'{i}: ' + '; '.join(erros))
    r = ler(rel)
    if r.get('id') != i or r.get('aprovado') is not True or r.get('rascunho') is not False:
        raise Recusado(f'{i}: relatório de outro vídeo, reprovado ou rascunho')
    return carregar(rot), r, mp4


def conferir_na_main(i, reserva, canal_id):
    """Última leitura antes do envio, direto da main do GitHub. Qualquer mudança desde a reserva cancela."""
    buscar_main()

    def j(p):
        b = da_main(p)
        return json.loads(b) if b else {}
    cfg = j('config/canal.json'); pub = cfg.get('publicacao') or {}; reg = j('dados/publicacoes.json')
    h = j('dados/homologacoes.json').get(i); rot = da_main(f'roteiros/{i}.json') or b''
    erros = homologacao.motivos(h, j('dados/estoque.json').get(i), pub.get('revisores_independentes') or [])
    regras = {
        'publicação desligada na main': pub.get('ligada') is True and bool(pub.get('aprovacao')),
        'saiu da fila na main': i in (cfg.get('fila') or []),
        'canal mudou na main': reg.get('canal_id') == canal_id,
        'reserva não está na main ou é de outra execução': (reg.get('videos') or {}).get(i) == reserva,
        'roteiro mudou na main': sha(rot) == reserva.get('roteiro_sha256'),
        'homologação mudou na main': sha(json.dumps(h, sort_keys=True).encode()) == reserva.get('homologacao_sha256'),
    }
    erros += [k for k, ok in regras.items() if not ok]
    if erros:
        raise Recusado(f'{i}: ' + '; '.join(erros))


def conferir(cfg, reg, agora, homologacoes, manifesto, get=youtube.get):
    """Dry-run: só leitura. Exige o ID fixado do canal e não imprime métricas, porque o log do repositório é público."""
    if not reg.get('canal_id'):
        raise SystemExit('registro sem canal_id; nada conferido')
    tk = youtube.token(); canal = youtube.conferir_canal(tk, cfg['nome'], reg['canal_id'], get=get)
    print(f"canal: {canal['id']} conferido")
    videos = youtube.videos_do_canal(tk, canal, [e.get('video_id') for e in reg['videos'].values()], get=get)
    print(f'leitura dos vídeos: ok ({len(videos)})')
    copia = json.loads(json.dumps(reg)); conciliar(copia, videos, titulos_do_registro(copia))
    vistos = {v['id'] for v in videos}
    for i, e in sorted(copia['videos'].items()):
        print(f"{i}: {situacao(e, agora)}, {'achado no canal' if e.get('video_id') in vistos else 'não achado no canal'}")
    dia = str(agora.date())
    get(youtube.ANALYTICS, {'ids': 'channel==MINE', 'startDate': dia, 'endDate': dia, 'metrics': 'views'}, tk)
    print('leitura do Analytics: ok')
    pub = cfg['publicacao']; faltam, fila = candidatos(cfg, copia, homologacoes, manifesto)
    ligada = pub.get('ligada') is True and bool(pub.get('aprovacao'))
    alvo = escolher(copia, fila, agora, pub['hora_utc'], pub['por_dia']) if ligada else None
    print(f'::notice::DRY-RUN, nada gravado nem enviado. Publicação {"ligada" if ligada else "DESLIGADA"}. Na fila: {len(faltam)}; '
          f'homologados: {len(fila)}. Agora iria: {alvo or "nada"}.')


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument('acao', choices=['planejar', 'conferir', 'reservar', 'enviar'])
    p.add_argument('id', nargs='?'); p.add_argument('--saida', default='saida')
    a = p.parse_args(argv)
    cfg = ler(CONFIG); reg = ler(REGISTRO, {'canal_id': None, 'videos': {}}); pub = cfg['publicacao']
    agora = datetime.now(timezone.utc); homs = ler(HOMOLOGACOES, {}); man = ler(MANIFESTO, {})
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
        incertos = conciliar(reg, youtube.videos_do_canal(tk, canal, [e.get('video_id') for e in reg['videos'].values()]), titulos_do_registro(reg))
        for i in incertos:
            print(f'::warning::{i}: envio anterior incerto e vídeo não achado no canal; não será reenviado sem conferência.')
        gravar(REGISTRO, reg)
        faltam, fila = candidatos(cfg, reg, homs, man)
        alvo = escolher(reg, fila, agora, pub['hora_utc'], pub['por_dia'])
        estado = ('PLANEJADO' if alvo else 'FILA_VAZIA' if not faltam else 'AGUARDA_HOMOLOGACAO' if not fila else 'EM_DIA')
        nivel = 'notice' if estado in ('PLANEJADO', 'EM_DIA') else 'warning'
        print(f'::{nivel}::{estado}. Na fila: {len(faltam)}. Agora: {alvo or "nada a enviar"}.')
        _saida('estado', estado)
        if alvo:
            _saida('execucao', man[alvo]['execucao']); _saida('artefato', man[alvo]['artefato'])
        return _saida('id', alvo or '')
    if a.acao == 'conferir':
        if not youtube.configurado():
            print('::error title=Conferência bloqueada::Faltam os segredos YT_*. Nada foi lido.')
            raise SystemExit(2)
        return conferir(cfg, reg, agora, homs, man)
    if a.acao == 'reservar':
        if a.id in reg['videos']:
            raise SystemExit(f'{a.id} já está no registro')
        conferir_pacote(a.id, a.saida, homs, man, pub['revisores_independentes']); h = homs[a.id]
        reg['videos'][a.id] = {'estado': 'enviando', 'reservado_em': iso(agora), 'execucao': execucao(),
                               'publicar_em': iso(proxima_vaga(reg, agora, pub['hora_utc'], pub['por_dia'])),
                               'sha256': h['sha256'], 'roteiro_sha256': h['roteiro_sha256'],
                               'homologacao_sha256': sha(json.dumps(h, sort_keys=True).encode())}
        return gravar(REGISTRO, reg)
    e = reg['videos'].get(a.id) or {}
    if e.get('estado') != 'enviando' or e.get('tentado') or e.get('execucao') != execucao():
        raise SystemExit(f'{a.id}: sem reserva desta execução; nada enviado')
    quando = datetime.fromisoformat(e['publicar_em'].replace('Z', '+00:00'))
    try:
        roteiro, rel, mp4 = conferir_pacote(a.id, a.saida, homs, man, pub['revisores_independentes'])
        corpo = corpo_do_video(roteiro, rel.get('creditos_fotos'), quando)
        tk = youtube.token(); youtube.conferir_canal(tk, cfg['nome'], reg['canal_id'])
        if quando < datetime.now(timezone.utc) + MARGEM_ENVIO:
            raise Recusado(f'{a.id}: o horário reservado já passou ou está em cima')
        conferir_na_main(a.id, e, reg['canal_id'])
    except Exception:
        del reg['videos'][a.id]; gravar(REGISTRO, reg)   # nada saiu daqui ainda: libera a reserva
        raise
    try:
        vid = youtube.enviar_video(tk, mp4, corpo, sha256=e['sha256'])
    except youtube.EnvioRecusado:
        del reg['videos'][a.id]; gravar(REGISTRO, reg)
        raise
    except Exception:
        e['tentado'] = True; gravar(REGISTRO, reg)
        raise
    e.update(estado='enviado', video_id=vid)
    gravar(REGISTRO, reg)
    gravar(FICHAS / f'{a.id}.json', {'id': a.id, 'video_id': vid, 'formula': roteiro['formula'], 'titulo': roteiro['titulo'],
                                     'trilha': roteiro.get('trilha', 'animada'), 'duracao_s': rel['duracao_s'],
                                     'segundos_de_render': rel['segundos_de_render'], 'linha_do_tempo': rel['linha_do_tempo']})
    print(f'::notice::{a.id} agendado para {e["publicar_em"]}: https://youtu.be/{vid}')


if __name__ == '__main__':
    main()
