"""Torre de Pisa. Modos: praca, solo, obra, linha, bloco, chao, base, bola, fechada, cava, conta, topo. Sul à direita. Torre de 55 m; 14 px/m na praça, 9 no solo, 42 na base."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
MARM, SOMB = '#F6ECD6', '#4A3F63'
NIVEIS = [(11, 15.5)] + [(6, 15.5)] * 6 + [(8, 12.2)]      # altura e largura de cada andar, em metros: somam 55


def _torre(ctx, x, y, s, graus, curva=1.0, niveis=8, alfa=1.0, base=True):
    """(x, y) = centro da torre no nível do chão; graus > 0 pende para a direita (sul). Devolve o centro do topo na tela."""
    lw = max(3, s * .5); ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(graus))
    if base:
        ctx.rectangle(-9.8 * s, 0, 19.6 * s, 3 * s); preencher(ctx, cor('cinza', alfa), lw=lw)
    for i, (h, w) in enumerate(NIVEIS[:niveis]):
        ctx.rotate(math.radians(-.16 * curva * (i > 0)) if i < 7 else math.radians(-.5 * curva)); ctx.rectangle(-w / 2 * s, -h * s, w * s, h * s); preencher(ctx, cor(MARM, alfa), lw=lw)
        n = 7 if i else 5; p = (w - 1) / n
        for j in range(n):
            a = (-w / 2 + .5 + (j + .5) * p) * s; r = p * .32 * s; topo, pe = -h * s * .72 + (r * .3), -h * s * .14
            ctx.new_path(); ctx.arc(a, topo, r, math.pi, 2 * math.pi); ctx.line_to(a + r, pe); ctx.line_to(a - r, pe); ctx.close_path(); preencher(ctx, cor(SOMB if i else '#CDBB97', alfa), lw=0 if s < 12 else 3)
        ctx.rectangle(-(w / 2 + .5) * s, -h * s - .3 * s, (w + 1) * s, .9 * s); preencher(ctx, cor('#D9C8A2', alfa), lw=max(2, s * .25)); ctx.translate(0, -h * s)
    p = ctx.user_to_device(0, 0); ctx.restore(); return ctx.device_to_user(*p)


def _centro(x, y, s, graus):
    """Centro de peso: 22,6 m acima do fundo da base (19,6 m acima do chão)."""
    a = math.radians(graus); return x + 19.6 * s * math.sin(a), y - 19.6 * s * math.cos(a)


def _tracejada(ctx, x1, y1, x2, y2, c, lw=12):
    for esp, tinta in ((lw + 8, (.08, .07, .16)), (lw, cor(c))):
        ctx.save(); ctx.set_dash([26, 30]); ctx.move_to(x1, y1); ctx.line_to(x2, y2); preencher(ctx, None, lw=esp, stroke=tinta); ctx.restore()


def _peso(ctx, x, y, r=26, t=0.0):
    ctx.arc(x, y, r * (1 + .12 * math.sin(t * 6)), 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=9)


def _ceu(ctx, t, chao):
    fundo(ctx, W, H, '#2C7BD6', '#A6E0FF', t=t, bolinhas=False)
    for i, (nx, ny) in enumerate(((160, 480), (820, 640))):
        xx = (nx + t * (16 + 6 * i)) % 1300 - 100
        for d, r in ((-50, 36), (0, 54), (52, 38)):
            ctx.arc(xx + d, ny, r, 0, 2 * math.pi); preencher(ctx, (1, 1, 1, .55), lw=0)
    ctx.rectangle(-20, chao, W + 40, H); preencher(ctx, '#4CB04F', lw=9)


def _camadas(ctx, t, chao, s, rx=True):
    """Solo na escala: 10 m de silte mole, 30 m de argila mole, areia embaixo."""
    for y0, h, c, amp in ((0, 10, '#A9764A', 5), (10, 30, '#7A5C8E', 9), (40, 130, '#D8B56A', 0)):
        ctx.move_to(-20, chao + y0 * s)
        for x in range(0, W + 40, 30):
            ctx.line_to(x, chao + y0 * s + (amp * math.sin(x / 90 + t * 4) if y0 else 0))
        ctx.line_to(W + 20, chao + (y0 + h) * s + 20); ctx.line_to(-20, chao + (y0 + h) * s + 20); ctx.close_path(); preencher(ctx, c, lw=7)


def pisa(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'praca'); g = v.get('_g', 5.5)
    if m in ('praca', 'fechada'):
        _ceu(ctx, t, 1180); s = 14.5; bal = .9 * math.sin(t * 2.6) * math.exp(-t * .25) if m == 'praca' else 0; x = 520 if m == 'praca' else 600
        tx, ty = _torre(ctx, x, 1180, s, g + bal, base=False)
        if m == 'praca':
            boneco(ctx, 900, 1180, 300, v.get('_cara', 'surpreso'), None, t); boneco(ctx, 170, 1180, 230, 'feliz', 'aponta', t + 1, cor_corpo='rosa')
        else:
            x0 = x - 7.75 * s; _tracejada(ctx, x0, 1180, x0, 440, 'branco'); k = ease_out_cubic((t - .3) / .8); r = 560
            ctx.new_path(); ctx.arc(x0, 1180, r, -math.pi / 2, -math.pi / 2 + math.radians(max(.2, g * k))); preencher(ctx, None, lw=16, stroke=cor('vermelho'))
            texto(ctx, v.get('valor', ''), 270, 640, 150 * pop(t - .5, .35), 'vermelho', contorno=22, largura_max=380)
            for i in range(6):
                ctx.rectangle(60 + i * 180, 1060, 26, 150); preencher(ctx, 'laranja', lw=8)
            for yy in (1085, 1145):
                ctx.rectangle(20, yy, W - 40, 26); preencher(ctx, 'branco', lw=8)
            ctx.save(); ctx.translate(CX, 1110); ctx.rotate(-.04); k = pop(t - .2, .35); ctx.scale(k, k); ret_arredondado(ctx, -230, -64, 460, 128, 20); preencher(ctx, 'vermelho', lw=12); texto(ctx, 'FECHADA', 0, 0, 84, 'branco', contorno=10); ctx.restore()
    elif m == 'solo':
        s = 9; ch = 860; raiox_fundo(ctx, W, H, t); lado = v.get('_lado'); _camadas(ctx, t, ch, s); k = ease_in_out((t - .2) / 1.5) if lado else 0
        if lado:      # o lado sul cede mais
            ctx.rectangle(CX, ch + 10, 9.8 * s, 38 * s); preencher(ctx, cor('vermelho', .16 + .22 * k), lw=0)
        _torre(ctx, CX, ch + 3 + 8 * k, s, 5.5 * k if lado else 5.5)
        if lado:
            a = 10 * math.sin(t * 7); seta(ctx, CX + 105, ch + 60 + a, CX + 105, ch + 60 + 170 * max(k, .55) + a, 'vermelho', lw=30); seta(ctx, CX - 65, ch + 60 + a / 2, CX - 65, ch + 60 + 80 * max(k, .75) + a / 2, 'branco', lw=16)
            texto(ctx, 'NORTE', 230, 760, 66, 'branco', contorno=14); texto(ctx, 'SUL', 860, 760, 66, 'vermelho', contorno=14)
        else:
            texto(ctx, 'BARRO MOLE', CX, ch + 24 * s, 100, 'branco', contorno=18)
    elif m == 'obra':
        _ceu(ctx, t, 1180); n = 1 + int(clamp((t - .1) / (dur * .62)) * 7.01); _torre(ctx, 330, 1180, 14.5, 13, curva=8, niveis=min(8, n), base=False)
        k = pop(t - dur * .55, .4) if t > dur * .55 else .001; ctx.save(); ctx.translate(850, 840 + 10 * math.sin(t * 5)); ctx.scale(k, k); ctx.rotate(.12)      # banana com a mesma curva
        ctx.move_to(-130, 260); ctx.curve_to(60, 180, 90, -90, 10, -270); ctx.line_to(-30, -262); ctx.curve_to(-30, -90, -60, 90, -160, 190); ctx.close_path(); preencher(ctx, 'amarelo', lw=14); ctx.rectangle(-34, -306, 46, 46); preencher(ctx, '#6B4A2B', lw=9); ctx.restore(); texto(ctx, 'curva exagerada', CX, 1240, 46, 'branco', contorno=10)
    elif m == 'linha':
        s = 14; ch = 1080; raiox_fundo(ctx, W, H, t); ctx.rectangle(-20, ch, W + 40, H); preencher(ctx, '#5A4334', lw=8); _torre(ctx, CX - 20, ch, s, g, alfa=.62); cx, cy = _centro(CX - 20, ch, s, g); k = ease_in_out((t - .3) / 1.1)
        fim = ch + 3 * s; seta(ctx, cx, cy, cx, cy + max(60, (fim - cy) * k), 'vermelho', lw=20); _peso(ctx, cx, cy, 30, t); texto(ctx, 'O PESO', cx + 300, cy, 84, 'vermelho', contorno=16)
    elif m == 'bloco':
        fundo(ctx, W, H, 'noite1', 'roxo', t=t); ch = 1120; ctx.rectangle(-20, ch, W + 40, H); preencher(ctx, '#8A90A8', lw=10); w, h = 170, 400; crit = math.degrees(math.atan(w / h))
        q = t / dur
        for i, xx in enumerate((120, 460)):
            if i == 0:
                u = max(0, t - dur * .22); a = 13 * ease_out_cubic(t / .5) if not u else 13 * abs(math.cos(u * 4.5)) * math.exp(-2.4 * u)      # solta: balança e assenta
            else:
                a = 13 + (crit + 4 - 13) * ease_in_out((q - .42) / .2); a += (90 - a) * clamp((q - .62) / .16) ** 2
            px = xx + w; ctx.save(); ctx.translate(px, ch); ctx.rotate(math.radians(a)); ctx.rectangle(-w, -h, w, h); preencher(ctx, 'verde' if i == 0 else 'laranja', lw=12); ctx.restore()
            A = math.radians(a); gx, gy = px - w / 2 * math.cos(A) + h / 2 * math.sin(A), ch - w / 2 * math.sin(A) - h / 2 * math.cos(A)
            if a < 60:
                _tracejada(ctx, gx, gy, gx, ch, 'vermelho', 11)
            _peso(ctx, gx, gy, 20, t)
        texto(ctx, 'DENTRO', 260, 560, 84, 'verde', contorno=16, largura_max=400)
        if q > .5:
            texto(ctx, 'FORA', 740, 560, 84 * pop(t - dur * .5, .3), 'laranja', contorno=16)
    elif m == 'chao':      # o mesmo bloco inclinado em dois chãos
        fundo(ctx, W, H, 'noite1', 'roxo', t=t); ch = 1040; k = ease_in_out((t - .5) / max(.6, dur - .9)); ctx.rectangle(-20, ch, CX + 20, H); preencher(ctx, '#8A90A8', lw=10)
        af = 90 * k; ctx.move_to(CX, ch); ctx.curve_to(CX + 60, ch, CX + 90, ch + .3 * af, CX + 170, ch + .3 * af); ctx.line_to(CX + 370, ch + af); ctx.curve_to(CX + 430, ch + af, CX + 450, ch, W + 20, ch); ctx.line_to(W + 20, H); ctx.line_to(CX, H); ctx.close_path(); preencher(ctx, '#7A5C8E', lw=10)
        for xx, yy, g_, c in ((CX - 270, ch, 6 * abs(math.cos(t * 5)) * math.exp(-2.6 * t), 'verde'), (CX + 270, ch + .65 * af, 4 + 13 * k, 'laranja')):
            A = math.radians(g_); ctx.save(); ctx.translate(xx + (85 if c == 'verde' else 0), yy); ctx.rotate(A); ctx.rectangle(-170 if c == 'verde' else -85, -400, 170, 400); preencher(ctx, c, lw=12); ctx.restore()
        texto(ctx, 'DURO', CX - 270, 1130, 84, 'verde', contorno=16); texto(ctx, 'MOLE', CX + 270, 1200, 84, 'laranja', contorno=16)
    elif m == 'base':
        s = 42; ch = 800; x = CX; raiox_fundo(ctx, W, H, t); ctx.rectangle(-20, ch, W + 40, H); preencher(ctx, '#5A4334', lw=8); ctx.save(); ctx.rectangle(0, 400, W, 1200); ctx.clip(); _torre(ctx, x, ch, s, g, alfa=.6); ctx.restore()
        a = math.radians(g); bx, by = x - 3 * s * math.sin(a), ch + 3 * s * math.cos(a); dx = 2.3 * s; k = ease_out_cubic((t - .2) / .7); yb = by + dx * math.tan(a)
        seta(ctx, bx + dx, 400, bx + dx, 400 + (yb - 400) * max(.2, k), 'vermelho', lw=22); ctx.move_to(bx, by - 200); ctx.line_to(bx, by + (190 if v.get('a') else 80)); preencher(ctx, None, lw=9, stroke=cor('branco'))
        k2 = ease_out_cubic((t - dur * .5) / .6); ye = by + 9.8 * s * math.sin(a)
        if not v.get('a'):
            ctx.rectangle(bx - 9.8 * s * k, by + 90, 19.6 * s * k, 26); preencher(ctx, 'verde', lw=8); texto(ctx, 'BASE', bx, by + 200, 100, 'verde', contorno=18); k2 = 0
        else:
            ctx.rectangle(bx, by + 64, dx, 20); preencher(ctx, 'vermelho', lw=7); texto(ctx, v.get('a', ''), bx + dx + 24, by + 78, 84, 'vermelho', contorno=16, ancora='esquerda')
            texto(ctx, 'centro', bx - 130, by + 60, 56, 'branco', contorno=12)
        if k2 > 0:
            ctx.rectangle(bx, by + 206, 9.8 * s * math.cos(a) * k2, 20); preencher(ctx, 'verde', lw=7); ctx.move_to(bx + 9.8 * s * math.cos(a), ye); ctx.line_to(bx + 9.8 * s * math.cos(a), by + 216); preencher(ctx, None, lw=9, stroke=cor('verde'))
            texto(ctx, v.get('b', ''), bx + 330, by + 272, 84, 'verde', contorno=16)
    elif m == 'bola':
        s = 11; ch = 975; raiox_fundo(ctx, W, H, t); q = clamp(t / (dur * .92)); deg = 3 + 9 * (math.floor(q * 3) + ease_in_out((q * 3) % 1)) / 3 if q < 1 else 12; af = 7 * (deg - 3)
        ctx.move_to(-20, ch); ctx.line_to(CX + 40, ch); ctx.curve_to(CX + 80, ch, CX + 90, ch + af, CX + 150, ch + af); ctx.curve_to(CX + 230, ch + af, CX + 250, ch, CX + 330, ch); ctx.line_to(W + 20, ch); ctx.line_to(W + 20, H); ctx.line_to(-20, H); ctx.close_path(); preencher(ctx, '#7A5C8E', lw=9)
        _torre(ctx, CX, ch + af * .45, s, deg, alfa=.9); k = (deg - 3) / 9; seta(ctx, CX + 9 * s, ch + 48 + af, CX + 9 * s, ch + 100 + 45 * k + af, 'vermelho', lw=22 + 16 * k)
        par = int(q * 6) % 2; texto(ctx, 'AFUNDA' if par else 'INCLINA', 858 if par else 250, ch + 150 if par else 640, 92 if par else 100, 'vermelho' if par else 'amarelo', contorno=18, largura_max=330 if par else 400); texto(ctx, 'inclinação exagerada', CX, 1240, 46, 'branco', contorno=10)
    elif m == 'cava':
        z = v.get('_z', 1); s = 12 * z; ch = 1010 if z == 1 else 720; x = CX - 20 if z == 1 else CX + 40 * z; tira = v.get('_tira'); q = ease_in_out((t - .4) / (dur - .7)) if tira else 0; raiox_fundo(ctx, W, H, t); ctx.rectangle(-20, ch, W + 40, H); preencher(ctx, '#7A5C8E', lw=8)
        deg = g + (1.2 if tira else 0) - (1.7 * q if tira else 0); a = math.radians(deg); _torre(ctx, x, ch, s, deg, alfa=1); ex, ey = x - 9.8 * s * math.cos(a) - 3 * s * math.sin(a), ch - 9.8 * s * math.sin(a) + 3 * s * math.cos(a)
        for i in range(3):      # brocas inclinadas entrando pelo lado alto
            k = ease_out_cubic((t - .15 - .2 * i) / .7); fx, fy = ex + (.6 + 1.9 * i) * s, ey + (2.1 + .3 * i) * s; ox, oy = fx - 9.5 * s, fy - 9.5 * s * .72; vai = .82 + .18 * math.sin(t * 5 + i * 2) if tira else 1; k *= vai
            px, py = ox + (fx - ox) * k, oy + (fy - oy) * k; ctx.move_to(ox, oy); ctx.line_to(px, py); preencher(ctx, None, lw=30 * z ** .5); ctx.move_to(ox, oy); ctx.line_to(px, py); preencher(ctx, None, lw=18 * z ** .5, stroke=cor('laranja'))
            if tira:
                ctx.arc(fx, fy, (16 + 6 * math.sin(t * 5 + i * 2)) * z ** .5, 0, 2 * math.pi); preencher(ctx, '#2B1E38', lw=6)
                for j in range(3):
                    u = (t * .6 + j / 3 + i * .1) % 1; ctx.arc(px + (ox - px) * u, py + (oy - py) * u - 26, 10, 0, 2 * math.pi); preencher(ctx, '#A9764A', lw=5)
        if tira:
            xs = x - 10.4 * s; seta(ctx, xs, ch - 290, xs, ch - 2.6 * s - 20 + 10 * math.sin(t * 6), 'verde', lw=26); texto(ctx, 'BAIXA', xs - 70, ch - 350, 78, 'verde', contorno=16, largura_max=290); texto(ctx, 'giro exagerado', CX, 1240, 46, 'branco', contorno=10)
        else:
            b = 10 * math.sin(t * 6); texto(ctx, 'LADO ALTO', 230, 660, 76, 'verde', contorno=16, largura_max=370); seta(ctx, x - 9.6 * s, 740 + b, x - 9.6 * s, ch - 50 + b, 'verde', lw=24)
            texto(ctx, 'LADO BAIXO', 870, 790, 60, 'vermelho', contorno=14, largura_max=330)
    elif m == 'conta':
        raiox_fundo(ctx, W, H, t); x0, y0, s = 270, 1150, 12.6; k = ease_in_out((t - .2) / .9); tx, ty = _torre(ctx, x0, y0, s, 9 * k + .01, curva=0, base=False, alfa=.85); _tracejada(ctx, x0, y0, x0, ty - 40, 'branco')
        if tx - x0 > 40:
            seta(ctx, x0, ty - 40, tx, ty - 40, 'verde', lw=16)
        texto(ctx, v.get('alt', ''), 700, 720, 130, MARM, contorno=20)
        if t > dur * .45:
            texto(ctx, v.get('a', ''), 730, 890, 90 * pop(t - dur * .45, .35), 'branco', contorno=16, largura_max=540)
        if v.get('b') and t > dur * .6:
            texto(ctx, v['b'], 730, 1010, 90 * pop(t - dur * .6, .35), 'verde', contorno=16, largura_max=540)
        texto(ctx, 'ângulo exagerado', 730, 1120, 46, 'branco', contorno=10)
    elif m == 'topo':
        s = 520; ch = 1140; _ceu(ctx, t, 2100); mov = .44 * s * ease_in_out((t - .3) / 1.4); x = 760 - mov; fundo_y = 620      # topo de perto: 520 px por metro
        _tracejada(ctx, 760, fundo_y - 60, 760, ch, 'vermelho'); ctx.rectangle(-20, fundo_y, x + 20, 150); preencher(ctx, '#D9C8A2', lw=12); ctx.rectangle(-20, fundo_y + 150, x - 50, 700); preencher(ctx, MARM, lw=12)
        for j in range(2):
            a = x - 260 - j * 330; ctx.new_path(); ctx.arc(a, fundo_y + 380, 105, math.pi, 2 * math.pi); ctx.line_to(a + 105, H); ctx.line_to(a - 105, H); ctx.close_path(); preencher(ctx, SOMB, lw=10)
        y = fundo_y - 60
        if mov > 90:
            seta(ctx, 760, y, x, y, 'verde', lw=20)
        texto(ctx, v.get('valor', ''), 760 - .22 * s, y - 110, 130, 'verde', contorno=20, largura_max=420)
        texto(ctx, 'antes', 880, 900, 64, 'vermelho', contorno=14)
    _tela(ctx, v, t, y=290)
