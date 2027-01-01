"""Publicação automática: escolhe o próximo da fila, reserva, envia agendado e registra o recibo.

    python -m ei.producao.publicacao planejar            # escreve id=... em GITHUB_OUTPUT (vazio = nada a fazer)
    python -m ei.producao.publicacao conferir            # dry-run: lê o canal e o Analytics, não grava nem envia
    python -m ei.producao.publicacao pode-postar ID --plataforma instagram --arquivo X.mp4   # trava da postagem manual
    python -m ei.producao.publicacao reservar ID --saida saida   # confere o MP4 homologado e grava a intenção
    python -m ei.producao.publicacao enviar ID --saida saida     # relê a main e só envia se nada mudou

O vídeo enviado é o MP4 do estoque que o QA independente homologou, conferido por hash: nada é renderizado aqui.
Registro: dados/publicacoes.json, gravado só por transação na main (registro.py). `videos` é o registro legado
do pipeline do YouTube (reserva/recibo); `plataformas` é o registro multiplataforma por episódio x plataforma
{id, url, publicado_em, origem, mp4_sha256, views_d1, views_d7, observacoes_views}. Post em outra plataforma
não tira o episódio da fila do YouTube, e vice-versa: quem decide repetição é ja_publicado(). Caminho de um envio:

    reserva (vaga e escopo presos por hash) -> reivindicação (um só vencedor, antes do primeiro byte) -> recibo

Sem a reivindicação na main, nenhum byte sai. Depois dela, qualquer queda deixa o vídeo INCERTO: ele não é reenviado
até ser achado no canal pela etiqueta. Reserva sem reivindicação é segura de soltar: nada saiu.
A main é relida depois da reivindicação. O ponto de não retorno é essa última fotografia: o que mudar depois dela não
cancela o envio; o vídeo sobe privado e agendado, e o cancelamento é no YouTube.
"""
import argparse
import hashlib
import json
import os
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import homologacao, registro, youtube
from .roteiro import carregar

RAIZ = Path(__file__).resolve().parents[3]
CONFIG = RAIZ / 'config' / 'canal.json'
REGISTRO = RAIZ / 'dados' / 'publicacoes.json'
FICHAS = RAIZ / 'dados' / 'fichas'
REG = 'dados/publicacoes.json'
MANIFESTO = RAIZ / 'dados' / 'estoque.json'
HOMOLOGACOES = RAIZ / 'dados' / 'homologacoes.json'
FOLGA = timedelta(hours=1)
RESERVA_VELHA = timedelta(hours=2)
MARGEM_ENVIO = timedelta(minutes=15)      # com a hora vencida, o YouTube publicaria na hora
PLATAFORMAS = ('youtube', 'instagram', 'facebook', 'tiktok')
# Declaração de mídia sintética/IA (pesquisa de 27/dez/2026, seção 1.5; espelho em dados/publicacoes.json
# e docs/M4_PUBLICACAO.md). Animação procedural não-realista + TTS genérico (Piper, não imita pessoa real).
# YouTube: animação irrealista é isenta, mas TTS genérico não é endereçado pela política -> decisão
# conservadora de declarar voluntariamente (custo esperado: rótulo na descrição expandida), além da
# divulgação na descrição. Instagram/Facebook: áudio que soa real sem selo perde recomendação -> rotular
# na dúvida. TikTok: provavelmente não obrigatório, mas incentivado e sem custo de distribuição declarado.
# Ratificação do titular pendente; a publicação automática segue desligada em config/canal.json.
DECLARACAO_IA = {'youtube': True, 'instagram': True, 'facebook': True, 'tiktok': True}


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else Path(b).read_bytes()).hexdigest()


def execucao():
    """Identifica esta tentativa. Reserva de outra execução, ou de outra tentativa da mesma, não serve."""
    return f"{os.environ.get('GITHUB_RUN_ID', 'local')}-{os.environ.get('GITHUB_RUN_ATTEMPT', '1')}"


def ler(p, padrao=None):
    return json.loads(Path(p).read_text(encoding='utf-8')) if Path(p).exists() else padrao


