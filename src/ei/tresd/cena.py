"""Casa, terreno e personagens em Blender. Roda sozinho, sem importar o resto do projeto: python cena.py plano.json --saida DIR."""
import argparse
import json
import math
import time
from pathlib import Path

import bpy          # antes do bmesh: é ele que registra os módulos do Blender
import bmesh
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

XD, FR, FU, PE = 9.0, 5.0, 17.0, 2.7      # face externa da parede da direita, frente, fundo e pé-direito (m)
E = .15
M, DEP = {}, []                            # materiais e peças que encolhem quando a parede anda


def mat(nome, rgb, rug=.75, alfa=1.0, emite=0.0):
    if nome not in M:
        m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = (*[(v / 255) ** 2.2 for v in rgb], 1)
        b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rug; b.inputs['Alpha'].default_value = alfa
        if emite:
            b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emite
        M[nome] = m
    return M[nome]


def caixa(x, y, z, a, b, c, m, bisel=.02, estica=False, pai=None):
    """Caixa com origem no canto. `estica` marca a que vai até a parede móvel."""
    me = bpy.data.meshes.new('c'); v = [(i * a, j * b, k * c) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m)
    o = bpy.data.objects.new('c', me); o.location = (x, y, z); o.parent = pai; bpy.context.scene.collection.objects.link(o)
    if bisel:
        k = o.modifiers.new('b', 'BEVEL'); k.width = bisel; k.segments = 2
    if estica:
        DEP.append((o, a))
    return o


def _por(o, m, pai):
    o.data.materials.append(m); o.parent = pai
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def esfera(x, y, z, r, m, esc=(1, 1, 1), pai=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=r, location=(x, y, z)); o = bpy.context.object; o.scale = esc; return _por(o, m, pai)


def cone(x, y, z, r, h, m, r2=None, pai=None, v=28):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(x, y, z + h / 2)); o = bpy.context.object
    _por(o, m, pai); k = o.modifiers.new('b', 'BEVEL'); k.width = .03; k.segments = 2; return o


def vazio(x, y, z, pai=None):
    o = bpy.data.objects.new('v', None); o.location = (x, y, z); o.parent = pai; bpy.context.scene.collection.objects.link(o); return o


def membro(pai, x, y, z, r, c, m, mao):
    """Braço ou perna: gira em torno do ombro ou do quadril."""
    g = vazio(x, y, z, pai); cone(0, 0, -c, r, c, m, pai=g); esfera(0, 0, -c, r * 1.25, mao, pai=g); return g


