"""Fala, tempos e estado de cada quadro. Não usa Blender."""
import argparse
import json
import re
from pathlib import Path

from . import FPS

ZERO = {'s': 0.0, 'j': 1.0, 'teto': 0.0, 'viz': 0.0, 'cota': 0.0, 'faixa': 0.0, 'perda': 0.0}
POSES = {'acena', 'festa', 'aperta', 'pensa', 'anda', 'fala'}
FOLGA = .16


def suave(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def validar(r):
    erros = []
    for i, c in enumerate(r['cenas']):
        ant = 0
        for p in c['planos']:
            if not ant < p['ate'] <= 1:
                erros.append(f'cena {i}: planos fora de ordem')
            ant = p['ate']
            erros += [f'cena {i}: estado desconhecido {k}' for k in p.get('set', {}) if k not in ZERO]
            if p.get('dono') and p['dono'][4] not in POSES:
                erros.append(f"cena {i}: pose desconhecida {p['dono'][4]}")
        if ant != 1:
            erros.append(f'cena {i}: último plano não fecha a cena')
    for k, f in r['calculos']['resultados'].items():
        if not re.fullmatch(r'[\w\s.+*/()-]+', f):
            erros.append(f'conta {k}: fórmula inválida')
        else:
            eval(f, {'__builtins__': {}}, dict(r['calculos']['entradas']))
    return erros


def planejar(r, duracoes):
    """Um dicionário por quadro: câmera, estado da obra e quem está em cena."""
    quadros, planos, est, dono, t0 = [], [], dict(ZERO), None, 0.0
    for i, (c, dur) in enumerate(zip(r['cenas'], duracoes)):
        ini = 0.0
        for k, p in enumerate(c['planos']):
            a, b = t0 + ini * dur, t0 + p['ate'] * dur; dono = p['dono'] if 'dono' in p else dono
            mov = {q: v for q, v in p.get('set', {}).items() if isinstance(v, list)}
            est = {**est, **{q: float(v) for q, v in p.get('set', {}).items() if not isinstance(v, list)}}
            n0, n1 = round(a * FPS), round(b * FPS)
            planos.append({'cena': i, 'q0': n0, 'q1': n1, 'tag': p.get('tag'), 'marcas': p.get('marcas', []), 'som': p.get('som', [])})
            for n in range(n0, n1):
                u = (n - n0) / max(1, n1 - n0 - 1); e = dict(est)
                for q, (v0, v1, u0, u1) in mov.items():
                    e[q] = v0 + (v1 - v0) * suave((u - u0) / (u1 - u0))
                lin = lambda par: [x + (y - x) * (.35 * u + .65 * suave(u)) for x, y in zip(*par)]
                quadros.append({'cam': lin(p['cam']), 'alvo': lin(p['alvo']), 'lente': p.get('lente', 35), 'e': e, 'dono': dono, 'viz_pose': p.get('viz_pose', 'olha'), 't': n / FPS, 'plano': len(planos) - 1})
            est = {**est, **{q: float(v[1]) for q, v in mov.items()}}; ini = p['ate']
        t0 += dur
    return quadros, planos


def main():
    a = argparse.ArgumentParser(); a.add_argument('roteiro'); a.add_argument('--saida', required=True); a = a.parse_args()
    from ..audiovisual import RATE
    from ..producao import legenda, montagem, som
    from ..producao.voz import Voz
    r = json.loads(Path(a.roteiro).read_text(encoding='utf-8')); erros = validar(r)
    if erros:
        raise SystemExit('\n'.join(erros))
    saida = Path(a.saida); saida.mkdir(parents=True, exist_ok=True); voz = Voz(); falas, dur = [], []
    for c in r['cenas']:
        pcm, (pal, _) = voz.falar(c['fala']); falas.append((pcm, pal)); dur.append(len(pcm) / 2 / RATE + FOLGA)
    quadros, planos = planejar(r, dur); total = len(quadros) / FPS; t, blocos, pals = 0.0, [], []
    for (pcm, pal), d in zip(falas, dur):
        blocos.append((t, som.reamostrar(pcm, RATE))); pals += legenda.blocos([(p, x + t, y + t) for p, x, y in pal]); t += d
    efeitos = [(p['q0'] / FPS + .04, n) for p in planos for n in p['som']]
    montagem.escrever_wav(saida / 'audio_mix.wav', som.mixar(total, blocos, efeitos, estilo='animada', trilha_ganho=.07), som.SR)
    (saida / 'plano.json').write_text(json.dumps({'id': r['id'], 'quadros': quadros, 'planos': planos, 'legenda': pals, 'total': total}, ensure_ascii=False), encoding='utf-8')
    print(r['id'], round(total, 1), 's', len(quadros), 'quadros', len(planos), 'planos')


if __name__ == '__main__':
    main()