def gravar(p, d):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(registro.texto(d), encoding='utf-8')


class ReciboDivergente(RuntimeError):
    """O canal e o registro se contradizem."""


class Recusado(RuntimeError):
    """Conferência final reprovada antes de qualquer byte sair: não há vídeo no canal."""


def iso(dt):
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _normal(x):
    return youtube._norm(x)


def conferir_retidos(reg, videos, canal_id):
    """Vídeo retirado por erro tem que ser VISTO no canal certo, em privado e sem agendamento. Na dúvida, para tudo.

    Ausência na leitura não é prova de nada (a lista do YouTube às vezes omite vídeo). Só deixa de ser exigido com
    'exclusao_comprovada': {'em', 'por', 'evidencia'} gravada por PR; e, se voltar a aparecer, também para."""
    achados = {}
    for v in videos:
        achados.setdefault(v['id'], []).append(v)
    for vid, r in (reg.get('retidos') or {}).items():
        def falha(motivo):
            raise ReciboDivergente(f'{vid}: vídeo retido {motivo}; nada será enviado até conferir no Studio')
        if any(e.get('video_id') == vid for e in reg['videos'].values()):
            falha('voltou a ser o vídeo de um episódio no registro')
        x = r.get('exclusao_comprovada') if isinstance(r, dict) else None; vistos = achados.get(vid, [])
        if x is not None:
            if not isinstance(x, dict) or not homologacao.quando(x.get('em')) or not all(isinstance(x.get(k), str) and x[k].strip() for k in ('por', 'evidencia')):
                falha('com exclusão mal registrada')
            if vistos:
                falha('dado como excluído apareceu no canal')
            continue
        if not vistos:
            falha('não apareceu na leitura do canal')
        for v in vistos:
            if not canal_id or (v.get('snippet') or {}).get('channelId') != canal_id:
                falha('não é deste canal, ou o canal não foi conferido')
            s = v.get('status') or {}
            if s.get('privacyStatus') != 'private' or s.get('publishAt'):
                falha('está público, não listado ou agendado')


def conciliar(reg, videos, titulos=None, canal_id=None):
    """Põe no registro o que o canal já tem. Devolve os IDs cujo envio segue incerto.

    Recibo manual (sem a etiqueta) só é confirmado se o título do vídeo for o do roteiro. Etiqueta de outro episódio
    no vídeo do recibo é erro: para tudo."""
    conferir_retidos(reg, videos, canal_id); titulos = titulos or {}; dono = {e['video_id']: i for i, e in reg['videos'].items() if e.get('video_id')}
    for v in videos:
        if v['id'] in (reg.get('retidos') or {}):      # já conferido acima; não conta como o vídeo do episódio
            continue
        if canal_id and v['snippet'].get('channelId') != canal_id:
            raise ReciboDivergente('o registro aponta para um vídeo que não é deste canal; nada foi enviado')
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
        e.update(estado='enviado', video_id=v['id'], publico_agora=v['status'].get('privacyStatus') == 'public')
        if v['status'].get('privacyStatus') == 'public':
            e.setdefault('publico_em', v['snippet']['publishedAt'])
        e['publicar_em'] = v['status'].get('publishAt') or e.get('publicar_em') or v['snippet']['publishedAt']
    return sorted(k for k, e in reg['videos'].items() if e['estado'] == 'enviando')


def titulos_do_registro(reg):
    ps = {i: RAIZ / 'roteiros' / f'{i}.json' for i in reg['videos']}
    return {i: ler(p)['titulo'] for i, p in ps.items() if p.exists()}


def proxima_vaga(reg, agora, hora_utc, por_dia=None):
    # por_dia=None: sem limite diário (cadência do titular, 27/dez/2026: próximo a cada 1.000 Views
    # do anterior ou 24h após ele, o que vier primeiro). Número positivo volta a ser teto, se um dia houver.
    ocupadas = [e['publicar_em'][:10] for e in reg['videos'].values() if e.get('publicar_em')]
    dia = agora.astimezone(timezone.utc).replace(hour=hora_utc, minute=0, second=0, microsecond=0)
    while dia < agora + FOLGA or (por_dia and ocupadas.count(dia.strftime('%Y-%m-%d')) >= por_dia):
        dia += timedelta(days=1)
    return dia


