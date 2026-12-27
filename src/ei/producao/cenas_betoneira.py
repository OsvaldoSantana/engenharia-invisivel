"""Caminhão de concreto. Modos: estrada, ingredientes, separa, suco, dentro (raio-x do tambor), conta, carros, relogio, reage, obra, boca, martelete. Tambor: boca à esquerda (traseira, mais alta), fundo à direita. Sem escala."""
import math
import random

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, set_cor, texto

CX = W / 2
CONC, PEDRA = '#A3A9B8', '#5E6478'
INC = .2      # inclinação do eixo do tambor (rad)


def _raio(u):
    """Raio do tambor (fração) ao longo do eixo: u = 0 na boca, 1 no fundo."""
    if u < .52:
        return .44 + .56 * u / .52
    return 1 if u < .74 else 1 - .42 * ((u - .74) / .26) ** 1.6


def _perfil(ctx, L, R):
    ctx.new_path(); us = [i / 40 for i in range(41)]
    for i, u in enumerate(us):
        (ctx.line_to if i else ctx.move_to)((u - .5) * L, -_raio(u) * R)
    for u in reversed(us):
        ctx.line_to((u - .5) * L, _raio(u) * R)
    ctx.close_path()


def _faixas(ctx, L, R, fase, c, larg, passo=.2, alfa=1):
    """Faixas em espiral. Girar o tambor faz a espiral andar no eixo: fase crescente vai para o fundo."""
    for i in range(-3, 8):
        b = i * passo + (fase % 1) * passo; ctx.new_path(); n = 14
        for j in range(n + 1):
            q = -1 + 2 * j / n; ctx.line_to((b + .9 * passo * math.asin(q) / math.pi * 2 - .5) * L, q * R * 1.02)
        set_cor(ctx, cor(c, alfa)); ctx.set_line_width(larg); ctx.stroke()


def _tambor(ctx, L, R, fase, raiox=False, nivel=-.1, t=0.0, vivo=1.0):
    """Origem no centro; já inclina. raiox = parede transparente, concreto e lâminas à mostra."""
    ctx.save(); ctx.rotate(INC)
    if not raiox:
        _perfil(ctx, L, R); preencher(ctx, 'branco', lw=12); ctx.save(); _perfil(ctx, L, R); ctx.clip(); _faixas(ctx, L, R, fase, 'laranja', .085 * L); ctx.restore(); _perfil(ctx, L, R); preencher(ctx, None, lw=11)
    else:
        _perfil(ctx, L, R); preencher(ctx, cor('raiox_linha', .10), lw=0); ctx.save(); _perfil(ctx, L, R); ctx.clip()
        ctx.save(); ctx.rotate(-INC); ctx.rectangle(-L, nivel * R + 6 * math.sin(t * 5), 2 * L, 3 * R); preencher(ctx, CONC, lw=7); rnd = random.Random(5)
        for i in range(46):      # pedras rodando com a massa
            a = rnd.uniform(0, 6.28) + t * 1.5 * vivo; r = rnd.uniform(.1, .5) * R; x = rnd.uniform(-.42, .42) * L + r * .8 * math.cos(a); y = (nivel + .62 + .25 * x / L) * R + r * math.sin(a) * .8
            if y > nivel * R + 22:
                ctx.arc(x, y, rnd.uniform(9, 20), 0, 2 * math.pi); preencher(ctx, PEDRA, lw=4)
        ctx.restore(); _faixas(ctx, L, R, fase, 'amarelo', .02 * L, alfa=.95); ctx.restore(); _perfil(ctx, L, R); preencher(ctx, None, lw=11, stroke=cor('raiox_linha'))
    ctx.save(); ctx.translate(-.5 * L, 0); ctx.scale(.32, 1); ctx.arc(0, 0, .46 * R, 0, 2 * math.pi); ctx.restore(); preencher(ctx, '#23202F', lw=8, stroke=cor('raiox_linha') if raiox else (.08, .07, .16)); ctx.restore()


def _roda(ctx, x, y, r, a):
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, '#23202F', lw=8); ctx.arc(x, y, r * .52, 0, 2 * math.pi); preencher(ctx, 'cinza', lw=6)
    for i in range(3):
        b = a + i * 2.094; ctx.move_to(x, y); ctx.line_to(x + r * .45 * math.cos(b), y + r * .45 * math.sin(b)); preencher(ctx, None, lw=5)


