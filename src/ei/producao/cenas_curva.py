"""Curva tombada (superelevação). Modos: estrada, cima, tras, pessoas, conta, barras, sobe, limite, caminhao, placa. Curva sempre para a esquerda; inclinação exagerada no desenho."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, set_cor, texto

CX = W / 2
NOTA = 'inclinação exagerada no desenho'


def _poli(ctx, pts, c, lw=8):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); preencher(ctx, c, lw=lw)


def _carro(ctx, s=1.0, c='vermelho', luz='#8E1220'):
    """Carro visto de trás (ou de frente, com luz clara); origem no chão, no meio das rodas; largura 340."""
    ctx.save(); ctx.scale(s, s)
    for x in (-150, 92):
        ret_arredondado(ctx, x, -78, 58, 78, 14); preencher(ctx, '#23202F', lw=8)
    _poli(ctx, [(-118, -190), (-88, -292), (88, -292), (118, -190)], c, 9)
    _poli(ctx, [(-92, -196), (-70, -270), (70, -270), (92, -196)], '#BFE9FF', 7)
    ret_arredondado(ctx, -170, -196, 340, 146, 34); preencher(ctx, c, lw=9)
    for x in (-150, 86):
        ret_arredondado(ctx, x, -166, 64, 36, 10); preencher(ctx, luz, lw=6)
    ret_arredondado(ctx, -52, -122, 104, 38, 6); preencher(ctx, 'branco', lw=6)
    ret_arredondado(ctx, -174, -72, 348, 26, 10); preencher(ctx, 'cinza', lw=6); ctx.restore()


def _caminhao(ctx, s=1.0):
    """Caminhão alto de trás; origem no chão; largura 320, altura 600."""
    ctx.save(); ctx.scale(s, s)
    for x in (-150, 62):
        ret_arredondado(ctx, x, -96, 88, 96, 14); preencher(ctx, '#23202F', lw=8)
    ret_arredondado(ctx, -160, -600, 320, 520, 16); preencher(ctx, 'laranja', lw=10)
    ctx.move_to(0, -585); ctx.line_to(0, -96); preencher(ctx, None, lw=7)
    for x in (-24, 24):
        ctx.move_to(x, -390); ctx.line_to(x, -290); preencher(ctx, None, lw=11)
    ret_arredondado(ctx, -168, -100, 336, 28, 8); preencher(ctx, 'cinza', lw=7); ctx.restore()


def _corte(ctx, ang, y=960, raiox=False):
    """Corte da pista: gira no meio; o lado de dentro (esquerda) desce. Devolve com o ctx já no plano da pista (dar restore depois)."""
    m = 700; dy = m * math.tan(ang)
    if not raiox:
        _poli(ctx, [(CX - m, y + dy + 30), (CX + m, y - dy + 30), (W + 200, H + 50), (-200, H + 50)], '#3A7A45', 9)
    ctx.save(); ctx.translate(CX, y); ctx.rotate(-ang)
    ctx.rectangle(-460, 0, 920, 66); preencher(ctx, cor('raiox_linha', .25) if raiox else '#4A4D63', lw=10, stroke=cor('raiox_linha') if raiox else (.08, .07, .16))
    for x, c in ((-440, 'branco'), (-9, 'amarelo'), (422, 'branco')):
        ctx.rectangle(x, -4, 18, 14); preencher(ctx, c, lw=0)


def _lados(ctx, y=1178):
    texto(ctx, 'DENTRO DA CURVA', 60, y, 50, 'branco', ancora='esquerda', contorno=12); texto(ctx, 'FORA', 1020, y, 50, 'branco', ancora='direita', contorno=12)


def _estrada(ctx, t, b):
    """Vista de trás do carro: pista em perspectiva, curva à esquerda, tombada em b (tangente)."""
    fundo(ctx, W, H, '#2F80ED', '#BFE9FF', t=t, bolinhas=False)
    for x, h in ((120, 210), (430, 150), (760, 240), (1010, 170)):
        _poli(ctx, [(x - 330, 640), (x, 640 - h), (x + 330, 640)], '#4C7FB8', 7)
    ctx.rectangle(0, 632, W, H); preencher(ctx, '#4CB35B', lw=8)

    def p(z, d):      # z à frente, d para fora da curva
        x = d - z * z / 210; q = 900 / (z + 6); return CX + q * x, 640 + q * (3.4 - d * b * min(1, 1.2 - z / 160))
    zs = [z ** 1.6 * .55 for z in range(0, 18)]
    _poli(ctx, [p(z, 6.4) for z in zs] + [(CX + 1500, H + 300), (CX + 1100, 660)], '#3A9A4A', 0)
    _poli(ctx, [p(z, -4.6) for z in zs] + [p(z, 4.6) for z in reversed(zs)], '#4A4D63', 10)
    for d in (-4.2, 4.2):
        _poli(ctx, [p(z, d - .1) for z in zs] + [p(z, d + .1) for z in reversed(zs)], 'branco', 0)
    for i in range(12):
        z = i * 5 - (t * 14) % 5
        if z > 0:
            _poli(ctx, [p(z, -.1), p(z, .1), p(z + 2.2, .1), p(z + 2.2, -.1)], 'amarelo', 0)
    for i in range(9):      # balizas do lado de fora
        z = i * 7 - (t * 14) % 7
        if z > .5:
            x, y = p(z, 5.2); q = 900 / (z + 6); ctx.rectangle(x - .1 * q, y - 1.1 * q, .22 * q, 1.1 * q); preencher(ctx, 'branco', lw=min(7, .06 * q)); ctx.rectangle(x - .1 * q, y - 1.0 * q, .22 * q, .3 * q); preencher(ctx, 'vermelho', lw=0)
    x, y = p(1.2, 1.9); ctx.save(); ctx.translate(x, y + 3 * math.sin(t * 17)); ctx.rotate(-math.atan(b)); _carro(ctx, .86); ctx.restore()


def _cima(ctx, t, dur, v):
    ox, oy, R, larg = 20, 900, 640, 250
    fundo(ctx, W, H, '#3FA34D', '#2C7A3C', t=t, bolinhas=False)
    for r, c, lw in ((R, (.08, .07, .16), larg + 22), (R, cor('#4A4D63'), larg), (R - larg / 2 + 16, cor('branco'), 9), (R + larg / 2 - 16, cor('branco'), 9)):
        ctx.new_path(); ctx.arc(ox, oy, r, -1.5, 1.2); set_cor(ctx, c); ctx.set_line_width(lw); ctx.stroke()
    for i in range(16):
        a = -1.4 + i * .17; ctx.new_path(); ctx.arc(ox, oy, R, a, a + .08); set_cor(ctx, 'amarelo'); ctx.set_line_width(10); ctx.stroke()
    a = -.32 + .5 * ease_in_out(clamp(t / dur)); rc = R + 58; x, y = ox + rc * math.cos(a), oy - rc * math.sin(a); tx, ty = -math.sin(a), -math.cos(a); nx, ny = -math.cos(a), math.sin(a)
    if v.get('raio'):
        ctx.arc(ox + 60, oy, 20, 0, 2 * math.pi); preencher(ctx, 'ciano', lw=7); seta(ctx, ox + 60, oy, ox + (R - 4) * math.cos(.12), oy - (R - 4) * math.sin(.12), 'ciano', lw=16); texto(ctx, v['raio'], 300, oy - 120, 100, 'ciano', contorno=16)
    if v.get('_reto'):
        k = ease_out_cubic((t - .25) / .7)
        texto(ctx, 'QUER IR', 280, 850, 88, 'amarelo', contorno=16); texto(ctx, 'RETO', 280, 945, 88, 'amarelo', contorno=16)
        ctx.save(); ctx.set_dash([26, 20]); ctx.move_to(x, y); ctx.line_to(x + tx * 430 * k, y + ty * 430 * k); set_cor(ctx, 'amarelo'); ctx.set_line_width(14); ctx.stroke(); ctx.restore()
        seta(ctx, x + tx * 400 * k, y + ty * 400 * k, x + tx * (400 * k + 50), y + ty * (400 * k + 50), 'amarelo', lw=20)
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.atan2(tx, -ty))
    for dx in (-60, 36):
        for dy in (-70, 38):
            ctx.rectangle(dx, dy, 24, 40); preencher(ctx, '#23202F', lw=5)
    ret_arredondado(ctx, -52, -104, 104, 208, 30); preencher(ctx, 'vermelho', lw=9); ret_arredondado(ctx, -38, -52, 76, 42, 10); preencher(ctx, '#BFE9FF', lw=6); ret_arredondado(ctx, -36, 48, 72, 28, 8); preencher(ctx, '#BFE9FF', lw=6); ctx.restore()
    if v.get('_puxa'):
        k = ease_out_cubic((t - .2) / .6)
        for s in (-56, 62):
            px, py = x + tx * s + nx * 66, y + ty * s + ny * 66; seta(ctx, px, py, px + nx * (70 + 190 * k), py + ny * (70 + 190 * k), 'verde', lw=22)
        texto(ctx, 'O PNEU PUXA', 270, y - 190, 62, 'verde', contorno=14, largura_max=430)


def curva(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'estrada'); k = ease_out_cubic(t / .8); rx = bool(v.get('_raiox'))
    if m == 'estrada':
        _estrada(ctx, t, .24 * ease_in_out(clamp((t - .1) / .9)) if v.get('_tomba') else .24 + .02 * math.sin(t * 2))
        for i, x in enumerate(v.get('linhas', [])):
            texto(ctx, x, CX, 270 + 125 * i, 110 * pop(t - .1 - i * .9, .35), ('amarelo', 'branco')[i], contorno=20)
    elif m == 'cima':
        _cima(ctx, t, dur, v)
    elif m == 'tras':
        a0, a1 = v.get('_de', 0), v.get('_ate', 0); a = a0 + (a1 - a0) * ease_in_out(clamp((t - .2) / 1.1))
        raiox_fundo(ctx, W, H, t) if rx else fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False); y = v.get('_py', 960); ctx.save()
        if v.get('_zoom'):
            z = v['_zoom']; ctx.translate(300, 800); ctx.scale(z, z); ctx.translate(-300, -800)
        esc = ease_in_out(clamp((t - .5) / max(.8, dur - .9))) if v.get('_desliza') else 0; dx = -330 * esc * esc
        _corte(ctx, a, y, rx)
        gx = 130      # o carro anda na faixa de fora
        if v.get('_liso'):
            ret_arredondado(ctx, -440, -12, 860, 22, 11); preencher(ctx, cor('ciano', .75), lw=0)
            for i in range(9):
                ctx.arc(-410 + i * 100, -14 - 10 * abs(math.sin(t * 4 + i)), 9 + i % 3 * 5, 0, 2 * math.pi); preencher(ctx, cor('branco', .8), lw=4)
        ctx.translate(gx + dx, 0 if v.get('_parado') else 2.5 * math.sin(t * 17)); ctx.push_group(); _carro(ctx, 1.3, luz='#FF6B6B' if v.get('_parado') else '#8E1220'); ctx.pop_group_to_source(); ctx.paint_with_alpha(.5 if rx else 1)
        if v.get('_pneu'):      # atrito: no pé do pneu, paralelo à pista, para dentro
            L = v['_pneu'] * k
            seta(ctx, -224, -30, -224 - max(30, L), -30, 'verde', lw=30)
        ctx.restore()
        if v.get('_normal'):      # empurrão do chão: perpendicular à pista; a parte dele que aponta para dentro sai do carro, na horizontal
            n, bx, by = 400 * k, CX + gx * math.cos(a), y - gx * math.sin(a)
            if rx:
                seta(ctx, bx, by, bx - math.sin(a) * n, by - math.cos(a) * n, 'branco', lw=24)
            if v['_normal'] > 1:
                kk = ease_out_cubic((t - .5) / .5); seta(ctx, bx - 250, by - 190, bx - 250 - max(20, 230 * kk + 10 * math.sin(t * 6)), by - 190, 'ciano', lw=34)
        if v.get('valor'):
            texto(ctx, v['valor'], v.get('_x', 250), v.get('_y', 720), 112 * pop(t - .35, .35), v.get('cor', 'verde'), contorno=18, largura_max=350)
        ctx.restore(); _lados(ctx)
    elif m == 'pessoas':
        fundo(ctx, W, H, 'noite1', 'roxo', t=t); ctx.rectangle(0, 1130, W, H); preencher(ctx, '#4A3560', lw=8)
        for i, (x, c) in enumerate(((230, 'ciano'), (540, 'rosa'), (850, 'laranja'))):
            q = pop(t - .12 * i, .35); boneco(ctx, x, 1130, 520 * max(.05, q), ('surpreso', 'feliz', 'surpreso')[i], None, t + i, cor_corpo=c)
        texto(ctx, v.get('valor', ''), CX, 480, 130, 'verde', contorno=20)
    elif m == 'conta':
        raiox_fundo(ctx, W, H, t)
        for i, (s, r, c, y) in enumerate(zip(v['linhas'], ('PRA FAZER A CURVA', 'O CHÃO AJUDA', 'SOBRA PRO PNEU'), ('branco', 'ciano', 'verde'), (470, 740, 1010))):
            if t > i * dur * .24:
                q = pop(t - i * dur * .24, .3); texto(ctx, s, CX, y, 140 * q, c, contorno=20, largura_max=860); texto(ctx, r, CX, y + 108, 54, c, contorno=12)
        ctx.rectangle(180, 890, 720, 10); preencher(ctx, 'branco', lw=0)
    elif m == 'barras':
        fundo(ctx, W, H, 'noite1', 'roxo', t=t); base, px = 1090, 2.7
        ctx.rectangle(110, base, 860, 14); preencher(ctx, 'branco', lw=0)
        for x, a, b, r in ((300, 220, 0, 'PLANA'), (780, 140, 80, 'TOMBADA')):
            h = a * px * k; ctx.rectangle(x - 130, base - h, 260, h); preencher(ctx, 'verde', lw=10); texto(ctx, 'PNEU', x, base - h / 2, 70, 'branco', contorno=14)
            if b:
                kk = ease_out_cubic((t - .5) / .6); g = max(2, b * px * kk); ctx.rectangle(x - 130, base - h - g, 260, g); preencher(ctx, 'ciano', lw=10)
                if kk > .6:
                    texto(ctx, 'CHÃO', x, base - h - g / 2, 70, 'branco', contorno=14)
            texto(ctx, r, x, base + 80, 66, 'amarelo', contorno=14)
    elif m == 'sobe':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False); a = .16 * ease_in_out(clamp((t - .1) / 1.0)); y = 860; _corte(ctx, a, y)
        for x, c, vz in ((-230, 'azul', '#FFE9A8'), (230, 'vermelho', '#8E1220')):
            ctx.save(); ctx.translate(x, 0); _carro(ctx, .78, c, luz=vz); ctx.restore()
        ctx.restore(); d = 460 * math.sin(a); xx = CX + 460 * math.cos(a) - 20
        ctx.save(); ctx.set_dash([20, 16]); ctx.move_to(CX - 450, y + d); ctx.line_to(xx + 10, y + d); set_cor(ctx, 'ciano'); ctx.set_line_width(10); ctx.stroke(); ctx.restore()
        if d > 40:
            seta(ctx, xx, y + d, xx, y - d + 6, 'ciano', lw=20)
        texto(ctx, v.get('valor', ''), 640, y + 225, 120 * pop(t - .7, .35), 'ciano', contorno=20); texto(ctx, v.get('rotulo', ''), CX, y + 325, 52, 'branco', contorno=12)
    elif m == 'limite':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False); a = .13 + .02 * math.sin(t * 3); y = 930
        ctx.save(); ctx.translate(CX, y); ctx.rotate(-.13 - .4 * k); ctx.set_dash([30, 22]); ctx.move_to(0, 0); ctx.line_to(500, 0); set_cor(ctx, 'vermelho'); ctx.set_line_width(18); ctx.stroke(); ctx.restore(); _corte(ctx, a, y); ctx.translate(-215, 0); _carro(ctx, .95, 'azul', '#FFE9A8'); ctx.restore()
        texto(ctx, 'DEMAIS', 720, 600, 84, 'vermelho', contorno=14); texto(ctx, v.get('valor', ''), CX, 1130, 130 * pop(t - .3, .35), 'verde', contorno=20)
    elif m == 'caminhao':
        fundo(ctx, W, H, 'noite1', '#7A2E1E', t=t, bolinhas=False); a = .36; y = 940; _corte(ctx, a, y); q = clamp((t - .7) / max(.8, dur - 1.0)); g = .5 * q * q
        ctx.translate(60 - 150, 0); ctx.rotate(-g); ctx.translate(150, 0); _caminhao(ctx, .9); ctx.restore(); _lados(ctx)
    elif m == 'placa':
        fundo(ctx, W, H, '#2F80ED', '#BFE9FF', t=t, bolinhas=False); ctx.rectangle(0, 1080, W, H); preencher(ctx, '#4CB35B', lw=8); q = pop(t, .4)
        _poli(ctx, [(-1300, H + 400), (560, 1080), (700, 1080), (2600, H + 400)], '#4A4D63', 9); z = 1 / (1.05 + .55 * t); ctx.save(); ctx.translate(640 + 90 * z, 1080 + 190 * z + 2 * math.sin(t * 17)); _carro(ctx, 1.05 * z); ctx.restore()
        ctx.rectangle(CX - 172, 800, 44, 380); preencher(ctx, 'cinza', lw=9); ctx.save(); ctx.translate(CX - 150, 640); ctx.scale(q, q)
        ctx.arc(0, 0, 270, 0, 2 * math.pi); preencher(ctx, 'branco', lw=10); ctx.arc(0, 0, 236, 0, 2 * math.pi); preencher(ctx, None, lw=52, stroke=cor('vermelho'))
        texto(ctx, v.get('valor', '').split(' ')[0], 0, -14, 210, '#14122A', contorno=0); texto(ctx, 'km/h', 0, 112, 66, '#14122A', contorno=0); ctx.restore()
    if v.get('_nota'):
        texto(ctx, NOTA, CX, 1246, 40, 'branco', contorno=10)
    _tela(ctx, v, t, y=290)