def situacao(e, agora):
    """Agendado não é publicado: só vira PUBLICADO quando o canal confirma que o vídeo está público."""
    if e.get('publico_em'):
        return 'PUBLICADO' if e.get('publico_agora', True) else 'SAIU_DO_AR'
    if e['estado'] == 'enviando':
        return 'INCERTO'
    if e['estado'] == 'aguarda_substituto':
        return 'AGUARDA_SUBSTITUTO'
    if not e.get('publicar_em'):
        return 'A_CONFERIR'
    return 'AGENDADO' if datetime.fromisoformat(e['publicar_em'].replace('Z', '+00:00')) > agora else 'A_CONFERIR'


def ja_publicado(reg, episodio, plataforma):
    """Já saiu (ou está em envio incerto) nesta plataforma? É a trava contra repetição multiplataforma.

    Consulta `plataformas` e, para o YouTube, também o legado `videos`: reserva em envio ('enviando')
    conta como publicado para este fim, porque reenviar é exatamente o risco. Outra plataforma não conta."""
    if plataforma not in PLATAFORMAS:
        raise ValueError(f'plataforma desconhecida: {plataforma}')
    e = ((reg.get('plataformas') or {}).get(episodio) or {}).get(plataforma)
    if isinstance(e, dict) and (e.get('id') or e.get('url')):
        return True
    if plataforma == 'youtube':
        v = (reg.get('videos') or {}).get(episodio) or {}
        return bool(v.get('video_id')) or v.get('estado') in ('enviado', 'enviando')
    return False


def livre(reg, episodio):
    """Ainda pode entrar na fila do YouTube: sem reserva no pipeline e sem envio manual registrado em `plataformas`."""
    return episodio not in reg['videos'] and not ja_publicado(reg, episodio, 'youtube')


def motivos_para_nao_postar(reg, homs, revisores, episodio, plataforma, sha_mp4, ler_parecer, agora=None):
    """Trava da postagem manual (Instagram, Facebook, TikTok): vazio = pode postar este arquivo nesta plataforma.

    O MP4 pode ter sido renderizado fora do Actions; o que importa é ser, byte a byte, o que o parecer aprovou."""
    erros = [f'já consta publicado em {plataforma}'] if ja_publicado(reg, episodio, plataforma) else []
    h = homs.get(episodio); erros += homologacao.motivos_parecer(h, revisores, ler_parecer, agora)
    if isinstance(h, dict) and h.get('sha256') != sha_mp4:
        erros.append('o arquivo não é o MP4 homologado (hash diferente)')
    return erros


def registrar_plataforma(reg, episodio, plataforma, dados):
    """Grava no registro (em memória) a publicação de um episódio numa plataforma. Recusa duplicar.

    Só fato datado entra: views_d1/views_d7 ficam None até haver observação na janela; observação fora
    da janela vai em observacoes_views com data e fonte, sem virar D+1/D+7 por aproximação."""
    if ja_publicado(reg, episodio, plataforma):
        raise ReciboDivergente(f'{episodio} já consta publicado em {plataforma}; nada registrado de novo')
    faltam = [k for k in ('id', 'url', 'publicado_em', 'origem') if not dados.get(k)]
    if faltam:
        raise ValueError(f'{episodio}/{plataforma}: faltam {", ".join(faltam)}')
    entrada = {'mp4_sha256': None, 'views_d1': None, 'views_d7': None, 'observacoes_views': [], **dados}
    reg.setdefault('plataformas', {}).setdefault(episodio, {})[plataforma] = entrada
    return entrada


