"""Vídeo longo: roteiro válido, conta que fecha com a fala, estado contínuo e todas as cenas desenhadas sem erro."""
import copy
import json
import re
import unittest
from pathlib import Path

import cairocffi as cairo

from ei.longo import H, W
from ei.longo import motor

RAIZ = Path(__file__).resolve().parents[1]
ROTEIROS = sorted((RAIZ / 'longos').glob('*.json'))


class TestLongo(unittest.TestCase):
    def setUp(self):
        self.r = json.loads(ROTEIROS[0].read_text(encoding='utf-8'))

    def test_roteiros_validos(self):
        for p in ROTEIROS:
            r = json.loads(p.read_text(encoding='utf-8')); self.assertEqual(motor.validar(r), [], p.name); self.assertEqual(r['id'], p.stem); self.assertGreaterEqual(len(r['calculos']['fontes']), 3)
            self.assertLessEqual(len(r['titulo']), 100)

    def test_erro_de_roteiro_e_pego(self):
        r = copy.deepcopy(self.r); r['cenas'][3]['set'] = {'nao_existe': 1}; r['cenas'][4]['inset'] = 'x'; r['cenas'][5].pop('cam'); r['calculos']['resultados']['ruim'] = '__import__("os")'
        self.assertEqual(len(motor.validar(r)), 4)

    def test_numeros_ditos_batem_com_a_conta(self):
        e = self.r['calculos']['entradas']; c = {k: eval(f, {}, dict(e)) for k, f in self.r['calculos']['resultados'].items()}; fala = ' '.join(x['fala'] for x in self.r['cenas'])
        self.assertAlmostEqual(c['pressao_fundo_tf_m2'], 10); self.assertIn('leva dez toneladas', fala)
        self.assertAlmostEqual(c['empuxo_parede_tf_m'], 50); self.assertIn('cinquenta toneladas', fala)
        self.assertAlmostEqual(c['subpressao_tf_m2'], 13); self.assertIn('treze toneladas', fala)
        self.assertTrue(695 <= c['sobra_tf'] <= 705); self.assertIn('setecentas toneladas', fala)
        self.assertTrue(7 < c['tampa_so_peso_m'] < 7.5); self.assertIn('mais de sete metros', fala)
        self.assertTrue(c['volume_m3'] > 1000); self.assertIn('mais de um milhão de litros', fala)

    def test_estado_continua_de_uma_cena_para_a_outra(self):
        cenas, _ = motor.planejar(self.r, motor.VozMuda())
        for a, b in zip(cenas, cenas[1:]):
            if b['c'].get('corte'):
                continue
            fim, _c = motor.estado(a, a['dur'] + 1); ini, _d = motor.estado(b, 0); self.assertEqual({k: round(v, 6) for k, v in fim.items()}, {k: round(v, 6) for k, v in ini.items()}, b['i'])

    def test_parentese_do_brooklyn_devolve_o_rio_como_estava(self):
        cenas, _ = motor.planejar(self.r, motor.VozMuda()); i = next(k for k, c in enumerate(cenas) if c['mundo'] == 'brooklyn'); j = next(k for k in range(i, len(cenas)) if cenas[k]['mundo'] == 'rio')
        for k in ('chapas', 'escoras', 'tampao', 'estacas', 'nivel'):
            self.assertEqual(cenas[j]['para'][k], cenas[i - 1]['para'][k], k)

    def test_toda_cena_desenha_e_o_contexto_volta_ao_normal(self):
        cenas, _ = motor.planejar(self.r, motor.VozMuda()); caps, _l = motor.capitulos(cenas); s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 8, H // 8)
        for c, cap in zip(cenas, caps):
            x = cairo.Context(s); x.scale(.125, .125); m = x.get_matrix().as_tuple(); motor.quadro(x, c, c['dur'] * .6, cap); self.assertEqual(x.get_matrix().as_tuple(), m, c['i'])

    def test_capitulos_do_youtube(self):
        cenas, _ = motor.planejar(self.r, motor.VozMuda()); _c, l = motor.capitulos(cenas); self.assertEqual(l[0][0], 0); self.assertTrue(all(b[0] - a[0] >= 10 for a, b in zip(l, l[1:])))

    def test_sem_promessa_nem_orientacao_de_obra(self):
        fala = ' '.join(c['fala'] for c in self.r['cenas']).lower(); self.assertFalse(re.search(r'faça você|faça em casa|garantid', fala))


if __name__ == '__main__':
    unittest.main()
