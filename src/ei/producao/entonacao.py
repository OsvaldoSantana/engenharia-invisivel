"""Entoação dirigida por cena (Carisma, item 7) — interface opt-in.

Decisão, pesquisa e regras em ``docs/CARISMA_7_ENTONACAO.md``.

O Piper não tem emoção, pitch, ênfase nem SSML: a direção de atuação
vem de segmentação, pausa explícita antes do payoff, ``length_scale``
por cena e ganho por cena (pesquisa de prosódia de 27/12/2026, fontes
no doc). ``noise_scale``/``noise_w`` NÃO são expressividade — ficam no
default da voz, nunca variam por intenção.

Formato do campo (schema, opcional, POR CENA):
    {"fala": "São cinco quilos pendurados numa alça fina só.",
     "entonacao": {"intencao": "payoff",
                   "texto_tts": "São cinco quilos, pendurados numa alça fina só.",
                   "pausa_antes_ms": 450}}        # overrides opcionais
    # forma curta equivalente: {"fala": ..., "intencao": "payoff"}
    # aliases aceitos (schema da pesquisa): intent, text_tts,
    # pause_before_ms, gain_db, pitch_st, length_scale.
- ``fala`` é o texto de exibição (legenda); ``texto_tts`` é o que vai
  ao Piper (pontuação de direção, número por extenso). Mesma contagem
  de palavras: a legenda casa palavra a palavra com o alinhamento.
- Overrides limitados às faixas conservadoras da pesquisa (FAIXAS);
  fora da faixa é erro de validação, não clamp silencioso.
- ``pitch_st`` é INTERFACE documentada e validada, ainda NÃO aplicada
  na síntese: pitch shift sem preservação de formantes arrisca
  artefato e desalinhamento; entra quando houver A/B cego aprovando
  (doc, seção Pitch). A direção aplicada registra ``pitch_aplicado``.
- Cena sem ``intencao``/``entonacao`` = comportamento legado idêntico:
  ``voz.Voz.falar`` nem chama este módulo, e o hash de estoque de quem
  não usa entonação não muda (hook marcado em voz.py/montagem.py fora
  do hash, mesmo princípio dos módulos OPCIONAIS de estoque.py).
- Pausa do humor (item 5): na cena de payoff com humor, se a direção
  não declara ``pausa_antes_ms``, a síntese consome
  ``humor.pausa_antes_payoff_ms`` (350–600 ms) via ``cena_efetiva``.
"""
import math
import re

from .roteiro import RoteiroInvalido

# Mapa intenção -> parâmetros conservadores (pesquisa §4.2, adaptado:
# length_scale absoluto; o legado usa base 0,92 + ajustes em voz.py,
# então cena dirigida soa um pouco mais pausada que o legado — é o
# contraste hook/payoff da pesquisa, não um acidente).
#   length_scale: <1 rápido, >1 pausado | pausa_antes_ms: silêncio
#   explícito antes da fala | ganho_db: pós, com teto anti-clip |
#   pitch_st: interface (não aplicado na v1, ver docstring).
INTENCOES = {
    'gancho':   {'length_scale': 0.94, 'pausa_antes_ms': 0,
                 'ganho_db': 1.0, 'pitch_st': 0.5},
    'pergunta': {'length_scale': 0.96, 'pausa_antes_ms': 150,
                 'ganho_db': 0.5, 'pitch_st': 0.5},
    'contexto': {'length_scale': 0.98, 'pausa_antes_ms': 200,
                 'ganho_db': 0.0, 'pitch_st': 0.0},
    'tensao':   {'length_scale': 0.94, 'pausa_antes_ms': 200,
                 'ganho_db': 0.5, 'pitch_st': 0.0},
    'conta':    {'length_scale': 1.00, 'pausa_antes_ms': 250,
                 'ganho_db': 0.0, 'pitch_st': 0.0},
    'suspense': {'length_scale': 1.08, 'pausa_antes_ms': 450,
                 'ganho_db': 0.5, 'pitch_st': -0.5},
    'payoff':   {'length_scale': 1.10, 'pausa_antes_ms': 400,
                 'ganho_db': 1.5, 'pitch_st': 0.5},
    'veredito': {'length_scale': 1.06, 'pausa_antes_ms': 300,
                 'ganho_db': 1.0, 'pitch_st': 0.0},
    'ironia':   {'length_scale': 1.04, 'pausa_antes_ms': 300,
                 'ganho_db': 0.0, 'pitch_st': -0.5},
    'cta':      {'length_scale': 1.00, 'pausa_antes_ms': 300,
                 'ganho_db': 0.5, 'pitch_st': 0.0},
    'neutro':   {'length_scale': 0.98, 'pausa_antes_ms': 200,
                 'ganho_db': 0.0, 'pitch_st': 0.0},
}
# Aliases da pesquisa/inglês -> intenção canônica.
ALIASES = {'hook': 'gancho', 'curiosidade': 'pergunta',
           'setup': 'contexto', 'escalada': 'tensao',
           'virada': 'suspense', 'revelacao': 'payoff',
           'fecho': 'cta', 'loop': 'cta'}
