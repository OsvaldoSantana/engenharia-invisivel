"""Portão de contas e números do roteiro. NÃO confere se a frase é verdadeira: isso é do QA independente.

O que ele garante, por código:
- cada resultado tem fórmula, refeita aqui a partir das entradas, sem ciclo e com tolerância fixa (o roteiro não escolhe);
- a conta é feita no SI e convertida aqui: dimensão e escala fecham (1.000 kg é 1 t, não 1.000 t);
- cada número falado ou mostrado bate, em valor e unidade, com uma grandeza declarada para aquela cena;
- cada entrada tem fonte ou é declarada hipótese;
- frase que parece garantia de segurança só passa se estiver em "frases_sensiveis" com o texto exato, e vai para o revisor.

    "entradas":   {"agua": {"valor": 1000, "unidade": "L", "hipotese": "caixa cheia"}}
    "resultados": {"massa": {"valor": 1000, "unidade": "kg", "formula": "agua * densidade"}}
    "afirmacoes": [{"id": "A1", "cenas": [3], "diz": ["agua", "massa"]},
                   {"id": "A2", "cenas": [21], "compara": "a / b", "maior_que": 0.5, "menor_que": 1}]
Limite conhecido: número escrito dentro do código do desenho não é lido aqui.
"""
import ast
import math
import operator
import re

from .girias import _sem_acento

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow}
TOL_CONTA, ARREDONDA_MAX = .01, .10
CHAVES = {'id', 'cenas', 'diz', 'fontes', 'hipotese', 'compara', 'maior_que', 'menor_que'}
SO_DESENHO = {'flecha', 'curvas', 'forcas', 'caminho', 'tam', 'a', 'pende', 'amp', 'ritmo', 'fase', 'fundo', 'n', 'px'}      # posição e movimento, não informação
CAMPO_UNIDADE = {'percentual': '%', 'kg': 'kg', 'ml': 'mL', 'lado_m': 'm', 'diametro_m': 'm'}
GARANTIA = [r'\b(sustenta|aguenta|resiste|suporta)\w*\b', r'\bsegur[ao]s?\b', r'\bgarant\w+', r'\bcerteza\b', r'\b(nenhum|sem|nao tem|nao ha) (risco|perigo)\b',
            r'(?<!nem )\b(nunca|jamais|sempre)\b', r'\bnao (cai|desaba|quebra|apresenta)\b', r'\b(quase )?nem sente\b', r'\bmargem de seguranca\b', r'\bde boa\b',
            r'\b(da pra|pode|podem) (colocar|apoiar|instalar|botar|cortar|tirar|remover|furar|subir|quebrar)\b', r'\bsem (precisar de )?engenheiro\b']

_U = {'zero': 0, 'um': 1, 'uma': 1, 'dois': 2, 'duas': 2, 'tres': 3, 'quatro': 4, 'cinco': 5, 'seis': 6, 'sete': 7, 'oito': 8, 'nove': 9, 'dez': 10, 'onze': 11,
      'doze': 12, 'treze': 13, 'catorze': 14, 'quatorze': 14, 'quinze': 15, 'dezesseis': 16, 'dezessete': 17, 'dezoito': 18, 'dezenove': 19, 'vinte': 20,
      'trinta': 30, 'quarenta': 40, 'cinquenta': 50, 'sessenta': 60, 'setenta': 70, 'oitenta': 80, 'noventa': 90, 'cem': 100, 'cento': 100}
_U.update({f'{r}{g}': v for r, v in (('duzent', 200), ('trezent', 300), ('quatrocent', 400), ('quinhent', 500), ('seiscent', 600), ('setecent', 700),
                                    ('oitocent', 800), ('novecent', 900)) for g in ('os', 'as')})