class Gente:
    def __init__(self, corpo, chapeu, capacete):
        self.g = vazio(0, 0, 0); self.q = vazio(0, 0, .62, self.g); g = self.q; pele = mat('pele', (242, 190, 150)); esc = mat('bota', (38, 42, 60)); branco = mat('olho', (255, 255, 255), .25); pup = mat('pupila', (18, 18, 28), .2)
        self.pe = [membro(self.g, s * .15, 0, .62, .1, .52, mat('calca', (44, 62, 110)), esc) for s in (-1, 1)]
        cone(0, 0, 0, .33, .62, corpo, .24, g); esfera(0, 0, .62, .245, corpo, (1, 1, .55), g); self.cab = vazio(0, 0, .78, g); h = self.cab
        esfera(0, 0, .3, .36, pele, (1, .95, 1), h); self.olhos = []
        for s in (-1, 1):
            esfera(s * .14, -.29, .34, .115, branco, (1, .6, 1.1), h); esfera(s * .125, -.355, .335, .052, pup, (1, .5, 1), h)
            b = caixa(s * .14 - .08, -.375, .455, .16, .05, .03, pup, .01, pai=h); self.olhos.append((b, s))
        self.boca = esfera(0, -.335, .15, .07, mat('boca', (130, 44, 52)), (1.2, .4, .6), h)
        if capacete:
            casco = esfera(0, 0, .5, .375, chapeu, (1, 1, .8), h); me = casco.data; fora = [v.index for v in me.vertices if v.co.z < -.02]; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[i] for i in fora], context='VERTS'); bm.to_mesh(me); bm.free(); aba = cone(0, -.07, .49, .44, .035, chapeu, pai=h); aba.scale = (.95, 1.08, 1); caixa(-.04, -.24, .755, .08, .48, .06, chapeu, .025, pai=h)
        else:
            cone(0, 0, .52, .56, .045, chapeu, pai=h); cone(0, 0, .54, .32, .26, chapeu, .24, h)
        self.br = [membro(g, s * .31, 0, .56, .075, .46, corpo, pele) for s in (-1, 1)]

    def pose(self, p, t):
        r = math.radians; o = math.sin(t * 7); a, b, inc, pulo, passo, brava = r(14), r(-14), 0, 0, 0, 0
        if p == 'acena': b = r(-150 + 18 * math.sin(t * 9))
        elif p == 'festa': a, b, pulo = r(150 + 12 * o), r(-150 - 12 * o), .12 * abs(math.sin(t * 6))
        elif p == 'aperta': a, b, inc = r(6), r(-6), r(3 * math.sin(t * 5))
        elif p == 'pensa': inc = r(6)
        elif p == 'fala': a, b = r(40 + 14 * o), r(-34 - 10 * math.sin(t * 5))
        elif p == 'anda': passo = r(26 * math.sin(t * 8)); pulo = .03 * abs(math.sin(t * 8))
        elif p == 'bravo': a, b, pulo, brava = r(140 + 16 * o), r(-140 - 16 * math.sin(t * 8)), .05 * abs(math.sin(t * 9)), r(24)
        frente = 0
        if p == 'pensa':
            b, frente = r(8), r(-128)
        self.br[0].rotation_euler = (-passo, a, 0); self.br[1].rotation_euler = (passo or frente, b, 0); self.pe[0].rotation_euler = (passo, 0, 0); self.pe[1].rotation_euler = (-passo, 0, 0)
        self.q.location.z = .62 + pulo + .012 * math.sin(t * 4); self.cab.rotation_euler = (0, inc, r(4 * math.sin(t * 2.3)))
        for s, (sob, lado) in zip((-1, 1), self.olhos):
            sob.rotation_euler = (0, lado * brava, 0); sob.location.z = .455 + (.02 if brava else 0)
        self.boca.scale = (1.2, .4, .45 + .55 * abs(math.sin(t * 11))) if p in ('fala', 'bravo', 'festa') else (1.2, .4, .3)


def arvore(x, y, k):
    cone(x, y, 0, .16 * k, 1.5 * k, mat('tronco', (124, 86, 58))); f, f2 = mat('folha', (70, 140, 82)), mat('folha2', (98, 166, 92))
    for dx, dy, z, r, m in ((0, 0, 2.3, 1.0, f), (.6, -.3, 1.9, .72, f2), (-.55, .25, 1.95, .7, f2), (.1, .1, 2.9, .66, f2)):
        esfera(x + dx * k, y + dy * k, z * k, r * k, m, (1, 1, .88))


def carro(x, y, cor):
    p, v, pn = mat('carro' + str(cor), cor, .28), mat('vidro', (58, 84, 110), .12), mat('pneu', (32, 34, 42)); caixa(x, y, .3, 1.7, 3.8, .55, p, .16); caixa(x + .13, y + .95, .82, 1.44, 2.0, .52, v, .2); caixa(x + .2, y + 1.15, 1.3, 1.3, 1.6, .08, p, .04)
    for a in (x + .08, x + 1.62):
        for b in (y + .75, y + 3.0):
            o = cone(a, b, 0, .32, .2, pn); o.rotation_euler = (0, math.pi / 2, 0); o.location = (a, b, .32)
    for a in (x + .25, x + 1.2):
        caixa(a, y - .02, .52, .26, .06, .14, mat('farol', (255, 246, 210), .2), .02)


