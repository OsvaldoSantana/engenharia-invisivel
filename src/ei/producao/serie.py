"""Invólucro de série da Fase 2 (E5) e pacote do quiz "Isso aguenta?" (E6).

Isto é ato de POSTAGEM, não de render: título, legenda, comentário fixado e
capa são montados a partir do roteiro sem tocar nele. Por isso este módulo
fica fora do hash de versão do estoque (ver FORA em estoque.py): aplicar a
série num vídeo pronto não quebra hash de roteiro nem homologação.

Uso: PYTHONPATH=src python -m ei.producao.serie ei-010-macaneta-longe-da-dobradica
     PYTHONPATH=src python -m ei.producao.serie ei-036-isso-aguenta-rede --capa capa.png
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]

SERIE = 'Raio-X da sua casa'
SERIE_HASHTAG = '#raioxdasuacasa'
DECLARACAO = 'Animação feita em código, com voz sintética. Engenharia do dia a dia, sem fórmula decorada: só a conta e o desenho.'

# Próximos 6 temas domésticos ainda não homologados, na ordem da fila
# (config/canal.json em 27/12/2026, depois dos 8 homologados). A numeração é
# da série, não da fila: posts fora da série entram no meio sem renumerar.
CANDIDATOS = (
    {'id': 'ei-004-pilar-redondo-ou-quadrado', 'numero': 1, 'gancho_capa': 'PILAR REDONDO OU QUADRADO?',
     'pergunta': 'O pilar da sua casa é redondo ou quadrado?', 'fonte': 'Euler (flambagem); TxDOT Hydraulic Design Manual', 'tag': '#pilar'},
    {'id': 'ei-010-macaneta-longe-da-dobradica', 'numero': 2, 'gancho_capa': 'MAÇANETA LONGE DA DOBRADIÇA',
     'pergunta': 'Você já empurrou uma porta do lado errado: sim ou não?', 'fonte': 'NASA Glenn (torque = força × distância)', 'tag': '#porta'},
    {'id': 'ei-029-chuveiro-pouca-agua', 'numero': 3, 'gancho_capa': 'MENOS ÁGUA, MAIS QUENTE?',
     'pergunta': 'Aí em casa, registro aberto ou quase fechado?', 'fonte': 'USP/GREF; Cemig', 'tag': '#chuveiro'},
    {'id': 'ei-011-torneira-pingando', 'numero': 4, 'gancho_capa': 'TORNEIRA PINGANDO',
     'pergunta': 'Torneira pingando aí: você conserta na hora ou deixa pra depois?', 'fonte': 'USGS (gota de torneira = 0,25 mL)', 'tag': '#torneira'},
    {'id': 'ei-030-degrau-diferente', 'numero': 5, 'gancho_capa': 'UM DEGRAU DIFERENTE',
     'pergunta': 'Qual escada já te pegou: a de casa ou a da rua?', 'fonte': 'Applied Ergonomics (degrau inconsistente)', 'tag': '#escada'},
    {'id': 'ei-012-elevador-vazio-quer-subir', 'numero': 6, 'gancho_capa': 'ELEVADOR VAZIO SOBE?',
     'pergunta': 'Você mora em prédio com elevador: sim ou não?', 'fonte': 'TK Elevator (contrapeso de 40% a 50% da carga)', 'tag': '#elevador'},
)

# E6: formato recorrente de quiz. O episódio 1 é a rede de dormir; a enquete
# de Stories vai ANTES do Reel (colhe a aposta) e o comentário fixado repete
# a pergunta binária com a fonte, como no CTA da Fase 0.
ISSO_AGUENTA = {
    'nome': 'Isso aguenta?',
    'episodio': 1,
    'id': 'ei-036-isso-aguenta-rede',
    'gancho_capa': 'CADA GANCHO SENTE QUANTO?',
    'enquete': {
        'pergunta': 'Isso aguenta? 🪢 Rede com uma pessoa de 80 kg: cada gancho sente…',
        'opcoes': ['Metade do peso (40 kg)', 'O peso inteiro (80 kg)'],
        'texto_stories': 'ISSO AGUENTA? #01\nRede com uma pessoa de 80 kg.\nCada gancho sente quanto?\n[enquete: Metade do peso (40 kg) | O peso inteiro (80 kg)]\nResposta no Reel de hoje. Comenta seu chute antes!',
    },
    'comentario_fixado': 'Isso aguenta? #01 · Você chutou metade ou o peso inteiro? Fonte: OpenStax, University Physics v. 1, cap. 12 (equilíbrio estático); ângulo de 30° de manual de fabricante de rede. Conta de papel, pessoa parada: balanço e tranco aumentam a força, e quem decide a fixação é o profissional.',
}


def candidato(id_):
    return next((c for c in CANDIDATOS if c['id'] == id_), None)


def rotulo(numero):
    return f'{SERIE} #{numero:02d}'


def titulo_serie(roteiro, numero):
    """Título de postagem com a série na frente. Não altera o roteiro."""
    titulo = f"{rotulo(numero)}: {roteiro['titulo']}"
    if len(titulo) > 100:
        raise ValueError(f'título com série passa de 100 caracteres ({len(titulo)}): {titulo}')
    return titulo


def comentario_fixado(roteiro, numero, cand=None):
    cand = cand or candidato(roteiro['id']) or {}
    pergunta = cand.get('pergunta') or 'Você já tinha reparado nisso em casa: sim ou não?'
    fonte = cand.get('fonte') or (roteiro['calculos']['fontes'][0].split(':')[0] if roteiro['calculos'].get('fontes') else '')
    base = roteiro.get('comentario_fixado') or f'{pergunta} Fonte: {fonte}.'
    return f'{rotulo(numero)} · {base}'


def legenda(roteiro, numero, cand=None):
    """Legenda de Instagram/Facebook: série, descrição do roteiro, CTA de série,
    declaração de mídia sintética, pergunta binária e até 5 hashtags."""
    cand = cand or candidato(roteiro['id']) or {}
    pergunta = cand.get('pergunta') or 'Você já tinha reparado nisso em casa: sim ou não?'
    tags = ['#engenharia', '#casa', SERIE_HASHTAG, cand.get('tag', '#curiosidades'), '#engenhariainvisivel']
    return '\n\n'.join([
        titulo_serie(roteiro, numero),
        roteiro['descricao'].strip(),
        f'Segue o Engenharia Invisível pra ver o próximo {rotulo(numero + 1).split(" #")[0].lower()}. 🏠',
        DECLARACAO,
        pergunta,
        ' '.join(tags),
    ])


def especificacao_capa(numero, gancho):
    """Capa 1080×1920 do invólucro: faixa da série no topo, gancho no centro,
    assinatura embaixo. Texto fora das zonas que a interface cobre."""
    return {
        'formato': '1080x1920',
        'faixa_topo': f'{SERIE.upper()} #{numero:02d}',
        'gancho': gancho,
        'assinatura': 'ENGENHARIA INVISÍVEL',
        'fundo': 'quadro do vídeo aos ~1,5 s (gancho) ou raio-x procedural, escurecido',
        'zonas_seguras': 'faixa entre y=120 e y=300; gancho entre y=760 e y=1160; assinatura em y=1560; nada abaixo de y=1680 (interface do Reel)',
        'cores': 'fundo raiox1/raiox2, faixa amarelo #FFD23F com texto escuro, gancho branco com contorno',
    }


def pacote(roteiro, numero=None):
    """Pacote de postagem pronto para colar. Sem número e fora dos candidatos,
    recusa: numeração da série é decisão registrada, não chute do código."""
    cand = candidato(roteiro['id'])
    numero = numero if numero is not None else (cand or {}).get('numero')
    if numero is None:
        raise ValueError(f"{roteiro['id']} não é candidato da série; passe numero= explicitamente")
    return {
        'id': roteiro['id'],
        'serie': SERIE,
        'numero': numero,
        'titulo': titulo_serie(roteiro, numero),
        'legenda': legenda(roteiro, numero, cand),
        'comentario_fixado': comentario_fixado(roteiro, numero, cand),
        'capa': especificacao_capa(numero, (cand or {}).get('gancho_capa') or roteiro['titulo']),
    }


def pacote_isso_aguenta(roteiro):
    """Pacote do E6: mesmo invólucro, com enquete de Stories e fixado próprios."""
    if roteiro['id'] != ISSO_AGUENTA['id']:
        raise ValueError(f"pacote do quiz é do episódio {ISSO_AGUENTA['id']}, não de {roteiro['id']}")
    tags = '#engenharia #casa #issoaguenta #rede #engenhariainvisivel'
    return {
        'id': roteiro['id'],
        'serie': ISSO_AGUENTA['nome'],
        'numero': ISSO_AGUENTA['episodio'],
        'titulo': roteiro['titulo'],
        'legenda': '\n\n'.join([
            roteiro['titulo'],
            roteiro['descricao'].strip(),
            'Segue o Engenharia Invisível pra ver o próximo Isso aguenta?. 🪢',
            DECLARACAO,
            'Você chutou metade ou o peso inteiro? Comenta antes de ver o veredito.',
            tags,
        ]),
        'comentario_fixado': ISSO_AGUENTA['comentario_fixado'],
        'enquete_stories': ISSO_AGUENTA['enquete'],
        'capa': especificacao_capa(ISSO_AGUENTA['episodio'], ISSO_AGUENTA['gancho_capa']) | {
            'faixa_topo': f"{ISSO_AGUENTA['nome'].upper()} #{ISSO_AGUENTA['episodio']:02d}"},
    }


def desenhar_capa(saida, faixa, gancho, quadro_png=None):
    """Desenha a capa 1080×1920 (PNG). Com quadro_png, usa o quadro do vídeo
    como fundo; sem ele, fundo raio-x procedural do canal."""
    import cairocffi as cairo

    from . import H, W
    from .desenho import cor, fundo, ret_arredondado, preencher, set_cor, texto

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    if quadro_png:
        img = cairo.ImageSurface.create_from_png(str(quadro_png))
        escala = max(W / img.get_width(), H / img.get_height())
        ctx.save()
        ctx.translate((W - img.get_width() * escala) / 2, (H - img.get_height() * escala) / 2)
        ctx.scale(escala, escala)
        ctx.set_source_surface(img, 0, 0)
        ctx.paint()
        ctx.restore()
        set_cor(ctx, cor('raiox1', .45)); ctx.rectangle(0, 0, W, H); ctx.fill()
        # limpa o texto do próprio quadro (tela do gancho e legenda queimada)
        set_cor(ctx, cor('noite1', .94)); ctx.rectangle(0, 0, W, 345); ctx.fill()
        ctx.rectangle(0, 1150, W, 380); ctx.fill()
    else:
        fundo(ctx, W, H, 'raiox1', 'raiox2', t=0, bolinhas=False)
        set_cor(ctx, cor('raiox_linha', .10)); ctx.set_line_width(2)
        for x in range(0, W, 80):
            ctx.move_to(x, 0); ctx.line_to(x, H)
        for y in range(0, H, 80):
            ctx.move_to(0, y); ctx.line_to(W, y)
        ctx.stroke()
    # faixa da série
    ret_arredondado(ctx, 70, 130, W - 140, 170, 42); preencher(ctx, 'amarelo', lw=10)
    texto(ctx, faixa, W / 2, 218, 84, '#14102A', contorno=0, largura_max=W - 220)
    # gancho em até 3 linhas (sem emoji: a fonte da capa não tem o glifo)
    import re
    gancho = re.sub(r'[\U0001F000-\U0001FAFF☀-➿]', '', gancho).strip()
    palavras, linhas, atual = gancho.split(), [], ''
    for p in palavras:
        if atual and len(atual) + len(p) > 16:
            linhas.append(atual); atual = p
        else:
            atual = f'{atual} {p}'.strip()
    if atual:
        linhas.append(atual)
    for i, linha in enumerate(linhas[:3]):
        texto(ctx, linha, W / 2, 900 + (i - (len(linhas[:3]) - 1) / 2) * 165, 150, 'branco',
              contorno=26, largura_max=W - 160)
    texto(ctx, 'ENGENHARIA INVISÍVEL', W / 2, 1560, 64, 'amarelo', contorno=14, largura_max=W - 200)
    surf.write_to_png(str(saida))
    return Path(saida)


def main(argv=None):
    import argparse

    p = argparse.ArgumentParser(description='Pacote de postagem da série (E5) ou do quiz (E6)')
    p.add_argument('id')
    p.add_argument('--numero', type=int, default=None)
    p.add_argument('--capa', default=None, help='PNG de saída da capa')
    p.add_argument('--quadro', default=None, help='PNG do quadro do vídeo para fundo da capa')
    a = p.parse_args(argv)
    roteiro = json.loads((RAIZ / 'roteiros' / f'{a.id}.json').read_text(encoding='utf-8'))
    pacote_ = pacote_isso_aguenta(roteiro) if a.id == ISSO_AGUENTA['id'] else pacote(roteiro, a.numero)
    if a.capa:
        desenhar_capa(a.capa, pacote_['capa']['faixa_topo'], pacote_['capa']['gancho'], a.quadro)
        pacote_['capa_arquivo'] = a.capa
    print(json.dumps(pacote_, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