def _caminhao(ctx, x, y, s, fase, t=0.0, anda=1.0, calha=False):
    """(x, y) = chão, no meio do caminhão; frente para a direita; comprimento 900."""
    ctx.save(); ctx.translate(x, y + 3 * math.sin(t * 15) * anda); ctx.scale(s, s)
    ctx.rectangle(-400, -150, 700, 40); preencher(ctx, '#3B4058', lw=9)
    for a, b in ((-330, -250), (170, -200)):      # apoios do tambor
        ctx.move_to(a - 40, -150); ctx.line_to(a, b - 40); ctx.line_to(a + 40, b - 40); ctx.line_to(a + 70, -150); ctx.close_path(); preencher(ctx, '#3B4058', lw=8)
    ctx.save(); ctx.translate(-85, -345); _tambor(ctx, 620, 178, fase); ctx.restore()
    ret_arredondado(ctx, 262, -400, 178, 300, 34); preencher(ctx, 'vermelho', lw=11); ret_arredondado(ctx, 318, -368, 108, 104, 16); preencher(ctx, '#BFE9FF', lw=8)
    ctx.rectangle(300, -226, 40, 10); preencher(ctx, 'branco', lw=0); ret_arredondado(ctx, 410, -164, 34, 34, 8); preencher(ctx, 'amarelo', lw=6)
    ctx.move_to(-440, -455); ctx.line_to(-340, -350); ctx.line_to(-385, -300); ctx.line_to(-440, -330); ctx.close_path(); preencher(ctx, 'cinza', lw=8)      # funil da boca
    if not calha:
        ctx.move_to(-420, -330); ctx.line_to(-450, -190); preencher(ctx, None, lw=34); ctx.move_to(-420, -330); ctx.line_to(-450, -190); preencher(ctx, None, lw=20, stroke=cor('cinza'))
    for wx in (-300, -160, 330):
        _roda(ctx, wx, -66, 66, t * 5 * anda)
    ctx.restore()


def _rua(ctx, t, v=1.0, c2='#BFE9FF'):
    fundo(ctx, W, H, '#2F80ED', c2, t=t, bolinhas=False)
    for i in range(7):
        x = (i * 260 - t * 60 * v) % 1820 - 260; h = 240 + (i * 97) % 230; ctx.rectangle(x, 1010 - h, 200, h); preencher(ctx, ('#6C8FC7', '#7FA3D6', '#5C7FB8')[i % 3], lw=6)
    ctx.rectangle(0, 1005, W, H); preencher(ctx, '#4A4D63', lw=8)
    for i in range(6):
        x = (i * 260 - t * 420 * v) % 1560 - 240; ctx.rectangle(x, 1178, 150, 16); preencher(ctx, 'branco', lw=0)


def _carrinho(ctx, x, y, s, c):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.move_to(-70, -62); ctx.line_to(-42, -108); ctx.line_to(38, -108); ctx.line_to(72, -62); ctx.close_path(); preencher(ctx, '#BFE9FF', lw=8)
    ret_arredondado(ctx, -112, -68, 224, 50, 20); preencher(ctx, c, lw=8)
    for wx in (-62, 62):
        ctx.arc(wx, -20, 24, 0, 2 * math.pi); preencher(ctx, '#23202F', lw=6)
    ctx.restore()


def _relogio(ctx, x, y, r, minutos, c='vermelho'):
    ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, 'branco', lw=14); a0 = -math.pi / 2; h = a0 + minutos / 720 * 2 * math.pi
    ctx.move_to(x, y); ctx.arc(x, y, r * .86, a0, max(h, a0 + .01)); ctx.close_path(); preencher(ctx, cor(c, .55), lw=0)
    for i in range(12):
        b = i * math.pi / 6; ctx.move_to(x + r * .8 * math.cos(b), y + r * .8 * math.sin(b)); ctx.line_to(x + r * .9 * math.cos(b), y + r * .9 * math.sin(b)); preencher(ctx, None, lw=9)
    for a, l, lw in ((h, .5, 20), (a0 + minutos / 60 * 2 * math.pi, .74, 13)):
        ctx.move_to(x, y); ctx.line_to(x + r * l * math.cos(a), y + r * l * math.sin(a)); preencher(ctx, None, lw=lw)
    ctx.arc(x, y, r * .07, 0, 2 * math.pi); preencher(ctx, c, lw=6)