_ESC = {'mil': 1e3, 'milhao': 1e6, 'milhoes': 1e6, 'bilhao': 1e9, 'bilhoes': 1e9, 'trilhao': 1e12, 'trilhoes': 1e12}
_FRACAO = {'metade': .5, 'dobro': 2, 'triplo': 3, 'quadruplo': 4}
UNIDADES = [('kgf.cm', r'kgf[·.]cm'), ('N.m', r'n[·.]m'), ('kgf', r'quilos? de forca|kgf'), ('tf', r'toneladas? de forca|tf'), ('kg', r'quilos?|kg'), ('t', r'toneladas?|t'), ('mL', r'mililitros?|ml'), ('L', r'litros?|l'),
            ('m3', r'metros? cubicos?|m³'), ('m2', r'metros? quadrados?|m²'), ('cm2', r'centimetros? quadrados?|cm²'), ('cm', r'centimetros?|cm'), ('mm', r'milimetros?|mm'),
            ('m', r'metros? por segundo|m/s|metros?|m'), ('km', r'quilometros? por hora|km/h|quilometros?|km'), ('kPa', r'quilopascal|quilopascais|kpa'), ('kW', r'quilowatts?|kw'), ('W', r'watts?|w'), ('kV', r'quilovolts?|kv'), ('V', r'volts?|v'),
            ('A', r'amperes?'), ('Hz', r'hertz|hz'), ('g', r'gramas?|g'), ('h', r'horas?|h'), ('min', r'minutos?|min'), ('s', r'segundos?|s'), ('dia', r'dias?'), ('ano', r'anos?'), ('C', r'graus?|°c'), ('%', r'por ?cento|%'), ('x', r'vezes|×|x')]
DENOMINADOR = {'m2': r'metro quadrado|m²', 'cm2': r'centimetro quadrado|cm²', 'm': r'cada metro|por metro|por m\b', 'L': r'litro', 'dia': r'\bdia\b', 'h': r'\bhora\b|/h\b', 's': r'\bsegundo\b|/s\b', 'min': r'\bminuto\b|/min\b', 'ano': r'\bano\b', 'm3': r'metro cubico|m³', 'pessoa': r'pessoa|pum'}


# medidas que o canal não usa: contam como número mesmo com 'uma', 'duas' e 'meia', e nunca batem
OUTRAS = re.compile(r'(libra|onca|arroba|saca|grama|miligrama|quintal|newton|quilonewton|pascal|quilopascal|megapascal|bar|atmosfera|joule|quilojoule|caloria|quilocaloria|watt|quilowatt|megawatt|'
                    r'cavalo|volt|quilovolt|ampere|hertz|polegada|pe|jarda|milha|quilometro|hectare|alqueire|galao|hora|minuto|segundo|semana|mes|ano|seculo|kelvin|fahrenheit|no)(s|es|oes)?')


def _conta(u):
    """Unidade de verdade, conhecida ou não. 'um cubo' e 'uma pessoa' não são medida."""
    return bool(u) and (u[0] != '?' or u[1:] in ('pes', 'meses', 'galoes') or bool(OUTRAS.fullmatch(u[1:])))


# palavras que podem vir depois de um número sem serem unidade
LIGACAO = set('a as o os e de do da dos das no na nos nas em por pra para com que mais menos cada ja se ou ao tambem'.split())
MEDIDA = {'lado', 'largura', 'diametro', 'altura', 'fundura', 'comprimento', 'vao'}


def _unidade(resto):
    """Unidade logo depois do número; '?palavra' se for um nome que não é unidade conhecida; None se não houver nada."""
    for u, p in UNIDADES:
        if re.match(rf'\s*(de\s+)?({p})(?![a-z0-9²³])', resto):
            return u
    m = re.match(r'\s*(?:de\s+)?([a-z]+)', resto)
    return f'?{m.group(1)}' if m and m.group(1) not in LIGACAO | MEDIDA else None