# Faixas de override (pesquisa: length 0,90–1,15 narração, payoff até
# 1,15; pausa dramática 350–600; ganho ±1–2 dB; pitch ±0,5–1 st).
FAIXAS = {'length_scale': (0.88, 1.18), 'pausa_antes_ms': (0, 700),
          'ganho_db': (-3.0, 3.0), 'pitch_st': (-1.0, 1.0)}
_CHAVES = {'intencao', 'intent', 'texto_tts', 'text_tts', 'length_scale',
           'pausa_antes_ms', 'pause_before_ms', 'ganho_db', 'gain_db',
           'pitch_st'}
_ALIAS_CHAVE = {'intent': 'intencao', 'text_tts': 'texto_tts',
                'pause_before_ms': 'pausa_antes_ms', 'gain_db': 'ganho_db'}
# Segmentação (pesquisa): frase de 6–14 palavras; curta de ênfase é
# ferramenta legítima no payoff/veredito/suspense. Aviso, nunca erro.
PALAVRAS_MIN, PALAVRAS_MAX = 6, 14
_CURTA_OK = {'payoff', 'veredito', 'suspense', 'gancho'}


def tem_direcao(cena):
    return bool(cena.get('entonacao') or cena.get('intencao')
                or cena.get('intent'))


def _numero(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)


def direcao_da_cena(cena, falha=None):
    """Normaliza a direção da cena -> dict determinístico ou None.

    ``falha(msg)`` levanta o erro do chamador; sem ela, ValueError.
    """
    def erro(msg):
        if falha:
            falha(msg)
        raise ValueError(msg)
    bruto = cena.get('entonacao')
    if bruto is None and not (cena.get('intencao') or cena.get('intent')):
        return None
    if bruto is None:
        bruto = {}
    if not isinstance(bruto, dict):
        erro('entonacao deve ser objeto {"intencao": ..., ...}')
    extras = set(bruto) - _CHAVES
    if extras:
        erro(f'entonacao: chaves desconhecidas {sorted(extras)} '
             f'(aceitas: {sorted(_CHAVES)})')
    d = {_ALIAS_CHAVE.get(k, k): v for k, v in bruto.items()}
    intencao = d.get('intencao') or cena.get('intencao') \
        or cena.get('intent')
    if not intencao:
        erro('entonacao sem intencao: declare a intenção da cena '
             f'({sorted(INTENCOES)})')
    intencao = ALIASES.get(str(intencao).lower(), str(intencao).lower())
    if intencao not in INTENCOES:
        erro(f'intencao {intencao!r} desconhecida '
             f'(catálogo: {sorted(INTENCOES)}; aliases: {sorted(ALIASES)})')
    out = {'intencao': intencao, **INTENCOES[intencao],
           'texto_tts': d.get('texto_tts'), 'overrides': []}
    for chave, (lo, hi) in FAIXAS.items():
        if chave in d:
            v = d[chave]
            if not _numero(v) or not lo <= v <= hi:
                erro(f'entonacao.{chave}={v!r} fora da faixa '
                     f'conservadora {lo}..{hi} (docs/CARISMA_7_ENTONACAO.md)')
            out[chave] = v
            out['overrides'].append(chave)
    out['pausa_antes_ms'] = int(round(out['pausa_antes_ms']))
    texto = out['texto_tts']
    if texto is not None:
        if not isinstance(texto, str) or not texto.strip():
            erro('entonacao.texto_tts vazio')
        if re.search(r'[<>\*_`#]|\d', texto):
            erro('entonacao.texto_tts com SSML/markdown/algarismo: o '
                 'Piper lê isso como fonema; número por extenso, '
                 'direção por pausa/parâmetro, não por marca no texto')
        if len(texto.split()) != len(cena.get('fala', '').split()):
            erro('entonacao.texto_tts com contagem de palavras diferente '
                 'da fala (legenda casa palavra a palavra): '
                 f"{len(texto.split())} != {len(cena.get('fala', '').split())}")
    return out


