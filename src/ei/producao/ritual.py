"""Ritual do canal (Carisma, item 2) — abertura, bordão, assinatura e veredito.

Decisão, pesquisa e regras de uso em ``docs/CARISMA_2_RITUAL.md``.
Bordão PROVISÓRIO "Oxe, bora fazer a conta" (alternativas em
``OPCOES_BORDAO``); o código não depende do texto.

Contrato, no mesmo espírito de ``mascote.py`` (item 1):
- opt-in por roteiro/cena: nenhum episódio existente importa este módulo,
  e ``estoque.versao()`` só o inclui (e o ``mascote.py`` que ele usa) no
  hash de quem o usa — vídeo homologado e hash de estoque não mudam.
  ``som.py`` e ``montagem.py`` NÃO são alterados (entram no hash de todos):
  a assinatura sonora é sintetizada aqui e misturada por
  ``mixar_assinatura()`` no sinal que o chamador já tem;
- a abertura não atrasa o hook: o título/gancho do episódio entra no
  quadro desde t=0, junto do mascote e do bordão — ritual é moldura do
  hook, não vinheta antes dele. Duração-alvo ~2 s (``DUR_ABERTURA``) e
  variante curta (~0,9 s) para hook de notícia urgente;
- assinatura visual = faixa de 4 cores da bandeira de Pernambuco
  (azul/amarelo/vermelho/verde, mesma paleta do mascote) + nome do canal;
  assinatura sonora = motivo curto procedural (batida de prancheta +
  arpejo de 5 notas), sem sample de terceiros — frequências e tempos em
  ``NOTAS_ABERTURA``/``NOTAS_FECHAMENTO``;
- fechamento com veredito: mascote na expressão ``veredito``, frase-padrão
  parametrizável, CTA de seguir e eco do bordão (gancho de loop para a
  abertura). Quem prova continua sendo a conta com fonte; o ritual só
  emoldura.
"""
import math
import wave
from pathlib import Path

import numpy as np

from . import H, W
from .desenho import (clamp, cor, ease_out_cubic, fundo, largura_texto, pop,
                      preencher, ret_arredondado, texto)
from .mascote import CORES, mascote

CX = W / 2

BORDAO_PROVISORIO = 'Oxe, bora fazer a conta'
# Bordão FALADO na voz atual (faber): "oxe" é gíria candidata em
# config/girias.json ("só com voz de sotaque nordestino; não cabe na voz
# atual") e o portão de gírias reprova roteiro com ela na fala. Então o
# bordão sonoro de agora é sem o "oxe" — e o lugar dele está marcado:
# quando a voz pernambucana for aprovada, troca-se BORDAO_FALADO por
# BORDAO_VOZ_NOVA e o status da gíria, sem tocar em cena nenhuma.
BORDAO_FALADO = 'Bora fazer a conta!'
BORDAO_VOZ_NOVA = 'Oxe, bora fazer a conta!'
OPCOES_BORDAO = (
    'Oxe, bora fazer a conta',      # provisório, usado na prova
    'Eita, aguenta ou não aguenta?',
    'Segura essa conta aí',
    'Bora conferir no prumo',
)
CANAL = 'ENGENHARIA INVISÍVEL'
CTA_PADRAO = 'Segue pra próxima conta'
FRASE_VEREDITO_PADRAO = 'Veredito: {veredito}'

DUR_ABERTURA = 2.0          # alvo: hook visível desde t=0, ritual cabe em ~2 s
DUR_ABERTURA_CURTA = 0.9    # variante p/ hook urgente: só faixa + mascote + título
DUR_FECHAMENTO = 2.6
VARIANTES = ('normal', 'curta')

# Faixa-assinatura: cores da bandeira de Pernambuco (docs/CARISMA_1_PERSONAGEM.md).
FAIXA_CORES = (CORES['camisa'], CORES['capacete'],
               CORES['acento_vermelho'], CORES['acento_verde'])