def _martelete(ctx, x, y, s, t):
    """Ponta em (x, y), apontando para baixo."""
    ctx.save(); ctx.translate(x, y + 9 * abs(math.sin(t * 28))); ctx.rotate(.25); ctx.scale(s, s); ctx.move_to(0, 0); ctx.line_to(-13, -46); ctx.line_to(-13, -150); ctx.line_to(13, -150); ctx.line_to(13, -46); ctx.close_path(); preencher(ctx, 'cinza', lw=8)
    ret_arredondado(ctx, -48, -350, 96, 206, 24); preencher(ctx, 'laranja', lw=10); ret_arredondado(ctx, -110, -392, 220, 36, 18); preencher(ctx, '#23202F', lw=8); ctx.restore()


def betoneira(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'estrada'); k = ease_out_cubic(t / .8); giro = t * .42 * v.get('_sentido', 1)
    if m == 'estrada':
        p = 0 if v.get('_parado') else 1; _rua(ctx, t, p, '#FFD9A8' if v.get('_parado') else '#BFE9FF')
        if v.get('_parado'):
            for i, (x, y, z, c) in enumerate(((150, 1046, .9, 'azul'), (420, 1046, .9, 'verde'), (690, 1046, .9, 'rosa'), (950, 1046, .9, 'laranja'), (60, 1185, 1.35, 'amarelo'), (1010, 1185, 1.35, 'ciano'))):
                _carrinho(ctx, x + 5 * math.sin(t * 3 + i), y, z, c)
                if i == 3:
                    _caminhao(ctx, 545, 1190, .68, giro, t, .3)
            _relogio(ctx, CX, 560, 150, 60 + 25 * t)
        else:
            _caminhao(ctx, CX + 6 - 260 * (1 - k), 1150, 1.04, giro, t)
    elif m == 'ingredientes':
        fundo(ctx, W, H, 'noite1', 'roxo', t=t); its = (('PEDRA', PEDRA), ('AREIA', '#E3B768'), ('CIMENTO', '#C9CDD8'), ('ÁGUA', 'ciano'))
        for i, (n, c) in enumerate(its):
            q = pop(t - .28 * i, .35) if t > .28 * i else 0
            if q <= .01:
                continue
            x, y = 300 + 480 * (i % 2), 500 + 400 * (i // 2); ctx.save(); ctx.translate(x, y + 6 * math.sin(t * 4 + i)); ctx.scale(q, q); rnd = random.Random(i)
            if n == 'ÁGUA':
                ctx.move_to(0, -120); ctx.curve_to(40, -50, 85, -10, 85, 40); ctx.arc(0, 40, 85, 0, math.pi); ctx.curve_to(-85, -10, -40, -50, 0, -120); ctx.close_path(); preencher(ctx, c, lw=10)
            elif n == 'PEDRA':
                for dx, dy, r in ((-75, 60, 62), (70, 65, 58), (0, -10, 68)):
                    ctx.new_path()
                    for j in range(7):
                        b = j * .8976; rr = r * rnd.uniform(.85, 1.12); ctx.line_to(dx + rr * math.cos(b), dy + rr * math.sin(b))
                    ctx.close_path(); preencher(ctx, c, lw=9)
            elif n == 'AREIA':
                ctx.move_to(-150, 120); ctx.curve_to(-60, 80, -40, -90, 0, -90); ctx.curve_to(40, -90, 60, 80, 150, 120); ctx.close_path(); preencher(ctx, c, lw=10)
                for _ in range(22):
                    a = rnd.uniform(-1, 1); ctx.arc(a * 85, 100 - rnd.uniform(0, 1) * 130 * (1 - abs(a)), 5, 0, 2 * math.pi); preencher(ctx, '#A87A36', lw=0)
            else:
                ret_arredondado(ctx, -100, -100, 200, 215, 22); preencher(ctx, c, lw=10); ctx.rectangle(-100, -40, 200, 70); preencher(ctx, 'azul', lw=7)
            texto(ctx, n, 0, 185, 74, 'branco', contorno=14); ctx.restore()
    elif m in ('separa', 'suco'):
        raiox_fundo(ctx, W, H, t) if m == 'separa' else fundo(ctx, W, H, 'noite1', '#7A4A1E', t=t); q = ease_in_out(clamp((t - .3) / max(1, dur - 1.1))); rnd = random.Random(9)
        x0, x1, y0, y1 = (170, 910, 450, 1130) if m == 'separa' else (330, 750, 520, 1130)
        def vaso():
            ctx.new_path()
            if m == 'separa':
                ret_arredondado(ctx, x0, y0, x1 - x0, y1 - y0, 30)
            else:
                ctx.move_to(x0 - 40, y0 - 90); ctx.line_to(x1 + 40, y0 - 90); ctx.line_to(x1 - 20, y1); ctx.line_to(x0 + 20, y1); ctx.close_path()
        ctx.save(); vaso(); ctx.clip(); ctx.rectangle(0, y0, W, H); preencher(ctx, CONC if m == 'separa' else '#FF9F2E', lw=0)
        h = (150 if m == 'separa' else 330) * q; ctx.rectangle(0, y0, W, h); preencher(ctx, cor('ciano' if m == 'separa' else '#FFD98A', .95), lw=0)
        if m == 'suco':
            hh = 40 + 130 * q; ctx.rectangle(0, y1 - hh, W, hh); set_cor(ctx, cor('#D9660F', q)); ctx.fill()
        for i in range(36 if m == 'separa' else 40):
            if m == 'separa':      # 9 colunas de 4 pedras, misturadas no começo e empilhadas no fim
                c, l = i % 9, i // 9; r = rnd.uniform(31, 41); x = x0 + 34 + c * 78 + 38 * (l % 2); ya = y0 + 45 + (l + rnd.uniform(.05, .85)) * 158; yb = y1 - 42 - (3 - l) * 66
                x += (1 - q) * rnd.uniform(-16, 16)
            else:
                r = rnd.uniform(6, 11); x = x0 + 40 + (i * .618) % 1 * (x1 - x0 - 80); ya = y0 + 40 + i / 40 * (y1 - y0 - 90); yb = max(ya, y1 - 34 - (i * 7) % 5 * 28)
            ctx.arc(x, ya + (yb - ya) * q, r, 0, 2 * math.pi); preencher(ctx, PEDRA if m == 'separa' else '#B84A00', lw=5 if m == 'separa' else 0)
        ctx.restore(); vaso(); preencher(ctx, None, lw=14, stroke=cor('raiox_linha') if m == 'separa' else cor('branco'))
        if m == 'separa':
            seta(ctx, 110, 700, 110, 700 + 330 * max(.15, q), 'amarelo', lw=26); seta(ctx, 970, 900, 970, 900 - 330 * max(.15, q), 'ciano', lw=26)
            texto(ctx, 'exagerado no desenho', CX, 1252, 40, 'branco', contorno=10); texto(ctx, 'PEDRA DESCE', 60, 1190, 58, 'amarelo', ancora='esquerda', contorno=14); texto(ctx, 'ÁGUA SOBE', 1020, 1190, 58, 'ciano', ancora='direita', contorno=14)
    elif m == 'dentro':
        raiox_fundo(ctx, W, H, t); sg = v.get('_sentido', 1); z = v.get('_zoom', 1)
        ctx.save(); ctx.translate(CX + 10, 790); ctx.scale(z, z); _tambor(ctx, 880, 275, giro * .9, True, -.05, t); ctx.restore()
        if v.get('_rumo'):
            c = 'verde' if sg > 0 else 'rosa'; d = 60 * ((t * 1.2) % 1); ca, sa = math.cos(INC), math.sin(INC)
            for o in (-190, 90):
                a, b = o - 70 + (d if sg > 0 else 60 - d), 0; x, y = CX + 10 + a * ca, 850 + a * sa
                seta(ctx, x - sg * 95 * ca, y - sg * 95 * sa, x + sg * 110 * ca, y + sg * 110 * sa, c, lw=46)
            texto(ctx, v.get('rotulo', ''), CX, 1165, 84, c, contorno=16)
        if v.get('_volta'):      # a lâmina leva a massa para cima e ela cai de volta
            q = max(.12, (t * .8) % 1.25); q = min(1, q); a0 = math.pi * .95; a1 = a0 + math.pi * 1.0 * q; ctx.new_path(); ctx.arc(CX + 60, 800, 175, a0, a1); preencher(ctx, None, lw=42); ctx.new_path(); ctx.arc(CX + 60, 800, 175, a0, a1); preencher(ctx, None, lw=30, stroke=cor('verde'))
            x, y = CX + 60 + 175 * math.cos(a1), 800 + 175 * math.sin(a1); seta(ctx, x, y, x - 50 * math.sin(a1), y + 50 * math.cos(a1), 'verde', lw=30)
        if v.get('valor'):
            texto(ctx, v['valor'], CX, 1165, 92, 'ciano', contorno=16)
        if v.get('_lamina'):
            texto(ctx, 'LÂMINAS EM ESPIRAL', CX, 1165, 74, 'amarelo', contorno=16)
    elif m == 'conta':
        raiox_fundo(ctx, W, H, t)
        for i, (s, r, c) in enumerate(zip(v['linhas'], v['rotulos'], ('ciano', 'branco', 'amarelo'))):
            if t > i * dur * .22:
                y = 440 + 285 * i; texto(ctx, s, CX, y, (120, 120, 150)[i] * pop(t - i * dur * .22, .3), c, contorno=20, largura_max=900); texto(ctx, r, CX, y + 100, 54, c, contorno=12)
    elif m == 'carros':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False); cs = ('vermelho', 'azul', 'verde', 'amarelo', 'rosa', 'ciano', 'laranja'); L, R, i = 940, 330, 0
        ctx.save(); ctx.translate(CX, 830); ctx.rotate(INC); _perfil(ctx, L, R); preencher(ctx, cor('branco', .22), lw=14)
        for y, n, dx in ((262, 3, 40), (168, 4, 20), (74, 5, 0), (-20, 4, 0), (-114, 3, 40)):      # 19 carros, de baixo para cima
            for j in range(n):
                ti = t - .06 * i; i += 1
                if ti > 0:
                    f = ease_out_cubic(ti / .3); ctx.save(); ctx.translate(dx + (j - (n - 1) / 2) * 168, y); ctx.scale(max(.001, f), max(.001, f)); _carrinho(ctx, 0, 0, .7, cs[(i * 3) % 7]); ctx.restore()
        ctx.restore(); texto(ctx, v.get('valor', ''), CX, 380, 130 * pop(t - .2, .35), 'amarelo', contorno=20)
    elif m == 'relogio':
        lim = v.get('_min', 150); fundo(ctx, W, H, 'noite1', '#7A1E3A' if lim > 100 else '#1E5AA8', t=t); _relogio(ctx, CX, 760, 300 * pop(t + .15, .4), lim * ease_in_out(clamp(t / max(1.2, dur * .7))), 'vermelho' if lim > 100 else 'azul')
        texto(ctx, v.get('valor', ''), CX, 1160, 120 * pop(t - .5, .35), 'amarelo', contorno=20, largura_max=900)
    elif m == 'reage':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t); t0 = dur * .3; q = clamp((t - t0 - .7) / max(1, dur - t0 - 1.3)); caiu = clamp((t - t0) / .6)
        ctx.move_to(190, 1120); ctx.curve_to(330, 1080, 400, 800, CX, 780); ctx.curve_to(680, 800, 750, 1080, 890, 1120); ctx.close_path(); base = [a + (b - a) * q for a, b in zip(cor('#C9CDD8'), cor('#7C8296'))]; preencher(ctx, tuple(base), lw=12)
        ctx.save(); ctx.move_to(190, 1120); ctx.curve_to(330, 1080, 400, 800, CX, 780); ctx.curve_to(680, 800, 750, 1080, 890, 1120); ctx.close_path(); ctx.clip()
        P = [(190, 1125), (380, 1125), (560, 1125), (730, 1125), (890, 1125), (330, 1010), (500, 1000), (690, 1010), (400, 870), (560, 880), (680, 870), (540, 760)]; T = ((0, 1, 5), (1, 6, 5), (1, 2, 6), (2, 7, 6), (2, 3, 7), (3, 4, 7), (5, 6, 8), (6, 9, 8), (6, 7, 9), (7, 10, 9), (8, 9, 11), (9, 10, 11))
        for i, tr in enumerate(T):      # a massa ganha faces de pedra, de baixo para cima
            g = clamp(q * 1.8 - i * .07); ctx.new_path(); [ctx.line_to(*P[n]) for n in tr]; ctx.close_path(); w = (.34, .48, .40, .55)[i % 4]; set_cor(ctx, (w, w + .03, w + .11, g)); ctx.fill_preserve(); set_cor(ctx, (.08, .07, .16, g)); ctx.set_line_width(7); ctx.stroke()
        ctx.restore()
        if caiu < 1:
            y = 520 + 14 * math.sin(t * 7) * (1 - caiu) + 250 * caiu * caiu; ctx.move_to(CX, y - 100); ctx.curve_to(CX + 30, y - 45, CX + 65, y - 10, CX + 65, y + 25); ctx.arc(CX, y + 25, 65, 0, math.pi); ctx.curve_to(CX - 65, y - 10, CX - 30, y - 45, CX, y - 100); ctx.close_path(); preencher(ctx, 'ciano', lw=9)
        else:
            for i in range(7):
                a = -2.7 + i * .38; r = 60 + 260 * clamp(t - t0 - .6); set_cor(ctx, cor('ciano', max(0, 1 - 1.4 * (t - t0 - .6)))); ctx.arc(CX + r * math.cos(a), 780 + r * math.sin(a), 16, 0, 2 * math.pi); ctx.fill()
    elif m in ('obra', 'boca'):
        fundo(ctx, W, H, '#2F80ED', '#FFE3B0', t=t, bolinhas=False); ctx.rectangle(0, 1120, W, H); preencher(ctx, '#B98A55', lw=8); sai = v.get('_sai', 0); s = .92 if m == 'obra' else 1.55; cx, cy = (650, 1140) if m == 'obra' else (890, 1240)
        _caminhao(ctx, cx, cy, s, giro if sai else 0, t, 0, m == 'boca'); px, py = cx - 430 * s, cy - 335 * s; qx, qy = (90, 985) if m == 'obra' else (130, 1010); lw = 44 * s
        if m == 'boca':
            ctx.move_to(px, py); ctx.line_to(qx, qy); preencher(ctx, None, lw=lw + 16); ctx.move_to(px, py); ctx.line_to(qx, qy); preencher(ctx, None, lw=lw, stroke=cor('cinza'))
        if sai:
            f = ease_out_cubic(t / 1.0); ex, ey = px + (qx - px) * f, py + (qy - py) * f; ctx.move_to(px, py); ctx.line_to(ex, ey); preencher(ctx, None, lw=lw * .62, stroke=cor(PEDRA))
            for i in range(9):
                g = (i / 9 + t * .7) % 1
                if g < f:
                    ctx.arc(px + (qx - px) * g, py + (qy - py) * g, 8 * s, 0, 2 * math.pi); preencher(ctx, CONC, lw=3)
            if t > .8:
                g = clamp((t - .8) / .4); ctx.move_to(qx, qy); ctx.curve_to(qx - 30, qy + 20, qx - 34, qy + 60, qx - 34, qy + 60 + 110 * g); preencher(ctx, None, lw=lw * .6, stroke=cor(PEDRA))
        if m == 'boca':
            hc = 40 * clamp((t - 1) / 1.2); ctx.move_to(-20, 1165); ctx.curve_to(60, 1165 - 1.6 * hc, 140, 1165 - 1.6 * hc, 320, 1165); ctx.close_path(); preencher(ctx, PEDRA, lw=8); ctx.rectangle(-20, 1155, 350, 85); preencher(ctx, '#C98B4E', lw=9)
        else:
            boneco(ctx, 140, 1235, 400, v.get('expressao', 'feliz'), 'aponta', t, cor_corpo='laranja', epi=True)
    elif m == 'martelete':
        fundo(ctx, W, H, 'noite1', '#3A3F55', t=t, bolinhas=False); ctx.save(); ctx.arc(CX, 800, 400, 0, 2 * math.pi); preencher(ctx, '#2A2E42', lw=0); ctx.arc(CX, 800, 400, 0, 2 * math.pi); ctx.clip()
        ctx.new_path(); ctx.move_to(0, 890)
        for i in range(13):
            ctx.line_to(i * 90, 890 + 26 * math.sin(i * 2.3))
        ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); preencher(ctx, '#8B91A3', lw=10)
        for i, (dx, dy) in enumerate(((-150, 130), (-60, 190), (80, 210), (190, 120))):
            q = clamp((t - .4 - i * .3) / .5); ctx.move_to(CX, 905); ctx.line_to(CX + dx * .5 * q, 905 + dy * .6 * q); ctx.line_to(CX + dx * q, 905 + dy * q); preencher(ctx, None, lw=9)
        ctx.restore(); ctx.arc(CX, 800, 400, 0, 2 * math.pi); preencher(ctx, None, lw=34, stroke=cor('branco')); ctx.arc(CX, 800, 420, 0, 2 * math.pi); preencher(ctx, None, lw=8); _martelete(ctx, CX, 912, 1.05, t)
        for i in range(8):
            g = (t * 1.7 + i / 8) % 1; a = -2.8 + i * .36; ctx.arc(CX + 190 * g * math.cos(a), 900 + 190 * g * math.sin(a) + 90 * g * g, 13 * (1 - g) + 3, 0, 2 * math.pi); preencher(ctx, '#8B91A3', lw=4)
    _tela(ctx, v, t, y=290)
