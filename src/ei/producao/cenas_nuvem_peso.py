"""Peso da nuvem. Modos: balanca, elefantes, cima, cubo, colher, pingo, gota, cai, relogio, sobe, disputa, ar, empate, junta, chuva. Nada em escala."""
import math
import random

from . import W, H
from .cenas_pisada import _elefante
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
BOLAS = ((-.62, .1, .36), (-.3, -.16, .44), (.1, -.26, .5), (.46, -.06, .42), (.74, .14, .3), (.05, .1, .46), (-.3, .14, .4), (.42, .16, .34))      # nuvem de base reta


def _fofa(ctx, x, y, s, t=0.0, c='#FFFFFF', alfa=1.0, cara=None, lw=11):
    """Cúmulo de base reta; (x, y) = meio da base; s = meia largura."""
    ctx.save(); ctx.translate(x, y); base = .36 * s
    def forma():
        ctx.new_path()
        for i, (dx, dy, r) in enumerate(BOLAS):
            ctx.new_sub_path(); ctx.arc(dx * s, dy * s - base, r * s * (1 + .025 * math.sin(t * 2.4 + i)), 0, 2 * math.pi)
    ctx.save(); ctx.rectangle(-2 * s, -3 * s, 4 * s, 3 * s); ctx.clip(); forma(); ctx.set_source_rgba(*cor('#14122A', alfa)); ctx.set_line_width(lw * 2); ctx.stroke()
    ctx.restore(); ctx.save(); ctx.rectangle(-2 * s, -3 * s, 4 * s, 3 * s); ctx.clip(); forma(); ctx.set_source_rgba(*cor(c, alfa)); ctx.fill()
    ctx.restore(); ctx.move_to(-.87 * s, 0); ctx.line_to(.945 * s, 0); preencher(ctx, None, lw=lw, stroke=cor('#14122A', alfa))
    if cara:
        for dx in (-.16, .2):
            ctx.new_path(); ctx.arc(dx * s, -.42 * s, .075 * s, 0, 2 * math.pi); preencher(ctx, '#14122A', lw=0); ctx.new_path(); ctx.arc(dx * s + .02 * s, -.445 * s, .026 * s, 0, 2 * math.pi); preencher(ctx, 'branco', lw=0)
        if cara == 'feliz':
            ctx.new_path(); ctx.arc(.02 * s, -.34 * s, .1 * s, .15 * math.pi, .85 * math.pi); preencher(ctx, None, lw=9)
        else:
            ctx.new_path(); ctx.arc(.02 * s, -.24 * s, .06 * s, 0, 2 * math.pi); preencher(ctx, '#7A1E3A', lw=7)
    ctx.restore()


def _ceu(ctx, t, chao=True):
    fundo(ctx, W, H, '#2C6FD1', '#9ADBFF', t=0, bolinhas=False)
    if chao:
        for x, r, c in ((180, 420, '#4CC36B'), (880, 480, '#3FA34D')):
            ctx.new_path(); ctx.arc(x, 1180 + r * .8, r, math.pi, 2 * math.pi); ctx.close_path(); preencher(ctx, c, lw=8)
        ctx.rectangle(-60, 1190, W + 120, H); preencher(ctx, '#3FA34D', lw=0)


def _gotinhas(ctx, x, y, w, h, t, n=46, c='ciano', vy=0.0, r=(6, 13), semente=5):
    rnd = random.Random(semente)
    for i in range(n):
        gx, gy = rnd.uniform(-w, w), rnd.uniform(-h, h); f = rnd.uniform(0, 6)
        ctx.new_path(); ctx.arc(x + gx + 5 * math.sin(t * 2 + f), y + (gy + vy * t + h) % (2 * h) - h, rnd.uniform(*r), 0, 2 * math.pi); preencher(ctx, c, lw=4)


def _gota(ctx, x, y, r, c='ciano'):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, c, lw=max(6, r * .06)); ctx.new_path(); ctx.arc(x - r * .35, y - r * .35, r * .18, 0, 2 * math.pi); preencher(ctx, (1, 1, 1, .8), lw=0)


