"""Portão de fatos do roteiro: conta refeita, número com dono e frase de segurança estrutural barrada.

Cada roteiro traz "afirmacoes". Uma afirmação cobre cenas e aponta fontes (índices de calculos.fontes) ou uma conta:
    {"cenas": [6], "conta": "pessoas * ml_por_pum / 1000", "igual": "litros_total"}
    {"cenas": [21], "conta": "metano_gado_m3_dia * duracao_s / 86400 / m3_total", "min": 0.5, "max": 1}
    {"cenas": [3], "fontes": [0], "hipotese": "50 mL por episódio"}
Os nomes vêm de calculos.entradas e calculos.resultados; duracao_s é a duração medida do vídeo.
O portão pega conta errada, número solto e garantia perigosa. Não prova que a fonte diz aquilo: isso é do QA independente.
"""
import ast
import math
import operator
import re

from .girias import NUMERO, _sem_acento

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow}
# Garantia de segurança estrutural que ninguém pode dar sem ver a obra
PERIGO = [r'\bnao (desaba|cai|quebra)\b', r'\bde boa\b.*\b(parede|viga|laje|telhado|pilar)', r'\b(quase )?nem sente\b',
          r'\bpode (colocar|apoiar|instalar|botar|cortar|tirar|quebrar)\b', r'\btem margem de seguranca\b', r'\baguenta (sim|tranquilo|de boa)\b',
          r'\b(e|fica) seguro (em cima|colocar|apoiar)', r'\bsem (precisar de )?engenheiro\b']


def calcular(expr, nomes):
    def v(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return n.value
        if isinstance(n, ast.Name):
            return nomes[n.id]
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](v(n.left), v(n.right))
        raise ValueError(f'conta não permitida: {expr}')
    return v(ast.parse(expr, mode='eval').body)


def nomes_do_roteiro(r):
    out = {'pi': math.pi}
    for grupo in ('entradas', 'resultados'):
        for k, x in (r['calculos'].get(grupo) or {}).items():
            for nome, val in ([(k, x)] if not isinstance(x, list) else [(f'{k}_{i}', y) for i, y in enumerate(x)]):
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    out[nome] = val
    return out


def tem_numero(fala):
    s = re.sub(r'\bas vezes\b|\b(os|as) (dois|duas)\b', ' ', _sem_acento(fala))
    return bool(NUMERO.search(s))


def _valores(x):
    if isinstance(x, dict):
        for y in x.values():
            yield from _valores(y)
    elif isinstance(x, list):
        for y in x:
            yield from _valores(y)
    else:
        yield x


def conferir(r, duracao_s=None):
    """Problemas encontrados (vazio = passou). Sem duração, a conta que depende dela é cobrada na montagem."""
    erros, cobertas = [], set(); fontes = r['calculos'].get('fontes') or []; nomes = nomes_do_roteiro(r); refeitos = set()
    if duracao_s:
        nomes['duracao_s'] = duracao_s
    for k, a in enumerate(r.get('afirmacoes') or []):
        cobertas |= set(a.get('cenas') or []); idx = a.get('fontes') or []
        if any(not isinstance(i, int) or not 0 <= i < len(fontes) for i in idx):
            erros.append(f'afirmação {k}: fonte inexistente')
        if not idx and not a.get('conta') and not a.get('hipotese'):
            erros.append(f'afirmação {k}: sem fonte, conta nem hipótese')
        if not a.get('conta') or ('duracao_s' in a['conta'] and not duracao_s):
            continue
        try:
            x = calcular(a['conta'], nomes)
            if 'igual' in a:
                alvo = nomes[a['igual']] if isinstance(a['igual'], str) else a['igual']; refeitos.add(a['igual'])
                ok = math.isclose(x, alvo, rel_tol=a.get('tolerancia', .02))
            else:
                ok = a['min'] <= x <= a['max']
        except (KeyError, ValueError, ZeroDivisionError, SyntaxError, TypeError) as e:
            erros.append(f'afirmação {k}: conta inválida ({e})'); continue
        if not math.isfinite(x) or not ok:
            erros.append(f'afirmação {k}: a conta dá {x:.4g}, fora do que o vídeo diz')
    for nome, val in (r['calculos'].get('resultados') or {}).items():
        if isinstance(val, (int, float)) and nome not in refeitos:
            erros.append(f'resultado {nome} não é refeito por nenhuma afirmação')
    resultados = set(_valores(r['calculos'].get('resultados') or {}))
    for i, c in enumerate(r['cenas']):
        if tem_numero(c['fala']) and i not in cobertas:
            erros.append(f'cena {i}: número sem fonte, conta ou hipótese')
        if 'percentual' in c['visual'] and c['visual']['percentual'] not in resultados:
            erros.append(f'cena {i}: porcentagem na tela sem cálculo')
        achados = [p for p in PERIGO if re.search(p, _sem_acento(c['fala']))]
        if achados or c['visual'].get('duplo'):
            erros.append(f'cena {i}: garantia de segurança estrutural sem avaliação da obra')
    return erros