# Assinatura sonora (procedural, sem sample): batida seca de prancheta em
# t=0 + arpejo em ré maior (D5–F#5–A5–B5–D6), 5 notas simples e cantáveis
# com salto final distintivo. Cada nota: (frequência Hz, início s, duração s).
# Timbre: seno + harmônicos 2 (0,35) e 3 (0,12), ataque de 5 ms, queda
# exponencial. Pico normalizado em 0,55 para ficar sob a voz.
NOTAS_ABERTURA = (
    (587.33, 0.10, 0.16),    # D5
    (739.99, 0.22, 0.16),    # F#5
    (880.00, 0.34, 0.16),    # A5
    (987.77, 0.46, 0.16),    # B5
    (1174.66, 0.58, 0.42),   # D6 (salto final, cauda longa)
)
# Fechamento: mesmo motivo resolvendo para baixo (D6–A5–F#5–D5) — reconhece
# como o mesmo ritual e aponta de volta para a abertura (loop).
NOTAS_FECHAMENTO = (
    (1174.66, 0.10, 0.16),   # D6
    (880.00, 0.22, 0.16),    # A5
    (739.99, 0.34, 0.16),    # F#5
    (587.33, 0.46, 0.48),    # D5 (resolução, cauda longa)
)
DUR_ASSINATURA = 1.0
SR_PADRAO = 44100           # mesmo SR de som.py, sem importar/alterar som.py


def _quebra(ctx, s, tam, larg):
    linhas, atual = [], ''
    for p in s.split():
        cand = (atual + ' ' + p).strip()
        if atual and largura_texto(ctx, cand, tam) > larg:
            linhas.append(atual)
            atual = p
        else:
            atual = cand
    if atual:
        linhas.append(atual)
    return linhas


def faixa_assinatura(ctx, t, y=118, altura=26, canal=CANAL, nome=True):
    """Faixa de 4 cores PE entrando da esquerda + nome do canal à direita.

    É a assinatura visual: mesma faixa, mesmo lugar (topo, acima da área
    útil), episódio após episódio. ``nome=False`` desenha só a faixa
    (fechamento, onde o nome já está no CTA)."""
    k = ease_out_cubic(clamp(t / .45))
    larg = (W - 120) / len(FAIXA_CORES)
    for i, c in enumerate(FAIXA_CORES):
        # cada cor entra com atraso curto: varredura, não bloco estático
        ki = ease_out_cubic(clamp((t - i * .07) / .4))
        if ki <= 0:
            continue
        ctx.rectangle(60 + i * larg, y, larg * ki, altura)
        preencher(ctx, c, lw=0)
    # brilho viajando na faixa: movimento contínuo p/ QA de congelamento
    if k >= 1:
        bx = 60 + ((t * 260) % (W - 120))
        ctx.rectangle(bx, y, 46, altura)
        preencher(ctx, (1, 1, 1, .28), lw=0)
    if nome and canal:
        texto(ctx, canal, W - 60, y + altura + 44, 44, 'branco',
              ancora='direita', contorno=10)


def _balao(ctx, x, y, s, t, tam=64):
    """Balão de fala do bordão, com rabicho para o mascote e pop de entrada."""
    k = pop(t, .35)
    linhas = _quebra(ctx, s, tam, 560)
    w = max(largura_texto(ctx, l, tam) for l in linhas) + 84
    h = len(linhas) * tam * 1.12 + 56
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.move_to(-w / 2 + 40, h / 2 - 30)
    ctx.line_to(-w / 2 - 56, h / 2 + 46)         # rabicho, ponta p/ o mascote
    ctx.line_to(-w / 2 + 130, h / 2 - 6)
    ctx.close_path(); preencher(ctx, 'branco', lw=9)
    ret_arredondado(ctx, -w / 2, -h / 2, w, h, 42)
    preencher(ctx, 'branco', lw=9)
    for i, l in enumerate(linhas):
        texto(ctx, l, 0, (i - (len(linhas) - 1) / 2) * tam * 1.12, tam,
              '#14102A', contorno=0)
    ctx.restore()