def montar():
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; O = {}
    grama, calc, asf, tij, terra = mat('grama', (134, 176, 104), .95), mat('calcada', (206, 204, 198)), mat('asfalto', (78, 82, 94), .9), mat('tijolo', (192, 108, 78), .9), mat('terra', (186, 152, 114), .95)
    par, topo, piso = mat('parede', (240, 232, 216)), mat('topo', (52, 62, 88)), mat('piso', (214, 206, 192))
    caixa(-45, -45, -.3, 100, 100, .3, grama, 0); caixa(-45, -9.5, 0, 100, 6.3, .03, asf, 0); caixa(-45, -3.2, 0, 100, 3.1, .12, calc, .02)
    for i in range(22):
        caixa(-44 + i * 4.4, -6.5, .03, 2.1, .16, .012, calc, 0)
    caixa(0, -.1, 0, 10, 20.1, .05, terra, 0); caixa(5.4, -.1, .05, 2.6, 5.1, .03, calc, .01)
    caixa(-.15, 0, 0, .15, 20, 1.8, tij); caixa(10, 0, 0, .15, 20, 1.8, tij); caixa(-.15, 20, 0, 10.3, .15, 1.8, tij); carro(5.9, .6, (214, 74, 62))
    for x, y, k in ((-4, 2.5, 1.1), (-6, 13, 1.4), (-3.4, 20, 1.1), (4, 24.5, 1.5), (9, 26, 1.2), (12.2, 3.0, .9), (21, 21, 1.4), (-9, -14, 1.4), (17, -14, 1.3)):
        arvore(x, y, k)
    # casa do vizinho e outra do outro lado
    for x0, cor in ((14.0, (226, 196, 150)), (-16.5, (170, 196, 206))):
        caixa(x0, 5, 0, 7, 11, 2.7, mat('viz' + str(x0), cor)); me = bpy.data.meshes.new('t'); a, b, c, d, h = x0 - .4, x0 + 7.4, 4.6, 16.4, 1.7
        me.from_pydata([(a, c, 2.7), (b, c, 2.7), (b, d, 2.7), (a, d, 2.7), ((a + b) / 2, c, 2.7 + h), ((a + b) / 2, d, 2.7 + h)], [], [(0, 1, 4), (2, 3, 5), (0, 4, 5, 3), (1, 2, 5, 4), (0, 3, 2, 1)]); me.materials.append(mat('telha', (178, 88, 66), .85)); S.collection.objects.link(bpy.data.objects.new('t', me))
        caixa(x0 + 2.9, 4.95, 0, 1, .08, 2.1, mat('porta', (120, 82, 54)))
    # casa do teste: esquerda na divisa, direita móvel
    def parede(x, y, a, b, est=False, z=.1, h=PE, t=True):
        caixa(x, y, z, a, b, h, par, .01, est)
        if t:
            caixa(x - .01, y - .01, z + h, a + .02, b + .02, .05, topo, .01, est)
    L = XD - E - E       # comprimento das peças que vão da esquerda até a parede da direita
    caixa(.05, FR, .03, XD - .05, FU - FR, .08, piso, .01, True)
    for x, y, a, b, c, est in ((E, FR + E, L, 4.0, (232, 190, 120), True), (5.0, 9.15, XD - 5.15, 3.0, (132, 186, 214), True), (5.0, 12.3, XD - 5.15, 1.45, (214, 220, 226), True), (5.0, 13.9, XD - 5.15, 2.95, (226, 156, 140), True), (E, 9.15, 4.7, 7.7, (178, 204, 156), False)):
        caixa(x, y, .11, a, b, .015, mat('pi' + str(c), c, .6), 0, est)
    parede(0, FR, E, FU - FR); parede(E, FR, 1.5, E); parede(2.75, FR, 1.0, E, z=1.0 + .1, h=.0001, t=False)
    parede(2.75, FR, .9, E); parede(3.65, FR, 2.6, E, h=.9, t=False); parede(3.65, FR, 2.6, E, z=2.2, h=.6); parede(6.25, FR, XD - 6.25 - E, E, True)
    parede(1.65, FR, 1.1, E, z=2.25, h=.55); caixa(3.65, FR + .05, 1.0, 2.6, .05, 1.2, mat('vidroj', (176, 214, 232), .1, .45), 0)
    parede(E, FU - E, L, E, True); parede(E, 9.0, 2.6, E)
    parede(4.85, 9.0, XD - 4.85 - E, E, True); parede(4.85, 9.15, E, 1.95); parede(4.85, 12.0, E, .3); parede(4.85, 12.15, XD - 4.85 - E, E, True); parede(4.85, 13.1, E, .8); parede(4.85, 13.75, XD - 4.85 - E, E, True); parede(4.85, 14.8, E, 2.05)
    # parede da direita: um grupo só, com duas janelas
    O['dir'] = vazio(0, 0, 0); g = O['dir']; J = ((10.0, 11.7), (14.5, 16.2)); za, zb = 1.05, 2.3
    def pd(y0, y1, z0, z1):
        caixa(XD - E, y0, .1 + z0, E, y1 - y0, z1 - z0, par, .005, pai=g)
    pd(FR, J[0][0], 0, PE); pd(J[0][1], J[1][0], 0, PE); pd(J[1][1], FU, 0, PE); caixa(XD - E - .01, FR - .01, .1 + PE, E + .02, FU - FR + .02, .05, topo, .01, pai=g); O['tij'] = []; O['vid'] = []; quadro, vj = mat('caixilho', (250, 250, 250), .4), mat('vidroj', (176, 214, 232))
    for y0, y1 in J:
        pd(y0, y1, 0, za); pd(y0, y1, zb, PE)
        for a in (y0, (y0 + y1) / 2 - .03, y1 - .06):
            O['vid'].append(caixa(XD - E + .03, a, .1 + za, .09, .06, zb - za, quadro, .005, pai=g))
        for z in (za, zb - .06):
            O['vid'].append(caixa(XD - E + .03, y0, .1 + z, .09, y1 - y0, .06, quadro, .005, pai=g))
        nl, nc = 7, 5; h, lg = (zb - za) / nl, (y1 - y0) / nc
        for k in range(nl):
            for c in range(nc + (k % 2)):
                a = y0 + (c - .5 * (k % 2)) * lg; i0, i1 = max(y0, a), min(y1, a + lg); o = caixa(0, 0, 0, E + .02, i1 - i0 - .015, h - .015, tij, .008, pai=g); o.location = (XD - E - .01, i0 + .0075, .1 + za + k * h); O['tij'].append((o, (k * nc + c) / (nl * nc + 3), o.location.copy()))
    O['teto'] = caixa(4.9, 9.05, .1 + PE, XD - 4.9, FU - 9.05, .08, par, 0, True); O['arg'] = [caixa(XD - E + .03, y0, .1 + za, .08, y1 - y0, zb - za, mat('argamassa', (150, 142, 132), .95), 0, pai=g) for y0, y1 in J]
    # móveis
    mad, br, az, ver = mat('madeira', (160, 116, 76)), mat('lencol', (248, 246, 240)), mat('azul', (70, 112, 186)), mat('verde', (86, 158, 118))
    for y, c in ((10.35, az), (14.75, ver)):
        caixa(5.1, y, .12, 2.0, 1.4, .32, mad, .04); caixa(5.15, y + .05, .42, 1.95, 1.3, .2, br, .08); caixa(5.75, y + .03, .46, 1.38, 1.34, .2, c, .08); caixa(5.2, y + .25, .6, .42, .9, .14, br, .07); caixa(5.05, y - .5, .12, .45, .42, .5, mad, .03); cone(5.27, y - .29, .62, .05, .2, br); cone(5.27, y - .29, .8, .16, .2, mat('abajur', (250, 214, 130)), .1)
    caixa(.5, 6.4, .12, .9, 2.3, .42, az, .1); caixa(.3, 6.4, .12, .35, 2.3, .85, az, .1); caixa(2.0, 7.0, .12, .7, 1.1, .34, mad, .03); caixa(5.9, 7.1, .12, 1.5, .95, .72, mad, .03)
    for x, y in ((6.1, 6.6), (6.9, 6.6), (6.1, 8.2), (6.9, 8.2)):
        caixa(x, y, .12, .42, .42, .45, br, .04)
    caixa(.2, 9.5, .12, .6, 4.5, .85, br, .03); caixa(.2, 14.3, .12, .7, .7, 1.7, mat('gela', (200, 210, 220), .3), .05); caixa(1.9, 12.2, .12, 1.2, .8, .74, mad, .03)
    # marcas de obra: cota do corredor, faixa da lei e área perdida
    am, vm = mat('cota', (255, 196, 40), .5, 1, .8), mat('faixa', (240, 52, 46), .6, .38, .45); O['cota'] = [caixa(0, 6.3, .1, 1, .07, .03, am, 0), caixa(0, 6.05, .1, .05, .57, .03, am, 0), caixa(9.95, 6.05, .1, .05, .57, .03, am, 0)]
    O['faixa'] = caixa(8.5, FR, .06, 1.5, FU - FR, 2.72, vm, 0); O['perda'] = caixa(8.51, FR, .1, .49, FU - FR, PE, mat('perda', (240, 52, 46), .6, .55, .6), 0)
    O['dono'] = Gente(mat('camisa', (28, 150, 226)), mat('capacete', (255, 138, 36), .35), True); O['viz'] = Gente(mat('camisa2', (126, 92, 176)), mat('palha', (232, 200, 130), .9), False)
    caixa(10.5, 10.2, 0, .9, 1.3, .62, mad, .03)
    # luz: sol vindo da direita, que é o lado das janelas
    sol = bpy.data.lights.new('sol', 'SUN'); sol.energy = 4.2; sol.angle = .035; sol.color = (1, .95, .86); so = bpy.data.objects.new('sol', sol); so.rotation_euler = (math.radians(-9), math.radians(47), math.radians(-16)); S.collection.objects.link(so)
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = w.node_tree.nodes['Background']; n.inputs[0].default_value = (.5, .72, 1, 1); n.inputs[1].default_value = .62
    nt = w.node_tree; ceu = nt.nodes.new('ShaderNodeBackground'); ceu.inputs[0].default_value = (.16, .5, 1, 1); ceu.inputs[1].default_value = 1.5; mx = nt.nodes.new('ShaderNodeMixShader'); lp = nt.nodes.new('ShaderNodeLightPath')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(n.outputs[0], mx.inputs[1]); nt.links.new(ceu.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs[0])
    O['luz'] = []
    for y0, y1 in J:        # a claridade que entra pela janela aberta
        lz = bpy.data.lights.new('jan', 'AREA'); lz.shape = 'RECTANGLE'; lz.size = y1 - y0 - .1; lz.size_y = zb - za - .1; lz.color = (1, .93, .8); lo = bpy.data.objects.new('jan', lz); lo.parent = g; lo.location = (XD - E - .03, (y0 + y1) / 2, .1 + (za + zb) / 2)
        lo.rotation_euler = Vector((-1, 0, -.35)).to_track_quat('-Z', 'Y').to_euler(); lo.visible_camera = False; S.collection.objects.link(lo); O['luz'].append(lz)
    c = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', c); S.collection.objects.link(cam); S.camera = cam; O['cam'] = cam
    return S, O