def numeros_falados(fala):
    """[(valor, unidade ou None)] dos números por extenso. 'Um' e 'dois' só contam com unidade ou escala ao lado."""
    s = _sem_acento(fala).replace('por cento', 'porcento'); ts = [(m.group(), m.start(), m.end()) for m in re.finditer(r'[a-z]+|[^\sa-z]', s)]; out = []; i = 0
    while i < len(ts):
        w = ts[i][0]
        if w in ('meia', 'meio'):      # meia tonelada; 'no meio da tábua' não é número
            u = _unidade(s[ts[i][2]:])
            if _conta(u):
                out.append((.5, u))
            i += 1; continue
        if w in _FRACAO:
            out.append((_FRACAO[w], None)); i += 1; continue
        if w not in _U and w != 'mil':
            i += 1; continue
        total, parte, j, usou = 0.0, 0.0, i, False
        while j < len(ts):
            w = ts[j][0]
            if w in _U:
                parte += _U[w]; usou = True; j += 1
            elif w in _ESC:
                fator = _ESC[w]; j += 1
                while j + 1 < len(ts) and ts[j][0] == 'de' and ts[j + 1][0] in _ESC:      # bilhões de bilhões
                    fator *= _ESC[ts[j + 1][0]]; j += 2
                total += (parte or 1) * fator; parte = 0; usou = True
            elif w == 'e' and j + 1 < len(ts) and (ts[j + 1][0] in _U or ts[j + 1][0] in _ESC) and usou:
                j += 1
            else:
                break
        v = total + parte
        if j + 1 < len(ts) and ts[j][0] == 'e' and ts[j + 1][0] in ('meia', 'meio'):      # duas e meia
            v += .5; j += 2
        fim = ts[j - 1][2]; u = _unidade(s[fim:])
        if u and u[0] != '?' and (q := re.match(r'\s*(?:de\s+)?[a-z]+(?:\s+(?:cubicos?|quadrados?|de forca))?\s+e\s+mei[ao]\b', s[fim:])):      # duas toneladas e meia
            v += .5
            while j < len(ts) and ts[j][1] < fim + q.end():
                j += 1
        m = re.match(r'\s*metros? e ([a-z]+(?: e [a-z]+)?)', s[fim:]) if u == 'm' else None
        cent = sum(_U.get(x, 0) for x in m.group(1).split() if x != 'e') if m and all(x in _U for x in m.group(1).split() if x != 'e') else 0
        if cent:      # "um metro e dezesseis"
            v += cent / 100
            while j < len(ts) and ts[j][1] < fim + m.end():
                j += 1
        if v not in (1, 2) or _conta(u) or j - i > 1:
            out.append((v, u))
        i = j
    return out


def numeros_na_tela(v):
    """[(valor, unidade ou None)] do que a cena mostra. Numeração de etapa ('ROUND 1', '3. CAVAR') não é dado."""
    out = []

    def texto(s):
        s = _sem_acento(s)
        s = re.sub(r'^\s*((round|bonus|passo)\s*\d+\s*(:|$)|\d+\.\s)', ' ', s)      # tira só a numeração da etapa
        for m in re.finditer(r'(?<![a-z₀-₉\d])\d{1,3}(?:\.\d{3})+(?!\d)|(?<![a-z\d])\d+(?:,\d+)?', s):
            x = float(m.group().replace('.', '').replace(',', '.')); resto = s[m.end():]
            for e in re.findall(r'milhao|milhoes|bilhao|bilhoes|trilhoes|\bmil\b', re.match(r'(?:\s+(?:de\s+)?(?:mil|milhao|milhoes|bilhao|bilhoes|trilhoes)\b)*', resto).group()):
                x *= _ESC[e]
            out.append((x, _unidade(re.sub(r'^(?:\s+(?:de\s+)?(?:mil|milhao|milhoes|bilhao|bilhoes|trilhoes)\b)+', '', resto))))

    def anda(k, x):
        if k in SO_DESENHO or (v.get('tipo') == 'foto' and k in ('centro', 'altura')) or k.startswith('_') or isinstance(x, bool):
            return
        if isinstance(x, (int, float)):
            suf = str(v.get('sufixo', '')) if k == 'valor' else ''
            if re.match(r'\s*(mil|milh|bilh|trilh)', _sem_acento(suf)):      # 8 + ' BILHÕES'
                return texto(f'{x:g}'.replace('.', ',') + suf)
            if not (k == 'andares' and x == 0):
                out.append((float(x), CAMPO_UNIDADE.get(k) or (_unidade(_sem_acento(suf)) if suf.strip() else None)))
        elif isinstance(x, str) and k not in ('tipo', 'modo', 'cor', 'forma', 'peca', 'posicao', 'arquivo', 'sufixo'):
            texto(x)
        elif isinstance(x, (list, tuple)):
            for y in x:
                anda(k, y)
    for k, x in v.items():
        if k != 'gases':
            anda(k, x)
    return out


def _nomes(expr):
    return {n.id for n in ast.walk(ast.parse(expr, mode='eval')) if isinstance(n, ast.Name)}


