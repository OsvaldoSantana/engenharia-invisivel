"""Nos EI-054 a 057 nenhum texto cai em cima do desenho, da margem ou da legenda falada, no vídeo inteiro.

Os quatro passaram no teste técnico em 01/01/2027 com placa sobre o rosto, nota atrás do corpo e opção encostada na
legenda: nada media isso. Aqui cada texto e cada placa é conferido no quadro de verdade, com o zoom da montagem."""
import glob
import json
import unittest
from unittest import mock

import cairocffi as cairo
import numpy as np

from ei.producao import H, W, cenas_cadeira, cenas_escada_rolante, cenas_gelo_boia, cenas_peso_brasil, rigor, rigor_livre
from ei.producao.cenas import CENAS

MODULOS = {'054': cenas_cadeira, '055': cenas_escada_rolante, '056': cenas_peso_brasil, '057': cenas_gelo_boia}
PROPOSITO = {('056', 'barra', '49%')}     # a placa do 49% mora em cima da própria barra
LEGENDA = (1288, 1412)
MARGEM = 30
DIFERENTE = 45                            # soma RGB/3 que o olho percebe como outra coisa


def _pixels(s):
    s.flush()
    return np.frombuffer(bytes(s.get_data()), np.uint8).reshape(H, W, 4)[:, :, :3].astype(int)


def _sujeira(img, caixa):
    """Fração da caixa que não é a cor de fundo dela: 0 quando o texto cai em área lisa."""
    x0, y0, x1, y1 = caixa
    r = img[max(0, y0):y1, max(0, x0):x1]
    return float((np.abs(r - np.median(r, axis=(0, 1))).mean(axis=2) > DIFERENTE).mean())


class Vigia:
    """Embrulha ``texto`` e as placas: guarda a caixa na tela, o que havia embaixo e como ficou."""

    def __init__(self, sup, ep, modo):
        self.sup, self.ep, self.modo, self.itens, self.dentro = sup, ep, modo, [], 0

    def _caixa(self, ctx, x, y, w, h, folga=0):
        cantos = [ctx.user_to_device(x + sx * (w / 2 + folga), y + sy * (h / 2 + folga)) for sx in (-1, 1) for sy in (-1, 1)]
        xs, ys = [c[0] for c in cantos], [c[1] for c in cantos]
        return int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1

    def texto(self, real):
        def f(ctx, s, x, y, tam, *a, **k):
            m = ctx.get_matrix()
            reto = abs(m[1]) < .02      # o nome do trilho corre inclinado: a caixa reta pegaria o trilho
            antes = None if self.dentro or not s.strip() or not reto else _pixels(self.sup)
            real(ctx, s, x, y, tam, *a, **k)
            if antes is not None:
                depois = _pixels(self.sup)
                ys, xs = np.nonzero(np.abs(depois - antes).mean(axis=2) > 8)
                if len(xs):
                    cx = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
                    self.itens.append(('texto', s, cx, _sujeira(antes, cx), depois[cx[1]:cx[3], cx[0]:cx[2]]))
        return f

    def placa(self, real):
        def f(ctx, x, y, s, *a, **k):
            antes = _pixels(self.sup)
            self.dentro += 1
            w, h = real(ctx, x, y, s, *a, **k)
            self.dentro -= 1
            if real.__module__.endswith('rigor_livre'):
                x = min(max(x, rigor_livre.X0 + w / 2), rigor_livre.X1 - w / 2)
            cx = self._caixa(ctx, x, y, w, h)
            self.itens.append(('placa', s, cx, _sujeira(antes, cx), _pixels(self.sup)[cx[1]:cx[3], cx[0]:cx[2]]))
            return w, h
        return f


def defeitos(ep):
    with open(next(p for p in glob.glob(f'roteiros/ei-{ep}-*.json') if 'variante' not in p), encoding='utf-8') as f:
        roteiro = json.load(f)
    saida = []
    for i, c in enumerate(roteiro['cenas']):
        v = c['visual']
        if v.get('abertura') == 'limpa':
            continue
        for t, z in ((.02, 1.052), (.32, 1.003), (3.4, 1.035)):
            sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            ctx = cairo.Context(sup)
            vg = Vigia(sup, ep, v.get('modo'))
            m = MODULOS[ep]
            remendos = [mock.patch.object(m, 'texto', vg.texto(m.texto)), mock.patch.object(rigor_livre, 'texto', vg.texto(rigor_livre.texto)),
                        mock.patch.object(rigor, 'placa', vg.placa(rigor.placa)), mock.patch.object(rigor_livre, 'placa', vg.placa(rigor_livre.placa))]
            for r in remendos:
                r.start()
            try:
                ctx.translate(W / 2, H * .42)
                ctx.scale(z, z)
                ctx.translate(-W / 2, -H * .42)
                CENAS[v['tipo']](ctx, t, 3.5, v)
            finally:
                for r in remendos:
                    r.stop()
            fim = _pixels(sup)
            onde = f'EI-{ep} cena {i} ({v.get("modo")}) t={t}'
            for tipo, s, (x0, y0, x1, y1), suja, como in vg.itens:
                if (ep, v.get('modo'), s) in PROPOSITO:
                    continue
                if suja > .012:
                    saida.append(f'{onde}: {tipo} "{s}" em cima do desenho ({suja:.1%})')
                atual = fim[y0:y1, x0:x1]
                if atual.shape == como.shape and (np.abs(atual - como).mean(axis=2) > DIFERENTE).mean() > .012:
                    saida.append(f'{onde}: {tipo} "{s}" coberta depois pelo desenho')
                if x0 < MARGEM or x1 > W - MARGEM:
                    saida.append(f'{onde}: {tipo} "{s}" fora da margem ({x0}–{x1})')
                if y1 > LEGENDA[0]:
                    saida.append(f'{onde}: {tipo} "{s}" na faixa da legenda (até {y1})')
            faixa = fim[LEGENDA[0]:LEGENDA[1], 80:W - 80]
            sujas = (np.abs(faixa - np.median(faixa, axis=1, keepdims=True)).mean(axis=2) > DIFERENTE).mean()
            if sujas > .01:
                saida.append(f'{onde}: desenho na faixa da legenda falada ({sujas:.1%})')
    return saida


class TestTextoLivre(unittest.TestCase):
    def test_ei_054(self):
        self.assertEqual(defeitos('054'), [])

    def test_ei_055(self):
        self.assertEqual(defeitos('055'), [])

    def test_ei_056(self):
        self.assertEqual(defeitos('056'), [])

    def test_ei_057(self):
        self.assertEqual(defeitos('057'), [])


if __name__ == '__main__':
    unittest.main()
