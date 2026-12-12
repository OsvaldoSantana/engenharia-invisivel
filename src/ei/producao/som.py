"""Efeitos sonoros e trilha sintetizados (sem biblioteca de terceiros) e mixagem."""
import numpy as np

SR = 44100


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _env(n, ataque=0.005, queda=None):
    e = np.ones(n)
    a = max(1, int(ataque * SR)); e[:a] = np.linspace(0, 1, a)
    if queda:
        e *= np.exp(-np.arange(n) / (queda * SR))
    return e


def _banda(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(f, len(x))


def _norm(x, pico=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * pico


def _rng(seed):
    return np.random.default_rng(seed)


def pop():
    t = _t(.09); f = 500 + 900 * t / .09
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), .002, .03), .6)


def tique():
    out = np.zeros(int(.9 * SR))
    for k in range(10):
        i = int(k * .085 * SR); c = np.sin(2 * np.pi * 1800 * _t(.012)) * _env(int(.012 * SR), .001, .004)
        out[i:i + len(c)] += c
    return _norm(out, .35)


def ding():
    t = _t(.8)
    return _norm((np.sin(2 * np.pi * 1320 * t) + .5 * np.sin(2 * np.pi * 2640 * t) + .25 * np.sin(2 * np.pi * 3960 * t)) * _env(len(t), .002, .25), .5)


def whoosh():
    t = _t(.55); n = _rng(1).standard_normal(len(t))
    x = _banda(n, 300, 4000) * np.sin(np.pi * t / .55) ** 2
    return _norm(x, .5)


def pum(dur=.55, f0=85, seed=2):
    t = _t(dur); r = _rng(seed)
    f = f0 * (1 - .35 * t / dur) * (1 + .08 * np.sin(2 * np.pi * 9 * t))
    fase = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(fase)) * .6 + .4 * np.sin(fase * 2)
    am = .55 + .45 * np.abs(np.sin(2 * np.pi * (22 + 6 * np.sin(2 * np.pi * 1.5 * t)) * t))
    x = x * am + .25 * r.standard_normal(len(t))
    x = _banda(x, 40, 1400) * _env(len(t), .01) * np.minimum(1, (dur - t) / .08)
    return _norm(x, .85)


def pum_grande():
    return pum(1.25, 70, 4)


def pum_coro():
    out = np.zeros(int(1.6 * SR)); r = _rng(5)
    for k in range(9):
        p = pum(r.uniform(.3, .6), r.uniform(60, 140), seed=k + 10); i = int(r.uniform(0, .9) * SR)
        out[i:i + len(p)] += p * r.uniform(.4, .8)
    return _norm(out, .85)


def raiox():
    t = _t(.7); f = 300 + 1500 * (t / .7) ** 2
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (.6 + .4 * np.sin(2 * np.pi * 30 * t))
    return _norm(x * _env(len(t), .01) * np.minimum(1, (.7 - t) / .1), .4)


def fogo():
    t = _t(1.1); r = _rng(7)
    x = _banda(r.standard_normal(len(t)), 200, 3000) * (.5 + .5 * (r.random(len(t)) > .995))
    return _norm(x * np.sin(np.pi * t / 1.1), .55)


def suspense():
    t = _t(1.4)
    x = sum(np.sin(2 * np.pi * f * t) for f in (55, 58.3, 110)) * _env(len(t), .005, .6)
    return _norm(x + .3 * _banda(_rng(8).standard_normal(len(t)), 30, 200) * _env(len(t), .001, .2), .8)


def muu():
    t = _t(1.3); f = 150 - 40 * t / 1.3 + 4 * np.sin(2 * np.pi * 5 * t)
    fase = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(fase * k) / k for k in range(1, 12))
    x = _banda(x, 80, 1800) * np.sin(np.pi * t / 1.3) ** .7
    return _norm(x, .6)


def boom():
    t = _t(1.2)
    x = np.sin(2 * np.pi * (55 - 20 * t) * t) * _env(len(t), .002, .35) + .6 * _banda(_rng(9).standard_normal(len(t)), 20, 400) * _env(len(t), .001, .12)
    return _norm(x, .9)


def arroto():
    t = _t(.9); f = 95 - 25 * t / .9
    fase = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(fase * k) / k ** .8 for k in range(1, 15)) * (.6 + .4 * np.sin(2 * np.pi * 14 * t))
    return _norm(_banda(x, 60, 1200) * np.sin(np.pi * t / .9) ** .5, .75)