_M, _F, _P = {'M': 1}, {'M': 1, 'L': 1, 'T': -2}, {'M': 1, 'L': -1, 'T': -2}
_E, _W, _V = {'M': 1, 'L': 2, 'T': -2}, {'M': 1, 'L': 2, 'T': -3}, {'M': 1, 'L': 2, 'T': -3, 'I': -1}      # energia, potência, tensão elétrica
# unidade -> (dimensão, quanto vale no SI)
BASE = {'kg': (_M, 1), 't': (_M, 1e3), 'g': (_M, 1e-3), 'Tg': (_M, 1e9), 'kgf': (_F, 9.80665), 'tf': (_F, 9806.65), 'N': (_F, 1), 'm': ({'L': 1}, 1), 'cm': ({'L': 1}, .01),
        'mm': ({'L': 1}, .001), 'L': ({'L': 3}, .001), 'mL': ({'L': 3}, 1e-6), 's': ({'T': 1}, 1), 'dia': ({'T': 1}, 86400), 'ano': ({'T': 1}, 365 * 86400), 'C': ({'K': 1}, 1),
        'Pa': (_P, 1), 'kPa': (_P, 1e3), 'MPa': (_P, 1e6), 'GPa': (_P, 1e9), 'km': ({'L': 1}, 1e3), 'h': ({'T': 1}, 3600), 'min': ({'T': 1}, 60), 'Hz': ({'T': -1}, 1),
        'J': (_E, 1), 'kJ': (_E, 1e3), 'W': (_W, 1), 'kW': (_W, 1e3), 'MW': (_W, 1e6), 'A': ({'I': 1}, 1), 'V': (_V, 1), 'kV': (_V, 1e3)}
CONTAGEM = {'1', 'x', 'fração', 'pessoas', 'pessoa', 'vezes', 'andares', 'tábuas', 'carros', 'meses', 'data', 'gotas', 'baldes', 'caixas', 'patas', 'degraus', 'camadas', 'voltas', 'elefantes', 'caminhões', 'prédios', 'copos', 'piscinas', 'furos', 'cabos', 'fios', 'pontes', 'banhos', 'folhas', 'dobras', 'lados', 'barras', 'tijolos', 'garrafas', 'roldanas', 'passos', 'quadras', 'estádios', 'geladeiras', 'motos', 'pisos'}


def _junta(a, b, k=1):
    out = {d: a.get(d, 0) + k * b.get(d, 0) for d in set(a) | set(b)}
    return {d: v for d, v in out.items() if abs(v) > 1e-9}


def escala(unidade):
    """'kgf/cm2' -> (dimensão, valor no SI). 'kgf.cm' é produto."""
    dim, fator = {}, 1.0; partes = unidade.split('/')
    for lado, p in [(1, x) for x in partes[0].split('.')] + [(-1, x) for x in partes[1:]]:
        if p in CONTAGEM:
            continue
        if p == '%':
            fator *= .01 ** lado; continue
        m = re.fullmatch(r'([^\d]+?)(\d*)', p)
        if not m or m.group(1) not in BASE:
            raise ValueError(f'unidade desconhecida: {unidade}')
        d, f = BASE[m.group(1)]; n = lado * int(m.group(2) or 1); dim = _junta(dim, d, n); fator *= f ** n
    return dim, fator