def abertura(ctx, t, titulo='', bordao=BORDAO_FALADO, variante='normal',
             canal=CANAL, fundo_cena=True):
    """Entrada-ritual do Capitão (~2 s) SEM atrasar o gancho.

    O título/hook está no quadro desde t=0, grande, no topo. O Capitão
    entra PULANDO da esquerda (corpo inteiro, ~700 px), pousa com
    squash ao lado do objeto da cena, aponta para o hook e o balão traz
    o bordão no instante em que ele é FALADO (a voz entra após a
    assinatura sonora — ver montagem, hook capitao-opt-in). Na variante
    curta ele já nasce em posição, apontando, sem balão.
    ``fundo_cena=False`` desenha só a moldura sobre a cena do episódio."""
    if variante not in VARIANTES:
        raise ValueError(f'variante desconhecida: {variante!r} (use {VARIANTES})')
    if fundo_cena:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    faixa_assinatura(ctx, t, canal=canal)
    if titulo:
        k = pop(t, .35)
        ctx.save(); ctx.translate(CX, 330); ctx.scale(k, k); ctx.translate(-CX, -330)
        linhas = _quebra(ctx, titulo, 118, 940)
        for i, l in enumerate(linhas):
            texto(ctx, l, CX + 70, 330 + (i - (len(linhas) - 1) / 2) * 126, 118,
                  'amarelo', contorno=20, largura_max=W - 90)
        ctx.restore()
    if variante == 'curta':
        mascote(ctx, 304, 1500, 680, t, expressao='aposta', entrada=False,
                falando=True, olhar=(0, -.6))
        return
    # balão do bordão: entra com pop quando a voz do bordão começa
    # (~0,55 s, depois da batida da assinatura) e sai antes da conta
    if bordao and .45 < t < 2.6:
        _balao(ctx, 742, 952, bordao, t - .45, tam=62)
    # Capitão entra pulando: arco da esquerda até a posição, pouso com
    # squash é do próprio mascote (expressão aposta + pop de entrada)
    q = ease_out_cubic(clamp(t / .7))
    x = -240 + (304 + 240) * q
    arco = -190 * math.sin(math.pi * clamp(t / .7))
    mascote(ctx, x, 1500 + arco, 700, t, expressao='aposta', entrada=False,
            falando=.45 < t < 2.2, olhar=(0, -.7))


def fechamento(ctx, t, veredito, frase_padrao=FRASE_VEREDITO_PADRAO,
               cta=CTA_PADRAO, bordao=BORDAO_FALADO, canal=CANAL,
               fundo_cena=True):
    """Fechamento-ritual: Capitão em VITÓRIA comemorando, veredito
    carimbado grande, CTA pulsando e eco do bordão falado ("...de
    novo?") costurando com a abertura no loop. O veredito continua
    vindo do roteiro (conferido por fatos) — o ritual só emoldura."""
    if fundo_cena:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    faixa_assinatura(ctx, t, canal=canal)
    mascote(ctx, 262, 1500, 700, t, expressao='vitoria', entrada=False,
            falando=t > 1.6)
    frase = frase_padrao.format(veredito=veredito) if '{veredito}' in frase_padrao \
        else frase_padrao
    k = pop(max(0.0, t - .2), .4)
    ctx.save(); ctx.translate(648, 470); ctx.rotate(-.05); ctx.scale(k, k)
    linhas = _quebra(ctx, frase, 88, 740)
    meia = max(140, len(linhas) * 56 + 58)
    ret_arredondado(ctx, -430, -meia, 860, 2 * meia, 42)
    preencher(ctx, (0.05, 0.03, 0.16, .55), lw=0)
    ret_arredondado(ctx, -430, -meia, 860, 2 * meia, 42)
    preencher(ctx, None, lw=26, stroke=cor(CORES['capacete']))
    for i, l in enumerate(linhas):
        texto(ctx, l, 0, (i - (len(linhas) - 1) / 2) * 100, 88,
              CORES['capacete'], contorno=16, largura_max=800)
    ctx.restore()
    if cta and t > .7:
        kc = pop(t - .7, .35)
        pulso = 1 + .04 * math.sin(t * 6)
        ctx.save(); ctx.translate(690, 1140); ctx.scale(kc * pulso, kc * pulso)
        ret_arredondado(ctx, -320, -72, 640, 144, 72)
        preencher(ctx, CORES['acento_verde'], lw=11)
        texto(ctx, cta, 0, 0, 60, 'branco', contorno=12, largura_max=580)
        ctx.restore()
    if bordao and t > 1.5:
        eco = bordao.rstrip('!') + ' de novo?'
        _balao(ctx, 700, 880, eco, t - 1.5, tam=58)