def escolher(reg, fila, agora, hora_utc, por_dia=None):
    """Próximo da fila, ou None. Envia no máximo um dia à frente, para o aprendizado ainda poder mudar a fila."""
    if proxima_vaga(reg, agora, hora_utc, por_dia) > agora + timedelta(hours=36):
        return None
    return next((i for i in fila if livre(reg, i)), None)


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
            # Declaração conservadora (ver DECLARACAO_IA): animação irrealista é isenta, TTS genérico
            # não é endereçado pela política; declarar custa no máximo o rótulo na descrição expandida.
            'status': {'privacyStatus': 'private', 'publishAt': iso(publicar_em), 'selfDeclaredMadeForKids': False,
                       'containsSyntheticMedia': DECLARACAO_IA['youtube'], 'embeddable': True, 'license': 'youtube'}}


def _saida(chave, valor):
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
            f.write(f'{chave}={valor}\n')
    print(f'{chave}={valor}')


def do_disco(caminho):
    p = RAIZ / caminho
    return p.read_bytes() if p.exists() else None


def candidatos(cfg, reg, homologacoes, manifesto, ler_parecer=do_disco):
    """O que falta da fila e, disso, o que o QA independente homologou."""
    faltam = [i for i in cfg['fila'] if livre(reg, i)]; revisores = cfg['publicacao']['revisores_independentes']
    return faltam, [i for i in faltam if not homologacao.motivos(homologacoes.get(i), manifesto.get(i), revisores, ler_parecer)]


def ligada(pub):
    """'bloqueio' com qualquer texto vale mais que 'ligada': ligar exige tirar o bloqueio também."""
    return pub.get('ligada') is True and not pub.get('bloqueio') and isinstance(pub.get('aprovacao'), str) and bool(pub['aprovacao'].strip())


def _h(x):
    return sha(json.dumps(x, sort_keys=True, ensure_ascii=False).encode())


def liberado(m, i):
    """Confere na main tudo o que autoriza este envio. Devolve (config, registro, hashes do escopo) ou recusa."""
    cfg = m.json('config/canal.json'); pub = cfg.get('publicacao') or {}; reg = m.json('dados/publicacoes.json')
    h = m.json('dados/homologacoes.json').get(i); man = m.json('dados/estoque.json').get(i); rot = m.bytes(f'roteiros/{i}.json') or b''
    erros = homologacao.motivos(h, man, pub.get('revisores_independentes') or [], m.bytes)
    regras = {'publicação desligada na main': ligada(pub), 'fora da fila na main': i in (cfg.get('fila') or []),
              'há divergência aberta entre registro e canal': not reg.get('divergencias'),
              'registro sem canal': bool(reg.get('canal_id')), 'roteiro diferente do homologado': bool(h) and sha(rot) == h.get('roteiro_sha256')}
    erros += [k for k, ok in regras.items() if not ok]
    if erros:
        raise Recusado(f'{i}: ' + '; '.join(erros))
    escopo = {'nome': cfg.get('nome'), 'canal_id': reg['canal_id'], 'homologacao': h, 'estoque': man,
              **{k: pub.get(k) for k in ('aprovacao', 'hora_utc', 'por_dia', 'revisores_independentes')}}
    return cfg, reg, {'sha256': h['sha256'], 'roteiro_sha256': h['roteiro_sha256'], 'relatorio_sha256': h['relatorio_sha256'], 'escopo_sha256': _h(escopo)}


def conferir_pacote(i, saida, hashes):
    """MP4, relatório e roteiro em disco são exatamente os homologados. Devolve (roteiro, relatório, mp4)."""
    pasta = Path(saida) / i; mp4 = pasta / f'{i}.mp4'; rel = pasta / 'relatorio.json'; rot = RAIZ / 'roteiros' / f'{i}.json'
    erros = [f'{k} em disco diferente do homologado' for k, p in (('sha256', mp4), ('relatorio_sha256', rel), ('roteiro_sha256', rot))
             if not p.exists() or sha(p) != hashes[k]]
    if erros:
        raise Recusado(f'{i}: ' + '; '.join(erros))
    r = ler(rel)
    if r.get('id') != i or r.get('aprovado') is not True or r.get('rascunho') is not False:
        raise Recusado(f'{i}: relatório de outro vídeo, reprovado ou rascunho')
    return carregar(rot), r, mp4


