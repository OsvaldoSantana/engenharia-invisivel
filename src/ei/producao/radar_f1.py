"""Radar F1 — varredura de notícias para a fórmula F1 (a engenharia por trás da notícia).

Lê SOMENTE feeds RSS/Atom públicos, feitos para leitura automatizada por leitores
de RSS (Agência Brasil, G1, CNN Brasil, BBC News Brasil e buscas do Google
Notícias, como prevê docs/ESTRATEGIA_CONTEUDO.md). Não baixa a página do artigo,
não faz scraping, não usa login nem contorna paywall/robots: o que entra na pauta
é título, resumo, link e data que o próprio feed publica.

Cada candidato é pontuado em caso real + conta que aparece na tela + fonte
citável + atualidade, com penalidade e marcação de risco editorial. Caso com
vítimas (morte, ferido, desaparecido) ou atribuição de culpa é marcado
SENSÍVEL: exige homologação e aprovação do titular antes de qualquer roteiro —
este módulo nunca produz roteiro, só pauta.

Uso:  PYTHONPATH=src python -m ei.producao.radar_f1 [--dias 21] [--saida-dir dados]
Saída: dados/pauta_f1.json + dados/pauta_f1.md (datados; o histórico fica no Git).
Código de saída 2 quando nenhum feed responde (rede bloqueada), com o erro de
cada feed registrado na pauta.
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from .girias import _sem_acento

UA = ('EngenhariaInvisivel-RadarF1/1.0 (leitor de RSS publico; '
      'repo github.com/OsvaldoSantana/engenharia-invisivel)')
TIMEOUT_S = 20
MAX_BYTES = 2_000_000
PAUSA_ENTRE_FEEDS_S = 0.5


def _google_noticias(consulta):
    q = urllib.parse.quote(consulta)
    return f'https://news.google.com/rss/search?q={q}&hl=pt-BR&gl=BR&ceid=BR:pt-419'


# peso_fonte: agência oficial > veículo nacional > agregador (link é redirect).
FEEDS = [
    {'nome': 'Agência Brasil — últimas notícias', 'tipo': 'agencia', 'peso_fonte': 20,
     'url': 'https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml'},
    {'nome': 'G1 — Brasil', 'tipo': 'veiculo', 'peso_fonte': 16,
     'url': 'https://g1.globo.com/rss/g1/brasil/'},
    {'nome': 'G1 — geral', 'tipo': 'veiculo', 'peso_fonte': 16,
     'url': 'https://g1.globo.com/rss/g1/'},
    {'nome': 'CNN Brasil', 'tipo': 'veiculo', 'peso_fonte': 16,
     'url': 'https://www.cnnbrasil.com.br/feed/'},
    {'nome': 'BBC News Brasil', 'tipo': 'veiculo', 'peso_fonte': 16,
     'url': 'https://feeds.bbci.co.uk/portuguese/rss.xml'},
    {'nome': 'Metrópoles', 'tipo': 'veiculo', 'peso_fonte': 16,
     'url': 'https://www.metropoles.com/feed'},
    {'nome': 'Poder360', 'tipo': 'veiculo', 'peso_fonte': 14,
     'url': 'https://www.poder360.com.br/feed/'},
    {'nome': 'Folha de S.Paulo — em cima da hora', 'tipo': 'veiculo', 'peso_fonte': 16,
     'url': 'https://feeds.folha.uol.com.br/emcimadahora/rss091.xml'},
    {'nome': 'UOL Notícias', 'tipo': 'veiculo', 'peso_fonte': 14,
     'url': 'https://rss.uol.com.br/feed/noticias.xml'},
    {'nome': 'Google Notícias — desabou/cedeu', 'tipo': 'agregador', 'peso_fonte': 10,
     'url': _google_noticias('"desabou" OR "cedeu" OR "desmoronou" (ponte OR viaduto OR muro OR prédio OR cobertura) when:21d')},
    {'nome': 'Google Notícias — interditado/rachadura', 'tipo': 'agregador', 'peso_fonte': 10,
     'url': _google_noticias('"interditado" OR "interditada" OR "rachadura" (ponte OR viaduto OR barragem OR prédio OR marquise OR passarela) when:21d')},
    {'nome': 'Google Notícias — rompeu/barragem/muro', 'tipo': 'agregador', 'peso_fonte': 10,
     'url': _google_noticias('"rompeu" OR "rompimento" (barragem OR adutora OR muro OR encosta OR talude) when:21d')},
]

# Termos de evento: fortes = falha consumada; médios = risco/interdição.
TERMOS_FORTES = ['desabou', 'desabaram', 'desaba', 'desabam', 'desabamento', 'desmoronou',
                 'desmoronamento', 'cedeu', 'cederam', 'cede', 'colapsou', 'colapso',
                 'rompeu', 'rompe', 'rompimento', 'tombou', 'tomba', 'caiu', 'ruiu',
                 'arrancada', 'arrancado', 'deslizamento', 'soterramento']
TERMOS_MEDIOS = ['interditado', 'interditada', 'interdicao', 'rachadura', 'rachaduras',
                 'trinca', 'trincas', 'evacuado', 'evacuada', 'desocupado', 'risco de desabamento',
                 'ameaca de desabamento', 'condenado pela defesa civil']
ESTRUTURAS = ['ponte', 'viaduto', 'barragem', 'represa', 'muro', 'predio', 'cobertura',
              'telhado', 'marquise', 'passarela', 'laje', 'piso', 'encosta', 'talude',
              'caixa d agua', 'caixa-d agua', 'reservatorio', 'adutora', 'tunel',
              'estacao', 'arquibancada', 'galpao', 'torre', 'edificio', 'condominio',
              'casa', 'sobrado', 'imovel', 'quadra',
              'hospital', 'escola', 'shopping', 'rodovia', 'estrada']
# Metáfora e ruído: evento sem estrutura física, ou estrutura em sentido figurado.
CONTEXTO_REJEITADO = ['futebol', 'jogador', 'time', 'gol', 'bolsa de valores', 'acoes',
                      'mercado financeiro', 'ponte aerea', 'muro das lamentacoes',
                      'desabou em lagrimas', 'desabou no choro', 'audiencia']

VITIMAS = ['morreu', 'mortos', 'mortas', 'morta', 'morto', 'morte', 'mortes', 'ferido',
           'feridos', 'ferida', 'feridas', 'vitima', 'vitimas', 'desaparecido',
           'desaparecida', 'desaparecidos', 'desaparecidas', 'soterrado', 'soterrada',
           'soterrados', 'soterradas', 'obito', 'obitos', 'faleceu']
CULPA = ['negligencia', 'culpa', 'culpado', 'indiciado', 'condenado por', 'condenada por',
         'omissao', 'falta de manutencao', 'responsavel pelo desabamento', 'imprudencia']
# "não houve vítimas" / "ninguém ficou ferido" não é caso com vítimas.
_NEGACAO_VITIMAS = re.compile(
    r'\b(nao houve|sem|nenhum\w*|ninguem|nao ha|nao foram|nao foi)\b[^.]{0,40}?'
    r'\b(vitimas?|ferid\w+|mort\w+|obitos?)\b')
IMPACTO_HUMANO = ['desalojado', 'desalojada', 'desalojados', 'desalojadas', 'desabrigado',
                  'desabrigada', 'desabrigados', 'desabrigadas', 'familias fora de casa',
                  'moradores retirados', 'sem moradia', 'deixaram seus apartamentos',
                  'deixaram o predio', 'fora de casa']
INVESTIGACAO = ['pericia', 'causas serao apuradas', 'causa ainda nao', 'investiga',
                'investigacao', 'inquerito', 'laudo']

# Catálogo fenômeno -> conta que aparece na tela (raio-x calculado, não inventado).
# (palavras do fenômeno, conta, fórmula/referência de cálculo)
CONTAS = [
    (['cobertura', 'telhado'], 'pressão de sucção do vento vs peso próprio + fixação da telha',
     'q = 0,613 · V² (NBR 6123); comparar sucção com peso da cobertura por m²'),
    (['caixa d agua', 'reservatorio'], 'massa da água e momento de tombamento pelo vento',
     '1 m³ de água = 1 t; momento do vento q·A·h vs momento restaurador peso·base/2'),
    (['barragem', 'represa'], 'pressão hidrostática crescendo com a profundidade e força total na face',
     'p = ρ·g·h; F = ½·ρ·g·h² por metro de largura'),
    (['muro'], 'empuxo de terra saturada pela chuva vs drenagem do muro de arrimo',
     'empuxo ativo Ka·γ·h²/2; γ sobe e a poropressão empurra quando o dreno entope'),
    (['encosta', 'talude', 'deslizamento'], 'fator de segurança do talude antes/depois da chuva',
     'FS = resistência ao cisalhamento / tensão mobilizada; chuva eleva a poropressão'),
    (['ponte', 'viaduto', 'passarela'], 'carga da correnteza/cheia e erosão da fundação (ou carga móvel vs capacidade)',
     'arrasto F = ½·ρ·v²·Cd·A; erosão localizada no pilar reduz o apoio até ceder'),
    (['marquise'], 'momento fletor de balanço com carga distribuída',
     'M = q·L²/2 na raiz; armadura superior é quem segura a marquise'),
    (['laje', 'piso'], 'carga distribuída (kN/m²) vs capacidade da laje',
     'somar peso próprio + uso; comparar com a carga de projeto (NBR 6120)'),
    (['adutora'], 'pressão interna e golpe de aríete no rompimento',
     'p = ρ·g·h da coluna; Δp do golpe de aríete = ρ·a·Δv'),
    (['predio', 'edificio', 'condominio', 'rachadura', 'trinca'],
     'recalque diferencial: um apoio desce milímetros e a parede racha em diagonal',
     'distorção angular β = Δ/L; fissura diagonal denuncia o lado que desceu'),
]
CONTA_GENERICA = ('carga que a estrutura recebia vs capacidade dela',
                  'reconstruir a carga do dia (chuva, vento, peso) e comparar com o projeto')


@dataclass
class Item:
    titulo: str
    link: str
    fonte: str
    tipo_fonte: str
    peso_fonte: int
    publicado_em: str | None = None   # ISO 8601 UTC
    resumo: str = ''
    fonte_original: str | None = None
    origem: str = 'feed'  # agregador: veículo citado no título
    origem: str = 'feed'  # 'feed' ou 'manual' (intake humano/busca, mesma régua)


@dataclass
class Candidato:
    titulo: str
    fonte: str
    link: str
    publicado_em: str | None
    termos: list = field(default_factory=list)
    estrutura: str | None = None
    conta_sugerida: dict = field(default_factory=dict)
    pontuacao: dict = field(default_factory=dict)
    risco: dict = field(default_factory=dict)
    sensivel: bool = False
    resumo: str = ''
    fonte_original: str | None = None
    origem: str = 'feed'


def _texto_limpo(s):
    s = re.sub(r'<[^>]+>', ' ', s or '')
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def _normalizar(s):
    return re.sub(r'[^a-z0-9 ]', ' ', _sem_acento(s or '')).strip()


def _contem(texto_norm, termos):
    return [t for t in termos if re.search(r'\b' + re.escape(t) + r'\b', texto_norm)]


def parse_data(s):
    """RFC 822 (RSS) ou ISO 8601 (Atom) -> datetime aware UTC, ou None."""
    if not s:
        return None
    s = s.strip()
    try:
        dt = parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            dt = datetime.fromisoformat(s.replace('Z', '+00:00'))
        except ValueError:
            return None
    if dt is None:
        return None
    return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _local(tag):
    return tag.rsplit('}', 1)[-1].lower()


def _filho(elem, nomes):
    for filho in elem:
        if _local(filho.tag) in nomes:
            return filho
    return None


def parse_feed(xml_bytes, feed):
    """RSS 2.0 ou Atom -> list[Item]. Levanta ET.ParseError se o XML for inválido."""
    raiz = ET.fromstring(xml_bytes)
    itens = []
    for elem in raiz.iter():
        if _local(elem.tag) not in ('item', 'entry'):
            continue
        titulo = _texto_limpo((_filho(elem, ('title',)).text or '') if _filho(elem, ('title',)) is not None else '')
        link_elem = _filho(elem, ('link',))
        link = ''
        if link_elem is not None:
            link = (link_elem.text or '').strip() or link_elem.get('href', '').strip()
        data_elem = _filho(elem, ('pubdate', 'published', 'updated', 'date'))
        dt = parse_data(data_elem.text if data_elem is not None else None)
        resumo_elem = _filho(elem, ('description', 'summary', 'content'))
        resumo = _texto_limpo(resumo_elem.text if resumo_elem is not None else '')[:600]
        if not titulo or not link:
            continue
        fonte_original = None
        if feed['tipo'] == 'agregador' and ' - ' in titulo:
            titulo, fonte_original = titulo.rsplit(' - ', 1)
            titulo, fonte_original = titulo.strip(), fonte_original.strip()
        itens.append(Item(titulo=titulo, link=link, fonte=feed['nome'],
                          tipo_fonte=feed['tipo'], peso_fonte=feed['peso_fonte'],
                          publicado_em=dt.isoformat() if dt else None,
                          resumo=resumo, fonte_original=fonte_original))
    return itens


def buscar_feed(feed, abrir=None):
    """Uma requisição ao feed público. Retorna (itens, status_dict); nunca levanta."""
    abrir = abrir or urllib.request.urlopen
    req = urllib.request.Request(feed['url'], headers={
        'User-Agent': UA,
        'Accept': 'application/rss+xml, application/atom+xml, application/xml, text/xml'})
    status = {'nome': feed['nome'], 'url': feed['url'], 'ok': False, 'itens': 0, 'erro': None}
    try:
        with abrir(req, timeout=TIMEOUT_S) as resp:
            corpo = resp.read(MAX_BYTES + 1)[:MAX_BYTES]
        itens = parse_feed(corpo, feed)
        status.update(ok=True, itens=len(itens))
        return itens, status
    except Exception as exc:  # rede, HTTP, XML inválido: registra e segue
        status['erro'] = f'{type(exc).__name__}: {exc}'
        return [], status


def conta_para(texto_norm, estrutura):
    for palavras, conta, formula in CONTAS:
        if _contem(texto_norm, palavras):
            return {'fenomeno': palavras[0], 'conta': conta, 'formula': formula}, 25
    if estrutura:
        conta, formula = CONTA_GENERICA
        return {'fenomeno': estrutura, 'conta': conta, 'formula': formula}, 12
    return {'fenomeno': None, 'conta': None, 'formula': None}, 0


def avaliar(item, agora, janela_dias):
    """Item -> Candidato pontuado, ou None se não é caso F1 dentro da janela."""
    texto = _normalizar(item.titulo + ' ' + item.resumo)
    if _contem(texto, CONTEXTO_REJEITADO) and not _contem(_normalizar(item.titulo), ESTRUTURAS):
        return None
    fortes = _contem(texto, TERMOS_FORTES)
    medios = _contem(texto, TERMOS_MEDIOS)
    estruturas = _contem(texto, ESTRUTURAS)
    if not estruturas or not (fortes or medios):
        return None
    dt = parse_data(item.publicado_em) if item.publicado_em else None
    idade_dias = (agora - dt).total_seconds() / 86400 if dt else None
    if idade_dias is not None and idade_dias > janela_dias:
        return None

    caso = (18 if fortes else 10) + 12
    conta, pts_conta = conta_para(texto, estruturas[0])
    fonte_pts = item.peso_fonte if dt else max(item.peso_fonte - 4, 0)
    if idade_dias is None:
        atualidade = 3
    elif idade_dias <= 2:
        atualidade = 15
    elif idade_dias <= 7:
        atualidade = 11
    elif idade_dias <= 14:
        atualidade = 7
    else:
        atualidade = 3

    texto_sem_negacao = _NEGACAO_VITIMAS.sub(' ', texto)
    vitimas = _contem(texto_sem_negacao, VITIMAS)
    culpa = _contem(texto, CULPA)
    impacto = _contem(texto, IMPACTO_HUMANO)
    investigacao = _contem(texto, INVESTIGACAO)
    sensivel = bool(vitimas or culpa)
    penalidade = (20 if vitimas else 0) + (12 if culpa else 0) \
        + (5 if impacto else 0) + (3 if investigacao else 0)
    nivel = 'sensivel' if sensivel else ('atencao' if (impacto or investigacao) else 'baixo')
    total = max(0, min(100, caso + pts_conta + fonte_pts + atualidade - penalidade))

    return Candidato(
        titulo=item.titulo, fonte=item.fonte, link=item.link,
        publicado_em=item.publicado_em, termos=fortes + medios,
        estrutura=conta['fenomeno'] if pts_conta == 25 else estruturas[0],
        conta_sugerida=conta,
        pontuacao={'total': total, 'caso_real': caso, 'conta_na_tela': pts_conta,
                   'fonte_citavel': fonte_pts, 'atualidade': atualidade,
                   'penalidade_risco': -penalidade},
        risco={'nivel': nivel, 'vitimas': vitimas, 'culpa': culpa,
               'impacto_humano': impacto, 'investigacao_em_curso': investigacao},
        sensivel=sensivel, resumo=item.resumo, fonte_original=item.fonte_original,
        origem=item.origem)


def deduplicar(candidatos):
    """Mesmo fato em vários feeds: fica o de fonte mais pesada (link direto > agregador)."""
    vistos, unicos = {}, []
    for c in sorted(candidatos, key=lambda c: -c.pontuacao['fonte_citavel']):
        chave_titulo = _normalizar(c.titulo)
        chave_link = c.link.split('?')[0].rstrip('/')
        if chave_titulo in vistos or chave_link in vistos:
            continue
        vistos[chave_titulo] = vistos[chave_link] = c
        unicos.append(c)
    return sorted(unicos, key=lambda c: -c.pontuacao['total'])


def carregar_manuais(caminho):
    """Intake manual (JSON): casos achados fora dos feeds, pontuados pela mesma régua.

    Cada entrada: titulo, link, fonte, peso_fonte, publicado_em (ISO), resumo e,
    quando o link é republicação/agregador, fonte_original. Origem fica rotulada
    na pauta — manual nunca se disfarça de achado de feed.
    """
    dados = json.loads(Path(caminho).read_text(encoding='utf-8'))
    return [Item(titulo=d['titulo'], link=d['link'], fonte=d['fonte'],
                 tipo_fonte=d.get('tipo_fonte', 'manual'),
                 peso_fonte=int(d.get('peso_fonte', 10)),
                 publicado_em=d.get('publicado_em'), resumo=d.get('resumo', ''),
                 fonte_original=d.get('fonte_original'), origem='manual')
            for d in dados]


def varrer(feeds=FEEDS, janela_dias=21, agora=None, abrir=None, pausa=PAUSA_ENTRE_FEEDS_S,
           manuais=None):
    agora = agora or datetime.now(timezone.utc)
    status_feeds, candidatos = [], []
    for i, feed in enumerate(feeds):
        if i and pausa:
            time.sleep(pausa)
        itens, status = buscar_feed(feed, abrir=abrir)
        status_feeds.append(status)
        for item in itens:
            c = avaliar(item, agora, janela_dias)
            if c:
                candidatos.append(c)
    for item in manuais or []:
        c = avaliar(item, agora, janela_dias)
        if c:
            candidatos.append(c)
    candidatos = deduplicar(candidatos)
    return {
        'gerado_em': agora.isoformat(),
        'janela_dias': janela_dias,
        'regra_editorial': ('Caso sensível (vítimas ou culpa) exige homologação e aprovação '
                            'do titular; o radar não produz roteiro de caso sensível.'),
        'feeds': status_feeds,
        'candidatos': [asdict(c) for c in candidatos if not c.sensivel],
        'sensiveis': [asdict(c) for c in candidatos if c.sensivel],
    }


def _ficha_md(c, pos):
    data = (c['publicado_em'] or 'sem data no feed')[:16].replace('T', ' ')
    fonte = c['fonte'] + (f" (via {c['fonte_original']})" if c['fonte_original'] else '')
    p, r = c['pontuacao'], c['risco']
    linhas = [
        f"### {pos}. {c['titulo']} — {p['total']}/100",
        f"- Fonte: {fonte} · {data} UTC · origem: {c.get('origem', 'feed')} · {c['link']}",
        f"- Termos: {', '.join(c['termos'])} · estrutura: {c['estrutura']}",
        f"- Conta na tela: {c['conta_sugerida']['conta']} ({c['conta_sugerida']['formula']})",
        f"- Pontos: caso {p['caso_real']} + conta {p['conta_na_tela']} + fonte "
        f"{p['fonte_citavel']} + atualidade {p['atualidade']} + risco {p['penalidade_risco']}",
        f"- Risco editorial: {r['nivel']}"
        + (f" · vítimas: {', '.join(r['vitimas'])}" if r['vitimas'] else '')
        + (f" · culpa: {', '.join(r['culpa'])}" if r['culpa'] else '')
        + (f" · impacto humano: {', '.join(r['impacto_humano'])}" if r['impacto_humano'] else '')
        + (' · investigação em curso: dizer "o que se sabe até agora"' if r['investigacao_em_curso'] else ''),
    ]
    if c['resumo']:
        linhas.append(f"- Resumo: {c['resumo'][:280]}")
    return '\n'.join(linhas)


def render_md(pauta):
    linhas = [
        '# Pauta F1 — radar de notícias',
        '',
        f"Varredura de {pauta['gerado_em'][:16].replace('T', ' ')} UTC · "
        f"janela de {pauta['janela_dias']} dias · só feeds RSS públicos (sem scraping).",
        '',
        f"> {pauta['regra_editorial']}",
        '',
        '## Candidatos (sem vítimas/culpa no feed)',
        '',
    ]
    linhas += [_ficha_md(c, i + 1) + '\n' for i, c in enumerate(pauta['candidatos'])] \
        or ['Nenhum candidato nesta varredura.\n']
    linhas += ['## Sensíveis — só com homologação e aprovação do titular', '']
    linhas += [_ficha_md(c, i + 1) + '\n' for i, c in enumerate(pauta['sensiveis'])] \
        or ['Nenhum caso sensível nesta varredura.\n']
    linhas += ['## Feeds consultados', '']
    for f in pauta['feeds']:
        linhas.append(f"- {'OK' if f['ok'] else 'FALHOU'} · {f['nome']} · {f['itens']} itens"
                      + (f" · {f['erro']}" if f['erro'] else '') + f" · {f['url']}")
    return '\n'.join(linhas) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description='Radar F1: pauta de notícias de engenharia (RSS público).')
    ap.add_argument('--dias', type=int, default=21, help='janela de atualidade (padrão 21)')
    ap.add_argument('--saida-dir', default='dados', help='onde gravar pauta_f1.json/.md')
    ap.add_argument('--manuais', default='dados/pauta_f1_manuais.json',
                    help='intake manual JSON (usado se existir; mesma régua dos feeds)')
    args = ap.parse_args(argv)
    manuais = carregar_manuais(args.manuais) if Path(args.manuais).exists() else []
    pauta = varrer(janela_dias=args.dias, manuais=manuais)
    saida = Path(args.saida_dir)
    saida.mkdir(parents=True, exist_ok=True)
    (saida / 'pauta_f1.json').write_text(
        json.dumps(pauta, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (saida / 'pauta_f1.md').write_text(render_md(pauta), encoding='utf-8')
    ok = sum(1 for f in pauta['feeds'] if f['ok'])
    print(f"feeds ok: {ok}/{len(pauta['feeds'])} · candidatos: {len(pauta['candidatos'])} "
          f"· sensíveis: {len(pauta['sensiveis'])} · pauta em {saida}/pauta_f1.md")
    for c in pauta['candidatos'][:5]:
        print(f"  {c['pontuacao']['total']:>3}  {c['titulo'][:90]}")
    return 0 if ok else 2


if __name__ == '__main__':
    sys.exit(main())