def _manada(ctx, t, parte=1.0):
    """Cem elefantes contados, em filas que formam uma nuvem; de y 380 a 1140."""
    pos = []
    for li, qt in enumerate((4, 7, 10, 11, 12, 12, 12, 11, 11, 10)):
        pos += [(CX + (j - (qt - 1) / 2) * 80, 440 + li * 72 + 7 * math.sin(t * 2.4 + li + j * .7)) for j in range(qt)]
    vis = pos[:int(parte * len(pos)) + 1]
    for rr, c in ((66, '#14122A'), (56, '#FFFFFF')):
        for x, y in vis:
            ctx.new_path(); ctx.arc(x, y - 30, rr, 0, 2 * math.pi); preencher(ctx, c, lw=0)
    for i, (x, y) in enumerate(vis):
        ctx.save(); ctx.translate(x - 9, y); ctx.scale(.345, .345); _elefante(ctx, 0, 0, 160, t + i); ctx.restore()


def nuvem_peso(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'balanca'); k = ease_out_cubic(clamp(t / .8))
    if m == 'balanca':
        _ceu(ctx, t); q = 1 - ease_in_out(clamp((t - .05) / .55)); a = math.exp(-2.2 * max(0, t - .6)) * math.sin(12 * max(0, t - .6)) if t > .6 else 0; af = 22 * (1 - q) + 16 * a; y = 940 + af
        ctx.rectangle(CX - 70, 940, 140, 130); preencher(ctx, '#4A4F66', lw=10); ret_arredondado(ctx, CX - 330, y - 14, 660, 52, 20); preencher(ctx, 'cinza', lw=10)
        ret_arredondado(ctx, CX - 300, 1030, 600, 190, 40); preencher(ctx, 'vermelho', lw=12); ret_arredondado(ctx, CX - 215, 1062, 430, 126, 22); preencher(ctx, '#0E2B1A', lw=8)
        s = v.get('visor', '? ? ?'); texto(ctx, s, CX, 1125, 92 * (1 if '?' in s else pop(t - .3, .3)), 'verde', contorno=0, largura_max=400)
        _fofa(ctx, CX - 10, y - 20 - 260 * q, 390, t, cara=v.get('_cara', 'feliz'))
    elif m == 'cubo':
        _ceu(ctx, t); L = 520; x0, y1 = CX - 330, 1050; d = 130; p = clamp(t / 1.0); am = cor('amarelo'); f = 6 * math.sin(t * 2.4)
        vs = ((0, 0), (L, 0), (L + d, -d), (L + d, -L - d), (d, -L - d), (0, -L)); tu = []
        for (ax, ay), (bx, by) in zip(vs, vs[1:] + vs[:1]):      # tufos em volta: nuvem em forma de cubo
            n = max(2, round(math.hypot(bx - ax, by - ay) / 88)); tu += [(x0 + ax + (bx - ax) * i / n, y1 + ay + (by - ay) * i / n, 46 + 8 * math.sin(i * 2.3 + ax) + .4 * f) for i in range(n)]
        for e, c in ((11, '#14122A'), (0, '#FFFFFF')):
            for px, py, r in tu:
                ctx.new_path(); ctx.arc(px, py, r + e, 0, 2 * math.pi); preencher(ctx, c, lw=0)
        for pts, c in ((((0, 0), (L, 0), (L, -L), (0, -L)), '#FFFFFF'), (((0, -L), (L, -L), (L + d, -L - d), (d, -L - d)), '#E9F2FF'), (((L, 0), (L + d, -d), (L + d, -L - d), (L, -L)), '#BFD0E8')):      # a nuvem enche o cubo inteiro
            ctx.new_path()
            for px, py in pts:
                ctx.line_to(x0 + px, y1 + py)
            ctx.close_path(); preencher(ctx, c, lw=0)
        for px, py, r in ((90, -70, 70), (210, -60, 62), (330, -72, 74), (440, -62, 60), (80, -430, 62), (200, -452, 54), (430, -440, 60), (60, -250, 52), (465, -245, 50)):      # tufos na face da frente
            ctx.new_path(); ctx.arc(x0 + px + f * (1 if py > -200 else -1), y1 + py + 20, r, 1.12 * math.pi, 1.88 * math.pi); preencher(ctx, None, lw=12, stroke=cor('#C4D6EF'))
        if v.get('_cara'):
            for dx in (-85, 85):
                ctx.new_path(); ctx.arc(x0 + L / 2 + dx, y1 - 285, 30, 0, 2 * math.pi); preencher(ctx, '#14122A', lw=0); ctx.new_path(); ctx.arc(x0 + L / 2 + dx + 9, y1 - 295, 10, 0, 2 * math.pi); preencher(ctx, 'branco', lw=0)
            ctx.new_path(); ctx.arc(x0 + L / 2, y1 - 262, 42, .15 * math.pi, .85 * math.pi); preencher(ctx, None, lw=11)
        for x1, y0, x2, y2 in ((x0, y1, x0 + L, y1), (x0, y1 - L, x0 + L, y1 - L), (x0, y1, x0, y1 - L), (x0 + L, y1, x0 + L, y1 - L), (x0 + d, y1 - L - d, x0 + L + d, y1 - L - d), (x0 + L + d, y1 - d, x0 + L + d, y1 - L - d), (x0, y1 - L, x0 + d, y1 - L - d), (x0 + L, y1 - L, x0 + L + d, y1 - L - d), (x0 + L, y1, x0 + L + d, y1 - d)):
            ctx.move_to(x1, y0); ctx.line_to(x1 + (x2 - x1) * p, y0 + (y2 - y0) * p); preencher(ctx, None, lw=18); ctx.move_to(x1, y0); ctx.line_to(x1 + (x2 - x1) * p, y0 + (y2 - y0) * p); preencher(ctx, None, lw=9, stroke=am)
        if v.get('_grade'):
            for i in range(1, 13):
                u = i * L / 13; ctx.move_to(x0 + u, y1); ctx.line_to(x0 + u, y1 - L * p); ctx.line_to(x0 + u + d * p, y1 - L - d * p); ctx.move_to(x0, y1 - u); ctx.line_to(x0 + L * p, y1 - u); ctx.line_to(x0 + (L + d) * p, y1 - u - d * p)
                ctx.move_to(x0 + L + i * d / 13, y1 - i * d / 13); ctx.line_to(x0 + L + i * d / 13, y1 - i * d / 13 - L * p); ctx.move_to(x0 + i * d / 13, y1 - L - i * d / 13); ctx.line_to(x0 + i * d / 13 + L * p, y1 - L - i * d / 13)
            preencher(ctx, None, lw=4, stroke=cor('#8A5A00'))
        for s, x, y, at in ((v.get('lado', ''), x0 + L / 2, y1 + 100, .3), (v.get('lado', ''), x0 + L + d + 72, y1 - d - L / 2 + 60, .6), (v.get('lado', ''), x0 + L + 172, y1 + 40, .9)):
            if s and t > at:
                texto(ctx, s, x, y, 76 * pop(t - at, .3), 'amarelo', contorno=15)
    elif m == 'colher':      # um metro cúbico de nuvem e a água que tem nele
        raiox_fundo(ctx, W, H, t); L = cor('raiox_linha'); x0, y0, s = 180, 520, 480; d = 120
        for x1, y1, x2, y2 in ((x0, y0, x0 + s, y0), (x0, y0 + s, x0 + s, y0 + s), (x0, y0, x0, y0 + s), (x0 + s, y0, x0 + s, y0 + s), (x0, y0, x0 + d, y0 - d), (x0 + s, y0, x0 + s + d, y0 - d), (x0 + d, y0 - d, x0 + s + d, y0 - d), (x0 + s + d, y0 - d, x0 + s + d, y0 + s - d), (x0 + s, y0 + s, x0 + s + d, y0 + s - d)):
            ctx.move_to(x1, y1); ctx.line_to(x2, y2); preencher(ctx, None, lw=9, stroke=L)
        _gotinhas(ctx, x0 + s / 2, y0 + s / 2, s / 2 - 24, s / 2 - 24, t, 60, r=(5, 9)); texto(ctx, v.get('caixa', ''), x0 + s / 2, y0 + s + 66, 66, 'branco', contorno=14, largura_max=560)
        a = ease_in_out(clamp((t - .7) / .8)); seta(ctx, 800, 700, 800 + 60 * a + 1, 700, 'amarelo', lw=20); _gota(ctx, 930, 700, max(2, 52 * a)); texto(ctx, v.get('agua', ''), 900, 830, 84 * max(.02, a), 'ciano', contorno=15, largura_max=290)
    elif m == 'elefantes':      # cem elefantes contados, em filas que formam a nuvem
        _ceu(ctx, t); _manada(ctx, t, clamp(t / .9) if v.get('_entra') else 1)
    elif m == 'cima':      # a nuvem em cima da pessoa
        _ceu(ctx, t); boneco(ctx, CX, 1190, 300, v.get('expressao', 'surpreso'), None, t); y = 700 + 18 * math.sin(t * 2)
        y, q = (850 + 18 * math.sin(t * 2), 330) if v.get('_bicho') else (y + 90, 370)
        if v.get('_bicho'):
            _elefante(ctx, CX - 30, y - 345, 290, t)
        _fofa(ctx, CX - 10, y, q, t, c=v.get('cor', '#FFFFFF'), cara=v.get('_cara'))
    elif m == 'pingo':      # conta-gotas: dez gotas contadas
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t); n = min(10, int(t / .17)); ctx.rectangle(CX - 46, 560, 92, 150); preencher(ctx, cor('branco', .35), lw=10); ctx.move_to(CX - 46, 708); ctx.line_to(CX - 12, 790); ctx.line_to(CX + 12, 790); ctx.line_to(CX + 46, 708); ctx.close_path(); preencher(ctx, cor('ciano', .8), lw=10); ret_arredondado(ctx, CX - 62, 400, 124, 170, 56); preencher(ctx, 'vermelho', lw=11)
        if n < 10:
            _gota(ctx, CX, 800 + 200 * ((t / .17) % 1), 20)
        for i in range(n):
            _gota(ctx, CX + (i - 4.5) * 92, 1060, 36)
    elif m == 'relogio':      # seis horas para descer um quilômetro
        raiox_fundo(ctx, W, H, t); q = clamp((t - .2) / max(1.5, dur * .7)); x = 250; ctx.move_to(x, 450); ctx.line_to(x, 1090); preencher(ctx, None, lw=9, stroke=cor('branco', .6)); ctx.move_to(x - 70, 450); ctx.line_to(x + 70, 450); ctx.move_to(x - 70, 1090); ctx.line_to(x + 70, 1090); preencher(ctx, None, lw=11, stroke=cor('branco'))
        _gota(ctx, x, 450 + 640 * q, 44); texto(ctx, v.get('altura_txt', ''), x + 30, 1165, 72, 'branco', contorno=14); cx, cy, r = 700, 770, 235; ctx.new_path(); ctx.arc(cx, cy, r, 0, 2 * math.pi); preencher(ctx, 'branco', lw=16)
        ctx.move_to(cx, cy); ctx.arc(cx, cy, r - 22, -math.pi / 2, -math.pi / 2 + max(.01, q * math.pi * 5.8 / 6)); ctx.close_path(); preencher(ctx, cor('laranja', .8), lw=0)
        for i in range(12):
            a = i * math.pi / 6; ctx.move_to(cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a)); ctx.line_to(cx + (r - 16) * math.cos(a), cy + (r - 16) * math.sin(a)); preencher(ctx, None, lw=9)
        for a, L, lw in ((-math.pi / 2 + q * math.pi * 5.8 / 6, 120, 20), (-math.pi / 2 + q * 2 * math.pi * 5.8, 180, 12)):
            ctx.move_to(cx, cy); ctx.line_to(cx + L * math.cos(a), cy + L * math.sin(a)); preencher(ctx, None, lw=lw)
    elif m == 'gota':      # dentro da nuvem: gotinhas de pertinho
        raiox_fundo(ctx, W, H, t); z = .4 + .6 * ease_in_out(clamp(t / 1.1)); _gotinhas(ctx, CX, 760, 470, 420, t, 54, vy=9, r=(8 * z, 24 * z))
        if v.get('_lupa'):
            _gota(ctx, CX, 720, 150 * z, 'ciano'); ctx.new_path(); ctx.arc(CX, 720, 215 * z, 0, 2 * math.pi); preencher(ctx, None, lw=30); ctx.new_path(); ctx.arc(CX, 720, 215 * z, 0, 2 * math.pi); preencher(ctx, None, lw=18, stroke=cor('amarelo')); ctx.move_to(CX + 152 * z, 720 + 152 * z); ctx.line_to(CX + 300 * z, 720 + 300 * z); preencher(ctx, None, lw=54); ctx.move_to(CX + 152 * z, 720 + 152 * z); ctx.line_to(CX + 300 * z, 720 + 300 * z); preencher(ctx, None, lw=36, stroke=cor('amarelo'))
    elif m == 'cai':      # velocidade de queda da gotinha
        raiox_fundo(ctx, W, H, t); y = 470 + (259 * t) % 480; ctx.rectangle(700, 430, 150, 660); preencher(ctx, 'amarelo', lw=10)
        for i in range(12):
            yy = 460 + i * 54; ctx.move_to(700, yy); ctx.line_to(700 + (75 if i % 2 == 0 else 42), yy); preencher(ctx, None, lw=7)
        texto(ctx, 'cm', 805, 1040, 52, '#14122A', contorno=0)
        for i in range(1, 5):
            ctx.new_path(); ctx.arc(400, y - i * 26, 60 - i * 9, 0, 2 * math.pi); preencher(ctx, cor('ciano', .16), lw=0)
        _gota(ctx, 400, y, 56); seta(ctx, 400, y + 74, 400, y + 160, 'vermelho', lw=22); texto(ctx, 'gotinha ampliada', CX, 1222, 46, 'branco', contorno=10)
        texto(ctx, v.get('valor', ''), 360, 1138, 84 * pop(t - .3, .3), 'vermelho', contorno=16, largura_max=560)
    elif m == 'sobe':      # o ar que sobe empurra as gotinhas para cima
        raiox_fundo(ctx, W, H, t); _fofa(ctx, CX - 10, 800, 400, t, alfa=.28); _gotinhas(ctx, CX, 640, 320, 130, t, 34, r=(8, 15))
        for i, x in enumerate((230, 390, 550, 710, 870)):
            p = (t * 1.1 + i * .37) % 1; y = 1130 - 150 * p; seta(ctx, x, y + 40, x, y - 130, 'verde', lw=28)
        texto(ctx, 'AR SUBINDO', CX, 1215, 66, 'verde', contorno=14)
    elif m == 'disputa':      # a queda da gotinha contra a subida do ar
        raiox_fundo(ctx, W, H, t); p = 14 * math.sin(t * 6); _gota(ctx, 280, 760, 58); seta(ctx, 280, 838, 280, 838 + 62, 'vermelho', lw=18); seta(ctx, 740, 1010 + p, 740, 1010 + p - 560 * max(.2, k), 'verde', lw=70)
        texto(ctx, 'GOTINHA', 280, 640, 58, 'ciano', contorno=14); texto(ctx, v.get('cai', ''), 280, 985, 76, 'vermelho', contorno=16, largura_max=400); texto(ctx, 'AR', 740, 1100, 66, 'branco', contorno=14); texto(ctx, v.get('sobe', ''), 740, 1175, 70, 'verde', contorno=16, largura_max=500)
    elif m == 'empate':      # nuvem de um lado, elefantes do outro, balança reta
        _ceu(ctx, t); g = .16 * math.exp(-2.4 * t) * math.cos(9 * t); py = 930; ctx.move_to(CX, py + 20); ctx.line_to(CX - 90, 1190); ctx.line_to(CX + 90, 1190); ctx.close_path(); preencher(ctx, 'laranja', lw=11); ctx.save(); ctx.translate(CX, py); ctx.rotate(g); ret_arredondado(ctx, -460, -22, 920, 44, 18); preencher(ctx, 'cinza', lw=11)
        _fofa(ctx, -245, -28, 205, t, cara='feliz'); ctx.translate(235, -26); ctx.scale(.44, .44); ctx.translate(-CX, -1130); _manada(ctx, t); ctx.restore(); texto(ctx, v.get('lado_a', ''), 290, 500, 66, 'branco', contorno=15, largura_max=430); texto(ctx, v.get('lado_b', ''), 780, 440, 66, 'cinza', contorno=15, largura_max=460); texto(ctx, v.get('rotulo', ''), 780, 515, 54, 'amarelo', contorno=13, largura_max=400)
    elif m == 'ar':      # balança de dois pratos: água da nuvem e o ar no mesmo espaço
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t); g = .2 * ease_in_out(clamp((t - .15) / .9)) + .012 * math.sin(t * 4); py = 620
        ctx.move_to(CX, py); ctx.line_to(CX, 1120); preencher(ctx, None, lw=46); ctx.move_to(CX, py); ctx.line_to(CX, 1120); preencher(ctx, None, lw=28, stroke=cor('cinza')); ret_arredondado(ctx, CX - 170, 1110, 340, 50, 20); preencher(ctx, 'cinza', lw=10)
        ax, ay, bx, by = CX - 290 * math.cos(g), py - 290 * math.sin(g), CX + 290 * math.cos(g), py + 290 * math.sin(g)
        ctx.move_to(ax, ay); ctx.line_to(bx, by); preencher(ctx, None, lw=44); ctx.move_to(ax, ay); ctx.line_to(bx, by); preencher(ctx, None, lw=26, stroke=cor('amarelo')); ctx.new_path(); ctx.arc(CX, py, 34, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=10)
        for x, y in ((ax, ay), (bx, by)):
            for dx in (-120, 120):
                ctx.move_to(x, y); ctx.line_to(x + dx, y + 230); preencher(ctx, None, lw=8, stroke=cor('branco'))
            ctx.new_path(); ctx.arc(x, y + 226, 140, 0, math.pi); ctx.close_path(); ctx.save(); ctx.restore(); preencher(ctx, 'cinza', lw=10)
        _gota(ctx, ax, ay + 190, 34); ret_arredondado(ctx, bx - 100, by + 34, 200, 188, 16); preencher(ctx, cor('raiox_linha', .4), lw=10)
        for i in range(3):
            yy = by + 78 + i * 48; ctx.move_to(bx - 66, yy)
            for j in range(1, 9):
                ctx.line_to(bx - 66 + j * 16, yy + 9 * math.sin(j * 1.3 + t * 5))
            preencher(ctx, None, lw=8, stroke=cor('branco'))
        texto(ctx, 'ÁGUA', ax, ay + 300, 58, 'ciano', contorno=14); texto(ctx, 'AR', bx, by + 300, 66, 'branco', contorno=14)
        if v.get('agua'):
            texto(ctx, v['agua'], 250, 440, 84 * pop(t - .1, .3), 'ciano', contorno=16, largura_max=400)
        if v.get('ar'):
            texto(ctx, v['ar'], 765, 440, 84 * pop(t - .4, .3), 'branco', contorno=16, largura_max=470)
    elif m == 'junta':      # gotinhas se juntando numa gota grande
        raiox_fundo(ctx, W, H, t); q = ease_in_out(clamp((t - .2) / max(1.2, dur * .55))); rnd = random.Random(9)
        for i in range(60):
            a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(170, 460); d *= 1 - clamp(q * 1.5 - rnd.uniform(0, .5))
            if d > 20:
                ctx.new_path(); ctx.arc(CX + d * math.cos(a), 640 + .85 * d * math.sin(a), 11, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=4)
        z = min(260, 900 * max(0, t - dur * .68) ** 2); _gota(ctx, CX, 640 + z, 24 + 130 * q, '#2F80ED')
        if z > 5:
            seta(ctx, CX, 640 + z + 175, CX, 640 + z + 300, 'vermelho', lw=28)
    elif m == 'chuva':
        fundo(ctx, W, H, '#26304F', '#5C7396', t=0, bolinhas=False); ctx.rectangle(-60, 1190, W + 120, H); preencher(ctx, '#2F6E3D', lw=8); rnd = random.Random(4)
        for i in range(46):
            x, f, vv = rnd.uniform(130, 950), rnd.uniform(0, 1), rnd.uniform(1.3, 1.9); y = 800 + ((f + t * vv) % 1) * 385; ctx.move_to(x, y - 44); ctx.line_to(x - 6, y); preencher(ctx, None, lw=13, stroke=cor('ciano'))
        _fofa(ctx, CX - 10, 815, 395, t, '#8B93AB', cara='surpreso')
    _tela(ctx, v, t, y=270)