def reservar(i, saida):
    def muda(m):
        agora = datetime.now(timezone.utc); cfg, reg, hashes = liberado(m, i); pub = cfg['publicacao']
        if not livre(reg, i):
            raise Recusado(f'{i} já está no registro')
        conferir_pacote(i, saida, hashes)
        reg['videos'][i] = {'estado': 'enviando', 'reservado_em': iso(agora), 'execucao': execucao(), **hashes,
                            'publicar_em': iso(proxima_vaga(reg, agora, pub['hora_utc'], pub['por_dia']))}
        return {REG: registro.texto(reg)}
    registro.transacao(f'Reserva o envio de {i}', muda)


def reivindicar(i, reserva, ficha):
    """Troca a reserva por uma tentativa única, na main. Se dois processos chegam juntos, só um push entra."""
    def muda(m):
        _, reg, hashes = liberado(m, i); atual = reg['videos'].get(i)
        if atual and atual.get('tentativa') == ficha:
            return {}
        if atual != reserva:
            raise Recusado(f'{i}: a reserva sumiu, mudou ou já foi usada')
        if any(reserva.get(k) != v for k, v in hashes.items()):
            raise Recusado(f'{i}: aprovação, horário, homologação ou roteiro mudou depois da reserva')
        if homologacao.quando(reserva['publicar_em']) < datetime.now(timezone.utc) + MARGEM_ENVIO:
            raise Recusado(f'{i}: o horário reservado já passou ou está em cima')
        reg['videos'][i] = {**reserva, 'tentativa': ficha, 'tentado_em': iso(datetime.now(timezone.utc))}
        return {REG: registro.texto(reg)}
    registro.transacao(f'Começa o envio de {i}', muda)


def soltar(i, dono):
    """Tira a reserva da main se ela ainda for exatamente `dono` (reserva ou tentativa de quem chama)."""
    def muda(m):
        reg = m.json(REG)
        if not dono(reg['videos'].get(i) or {}):
            return {}
        del reg['videos'][i]
        return {REG: registro.texto(reg)}
    registro.transacao(f'Libera a reserva de {i}', muda)


def _soltar(i, dono):
    """Solta sem esconder o erro que trouxe até aqui. Se não conseguir, a entrada fica na main e nada é reenviado."""
    try:
        soltar(i, dono)
    except Exception as x:
        print(f'::warning::{i}: não consegui soltar a reserva ({type(x).__name__}); ela fica travada na main.')


def intacta(e, reserva, ficha):
    """A entrada é exatamente a nossa tentativa: em envio, sem vídeo e sem nada mexido por outra rotina."""
    return {k: v for k, v in (e or {}).items() if k != 'tentado_em'} == {**reserva, 'tentativa': ficha}


def ultima_conferencia(i, reserva, ficha):
    """Última fotografia da main, já com a reivindicação feita. O que mudar depois dela não é visto antes do envio."""
    _, reg, hashes = liberado(registro.Main(), i)
    if not intacta(reg['videos'].get(i), reserva, ficha):
        raise Recusado(f'{i}: outra rotina mexeu no registro depois da reivindicação')
    if any(reserva.get(k) != v for k, v in hashes.items()):
        raise Recusado(f'{i}: aprovação, horário, homologação ou roteiro mudou depois da reserva')
    if homologacao.quando(reserva['publicar_em']) < datetime.now(timezone.utc) + MARGEM_ENVIO:
        raise Recusado(f'{i}: o horário reservado já passou ou está em cima')