def avisos_da_cena(cena, i=0):
    """Avisos de segmentação/escrita p/ o Piper (só cena dirigida)."""
    d = direcao_da_cena(cena)
    if d is None:
        return []
    from .voz import frases
    avisos = []
    texto = d['texto_tts'] or cena.get('fala', '')
    for f in frases(texto):
        n = len(f.split())
        if n > PALAVRAS_MAX:
            avisos.append(f'cena {i}: frase de {n} palavras '
                          f'(segmentação {PALAVRAS_MIN}–{PALAVRAS_MAX}; '
                          'quebre em duas cenas/frases)')
        elif n < 3 and d['intencao'] not in _CURTA_OK:
            avisos.append(f'cena {i}: frase de {n} palavra(s) fora de '
                          'payoff/veredito/suspense/gancho lê como '
                          'tropeço, não ênfase')
    if re.search(r'…|\.\.\.|—', texto):
        avisos.append(f'cena {i}: reticências/travessão no texto do '
                      'Piper têm efeito não verificado em pt-BR; use '
                      'pausa_antes_ms e deixe a marca só na legenda')
    if re.search(r'\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{4,}\b', texto):
        avisos.append(f'cena {i}: MAIÚSCULAS não criam ênfase no Piper '
                      '(risco de soletração); ênfase = frase curta + '
                      'pausa + ganho, caixa alta só na tela')
    if i == 0 and d['pausa_antes_ms'] > 0:
        avisos.append('cena 0: pausa antes do gancho atrasa o hook '
                      '(começa no frame 1); pausa_antes_ms=0 no gancho')
    return avisos


def validar(r):
    """Valida a entonação de todas as cenas. Devolve avisos (segmentação
    e afins); levanta RoteiroInvalido em schema/faixa. Roteiro sem
    nenhuma cena dirigida (legado) = silêncio total, sem aviso."""
    avisos = []
    for i, cena in enumerate(r.get('cenas', [])):
        def falha(msg, i=i):
            raise RoteiroInvalido(f"{r.get('id', '?')}: cena {i}: {msg}")
        direcao_da_cena(cena, falha)
        avisos += avisos_da_cena(cena, i)
    # Humor (item 5): pausa cômica e pausa de entonação na mesma cena
    # de payoff têm de contar a mesma história.
    if r.get('humor'):
        from . import humor
        i = r['humor'].get('cena_payoff')
        if isinstance(i, int) and 0 <= i < len(r.get('cenas', [])):
            d = direcao_da_cena(r['cenas'][i])
            pausa_humor = humor.pausa_antes_payoff_ms(r)
            if d and 'pausa_antes_ms' in d['overrides'] \
                    and d['pausa_antes_ms'] != pausa_humor:
                avisos.append(
                    f'cena {i}: pausa_antes_ms={d["pausa_antes_ms"]} '
                    f'difere da pausa do humor ({pausa_humor} ms); a '
                    'síntese usa a da entonação — alinhe as duas')
    return avisos


def plano(r):
    """Direção efetiva por cena (None = legado), já com a pausa do
    humor consumida na cena de payoff sem override de pausa."""
    return [direcao_da_cena(cena_efetiva(r, i, c))
            for i, c in enumerate(r.get('cenas', []))]


def cena_efetiva(roteiro, i, cena):
    """Cena como a síntese a vê: sem direção, a própria cena (legado);
    com direção na cena de payoff do humor e sem override de pausa,
    injeta ``humor.pausa_antes_payoff_ms`` (interface do item 5)."""
    if not tem_direcao(cena) or not roteiro.get('humor'):
        return cena
    if roteiro['humor'].get('cena_payoff') != i:
        return cena
    d = direcao_da_cena(cena)
    if 'pausa_antes_ms' in d['overrides']:
        return cena
    from . import humor
    ent = dict(cena.get('entonacao') or {})
    ent.setdefault('intencao', d['intencao'])
    ent['pausa_antes_ms'] = humor.pausa_antes_payoff_ms(roteiro)
    return {**cena, 'entonacao': ent}


def fator_pitch(pitch_st):
    """Fator de frequência de ``pitch_st`` semitons (interface v1:
    validado e registrado, ainda não aplicado — ver docstring)."""
    return 2 ** (pitch_st / 12)


