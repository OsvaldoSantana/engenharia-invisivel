"""Curva do cano da pia (fecho hídrico). Modos: pia, reto, rua, curva, coluna, moeda, vaso, relogio, banheiro, predio, telhado, ralo, sanfonado. Água = ciano; cheiro = verde. Na curva: tubo de 4 cm e tampa de 5 cm, mesma escala."""
import math
import random

from . import W, H
from .desenho import CONTORNO, boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, nuvem, pop, preencher, raiox_fundo, ret_arredondado, set_cor, seta
from .desenho import texto as _texto

CX = W / 2
CANO, VAZIO, AGUA = '#D9DDEA', '#2A2350', '#2FA8F0'


def texto(ctx, s, x, y, tam, *a, **k):
    if tam >= 5:      # antes de surgir, o texto não deixa um pontinho de contorno na tela
        _texto(ctx, s, x, y, tam, *a, **k)


def _pontos(xa, y0, yh, s, xf):
    """Linha de centro: desce, faz o U, sobe e vira para a parede. Devolve pontos a cada ~8 px."""
    R, r = 4.4 * s, 3.3 * s; yu = yh + 9 * s - R; xb = xa + 2 * R; p = []
    ln = lambda a, b: p.extend((a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for m in [max(1, int(math.dist(a, b) / 8))] for i in range(m))
    ln((xa, y0), (xa, yu)); n = max(6, int(math.pi * R / 8)); p.extend((xa + R - R * math.cos(math.pi * i / n), yu + R * math.sin(math.pi * i / n)) for i in range(n))
    ln((xb, yu), (xb, yh + r)); n = max(4, int(math.pi * r / 16)); p.extend((xb + r - r * math.cos(math.pi / 2 * i / n), yh + r - r * math.sin(math.pi / 2 * i / n)) for i in range(n))
    ln((xb + r, yh), (xf, yh)); p.append((xf, yh)); return p


def _linha(ctx, p):
    ctx.new_path()
    for i, q in enumerate(p):
        (ctx.line_to if i else ctx.move_to)(*q)


def _tubo(ctx, p, d, nivel=None, xmax=1e4, raio=False, xmin=-1e4):
    """Tubo cortado ao meio, com água parada abaixo de `nivel` (y) e à esquerda de xmax."""
    ctx.set_line_cap(0); ctx.set_line_join(1)
    for w, c in ((d + 34, CONTORNO), (d + 20, 'raiox_linha' if raio else CANO), (d, '#0A3350' if raio else VAZIO)):
        _linha(ctx, p); set_cor(ctx, c); ctx.set_line_width(w); ctx.stroke()
    if nivel is not None:
        ctx.save(); ctx.rectangle(xmin, nivel, xmax - xmin, 4000); ctx.clip(); _linha(ctx, p); set_cor(ctx, AGUA); ctx.set_line_cap(0); ctx.set_line_width(d); ctx.stroke(); ctx.restore()


def _em(p, u):
    return p[int(clamp(u) * (len(p) - 1))]


def _cheiro(ctx, p, t, u0, u1, r=30, n=4, vel=.45, volta=False, esp=26, teto=None):
    """Nuvens andando de u0 até u1 na linha do tubo; volta=True bate na água e recua."""
    for i in range(n):
        z = (t * vel + i / n) % 1; k = (1 - abs(2 * z - 1)) if volta else z; x, y = _em(p, u0 + (u1 - u0) * k); a = 1 if volta else min(1, 6 * z, 6 * (1 - z)); y = min(y, teto - r * .8) if teto else y
        nuvem(ctx, x + esp * .4 * math.sin(t * 5 + i), y + esp * .5 * math.sin(i * 2.4), r, 'verde', t, seed=i + 2, lw=5, alfa=a)


def _agua_desce(ctx, x, y0, y1, w, t):
    ctx.rectangle(x - w / 2 + 2 * math.sin(t * 20), y0, w, max(1, y1 - y0)); set_cor(ctx, AGUA); ctx.fill()
    for i in range(6):
        y = y0 + ((t * 900 + i * (y1 - y0) / 6) % max(1, y1 - y0)); ctx.rectangle(x - w * .12, y, w * .2, min(34, y1 - y)); set_cor(ctx, (1, 1, 1, .6)); ctx.fill()


def _corre(ctx, p, d, t, u0=0.0, c=(1, 1, 1, .7), n=12):
    for i in range(n):
        x, y = _em(p, u0 + (1 - u0) * ((t * .5 + i / n) % 1)); ctx.arc(x + d * .2 * math.sin(i * 2.1), y + d * .2 * math.cos(i * 1.7), d * .07, 0, 2 * math.pi); set_cor(ctx, c); ctx.fill()


def _caixa_ralo(ctx, x, y, nivel, t):
    """Ralo com caixa sifonada em corte. y = piso; nivel 0..1 da tampa de água. Devolve (linha da água, ponta da parede)."""
    ctx.rectangle(-20, y, W + 40, 1400); preencher(ctx, '#6B5B4B', lw=0); ctx.rectangle(-20, y, W + 40, 34); preencher(ctx, '#C9CEDD', lw=8)
    for i in range(9):
        ctx.move_to(i * 140 - 30, y); ctx.line_to(i * 140 - 30, y + 34); preencher(ctx, None, lw=5)
    ctx.rectangle(x + 150, y + 118, W, 116); preencher(ctx, CANO, lw=9); ctx.rectangle(x + 140, y + 132, W, 88); set_cor(ctx, VAZIO); ctx.fill()
    ctx.rectangle(x - 190, y + 4, 380, 456); preencher(ctx, CANO, lw=10); ctx.rectangle(x - 172, y, 344, 442); set_cor(ctx, VAZIO); ctx.fill(); ctx.rectangle(x + 160, y + 132, 34, 88); ctx.fill()
    ver, bai = y + 220, y + 372; na = ver + (bai + 14 - ver) * (1 - nivel); ctx.rectangle(x - 172, na, 344, y + 442 - na); set_cor(ctx, AGUA); ctx.fill()
    ctx.move_to(x - 172, na); ctx.line_to(x + 172, na); preencher(ctx, None, lw=6, stroke=cor('branco'))
    ctx.rectangle(x + 50, y + 34, 24, bai - y - 34); preencher(ctx, CANO, lw=7)      # parede que mergulha na água
    ctx.rectangle(x + 62, y + 34, 128, 22); preencher(ctx, CANO, lw=7)
    for i in range(6):
        ctx.rectangle(x - 172 + i * 37, y + 2, 20, 26); preencher(ctx, '#6B7188', lw=5)
    return na, bai


def sifao(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'pia'); a = v.get('agua', '')
    if m in ('curva', 'predio', 'coluna'):
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, *{'pia': ('#1E5AA8', '#3E8FD8'), 'reto': ('#3B1E6E', '#7B4DFF'), 'rua': ('#1E5AA8', '#5FB4F0'), 'telhado': ('#1E5AA8', '#5FB4F0'), 'banheiro': ('#2C3A4A', '#5B7286'), 'ralo': ('#1C6E7A', '#49B3BE'), 'vaso': ('#1C6E7A', '#49B3BE')}.get(m, ('noite1', 'roxo')), t=t, bolinhas=m in ('moeda', 'relogio', 'sanfonado', 'reto'))
    if m in ('pia', 'reto'):
        ctx.save(); ctx.translate(CX, 395); ctx.scale(.93, .93); ctx.translate(-CX, -330); s = 25; xa, yt = 330, 610; reto = m == 'reto'; ctx.rectangle(940, 330, 300, 1890); preencher(ctx, '#B9A78F', lw=10)      # parede
        ctx.rectangle(-100, 1200, W + 200, 1000); preencher(ctx, '#4A3560', lw=8)
        if reto:
            p = [(xa, yt + i * 8) for i in range(48)] + [(xa + 100 - 100 * math.cos(math.pi / 2 * i / 20), yt + 384 + 100 * math.sin(math.pi / 2 * i / 20)) for i in range(20)] + [(xa + 100 + i * 8, yt + 484) for i in range(98)]
            _tubo(ctx, p, 4 * s)
        else:
            p = _pontos(xa, yt, 830, s, 1140); _tubo(ctx, p, 4 * s, 830 + 2 * s, xa + 12.1 * s); ctx.rectangle(xa + 12.1 * s, 830 + 1.1 * s, 900, .9 * s); set_cor(ctx, AGUA); ctx.fill(); _agua_desce(ctx, xa, yt, 880, 44, t); _corre(ctx, p, 4 * s, t, .12)
        ctx.move_to(60, 470); ctx.line_to(600, 470); ctx.curve_to(600, 600, 540, 640, 440, 640); ctx.line_to(220, 640); ctx.curve_to(120, 640, 60, 600, 60, 470); ctx.close_path(); preencher(ctx, '#E9ECF5', lw=12)
        ctx.rectangle(-100, 440, 780, 36); preencher(ctx, '#C9CEDD', lw=10)
        ctx.move_to(610, 440); ctx.line_to(610, 330); ctx.curve_to(610, 240, 330, 240, 330, 340); preencher(ctx, None, lw=54); ctx.move_to(610, 440); ctx.line_to(610, 330); ctx.curve_to(610, 240, 330, 240, 330, 340); preencher(ctx, None, lw=36, stroke=cor('cinza'))
        if not reto:
            _agua_desce(ctx, xa, 352, 446, 30, t); _cheiro(ctx, p, t, 1, .74, 34, 3, .5, True)
            seta(ctx, 760, 1130, 590, 1075, 'amarelo', lw=26)
        else:
            _cheiro(ctx, p, t, 1, 0, 36, 5, .4)
            for i in range(5):
                z = (t * .6 + i / 5) % 1; nuvem(ctx, xa - 60 + 60 * math.sin(i * 2 + t), 430 - 190 * z, 36 + 40 * z, 'verde', t, seed=i, lw=6, alfa=1 - z)
            boneco(ctx, 780, 1200, 560, 'nojo', 'tapa_nariz', t)
        ctx.restore()
    elif m == 'rua':      # a pia, o cano e o esgoto da rua (sem escala)
        ctx.rectangle(-20, 900, W + 40, 1100); preencher(ctx, '#7A5230', lw=10); ctx.rectangle(120, 520, 480, 380); preencher(ctx, '#FFE2B8', lw=11); ctx.move_to(70, 530); ctx.line_to(360, 350); ctx.line_to(650, 530); ctx.close_path(); preencher(ctx, 'vermelho', lw=11)
        ctx.rectangle(660, 884, W, 30); preencher(ctx, '#4A4F63', lw=8); p = [(300, 690 + i * 8) for i in range(41)] + [(300 + i * 8, 1018 + i * 1.2) for i in range(1, 70)]; _tubo(ctx, p, 48)
        ctx.arc(900, 1100, 105, 0, 2 * math.pi); preencher(ctx, CANO, lw=11); ctx.arc(900, 1100, 84, 0, 2 * math.pi); set_cor(ctx, VAZIO); ctx.fill(); ctx.arc(900, 1100, 84, .25, math.pi - .25); ctx.close_path(); set_cor(ctx, '#6E7F3A'); ctx.fill()
        ctx.move_to(210, 640); ctx.line_to(400, 640); ctx.line_to(370, 700); ctx.line_to(240, 700); ctx.close_path(); preencher(ctx, '#E9ECF5', lw=9); _cheiro(ctx, p, t, 1, 0, 26, 6, .45, esp=10)
        for i in range(3):
            z = (t * .7 + i / 3) % 1; nuvem(ctx, 305 + 40 * math.sin(i * 3), 630 - 80 * z, 22 + 22 * z, 'verde', t, seed=i + 5, lw=5, alfa=1 - z)
        texto(ctx, 'ESGOTO', 900, 1236, 64, 'verde', contorno=14); texto(ctx, 'PIA', 480, 665, 60, 'branco', contorno=12)
    elif m == 'curva':
        s, xa, yh = 40, 230, 620; ver, dip = yh + 2 * s, yh + 7 * s; xs = xa + 12.1 * s; p = _pontos(xa, 385, yh, s, 1100); niv = 1.0; k = ease_in_out(clamp((t - .3) / max(1, dur * .55)))
        if a == 'para':
            niv = 1.0
        elif a == 'seca':
            niv = 1 - 1.5 * k
        elif a == 'enche':
            niv = -.5 + 1.5 * ease_out_cubic(clamp((t - .15) / 1.2))
        y = dip - (dip - ver) * niv; _tubo(ctx, p, 4 * s, y, xs, True); passa = a == 'passa' or (a == 'para' and t < .8)
        if passa:
            ctx.rectangle(xs, yh + 1.1 * s, 900, .9 * s); set_cor(ctx, AGUA); ctx.fill(); _agua_desce(ctx, xa, 385, y + 10, 70, t); _corre(ctx, p, 4 * s, t, .1, n=16)
        if a == 'enche' and t < 1.3:
            _agua_desce(ctx, xa, 385, y + 10, 60, t)
        for x0 in (xa, xa + 8.8 * s):      # linha da água dos dois lados
            q = 4 * math.sin(t * 5); ctx.move_to(x0 - 2 * s + 4, y + q); ctx.line_to(x0 + 2 * s - 4, y - q)
            preencher(ctx, None, lw=8, stroke=cor('branco')) if niv > 0 else ctx.new_path()
        if a == 'seca' and niv < -.3:
            _cheiro(ctx, p, t, 1, 0, 44, 6, .5, esp=20, teto=y + 6)
        elif a in ('passa', 'seca', 'enche', 'bate'):
            _cheiro(ctx, p, t, 1, .77, 46, 3, .55, True, 20)
        if a == 'passa':
            seta(ctx, xa - 150, 480, xa - 150, 720, 'ciano', lw=30); texto(ctx, 'ÁGUA PASSA', 290, 1190, 66, 'ciano', contorno=14); texto(ctx, 'CHEIRO NÃO', 790, 1190, 66, 'verde', contorno=14)
        if a == 'regua':
            q = ease_out_cubic(t / .6); xr = xa + 4.4 * s; ctx.move_to(60, ver); ctx.line_to(1020, ver); ctx.move_to(60, dip); ctx.line_to(1020, dip); ctx.set_dash([22, 14]); preencher(ctx, None, lw=6, stroke=cor('amarelo')); ctx.set_dash([])
            ym = (ver + dip) / 2; seta(ctx, 880, ym, 880, ym - 100 * q, 'amarelo', lw=16); seta(ctx, 880, ym, 880, ym + 100 * q, 'amarelo', lw=16); texto(ctx, v.get('valor', ''), 860, dip + 110, 130 * pop(t - .3) if t > .3 else 1, 'amarelo', contorno=18)
        if a in ('', 'para') and t > .5:
            seta(ctx, 700, 1140, 560, 1040, 'amarelo', lw=22); texto(ctx, v.get('rotulo', ''), 800, 1190, 84, 'amarelo', contorno=16, largura_max=460)
    elif m == 'coluna':      # 1 x 1 x 5 cm, 112 px por cm
        q = ease_out_cubic(clamp((t - .2) / .9)); u = 112; x0, yb = 440, 1010; ret_arredondado(ctx, 300, yb + 6, 400, 150, 26); preencher(ctx, 'cinza', lw=11); ctx.rectangle(370, yb + 50, 260, 76); preencher(ctx, '#0E2B1A', lw=8)
        texto(ctx, v.get('valor', '') if q > .95 else '...', 500, yb + 88, 72, 'verde', contorno=0); h = 5 * u * max(.02, q); d = 40
        ctx.move_to(x0 + u, yb); ctx.line_to(x0 + u + d, yb - d * .6); ctx.line_to(x0 + u + d, yb - h - d * .6); ctx.line_to(x0 + u, yb - h); ctx.close_path(); preencher(ctx, '#1C79B8', lw=8)
        ctx.move_to(x0, yb - h); ctx.line_to(x0 + d, yb - h - d * .6); ctx.line_to(x0 + u + d, yb - h - d * .6); ctx.line_to(x0 + u, yb - h); ctx.close_path(); preencher(ctx, '#8FDBFF', lw=8); ctx.rectangle(x0, yb - h, u, h); preencher(ctx, AGUA, lw=8)
        for i in range(1, 5):
            if h > i * u:
                ctx.move_to(x0, yb - i * u); ctx.line_to(x0 + 34, yb - i * u); preencher(ctx, None, lw=6, stroke=cor('branco'))
        seta(ctx, 735, yb - 2.5 * u, 735, yb - 5 * u * max(.55, q), 'amarelo', lw=14); seta(ctx, 735, yb - 2.5 * u, 735, yb - 4, 'amarelo', lw=14); texto(ctx, v.get('alto', ''), 925, yb - 2.5 * u, 100, 'amarelo', contorno=16); texto(ctx, v.get('lado', ''), 210, yb - 40, 72, 'amarelo', contorno=14); texto(ctx, 'ÁGUA', 250, 600, 84, 'ciano', contorno=14)
    elif m == 'moeda':      # balança de dois pratos
        g = .1 * math.exp(-t * 1.6) * math.cos(t * 7) + .012 * math.sin(t * 2); ctx.rectangle(CX - 14, 480, 28, 640); preencher(ctx, 'cinza', lw=9); ret_arredondado(ctx, CX - 170, 1110, 340, 50, 20); preencher(ctx, 'cinza', lw=10)
        ctx.save(); ctx.translate(CX, 480); ctx.rotate(g); ctx.rectangle(-340, -16, 680, 32); preencher(ctx, 'laranja', lw=9); ctx.restore(); ctx.arc(CX, 480, 30, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=9)
        for sg in (-1, 1):
            x, y = CX + sg * 330 * math.cos(g), 480 + sg * 330 * math.sin(g)
            for d in (-150, 150):
                ctx.move_to(x, y); ctx.line_to(x + d, y + 420); preencher(ctx, None, lw=7)
            if sg < 0:
                ctx.rectangle(x - 32, y + 420 - 320, 64, 320); preencher(ctx, AGUA, lw=9); ctx.move_to(x - 32, y + 100); ctx.line_to(x - 14, y + 89); ctx.line_to(x + 50, y + 89); ctx.line_to(x + 32, y + 100); ctx.close_path(); preencher(ctx, '#8FDBFF', lw=7)
            else:      # moeda de 2 cm na mesma escala da coluna (64 px por cm)
                ctx.arc(x, y + 420 - 64, 64, 0, 2 * math.pi); preencher(ctx, '#D9A441', lw=9); ctx.arc(x, y + 356, 50, 0, 2 * math.pi); preencher(ctx, None, lw=5); texto(ctx, '10', x, y + 354, 60, '#5A3A0C', contorno=0)
            ctx.move_to(x - 160, y + 420); ctx.curve_to(x - 120, y + 480, x + 120, y + 480, x + 160, y + 420); ctx.close_path(); preencher(ctx, 'cinza', lw=9)
        texto(ctx, v.get('lado_a', ''), 230, 1070, 110, 'ciano', contorno=16); texto(ctx, v.get('lado_b', ''), 850, 1070, 110, 'amarelo', contorno=16); texto(ctx, 'moeda de dez centavos', 800, 1210, 50, 'amarelo', contorno=11)
    elif m == 'vaso':      # corte do vaso: a água da bacia e a da curva são a mesma tampa
        ctx.rectangle(-20, 1130, W + 40, 900); preencher(ctx, '#4A5F70', lw=9); ctx.rectangle(700, 400, 230, 330); preencher(ctx, '#F4F6FB', lw=12); ctx.rectangle(690, 372, 250, 40); preencher(ctx, '#E1E5F0', lw=11)
        ctx.move_to(150, 640); ctx.line_to(860, 640); ctx.line_to(860, 1130); ctx.line_to(330, 1130); ctx.curve_to(330, 960, 170, 880, 150, 640); ctx.close_path(); preencher(ctx, '#F4F6FB', lw=13)
        n = 860 + 4 * math.sin(t * 4); d = 92; p = [(420, 930)]
        for c0, c1, c2, c3 in (((420, 930), (430, 1075), (580, 1060), (605, 940)), ((605, 940), (625, 790), (770, 770), (775, 930))):
            p += [tuple((1 - q) ** 3 * c0[j] + 3 * (1 - q) ** 2 * q * c1[j] + 3 * (1 - q) * q * q * c2[j] + q ** 3 * c3[j] for j in (0, 1)) for q in (i / 30 for i in range(1, 31))]
        p += [(775, 930 + i * 8) for i in range(1, 44)]; bac = lambda: (ctx.new_path(), ctx.move_to(200, 652), ctx.line_to(640, 652), ctx.curve_to(620, 800, 480, 860, 466, 940), ctx.line_to(374, 940), ctx.curve_to(360, 860, 220, 800, 200, 652), ctx.close_path())
        w = min(y for _, y in p[31:]) + d / 2; ctx.set_line_cap(0); _linha(ctx, p); set_cor(ctx, CONTORNO); ctx.set_line_width(d + 18); ctx.stroke(); bac(); preencher(ctx, VAZIO, lw=9); _linha(ctx, p); set_cor(ctx, VAZIO); ctx.set_line_width(d); ctx.set_line_cap(0); ctx.stroke()
        ctx.save(); ctx.rectangle(0, w + 3 * math.sin(t * 4), 690, 600); ctx.clip(); bac(); set_cor(ctx, AGUA); ctx.fill(); _linha(ctx, p); set_cor(ctx, AGUA); ctx.set_line_width(d); ctx.stroke(); ctx.restore()
        ret_arredondado(ctx, 130, 618, 590, 34, 16); preencher(ctx, '#E1E5F0', lw=10); _cheiro(ctx, p, t, .86, .68, 30, 3, .6, True, 12); seta(ctx, 210, 1010, 392, 900, 'amarelo', lw=24); texto(ctx, v.get('rotulo', ''), 190, 1080, 84, 'amarelo', contorno=16)
    elif m == 'relogio':
        x, y = 320, 640; ctx.arc(x, y, 215, 0, 2 * math.pi); preencher(ctx, '#8A5A3B', lw=13); ctx.arc(x, y, 178, 0, 2 * math.pi); preencher(ctx, '#FFF3D6', lw=9)
        for i in range(12):
            b = i * math.pi / 6; ctx.move_to(x + 150 * math.cos(b), y + 150 * math.sin(b)); ctx.line_to(x + 168 * math.cos(b), y + 168 * math.sin(b)); preencher(ctx, None, lw=9)
        for L, b, w in ((90, t * .5 - 1, 17), (135, t * 3, 12)):
            ctx.move_to(x, y); ctx.line_to(x + L * math.cos(b), y + L * math.sin(b)); preencher(ctx, None, lw=w)
        ctx.arc(x, y, 15, 0, 2 * math.pi); preencher(ctx, 'vermelho', lw=6); s = 21; p = _pontos(640, 470, 660, s, 640 + 12.1 * s); r = 3.3 * s; xe = p[-1][0]; p += [(xe + r * math.sin(math.pi / 2 * i / 12), 660 + r - r * math.cos(math.pi / 2 * i / 12)) for i in range(1, 13)] + [(xe + r, 660 + r + i * 8) for i in range(1, 32)]
        p = p[:max(2, int(len(p) * ease_out_cubic(clamp((t - .1) / 1.1))))]; _tubo(ctx, p, 4 * s, 660 + 2 * s if t > 1.0 else None, 640 + 12.1 * s); texto(ctx, v.get('valor', ''), CX, 1100, 190 * pop(t - .3) if t > .3 else 1, 'amarelo', contorno=22)
    elif m == 'banheiro':
        for i in range(8):
            for j in range(7):
                ctx.rectangle(i * 140 - 20, 330 + j * 118, 140, 118); preencher(ctx, ('#8FA6B8', '#839AAC')[(i + j) % 2], lw=4)
        ctx.move_to(-20, 960); ctx.line_to(W + 20, 960); ctx.line_to(W + 20, H); ctx.line_to(-20, H); ctx.close_path(); preencher(ctx, '#5F7486', lw=9)
        for r in (70, 130, 190):      # teia no canto: ninguém entra ali
            ctx.new_path(); ctx.arc(0, 330, r, .05, math.pi / 2 - .05); preencher(ctx, None, lw=4, stroke=(1, 1, 1, .7))
        for b in (.15, .6, 1.0, 1.4):
            ctx.move_to(0, 330); ctx.line_to(215 * math.cos(b), 330 + 215 * math.sin(b)); preencher(ctx, None, lw=4, stroke=(1, 1, 1, .7))
        ctx.save(); ctx.translate(360, 1110); ctx.scale(1, .36); ctx.arc(0, 0, 165, 0, 2 * math.pi); ctx.restore(); preencher(ctx, 'cinza', lw=10)
        for i in range(-3, 4):
            ctx.save(); ctx.translate(360 + i * 38, 1110); ctx.scale(1, 1.6); ctx.arc(0, 0, 13, 0, 2 * math.pi); ctx.restore(); preencher(ctx, CONTORNO, lw=0)
        for i in range(6):
            z = (t * .5 + i / 6) % 1; nuvem(ctx, 360 + 70 * math.sin(i * 2 + t * 1.5), 1080 - 620 * z, 42 + 62 * z, 'verde', t, seed=i, lw=7, alfa=min(1, 2 * (1 - z)))
        boneco(ctx, 830, 1190, 620, 'nojo', 'tapa_nariz', t, vira=-1)
    elif m == 'predio':      # descida de água no tubo do prédio puxa a tampa do ramal
        z = ((t + .15) % 2.2) / 2.2; k = ease_in_out(clamp((z - .3) / .45)); s = 25; xq, yh = 700, 660; xa = 250; p = _pontos(xa, 470, yh, s, xq); ver, dip = yh + 2 * s, yh + 7 * s; nv = ver + (dip - ver + 12) * k
        for y in (420, 1010):
            ctx.rectangle(-20, y, W + 40, 26); preencher(ctx, '#1D5A78', lw=6)
        tp = [(xq + 60, 390), (xq + 60, 1190)]; _tubo(ctx, tp, 150, None, raio=True); _tubo(ctx, p, 4 * s, nv, xa + 12.1 * s, True); ctx.rectangle(xq - 26, yh - 2 * s, 40, 4 * s); set_cor(ctx, '#0A3350'); ctx.fill()
        ya = 390 + 950 * z; ctx.save(); ctx.rectangle(xq - 14, 390, 148, 800); ctx.clip(); ret_arredondado(ctx, xq - 14, ya - 150, 148, 240, 50); set_cor(ctx, AGUA); ctx.fill(); ctx.restore()
        if z > .3:
            seta(ctx, xq - 175, yh, xq + 10 + 8 * math.sin(t * 16), yh, 'rosa', lw=26)
            for i in range(5):
                u = (t * 1.3 + i / 5) % 1; x, y = _em(p, .62 + .38 * u); ctx.arc(x, y + 24, 12, 0, 2 * math.pi); preencher(ctx, AGUA, lw=5)
        texto(ctx, 'PUXA', 470, 560, 84, 'rosa', contorno=16); texto(ctx, 'água descendo', xq + 60, 1240, 54, 'ciano', contorno=12); seta(ctx, xq + 215, 760, xq + 215, 960, 'ciano', lw=24)
    elif m == 'telhado':
        ctx.rectangle(-20, 1150, W + 40, 900); preencher(ctx, '#3A9A4A', lw=9); xq = 780; ctx.rectangle(140, 700, 800, 450); preencher(ctx, '#FFE2B8', lw=12); s = 19; p = _pontos(290, 840, 900, s, xq - 10); tp = [(xq, 330), (xq, 1190)]
        _tubo(ctx, tp, 84); _tubo(ctx, p, 4 * s, 900 + 2 * s, 290 + 12.1 * s); ctx.rectangle(xq - 60, 900 - 2 * s, 40, 4 * s); set_cor(ctx, VAZIO); ctx.fill(); ctx.save(); ctx.move_to(70, 710); ctx.line_to(540, 450); ctx.line_to(1010, 710); ctx.close_path(); preencher(ctx, 'vermelho', lw=12); ctx.restore(); _tubo(ctx, [(xq, 330), (xq, 720)], 84)
        ctx.move_to(215, 775); ctx.line_to(365, 775); ctx.line_to(345, 842); ctx.line_to(235, 842); ctx.close_path(); preencher(ctx, '#E9ECF5', lw=9)
        for i in range(4):
            z = (t * .7 + i / 4) % 1; y = 350 + 520 * z; seta(ctx, xq, y, xq, y + 62, 'amarelo', lw=16)
        texto(ctx, 'AR', 620, 350, 100, 'amarelo', contorno=16); seta(ctx, 690, 300, 765, 318 + 6 * math.sin(t * 8), 'amarelo', lw=14); texto(ctx, 'a água fica', 420, 1200, 66, 'ciano', contorno=13)
    elif m == 'ralo':
        k = ease_in_out(clamp((t - .35) / max(1, dur * .5))); x = 400; na, bai = _caixa_ralo(ctx, x, 720, k, t); jo = t > .2 and k < 1
        if jo:
            _agua_desce(ctx, x - 90, 560, na + 6, 40, t)
        if k < .12:
            pc = [(1090 - i * 8, 896) for i in range(66)] + [(x + 110, 896 + i * 8) for i in range(28)] + [(x + 110 - i * 8, 1116) for i in range(20)] + [(x - 60, 1116 - i * 8) for i in range(52)]; _cheiro(ctx, pc, t, 0, 1, 30, 7, .5)
        else:
            pc = [(1090 - i * 8, 896) for i in range(60)]; _cheiro(ctx, pc, t, 0, 1, 34, 3, .6, True, 12)
        ctx.save(); ctx.translate(x + 60, 470); ctx.rotate(-1.15 if jo else -.35); ctx.move_to(-70, -120); ctx.line_to(70, -120); ctx.line_to(56, 120); ctx.line_to(-56, 120); ctx.close_path(); preencher(ctx, cor('#CDEBFF', .75), lw=10); ctx.move_to(70, -80); ctx.curve_to(150, -80, 150, 70, 62, 70); preencher(ctx, None, lw=18)
        if k < .9:
            ctx.move_to(-62, -20 - 60 * (1 - k)); ctx.line_to(60, 40); ctx.line_to(54, 112); ctx.line_to(-54, 112); ctx.close_path(); preencher(ctx, AGUA, lw=0)
        ctx.restore(); texto(ctx, v.get('valor', ''), 830, 480, 110 * pop(t - .3) if t > .3 else 1, 'ciano', contorno=18, largura_max=370)
    elif m == 'sanfonado':
        k = ease_in_out(clamp((t - .4) / max(1, dur * .45))); p0 = _pontos(230, 400, 680, 36, 1100); n = len(p0); fim = [(230 + 870 * q, 400 + 420 * q + 50 * math.sin(q * math.pi)) for q in (i / (n - 1) for i in range(n))]; p = [(a0 + (b0 - a0) * k, a1 + (b1 - a1) * k) for (a0, a1), (b0, b1) in zip(p0, fim)]
        d = 144; im = max(range(n), key=lambda i: p[i][1]); jw = min(range(im, n), key=lambda i: p[i][1]); ver = p[jw][1] + d / 2; tem = jw > im + 5 and ver < p[im][1] + d / 2 - 4; _tubo(ctx, p, d, ver if tem else None, p[jw][0] if tem else 0)
        for i in range(3, n - 3, 5):      # gomos
            (x0, y0), (x1, y1) = p[i - 2], p[i + 2]; L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L, (x1 - x0) / L; x, y = p[i]
            for sg in (-1, 1):
                ctx.move_to(x + sg * nx * d * .44, y + sg * ny * d * .44); ctx.line_to(x + sg * nx * d * .62, y + sg * ny * d * .62); preencher(ctx, None, lw=9)
        _cheiro(ctx, p, t, 1, *((.78, 40, 3, .55, True) if tem and ver < p[im][1] - d * .4 else (0, 42, 6, .5)), teto=ver + 6 if tem and ver >= p[im][1] - d * .4 else None)
    _tela(ctx, v, t, y=290 if m not in ('reto', 'pia', 'curva') else 250)