def derrota():
    out = []
    for f, d in ((392, .35), (370, .35), (349, .35), (330, .9)):
        t = _t(d); fase = 2 * np.pi * f * t * (1 + (.01 * np.sin(2 * np.pi * 6 * t) if d > .5 else 0))
        x = sum(np.sin(fase * k) * (.6 ** k) for k in range(1, 8)) * _env(len(t), .02) * np.minimum(1, (d - t) / .05)
        out.append(x)
    return _norm(np.concatenate(out), .5)


EFEITOS = {'pop': pop, 'tique': tique, 'ding': ding, 'whoosh': whoosh, 'pum': pum, 'pum_grande': pum_grande,
           'pum_coro': pum_coro, 'raiox': raiox, 'fogo': fogo, 'suspense': suspense, 'muu': muu, 'boom': boom,
           'arroto': arroto, 'derrota': derrota}


def trilha(dur, bpm=104, seed=3):
    """Arpejo pentatônico com baixo, leve e repetitivo, para ficar por baixo da voz."""
    n = int(dur * SR); out = np.zeros(n); r = _rng(seed)
    passo = 60 / bpm / 2
    escala = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3]
    padrao = [0, 2, 4, 2, 5, 4, 2, 1]
    nota_t = _t(passo * 1.8)
    env = np.exp(-nota_t / .12)
    k = 0; i = 0
    while i < n:
        f = escala[padrao[k % len(padrao)]] * (1 if (k // 16) % 2 == 0 else 1.122)
        x = (np.sin(2 * np.pi * f * nota_t) + .3 * np.sin(4 * np.pi * f * nota_t)) * env
        j = min(n, i + len(x)); out[i:j] += x[:j - i] * .5
        if k % 4 == 0:
            fb = f / 4; xb = np.sin(2 * np.pi * fb * _t(passo * 4)) * np.exp(-_t(passo * 4) / .4)
            jb = min(n, i + len(xb)); out[i:jb] += xb[:jb - i] * .8
        i += int(passo * SR); k += 1
    return _norm(out, 1.0)


def trilha_sobria(dur, seed=4):
    """Pad lento em lá menor (Am–F–C–G), sem percussão, para casos reais com vítimas."""
    n = int(dur * SR); out = np.zeros(n)
    acordes = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 261.6, 329.6), (196.0, 246.9, 293.7)]
    passo = 4.0; i = 0; k = 0
    t = _t(passo + 1.5)
    env = np.minimum(1, t / 1.2) * np.minimum(1, np.maximum(0, (passo + 1.5 - t) / 1.5))
    while i < n:
        x = sum(np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 2.003 * t) for f in acordes[k % 4]) * env
        j = min(n, i + len(x)); out[i:j] += x[:j - i]
        i += int(passo * SR); k += 1
    return _norm(out, 1.0)


def reamostrar(pcm16, sr_in):
    x = np.frombuffer(pcm16, dtype=np.int16).astype(np.float64) / 32768
    if sr_in == SR:
        return x
    n = int(len(x) * SR / sr_in)
    return np.interp(np.arange(n) * sr_in / SR, np.arange(len(x)), x)


def mixar(dur, voz_blocos, efeitos, trilha_ganho=.11, estilo='animada'):
    """voz_blocos: [(inicio_s, sinal)], efeitos: [(inicio_s, nome)] → sinal float mono."""
    n = int(dur * SR) + SR // 2
    voz = np.zeros(n)
    for ini, x in voz_blocos:
        i = int(ini * SR); voz[i:i + len(x)] += x[:max(0, n - i)]
    fx = np.zeros(n)
    for ini, nome in efeitos:
        x = EFEITOS[nome](); i = int(ini * SR)
        if i < n:
            fx[i:i + len(x)] += x[:n - i] * .45
    # ducking: trilha baixa onde há voz
    env = np.convolve(np.abs(voz), np.ones(SR // 10) / (SR // 10), mode='same')
    duck = np.where(env > .01, .45, 1.0)
    duck = np.convolve(duck, np.ones(SR // 8) / (SR // 8), mode='same')
    base = trilha_sobria if estilo == 'sobria' else trilha
    mus = np.resize(base(n / SR + .01)[:n], n) * trilha_ganho * duck   # mesmo tamanho, sem depender de arredondamento
    mix = voz + fx + mus
    return mix / max(1.0, np.max(np.abs(mix)) / .95)