def aplicar_ganho(pcm, ganho_db):
    """Ganho por cena em int16 com teto anti-clip. Devolve
    (pcm, ganho_efetivo_db): se o pico estouraria, o ganho é reduzido
    até caber em 0,98 FS e o efetivo é o que vale no registro."""
    import numpy as np
    if not ganho_db:
        return pcm, 0.0
    x = np.frombuffer(pcm, dtype='<i2').astype(np.float64)
    if not len(x):
        return pcm, 0.0
    fator = 10 ** (ganho_db / 20)
    pico = np.max(np.abs(x)) / 32768
    if pico * fator > 0.98:
        fator = 0.98 / pico if pico else fator
    y = np.clip(np.trunc(x * fator), -32768, 32767).astype('<i2')
    return y.tobytes(), round(20 * math.log10(fator), 3) if fator else 0.0


def sintetizar(voz, cena):
    """Sintetiza uma cena dirigida com a ``Voz`` do pipeline.

    Mesmo contrato de ``Voz.falar``: (pcm int16 mono 22050 Hz,
    ([(palavra, t0, t1)], aproximado)). Diferenças do legado, só aqui:
    texto_tts no lugar da fala, length_scale da intenção,
    normalize_audio=False + compensação própria de pico para −2 dBFS
    (sem ela a cena dirigida sai ~6 dB abaixo da legada normalizada —
    medido na prova do item; o headroom de 2 dB é onde o ganho da
    intenção mora), trim do silêncio inicial do Piper (~0,22 s
    medidos) para ``pausa_antes_ms`` ser a pausa percebida (+40 ms de
    respiro), pausa explícita antes e ganho pós com teto.
    noise_scale/noise_w: default da voz, intactos.
    A direção aplicada fica em ``voz.ultima_direcao`` p/ registro/QA.
    """
    from ..audiovisual import RATE, word_starts
    from .voz import aplicar_pronuncia, frases, tempos_palavras
    d = direcao_da_cena(cena)
    if d is None:                       # defesa: hook já filtra
        return voz.falar(cena['fala'])
    texto = d['texto_tts'] or cena['fala']
    lista = frases(texto)
    pecas, pos, aprox_total, palavras_out = [], 0, False, []
    exibidas = cena['fala'].split()
    cursor = 0
    for i, f in enumerate(lista):
        falada = aplicar_pronuncia(f, voz.lex)
        cfg = voz._cfg(length_scale=d['length_scale'],
                       normalize_audio=False)
        ini_frase, ws_frase = pos, []
        for ch in voz.voice.synthesize(falada, syn_config=cfg,
                                       include_alignments=True):
            audio = ch.audio_int16_bytes
            if ch.phoneme_alignments:
                ws, _ = word_starts(ch.phoneme_alignments, pos)
                ws_frase += ws
            pecas.append(audio)
            pos += len(audio) // 2
        n = len(f.split())
        tempos, aprox = tempos_palavras(exibidas[cursor:cursor + n],
                                        ws_frase, pos, ini_frase)
        palavras_out += tempos
        aprox_total |= aprox
        cursor += n
        if i < len(lista) - 1:
            from .voz import PAUSA
            sil = b'\0\0' * round(PAUSA.get(f[-1:], PAUSA['']) * RATE)
            pecas.append(sil)
            pos += len(sil) // 2
    bruto = b''.join(pecas)
    # Trim do silêncio inicial: mantém 40 ms antes da 1ª palavra.
    corte = 0
    if palavras_out:
        corte = max(0, int(palavras_out[0][1] * RATE) - round(.04 * RATE))
        bruto = bruto[corte * 2:]
    pausa = b'\0\0' * round(d['pausa_antes_ms'] / 1000 * RATE)
    desloc = (len(pausa) // 2 - corte) / RATE
    palavras_out = [(p, a + desloc, b + desloc)
                    for p, a, b in palavras_out]
    # Compensação de pico p/ −2 dBFS + ganho da intenção (teto 0,98 FS).
    import numpy as np
    x = np.frombuffer(bruto, dtype='<i2').astype(np.float64)
    pico_db = 20 * math.log10(np.max(np.abs(x)) / 32768) if len(x) \
        and np.max(np.abs(x)) else -2.0
    compensacao = round(-2.0 - pico_db, 3)
    pcm, ganho_efetivo = aplicar_ganho(pausa + bruto,
                                       compensacao + d['ganho_db'])
    voz.ultima_direcao = {**d, 'ganho_compensacao_db': compensacao,
                          'ganho_efetivo_db': ganho_efetivo,
                          'pitch_aplicado': False,
                          'fator_pitch': round(fator_pitch(d['pitch_st']), 4)}
    return pcm, (palavras_out, aprox_total)
