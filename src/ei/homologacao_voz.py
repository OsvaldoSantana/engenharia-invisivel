"""Portões da voz. Tudo é negado por padrão: falta de dado, tipo errado ou número impossível reprova.

    python -m ei.homologacao_voz treino PASTA     # a base tem direito de uso? (antes de gastar GPU)
    python -m ei.homologacao_voz voz RELATORIO    # a voz pronta pode entrar na produção?

A voz atual (Piper faber) segue valendo enquanto nenhuma candidata passar nos dois.
"""
import json
import math
import re
import sys
from pathlib import Path

FRASES_MIN, TERMOS_MIN, SEMELHANCA_MAX, FOLGA_CER = 60, 20, 0.90, 0.02
TIPOS = {'original', 'sintetica', 'consentida'}
HEX = re.compile(r'[0-9a-f]{64}')


def _hash(v):
    return isinstance(v, str) and bool(HEX.fullmatch(v))


def _num(v, inteiro=False):
    """Número finito ou None. Booleano, texto, NaN e infinito não são medida."""
    if isinstance(v, bool) or not isinstance(v, int if inteiro else (int, float)) or not math.isfinite(v):
        return None
    return v


def _texto(v):
    return isinstance(v, str) and len(v.strip()) >= 3


def direitos(d):
    """Motivos pelos quais a base não pode ser usada. Licença aberta sozinha não basta: precisa do ok do falante
    adulto para gerar voz sintética comercial, ou de base sem pessoa real."""
    if not isinstance(d, dict) or not isinstance(d.get('fontes'), list) or not d['fontes']:
        return ['sem registro de direitos por fonte']
    ruins = []
    for k, f in enumerate(d['fontes']):
        f = f if isinstance(f, dict) else {}
        regras = {'nome': _texto(f.get('nome')), 'tipo': f.get('tipo') in TIPOS, 'licença': _texto(f.get('licenca')),
                  'evidência': _texto(f.get('evidencia')), 'hash': _hash(f.get('sha256')),
                  'autorização para voz sintética comercial': f.get('autoriza_voz_sintetica_comercial') is True,
                  'falante adulto': f.get('tipo') == 'sintetica' or f.get('falante_adulto') is True}
        ruins += [f'fonte {k + 1}: falta {n}' for n, ok in regras.items() if not ok]
    return ruins


def avaliar(r):
    """Recebe o relatório da candidata e devolve os motivos de reprovação (vazio = aprovada)."""
    r = r if isinstance(r, dict) else {}
    cer, ref = _num(r.get('cer')), _num(r.get('cer_faber'))
    frases, termos = _num(r.get('frases'), True), _num(r.get('termos_tecnicos'), True)
    por = r.get('semelhanca_por_doador'); fontes = (r.get('direitos') or {}).get('fontes') if isinstance(r.get('direitos'), dict) else None
    sem = [_num(v) for v in por.values()] if isinstance(por, dict) else []
    so_sintetica = isinstance(fontes, list) and bool(fontes) and all(isinstance(f, dict) and f.get('tipo') == 'sintetica' for f in fontes)
    n = _num(r.get('doadores'), True)
    medida = n is not None and n == len(sem) and (n > 0 or so_sintetica) and all(v is not None and -1 <= v < SEMELHANCA_MAX for v in sem)
    regras = {
        'direitos da base incompletos': not direitos(r.get('direitos')),
        f'menos de {FRASES_MIN} frases avaliadas': frases is not None and frases >= FRASES_MIN,
        'frases repetidas do treino': r.get('frases_ineditas') is True,
        f'menos de {TERMOS_MIN} termos técnicos': termos is not None and frases is not None and termos >= TERMOS_MIN,
        'erro de transcrição inválido ou acima do da faber': None not in (cer, ref) and cer >= 0 and 0 <= ref <= 1 and cer <= ref + FOLGA_CER,
        f'semelhança não medida doador a doador ou a partir de {SEMELHANCA_MAX}': medida,
        'avaliação sem falantes separados do treino': r.get('falantes_separados') is True,
        'modelo leva o vetor de falantes individuais': r.get('vetores_individuais_no_modelo') is False,
        'sem teste cego independente': r.get('teste_cego') is True,
        'sem hash do modelo': _hash(r.get('sha256')),
    }
    return [motivo for motivo, ok in regras.items() if not ok]


def main(argv=None):
    acao, alvo = (argv or sys.argv[1:])[:2]
    if acao not in ('treino', 'voz'):
        raise SystemExit('use treino PASTA ou voz RELATORIO')
    p = Path(alvo) / 'direitos.json' if acao == 'treino' else Path(alvo)
    try:
        d = json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        d = None
    erros = direitos(d) if acao == 'treino' else avaliar(d)
    for e in erros:
        print(f'::error title=Voz barrada::{e}')
    raise SystemExit(1 if erros else 0)


if __name__ == '__main__':
    main()
