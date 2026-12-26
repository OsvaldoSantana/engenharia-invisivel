"""Portões da voz. Tudo é negado por padrão: falta de dado, tipo errado ou número impossível reprova.

    python -m ei.homologacao_voz voz RELATORIO MODELO   # a voz pronta atende aos requisitos formais?
    python -m ei.homologacao_voz resumo RELATORIO       # só os números agregados, para log público

LIMITE: isto confere forma, coerência e vínculo por hash. Não prova que alguém autorizou o uso da voz. Passar aqui não
homologa nem libera treino: a autorização de cada adulto e o teste cego são conferidos por pessoa, fora do repositório.
A voz atual (Piper faber) segue valendo.
"""
import hashlib
import json
import math
import re
import sys
from pathlib import Path

FRASES_MIN, TERMOS_MIN, SEMELHANCA_MAX, FOLGA_CER = 60, 20, 0.90, 0.02
TIPOS = ('original', 'sintetica', 'consentida')
HEX = re.compile(r'[0-9a-f]{64}')
RESUMO = {'dados': ('frases', 'horas', 'vozes_no_modelo'), 'treino': ('codigo', 'horas', 'epoca', 'passo'),
          'propria': ('cer', 'semelhanca_max', 'semelhanca_mediana'), 'faber': ('cer', 'semelhanca_max', 'semelhanca_mediana')}


class SemAutorizacao(RuntimeError):
    pass


def _hash(v):
    return isinstance(v, str) and bool(HEX.fullmatch(v)) and len(set(v)) > 4


def _num(v, inteiro=False):
    """Número finito e de tamanho razoável, ou None. Booleano, texto, NaN e infinito não são medida."""
    if type(v) is not int and (inteiro or type(v) is not float):
        return None
    return v if abs(v) <= 10 ** 9 and math.isfinite(v) else None


def _texto(v):
    return isinstance(v, str) and len(v.strip()) >= 3


def _lista(v):
    return v if isinstance(v, list) else []


def fontes(d):
    return [f if isinstance(f, dict) else {} for f in _lista(d.get('fontes') if isinstance(d, dict) else None)]


def direitos(d):
    """Requisitos formais por pessoa ou fonte. Licença aberta sozinha não basta."""
    fs = fontes(d)
    if not fs:
        return ['sem registro de direitos por fonte']
    ruins = []; ids = [f.get('id') for f in fs if _texto(f.get('id'))]
    if len(ids) != len(fs) or len(set(ids)) != len(ids):
        ruins.append('fonte sem identificador próprio ou repetido')
    for k, f in enumerate(fs):
        real = f.get('tipo') != 'sintetica'
        regras = {'tipo': isinstance(f.get('tipo'), str) and f['tipo'] in TIPOS, 'licença': _texto(f.get('licenca')),
                  'origem': _texto(f.get('origem')), 'hash do material': _hash(f.get('sha256')), 'hash da evidência': _hash(f.get('evidencia_sha256')),
                  'autorização para voz sintética comercial': f.get('autoriza_voz_sintetica_comercial') is True,
                  'falante adulto': not real or f.get('falante_adulto') is True}
        ruins += [f'fonte {k + 1}: falta {n}' for n, ok in regras.items() if not ok]
    return ruins


def conferir_entrada(d, origem, arquivo=None):
    """Chamada pelo caderno: antes de baixar (só a origem) e depois (o arquivo). O que se usa é o que foi declarado."""
    erros = direitos(d)
    if erros:
        raise SemAutorizacao('; '.join(erros))
    f = next((f for f in fontes(d) if f['origem'] == origem), None)
    if not f:
        raise SemAutorizacao('esta origem não está no registro de direitos')
    if arquivo is not None and hashlib.sha256(Path(arquivo).read_bytes()).hexdigest() != f['sha256']:
        raise SemAutorizacao('o material baixado não é o registrado')
    return f


def avaliar(r, modelo=None):
    """Motivos de reprovação da candidata (vazio = atende aos requisitos formais). `modelo` é o arquivo a ser usado."""
    r = r if isinstance(r, dict) else {}; d = r.get('direitos'); reais = {f.get('id') for f in fontes(d) if f.get('tipo') != 'sintetica' and _texto(f.get('id'))}
    cer, ref = _num(r.get('cer')), _num(r.get('cer_faber'))
    frases = [' '.join(f.lower().split()) for f in _lista(r.get('frases')) if _texto(f)]
    termos = {t.lower() for t in _lista(r.get('termos_tecnicos')) if _texto(t) and any(t.lower() in f for f in frases)}
    por = r.get('semelhanca_por_doador'); por = por if isinstance(por, dict) else None
    medida = por is not None and set(por) == reais and all((_num(v) is not None and -1 <= v < SEMELHANCA_MAX) for v in por.values())
    treino, teste = _lista(r.get('falantes_treino')), _lista(r.get('falantes_teste'))
    separados = all(_texto(x) for x in treino + teste) and set(treino) | set(teste) == reais and not set(treino) & set(teste) and (bool(teste) or not reais)
    real = hashlib.sha256(Path(modelo).read_bytes()).hexdigest() if modelo and Path(modelo).is_file() else None
    regras = {
        'direitos da base incompletos': not direitos(d),
        f'menos de {FRASES_MIN} frases diferentes na avaliação': len(set(frases)) >= FRASES_MIN and len(set(frases)) == len(frases),
        f'menos de {TERMOS_MIN} termos técnicos dentro das frases': len(termos) >= TERMOS_MIN,
        'erro de transcrição inválido ou acima do da faber': None not in (cer, ref) and cer >= 0 and 0 <= ref <= 1 and cer <= ref + FOLGA_CER,
        f'semelhança não medida pessoa a pessoa ou a partir de {SEMELHANCA_MAX}': medida,
        'falantes de teste não separados dos de treino': separados,
        'modelo leva o vetor de falantes individuais': r.get('vetores_individuais_no_modelo') is False,
        'teste cego sem hash do registro': _hash(r.get('teste_cego_sha256')),
        'o modelo não é o do relatório': real is not None and r.get('sha256') == real,
    }
    return [motivo for motivo, ok in regras.items() if not ok]


def resumo(r):
    """Só números das chaves conhecidas. Texto, nome de arquivo, erro e chave nova não passam."""
    r = r if isinstance(r, dict) else {}; out = {}
    for grupo, chaves in RESUMO.items():
        g = r.get(grupo) if isinstance(r.get(grupo), dict) else {}
        out[grupo] = {k: g[k] for k in chaves if _num(g.get(k)) is not None}
    return {**out, 'terminou_com_erro': bool(r.get('erro')) or not r}


def _json(p):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError, RecursionError):
        return None


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) == 2 and a[0] == 'resumo':
        return print(json.dumps(resumo(_json(a[1])), ensure_ascii=False))
    if len(a) != 3 or a[0] != 'voz':
        raise SystemExit('use: voz RELATORIO MODELO, ou resumo RELATORIO')
    erros = avaliar(_json(a[1]), a[2])
    for e in erros:
        print(f'::error title=Voz barrada::{e}')
    if not erros:
        print('Requisitos formais atendidos. NÃO é homologação: falta conferir a autorização de cada pessoa e o teste cego.')
    raise SystemExit(1 if erros else 0)


if __name__ == '__main__':
    main()