def calcular(expr, nomes):
    """Conta em SI. `nomes` traz (valor no SI, dimensão). Devolve o mesmo par. O roteiro não escreve fator de conversão."""
    def v(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return float(n.value), {}
        if isinstance(n, ast.Name):
            return nomes[n.id]
        if not isinstance(n, ast.BinOp) or type(n.op) not in OPS:
            raise ValueError(f'conta não permitida: {expr}')
        (x, a), (y, b) = v(n.left), v(n.right)
        if isinstance(n.op, ast.Pow):
            if b:
                raise ValueError('expoente com unidade')
            d = {k: e * y for k, e in a.items() if abs(e * y) > 1e-9}
        elif isinstance(n.op, (ast.Add, ast.Sub)):
            if a != b:
                raise ValueError('soma de grandezas diferentes')
            d = a
        else:
            d = _junta(a, b, 1 if isinstance(n.op, ast.Mult) else -1)
        return OPS[type(n.op)](x, y), d
    x, d = v(ast.parse(expr, mode='eval').body)
    if isinstance(x, complex) or not math.isfinite(x):
        raise ValueError('resultado impossível')
    return x, d


def _num(x):
    return type(x) in (int, float) and math.isfinite(x)


def _si(g):
    dim, fator = escala(g[1])
    return g[0] * fator, dim


def grandezas(c):
    """Refaz os resultados na ordem das dependências. Devolve ({nome: (valor, unidade)}, erros)."""
    erros, out, fontes = [], {}, c.get('fontes') or []; ent, res = c.get('entradas') or {}, c.get('resultados') or {}
    for k, e in ent.items():
        if not isinstance(e, dict) or not _num(e.get('valor')) or not isinstance(e.get('unidade'), str) or set(e) - {'valor', 'unidade', 'fonte', 'hipotese'}:
            erros.append(f'entrada {k}: fora do formato'); continue
        if type(e.get('fonte')) is not int and not str(e.get('hipotese') or '').strip():
            erros.append(f'entrada {k}: sem fonte nem hipótese declarada')
        if type(e.get('fonte')) is int and not 0 <= e['fonte'] < len(fontes):
            erros.append(f'entrada {k}: fonte inexistente')
        try:
            escala(e['unidade'])
        except ValueError as x:
            erros.append(f'entrada {k}: {x}'); continue
        out[k] = (float(e['valor']), e['unidade'])
    si = {k: _si(v) for k, v in out.items()} | {'pi': (math.pi, {})}; faltam = {}
    for k, r in res.items():
        if k in ent or not isinstance(r, dict) or not _num(r.get('valor')) or not isinstance(r.get('unidade'), str) or set(r) - {'valor', 'unidade', 'formula'}:
            erros.append(f'resultado {k}: fora do formato'); continue
        try:
            usa = _nomes(r.get('formula') or '') - {'pi'}
        except SyntaxError:
            usa = set()
        if not usa:
            erros.append(f'resultado {k}: a fórmula não usa nenhuma entrada'); continue
        faltam[k] = usa
    while faltam:
        prontos = [k for k, usa in faltam.items() if usa <= set(si)]
        if not prontos:
            erros += [f'resultado {k}: depende de si mesmo ou de nome inexistente' for k in faltam]; break
        for k in prontos:
            del faltam[k]; r = res[k]
            try:
                x, d = calcular(r['formula'], si); dim, fator = escala(r['unidade'])
                if {k_: round(e, 6) for k_, e in d.items()} != dim:
                    raise ValueError(f'a fórmula não dá {r["unidade"]}')
            except (ValueError, KeyError, ZeroDivisionError, OverflowError) as e:
                erros.append(f'resultado {k}: {e or type(e).__name__}'); continue
            x /= fator
            if not math.isclose(x, r['valor'], rel_tol=TOL_CONTA):
                erros.append(f'resultado {k}: a conta dá {x:.5g} {r["unidade"]}, o roteiro diz {r["valor"]:.5g}')
            out[k] = (x, r['unidade']); si[k] = _si(out[k])
    return out, erros


def arredonda_para(dito, valor):
    """O dito é um arredondamento do valor: 1 ou 2 algarismos (erro até 10%) ou 3 a 5. "999" não serve para 1.000."""
    if valor == 0 or dito == 0:
        return dito == valor
    erro = abs(dito - valor) / abs(valor)
    return erro <= ARREDONDA_MAX and any(math.isclose(dito, float(f'{valor:.{n}e}'), rel_tol=1e-9) for n in range(5))


def _bate(dito, u, valor, unidade, contexto):
    if not arredonda_para(dito, valor):
        return False
    num, _, den = unidade.partition('/')
    if u and u[0] == '?':      # nome próprio da grandeza: pessoas, andares, tábuas
        return len(num) > 3 and _sem_acento(num)[:4] == u[1:5]
    if den and den in DENOMINADOR and not re.search(DENOMINADOR[den], contexto):
        return False
    return u is None or u == num


def frases_sensiveis(r):
    """Frases afirmativas que soam como garantia. Pergunta não conta."""
    out = []
    for i, c in enumerate(r['cenas']):
        for f in re.split(r'(?<=[.!?])\s+', c['fala'].strip()):
            if not f.endswith('?') and any(re.search(p, _sem_acento(f)) for p in GARANTIA):
                out.append((i, f))
        for k in ('tela', 'texto', 'rotulo'):
            s = str(c['visual'].get(k, ''))
            if s and not s.endswith('?') and any(re.search(p, _sem_acento(s)) for p in GARANTIA):
                out.append((i, s))
    return out


def conferir(r, duracao_s=None):
    """Problemas encontrados (vazio = passou). Sem duração, a comparação que depende dela fica para a montagem."""
    G, erros = grandezas(r['calculos']); fontes = r['calculos'].get('fontes') or []; n = len(r['cenas']); por_cena = {i: [] for i in range(n)}; ids = set(); ditas = set()
    si = {k: _si(g) for k, g in G.items()} | {'pi': (math.pi, {})} | ({'duracao_s': (float(duracao_s), {'T': 1})} if duracao_s else {})
    for a in r.get('afirmacoes') or []:
        i = a.get('id')
        if set(a) - CHAVES or not isinstance(i, str) or i in ids:
            erros.append(f'afirmação {i}: chave desconhecida, sem id ou repetida'); continue
        ids.add(i); cenas = a.get('cenas') or []
        if not cenas or any(type(c) is not int or not 0 <= c < n for c in cenas):
            erros.append(f'afirmação {i}: cena inexistente'); continue
        if any(type(f) is not int or not 0 <= f < len(fontes) for f in a.get('fontes') or []):
            erros.append(f'afirmação {i}: fonte inexistente')
        if not any(a.get(k) for k in ('diz', 'fontes', 'compara', 'hipotese')):
            erros.append(f'afirmação {i}: não diz em que se apoia')
        for g in a.get('diz') or []:
            if g not in G:
                erros.append(f'afirmação {i}: grandeza {g} não existe'); continue
            ditas.add(g)
            for c in cenas:
                por_cena[c].append(G[g])
        if a.get('compara'):
            u = G[a['compara']][1] if a['compara'] in G else ''; fator = escala(u)[1] if u else 1      # limite escrito como número está na unidade da grandeza
            lim = {k: (si[a[k]][0] / fator if a[k] in si else None) if isinstance(a[k], str) else a[k] for k in ('maior_que', 'menor_que') if k in a}
            for c in cenas:
                por_cena[c] += [(float(x), '=' + u) for x in lim.values() if _num(x)]
            try:
                if not (_nomes(a['compara']) - {'pi'}):
                    raise ValueError('sem grandeza')
                if 'duracao_s' in _nomes(a['compara']) and not duracao_s:
                    continue
                x, d = calcular(a['compara'], si); x /= fator
                if (d and not u) or any(si[a[k]][1] != d for k in lim if isinstance(a[k], str) and a[k] in si):
                    raise ValueError('compara grandezas de tipos diferentes')
                if not lim or not all(_num(y) for y in lim.values()) or x <= lim.get('maior_que', -math.inf) or x >= lim.get('menor_que', math.inf):
                    erros.append(f'afirmação {i}: a conta dá {x:.4g}, fora do que o vídeo diz')
            except (KeyError, ValueError, ZeroDivisionError, SyntaxError, OverflowError) as e:
                erros.append(f'afirmação {i}: comparação inválida ({e})')
    for i, c in enumerate(r['cenas']):
        fala = _sem_acento(c['fala']); tela = _sem_acento(' '.join(str(x) for x in c['visual'].values()))
        for onde, nums, ctx in (('fala', numeros_falados(c['fala']), fala), ('tela', numeros_na_tela(c['visual']), fala + ' ' + tela)):
            for x, u in nums:
                if not any((math.isclose(x, v) and (_bate(x, u, v, un[1:], ctx) if un[1:] else u is None)) if un[0] == '=' else _bate(x, u, v, un, ctx)
                           for v, un in por_cena[i]):
                    erros.append(f'cena {i} ({onde}): {x:g} {u or ""} não bate com nenhuma grandeza declarada para a cena')
    aceitas = r.get('frases_sensiveis') or {}
    achadas = {f for _, f in frases_sensiveis(r)}
    erros += [f'cena {i}: "{f}" soa como garantia e não está em frases_sensiveis' for i, f in frases_sensiveis(r) if not str(aceitas.get(f) or '').strip()]
    erros += [f'frases_sensiveis tem texto que não está no vídeo: "{f}"' for f in aceitas if f not in achadas]
    return erros