def aplicar(O, q):
    e = q['e']; s = e['s']; O['dir'].location.x = -s
    for o, a in DEP:
        o.scale.x = (a - s) / a
    for o, ordem, base in O['tij']:
        u = min(1, max(0, ((1 - e['j']) * 1.25 - ordem) / .25)); o.hide_render = u <= 0; o.scale = (max(.01, u),) * 3; o.location = base + Vector((.5 * (1 - u), 0, .25 * (1 - u)))
    for o in O['vid']:
        o.hide_render = e['j'] < .5
    O['teto'].hide_render = e['teto'] < .5; O['teto'].visible_camera = e['teto'] > 1.5
    for o in O['arg']:
        o.hide_render = e['j'] > .04
    for lz in O['luz']:
        lz.energy = 95 * max(0, e['j'] - .05) if e['teto'] > .5 else 0
    for o in O['cota']:
        o.hide_render = e['cota'] < .5
    x0 = XD - s; O['cota'][0].location.x = x0; O['cota'][0].scale.x = 10 - x0; O['cota'][1].location.x = x0
    O['faixa'].hide_render = e['faixa'] < .5; O['perda'].hide_render = e['perda'] < .5
    d = q['dono']; O['dono'].g.location = (d[0], d[1], d[2] + .08) if d else (0, 0, -9)
    if d:
        O['dono'].g.rotation_euler.z = math.radians(d[3]); O['dono'].pose(d[4], q['t'])
    O['viz'].g.location = (10.75, 10.85, -1.9 + 2.55 * e['viz']) if e['viz'] > .02 else (0, 0, -9); O['viz'].g.rotation_euler.z = math.radians(-90); O['viz'].pose(q['viz_pose'], q['t'])
    c, a = Vector(q['cam']), Vector(q['alvo']); O['cam'].location = c; O['cam'].rotation_euler = (a - c).to_track_quat('-Z', 'Y').to_euler(); O['cam'].data.lens = q['lente']