def enviar(i, saida):
    m = registro.Main(); reg = m.json(REG); reserva = (reg.get('videos') or {}).get(i) or {}
    if reserva.get('estado') != 'enviando' or reserva.get('tentativa') or reserva.get('execucao') != execucao():
        raise SystemExit(f'{i}: sem reserva livre desta execução; nada enviado')
    ficha = uuid.uuid4().hex
    try:
        roteiro, rel, mp4 = conferir_pacote(i, saida, reserva)
        corpo = corpo_do_video(roteiro, rel.get('creditos_fotos'), homologacao.quando(reserva['publicar_em']))
        tk = youtube.token(); youtube.conferir_canal(tk, m.json('config/canal.json')['nome'], reg['canal_id'])
        reivindicar(i, reserva, ficha)
    except Exception:
        _soltar(i, lambda e: e == reserva)      # se outro processo já reivindicou, a entrada mudou e não é tocada
        raise
    try:
        ultima_conferencia(i, reserva, ficha)
    except Exception:
        _soltar(i, lambda e: intacta(e, reserva, ficha))      # nada saiu; só desfaz a tentativa se ela seguir intacta
        raise
    # PONTO DE NÃO RETORNO: a fotografia acima. Mudança na main depois dela não cancela mais: só no YouTube. Qualquer queda deixa a tentativa na main: INCERTO, sem reenvio
    try:
        vid = youtube.enviar_video(tk, mp4, corpo, sha256=reserva['sha256'])
    except youtube.EnvioRecusado:
        _soltar(i, lambda e: intacta(e, reserva, ficha))      # o YouTube recusou antes do primeiro byte
        raise
    dados = {'id': i, 'video_id': vid, 'formula': roteiro['formula'], 'titulo': roteiro['titulo'], 'trilha': roteiro.get('trilha', 'animada'),
             'duracao_s': rel['duracao_s'], 'segundos_de_render': rel['segundos_de_render'], 'linha_do_tempo': rel['linha_do_tempo']}

    def recibo(m):
        reg = m.json(REG); e = reg['videos'].get(i); fim['ok'] = True
        if intacta(e, reserva, ficha):
            e.update(estado='enviado', video_id=vid)
        elif (e or {}).get('video_id') != vid:      # outra rotina gravou outro vídeo: guarda os dois e não apaga nenhum
            fim['ok'] = False; reg.setdefault('divergencias', []).append({'id': i, 'video_id': vid, 'tentativa': ficha})
            return {REG: registro.texto(reg)}
        return {REG: registro.texto(reg), f'dados/fichas/{i}.json': registro.texto(dados)}
    fim = {}; registro.transacao(f'Recibo de {i}', recibo)
    if not fim['ok']:
        raise ReciboDivergente(f'{i}: enviado, mas o registro já tinha outro vídeo; os dois foram guardados e a publicação para até a conferência')
    print(f'::notice::{i} enviado e agendado.')


def soltar_velhas(reg, agora):
    """Reserva sem tentativa há mais de duas horas: nada saiu, e quem a fez não consegue mais reivindicar depois disto."""
    for i, e in list(reg['videos'].items()):
        if e['estado'] == 'enviando' and e.get('execucao') and not e.get('tentativa') and homologacao.quando(e['reservado_em']) < agora - RESERVA_VELHA:
            del reg['videos'][i]