# --------------------------------------------------------------------------
# Assinatura sonora procedural (sem sample de terceiros)
# --------------------------------------------------------------------------

def _batida_prancheta(sr):
    """Batida seca de prancheta: ruído curto determinístico + corpo grave."""
    dur = .07
    n = int(dur * sr)
    tt = np.arange(n) / sr
    rng = np.random.default_rng(20261227)     # semente fixa: som idêntico sempre
    ruido = rng.standard_normal(n)
    # passa-baixa simples (média móvel) p/ tirar o chiado agudo
    ruido = np.convolve(ruido, np.ones(24) / 24, mode='same')
    corpo = np.sin(2 * np.pi * 190 * tt) * np.exp(-tt / .018)
    return (ruido * 2.2 * np.exp(-tt / .012) + corpo) * .8


def _nota(freq, dur, sr):
    tt = np.arange(int(dur * sr)) / sr
    x = (np.sin(2 * np.pi * freq * tt)
         + .35 * np.sin(4 * np.pi * freq * tt)
         + .12 * np.sin(6 * np.pi * freq * tt))
    ataque = np.minimum(1, tt / .005)
    return x * ataque * np.exp(-tt / (dur * .45))


def assinatura_sonora(variante='abertura', sr=SR_PADRAO):
    """Sinal float mono da assinatura (~1,0 s, pico 0,55), determinístico.

    ``variante``: 'abertura' (arpejo subindo) ou 'fechamento' (mesmo
    motivo resolvendo). Compatível com o pipeline: mesmo SR de ``som.py``
    e formato float mono de ``som.mixar`` — misture com
    ``mixar_assinatura`` sem alterar ``som.py``/``montagem.py``."""
    if variante not in ('abertura', 'fechamento'):
        raise ValueError(f"variante desconhecida: {variante!r} "
                         "(use 'abertura' ou 'fechamento')")
    notas = NOTAS_ABERTURA if variante == 'abertura' else NOTAS_FECHAMENTO
    out = np.zeros(int(DUR_ASSINATURA * sr))
    batida = _batida_prancheta(sr)
    out[:len(batida)] += batida
    for freq, inicio, dur in notas:
        x = _nota(freq, dur, sr)
        i = int(inicio * sr)
        j = min(len(out), i + len(x))
        out[i:j] += x[:j - i]
    pico = np.max(np.abs(out)) or 1
    return out / pico * .55


def mixar_assinatura(mix, inicio_s, variante='abertura', ganho=1.0, sr=SR_PADRAO):
    """Devolve cópia de ``mix`` com a assinatura somada em ``inicio_s``.

    Não muta a entrada e estende o sinal se a assinatura passar do fim.
    Quem chama continua dono da normalização final (como em ``som.mixar``)."""
    x = assinatura_sonora(variante, sr=sr) * ganho
    i = max(0, int(inicio_s * sr))
    out = np.zeros(max(len(mix), i + len(x)))
    out[:len(mix)] += mix
    out[i:i + len(x)] += x
    return out


def escrever_wav_assinatura(caminho, variante='abertura', sr=SR_PADRAO):
    """Escreve a assinatura como WAV 16-bit mono (prova/escuta do titular)."""
    x = assinatura_sonora(variante, sr=sr)
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(caminho), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm)
    return caminho