def main():
    a = argparse.ArgumentParser(); a.add_argument('plano'); a.add_argument('--saida', required=True); a.add_argument('--parte', default='0/1'); a.add_argument('--escala', type=float, default=.5); a.add_argument('--amostras', type=int, default=16); a.add_argument('--quadros'); a = a.parse_args()
    P = json.loads(Path(a.plano).read_text(encoding='utf-8')); S, O = montar(); R = S.render; R.engine = 'CYCLES'; C = S.cycles; C.device = 'CPU'; C.samples = a.amostras; C.use_adaptive_sampling = True; C.adaptive_threshold = .05; C.use_denoising = True; C.denoiser = 'OPENIMAGEDENOISE'
    C.max_bounces = 5; C.diffuse_bounces = 3; C.glossy_bounces = 2; C.transparent_max_bounces = 4; C.caustics_reflective = C.caustics_refractive = False; C.seed = 7; R.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .45
    R.resolution_x, R.resolution_y = round(1080 * a.escala), round(1920 * a.escala); R.image_settings.file_format = 'JPEG'; R.image_settings.quality = 95; d = Path(a.saida); d.mkdir(parents=True, exist_ok=True)
    k, n = map(int, a.parte.split('/')); lista = [int(x) for x in a.quadros.split(',')] if a.quadros else range(k, len(P['quadros']), n); pts = {}; t0 = time.time()
    for i in lista:
        q = P['quadros'][i]; aplicar(O, q); bpy.context.view_layer.update(); R.filepath = str(d / f'{i:05d}.jpg'); bpy.ops.render.render(write_still=True)
        pts[i] = [[round(v, 5) for v in world_to_camera_view(S, O['cam'], Vector(m[1:]))] for m in P['planos'][q['plano']]['marcas']]
    (d / f'pontos-{k:03d}.json').write_text(json.dumps(pts)); print('TEMPO', len(lista), 'quadros', round((time.time() - t0) / max(1, len(lista)), 2), 's por quadro', flush=True)


if __name__ == '__main__':
    main()