def conferir(cfg, reg, agora, homologacoes, manifesto, get=youtube.get):
    """Dry-run: só leitura. Exige o ID fixado do canal e não imprime métricas, porque o log do repositório é público."""
    if not reg.get('canal_id'):
        raise SystemExit('registro sem canal_id; nada conferido')
    tk = youtube.token(); canal = youtube.conferir_canal(tk, cfg['nome'], reg['canal_id'], get=get)
    print(f"canal: {canal['id']} conferido")
    videos = youtube.videos_do_canal(tk, canal, [*(e.get('video_id') for e in reg['videos'].values()), *(reg.get('retidos') or {})], get=get)
    print(f'leitura dos vídeos: ok ({len(videos)})')
    copia = json.loads(json.dumps(reg)); conciliar(copia, videos, titulos_do_registro(copia), reg['canal_id'])
    vistos = {v['id'] for v in videos}
    for i, e in sorted(copia['videos'].items()):
        print(f"{i}: {situacao(e, agora)}, {'achado no canal' if e.get('video_id') in vistos else 'não achado no canal'}")
    dia = str(agora.date())
    get(youtube.ANALYTICS, {'ids': 'channel==MINE', 'startDate': dia, 'endDate': dia, 'metrics': 'views'}, tk)
    print('leitura do Analytics: ok')
    pub = cfg['publicacao']; faltam, fila = candidatos(cfg, copia, homologacoes, manifesto)
    alvo = escolher(copia, fila, agora, pub['hora_utc'], pub['por_dia']) if ligada(pub) else None
    print(f'::notice::DRY-RUN, nada gravado nem enviado. Publicação {"ligada" if ligada(pub) else "DESLIGADA"}. Na fila: {len(faltam)}; '
          f'homologados: {len(fila)}. Agora iria: {alvo or "nada"}.')


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument('acao', choices=['planejar', 'conferir', 'pode-postar', 'reservar', 'enviar'])
    p.add_argument('id', nargs='?'); p.add_argument('--saida', default='saida')
    p.add_argument('--plataforma', choices=PLATAFORMAS); p.add_argument('--arquivo')
    a = p.parse_args(argv)
    cfg = ler(CONFIG); reg = ler(REGISTRO, {'canal_id': None, 'videos': {}}); pub = cfg['publicacao']
    agora = datetime.now(timezone.utc); homs = ler(HOMOLOGACOES, {}); man = ler(MANIFESTO, {})
    if a.acao == 'pode-postar':
        if not (a.id and a.plataforma and a.arquivo):
            p.error('pode-postar pede ID, --plataforma e --arquivo')
        # A main de agora e as branches dados/* ainda não mescladas: outro operador pode ter postado há minutos
        # ou revogado a homologação.
        m = registro.Main(); erros = []
        for r in registro.ramos('dados/'):
            b = registro.Main(r)
            if ja_publicado(b.json(REG), a.id, a.plataforma):
                erros.append(f'já consta publicado em {a.plataforma} na branch {r}, ainda fora da main')
            if (b.json('dados/homologacoes.json').get(a.id) or {}).get('revogada', False) is not False:
                erros.append(f'homologação revogada na branch {r}, ainda fora da main')
        erros += motivos_para_nao_postar(m.json(REG), m.json('dados/homologacoes.json'), m.json('config/canal.json')['publicacao']['revisores_independentes'],
                                        a.id, a.plataforma, sha(Path(a.arquivo)), m.bytes)
        print(f'{a.id} em {a.plataforma}: ' + ('NÃO POSTAR: ' + '; '.join(erros) if erros else 'arquivo homologado, e nenhum registro desta postagem na main nem nas branches dados/*. Falta o sim do titular, se este vídeo ainda não teve.'))
        raise SystemExit(1 if erros else 0)
    if a.acao == 'planejar':
        print(f'registro: {len(reg["videos"])} vídeo(s)')      # log público: só totais
        if not youtube.configurado():
            _saida('id', ''); _saida('estado', 'BLOQUEADO')
            print('::error title=Publicação bloqueada::Falta a autorização do YouTube (segredos YT_*). Nada foi publicado.')
            raise SystemExit(2)
        if not ligada(pub):
            print('::warning::Publicação desligada em config/canal.json.')
            _saida('estado', 'DESLIGADO'); return _saida('id', '')
        tk = youtube.token(); canal = youtube.conferir_canal(tk, cfg['nome'], reg['canal_id'])
        videos = youtube.videos_do_canal(tk, canal, [*(e.get('video_id') for e in reg['videos'].values()), *(reg.get('retidos') or {})]); visto = {}

        def concilia(m):
            r = m.json(REG); r['canal_id'] = r.get('canal_id') or canal['id']; soltar_velhas(r, agora)
            visto['incertos'] = conciliar(r, videos, titulos_do_registro(r), r['canal_id']); visto['reg'] = r
            return {REG: registro.texto(r)}
        registro.transacao('Confere o registro com o canal', concilia); reg = visto['reg']
        if visto['incertos']:
            print(f"::warning::{len(visto['incertos'])} envio(s) incerto(s), não achado(s) no canal; não serão reenviados sem conferência.")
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
    return reservar(a.id, a.saida) if a.acao == 'reservar' else enviar(a.id, a.saida)


if __name__ == '__main__':
    main()
