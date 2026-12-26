"""Arco de pedra sem argamassa. Modos: gancho, cola, aqueduto, predio, muitos, junta, cunha, presa, fluxo, aperto, palito, balanca, barras, falta, desaba, molde, sobe, chave, pes. Aqueduto e prédio na mesma escala (px por m); arco isolado sem escala."""
import math

import cairocffi as cairo

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, predio, preencher, raiox_fundo, ret_arredondado, seta, set_cor, texto

CX = W / 2
PEDRAS = ('#D3CBBC', '#BDB4A5', '#C9C0B0', '#B2A999')
MADEIRA, CHAO, LINHA = '#C98B4E', 1160, (.08, .07, .16)
AX, AY, RI, RO, N = CX, 890, 265, 400, 11      # arco isolado: centro, raios e número de pedras (ímpar: a do meio é a chave)


def _ceu(ctx, t):
    fundo(ctx, W, H, '#2A6FC9', '#A9DEFF', t=t, bolinhas=False)
    for i in range(3):
        x = (i * 460 + t * 26) % (W + 300) - 150; y = 420 + 95 * i
        for dx, r in ((-46, 34), (0, 50), (48, 36)):
            ctx.arc(x + dx, y, r, 0, 2 * math.pi); set_cor(ctx, (1, 1, 1, .5)); ctx.fill()


def _solo(ctx, y=CHAO, c='#6FA84B'):
    ctx.rectangle(-20, y, W + 40, H - y); preencher(ctx, c, lw=9)


def _pedra(ctx, i, cx=AX, cy=AY, ri=RI, ro=RO, n=N, dx=0, dy=0, giro=0, abre=0, c=None, lw=9, stroke=LINHA):
    """Pedra i do arco, contada da esquerda para a direita. abre afasta a pedra do centro (junta aberta)."""
    p = math.pi / n; a0, a1 = math.pi + i * p, math.pi + (i + 1) * p; m = (a0 + a1) / 2; rm = (ri + ro) / 2
    ctx.save(); ctx.translate(cx + abre * math.cos(m) + dx, cy + abre * math.sin(m) + dy)
    if giro:
        ctx.translate(rm * math.cos(m), rm * math.sin(m)); ctx.rotate(giro); ctx.translate(-rm * math.cos(m), -rm * math.sin(m))
    ctx.new_path(); ctx.arc(0, 0, ro, a0, a1); ctx.arc_negative(0, 0, ri, a1, a0); ctx.close_path()
    preencher(ctx, c or ('amarelo' if i == n // 2 else PEDRAS[i % 4]), lw=lw, stroke=stroke); ctx.restore()


def _pes(ctx, rx=False):
    """Pilares e terreno dos dois lados: é neles que o arco se apoia."""
    f = cor('raiox_linha', .16) if rx else None; s = cor('raiox_linha') if rx else LINHA
    for x in (-20, AX + RO):
        ctx.rectangle(x, AY - 60, AX - RO + 20, CHAO - AY + 80); preencher(ctx, f or '#8A6239', lw=8, stroke=s)
    for x in (AX - RO, AX + RI):
        for j in range(3):
            ctx.rectangle(x, AY + j * 90, RO - RI, 90); preencher(ctx, f or PEDRAS[(j + 1) % 4], lw=8, stroke=s)


def _molde(ctx, dy=0, k=1):
    r = RI - 8; ctx.save(); ctx.translate(AX, AY + dy); ctx.new_path(); ctx.rectangle(-r - 20, -r * k - 30, 2 * r + 40, r * k + 420); ctx.clip()
    for x in (-150, 0, 150):
        ctx.rectangle(x - 15, -40, 30, 330); preencher(ctx, '#A66E38', lw=7)
    ctx.new_path(); ctx.arc(0, 0, r, math.pi, 2 * math.pi); ctx.close_path(); preencher(ctx, MADEIRA, lw=9)
    ctx.new_path(); ctx.arc(0, 0, r - 46, math.pi, 2 * math.pi); ctx.close_path(); preencher(ctx, '#7A4F2A', lw=7)
    for x in (-150, -75, 0, 75, 150):
        ctx.move_to(0, -8); ctx.line_to(x * 1.05, -math.sqrt(max(1, (r - 50) ** 2 - (x * 1.05) ** 2))); preencher(ctx, None, lw=20); ctx.move_to(0, -8)
        ctx.line_to(x * 1.05, -math.sqrt(max(1, (r - 50) ** 2 - (x * 1.05) ** 2))); preencher(ctx, None, lw=11, stroke=cor(MADEIRA))
    ctx.rectangle(-r, -10, 2 * r, 30); preencher(ctx, MADEIRA, lw=8); ctx.restore()


def _aqueduto(ctx, x0, base, e, vaos, t, agua=True, rx=False):
    """Dois andares de arcos: vão de 4,5 m, pilar de 2,4 m, topo a 28,1 m. e = px por metro."""
    f = cor('raiox_linha', .14) if rx else '#CFC6B5'; s = cor('raiox_linha') if rx else LINHA; passo = 6.9; w = vaos * passo + 2.4; lw = max(3, e * .22)
    Y = lambda m: base - m * e
    ctx.new_path(); ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.rectangle(x0, Y(28.1), w * e, 28.1 * e)
    for i in range(vaos):
        cx = x0 + (2.4 + i * passo + 2.25) * e
        for piso, chave in ((0, 19), (20.6, 26)):
            r = 2.25 * e; ctx.new_sub_path(); ctx.move_to(cx - r, Y(piso)); ctx.line_to(cx - r, Y(chave - 2.25)); ctx.arc(cx, Y(chave - 2.25), r, math.pi, 2 * math.pi); ctx.line_to(cx + r, Y(piso)); ctx.close_path()
    preencher(ctx, f, lw=lw, stroke=s); ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    fina = cor('raiox_linha', .35) if rx else (.08, .07, .16, .28)
    for i in range(vaos + 1):      # fiadas de blocos nos pilares e pedras dos arcos
        x = x0 + i * passo * e
        for m in range(2, 17, 2):
            ctx.move_to(x, Y(m)); ctx.line_to(x + 2.4 * e, Y(m)); preencher(ctx, None, lw=max(2, lw * .5), stroke=fina)
        if i < vaos:
            for chave in (19, 26):
                for j in range(1, 9):
                    a = math.pi + j * math.pi / 9; cx, cy = x + 4.65 * e, Y(chave - 2.25)
                    ctx.move_to(cx + 2.25 * e * math.cos(a), cy + 2.25 * e * math.sin(a)); ctx.line_to(cx + 3.1 * e * math.cos(a), cy + 3.1 * e * math.sin(a)); preencher(ctx, None, lw=max(2, lw * .5), stroke=fina)
    ctx.rectangle(x0, Y(20.6), w * e, .5 * e); preencher(ctx, f, lw=lw * .7, stroke=s)
    if agua:
        ctx.rectangle(x0, Y(28.1), w * e, .75 * e); preencher(ctx, 'oceano', lw=lw * .7)
        for i in range(vaos * 2):
            x = x0 + (i * passo / 2 * e + t * 240) % (w * e - 40); ctx.move_to(x, Y(27.72)); ctx.line_to(x + 34, Y(27.72)); preencher(ctx, None, lw=max(3, e * .16), stroke=cor('branco'))


def _rotulo(ctx, s, x, y, tam=60, c='branco', **k):
    texto(ctx, s, x, y, tam, c, contorno=max(10, tam * .2), **k)


def arco(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'gancho'); k = ease_out_cubic(t / .8); rx = m in ('presa', 'fluxo', 'pes')
    if rx:
        raiox_fundo(ctx, W, H, t)
    elif m in ('aperto', 'palito', 'balanca', 'barras', 'cunha', 'cola'):
        fundo(ctx, W, H, 'noite1', 'roxo' if m in ('cunha', 'cola') else '#1E5AA8', t=t)
    else:
        _ceu(ctx, t)
    if m in ('gancho', 'falta', 'desaba', 'molde', 'sobe', 'chave'):
        _solo(ctx); _pes(ctx)
    if m == 'gancho':
        q = 1 if v.get('final') else ease_in_out(clamp((t - .75) / .5)); topo = AY - RO - 40      # enchimento e caminho em cima do arco: vira ponte
        for x in (-20, AX + RO):
            ctx.rectangle(x, topo, AX - RO + 20, CHAO - topo + 20); preencher(ctx, '#8A6239', lw=8)
        ctx.save(); ctx.rectangle(0, AY - 8 - (AY - topo + 20) * q, W, (AY - topo + 20) * q); ctx.clip(); ctx.new_path(); ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.rectangle(AX - RO, topo, 2 * RO, AY - topo); ctx.new_sub_path(); ctx.arc(AX, AY, RI + 40, math.pi, 2 * math.pi); ctx.close_path()
        preencher(ctx, '#8F8778', lw=8); ctx.set_fill_rule(cairo.FILL_RULE_WINDING); ctx.rectangle(AX - RO, topo - 14, 2 * RO, 30); preencher(ctx, '#D9DCE6', lw=8); ctx.restore()
        for i in range(N):
            q = ease_in_out(clamp((t - .07 * abs(i - N // 2 if i != N // 2 else 6)) / .55)); folga = 13 * (.5 + .5 * math.sin(t * 5)) * q * (0 if v.get('final') else 1)
            _pedra(ctx, i, dy=(-170 if i == N // 2 else -480) * (1 - q), giro=.6 * (1 - q) * (1 if i % 2 else -1), abre=folga)
        if v.get('final'):
            boneco(ctx, 300 + 480 * ease_in_out(clamp(t / max(1.2, dur))), CHAO, 340, 'surpreso', None, t)
    elif m == 'cola':      # a cola é o peso
        ctx.save(); ctx.translate(0, 170); _solo(ctx, c='#3A5A3A'); _pes(ctx)
        for i in range(N):
            _pedra(ctx, i)
        ctx.restore()
        ctx.save(); ctx.translate(CX, 400 + 14 * math.sin(t * 5)); ctx.scale(max(.001, pop(t, .4)), max(.001, pop(t, .4))); ret_arredondado(ctx, -150, -170, 300, 270, 34); preencher(ctx, 'laranja', lw=12)
        ctx.move_to(-70, 100); ctx.line_to(70, 100); ctx.line_to(20, 180); ctx.line_to(-20, 180); ctx.close_path(); preencher(ctx, 'branco', lw=10)
        ctx.rectangle(-150, -100, 300, 130); preencher(ctx, 'branco', lw=8); texto(ctx, v.get('rotulo', 'PESO'), 0, -36, 92, 'laranja', contorno=14, largura_max=270); ctx.restore()
        for i in range(3):
            y = 592 + (t * 1.6 + i / 3) % 1 * 55; ctx.arc(CX, y, 11, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=6)
    elif m == 'aqueduto':
        _solo(ctx); _aqueduto(ctx, -60 - 120 * ease_in_out(clamp(t / max(1.5, dur))), CHAO, 27, 7, t)
    elif m == 'predio':
        _solo(ctx); e = 27; _aqueduto(ctx, 560, CHAO, e, 3, t)
        h = 28 * e * k; ctx.save(); ctx.rectangle(0, CHAO - h, W, h); ctx.clip(); predio(ctx, 330, CHAO, 250, 27 * e, andares=9, c='rosa'); ctx.restore()
        seta(ctx, 120, CHAO - 14 * e, 120, CHAO - 28.1 * e * max(.6, k), 'amarelo', lw=14); seta(ctx, 120, CHAO - 14 * e, 120, CHAO, 'amarelo', lw=14)
    elif m == 'muitos':
        _solo(ctx); _aqueduto(ctx, -40 - (t * 330) % (6.9 * 21), CHAO, 21, 9, t)
        if v.get('rotulo') and t > .35 * dur:
            _rotulo(ctx, v['rotulo'], CX, 420, 66 * pop(t - .35 * dur, .3), 'branco')
    elif m == 'junta':
        for j in range(5):
            for i in range(-1, 4):
                x = i * 330 + (165 if j % 2 else 0); y = 400 + j * 165; ctx.rectangle(x, y, 330, 165); preencher(ctx, PEDRAS[(i + 2 * j) % 4], lw=11)
        q = ease_in_out(clamp(t / 1.1)); lx, ly = 900 - 405 * q, 560 + 170 * q
        ctx.save(); ctx.new_path(); ctx.arc(lx, ly, 205, 0, 2 * math.pi); ctx.clip(); ctx.translate(lx, ly); ctx.scale(2.1, 2.1); ctx.translate(-lx, -ly)
        for j in range(5):
            for i in range(-1, 4):
                x = i * 330 + (165 if j % 2 else 0); y = 400 + j * 165; ctx.rectangle(x, y, 330, 165); preencher(ctx, PEDRAS[(i + 2 * j) % 4], lw=5)
        ctx.restore(); ctx.move_to(lx + 150, ly + 150); ctx.line_to(lx + 300, ly + 300); preencher(ctx, None, lw=62); ctx.move_to(lx + 150, ly + 150); ctx.line_to(lx + 300, ly + 300); preencher(ctx, None, lw=42, stroke=cor('laranja'))
        ctx.new_path(); ctx.arc(lx, ly, 205, 0, 2 * math.pi); preencher(ctx, None, lw=40); ctx.new_path(); ctx.arc(lx, ly, 205, 0, 2 * math.pi); preencher(ctx, None, lw=22, stroke=cor('laranja'))
    elif m == 'cunha':
        g = .5 * (1 - k) + .05 * math.sin(t * 3); ctx.save(); ctx.translate(CX, 760); ctx.rotate(g); ctx.scale(max(.001, pop(t, .4)), max(.001, pop(t, .4)))
        ctx.move_to(-270, -230); ctx.line_to(270, -230); ctx.line_to(150, 230); ctx.line_to(-150, 230); ctx.close_path(); preencher(ctx, 'amarelo', lw=16)
        for a, b in ((-120, -90), (60, -20), (-40, 90), (130, 120), (-90, 170)):
            ctx.arc(a, b, 10, 0, 2 * math.pi); set_cor(ctx, (.08, .07, .16, .3)); ctx.fill()
        ctx.restore(); q = clamp((t - .5) / .4)
        if q:
            seta(ctx, CX, 470, CX - 262 * q, 470, 'ciano', lw=13); seta(ctx, CX, 470, CX + 262 * q, 470, 'ciano', lw=13); _rotulo(ctx, 'LARGA EM CIMA', CX, 390, 70, 'ciano')
            seta(ctx, CX, 1045, CX - 145 * q, 1045, 'rosa', lw=13); seta(ctx, CX, 1045, CX + 145 * q, 1045, 'rosa', lw=13); _rotulo(ctx, 'ESTREITA EMBAIXO', CX, 1130, 70, 'rosa')
    elif m == 'presa':      # zoom em três pedras: a do meio desce até travar
        d = -120 * (1 - ease_out_cubic(t / .9)); R = dict(cx=CX, cy=1650, ri=760, ro=1090, n=15); ctx.save(); ctx.translate(CX, 740); ctx.scale(1.3, 1.3); ctx.translate(-CX, -740)
        for i, f in ((6, .18), (8, .18)):
            _pedra(ctx, i, c=cor('raiox_linha', f), lw=9, stroke=cor('raiox_linha'), **R)
        _pedra(ctx, 7, dy=d, c=cor('amarelo', .75), lw=10, stroke=cor('branco'), **R)
        seta(ctx, CX, 600 + d, CX, 740 + d + 10 * math.sin(t * 6), 'laranja', lw=26)
        if t > .8:
            q = 1 + .06 * math.sin(t * 7)
            seta(ctx, CX - 290 * q, 745, CX - 100, 720, 'verde', lw=24); seta(ctx, CX + 290 * q, 745, CX + 100, 720, 'verde', lw=24)
        ctx.restore(); _rotulo(ctx, 'PESO', CX, 420, 88, 'laranja'); _rotulo(ctx, 'aperto', 220, 1080, 76, 'verde'); _rotulo(ctx, 'aperto', W - 220, 1080, 76, 'verde')
    elif m == 'fluxo':
        ctx.rectangle(-20, CHAO, W + 40, 60); preencher(ctx, cor('laranja', .15), lw=8, stroke=cor('raiox_linha')); _pes(ctx, True)
        for i in range(N):
            _pedra(ctx, i, c=cor('amarelo', .5) if i == N // 2 else cor('raiox_linha', .16), stroke=cor('raiox_linha'))
        for x in (-250, -125, 0, 125, 250):
            topo = AY - math.sqrt(RO ** 2 - x ** 2); seta(ctx, CX + x, topo - 120 - 10 * math.sin(t * 6), CX + x, topo - 10, 'laranja', lw=16)
        rm = (RI + RO) / 2; q = clamp(t / 1.0)
        for lado in (-1, 1):
            for j in range(5):      # aperto caminhando do topo até o chão, pelo meio das pedras
                s = (j / 5 + t * .28) % 1 * q; L = rm * math.pi / 2; p = s * (L + 200); f = lambda p: (CX + lado * rm * math.sin(p / rm), AY - rm * math.cos(p / rm)) if p < L else (CX + lado * rm, AY + p - L)
                a, b = f(p), f(p + 84); seta(ctx, *a, *b, 'verde', lw=24)
        _rotulo(ctx, 'PESO', CX, 290, 78, 'laranja'); _rotulo(ctx, 'APERTO', CX, 800, 78, 'verde')
    elif m == 'aperto':
        z = .5 + .5 * math.sin(t * 5); y1, y2 = 560, 960
        ctx.rectangle(CX - 150 + 8 * z, y1 - 105, 300 - 16 * z, 210); preencher(ctx, PEDRAS[0], lw=11)
        seta(ctx, 150, y1, CX - 156 + 8 * z, y1, 'verde', lw=34); seta(ctx, W - 150, y1, CX + 156 - 8 * z, y1, 'verde', lw=34)
        ab = 46 * ease_in_out(clamp((t - .7) / .5))
        for s in (-1, 1):
            ctx.move_to(CX + s * (150 + ab), y2 - 105); ctx.line_to(CX + s * (4 + ab), y2 - 105)
            for j, dx in enumerate((18, -10, 16, -14, 0)):
                ctx.line_to(CX + s * ab + dx, y2 - 63 + j * 42)
            ctx.line_to(CX + s * (150 + ab), y2 + 105); ctx.close_path(); preencher(ctx, PEDRAS[0], lw=11)
            seta(ctx, CX + s * (156 + ab), y2, CX + s * (380 + 10 * z), y2, 'vermelho', lw=34)
        _rotulo(ctx, 'APERTO: FORTE', CX, y1 - 165, 78, 'verde'); _rotulo(ctx, 'PUXÃO: FRACA', CX, y2 + 175, 78, 'vermelho')
    elif m == 'palito':
        _solo(ctx, c='#3A5A3A'); e = 27; ctx.save(); ctx.translate(0, 0); _aqueduto(ctx, 560, CHAO, e, 3, t, agua=False); ctx.restore(); h = 28.1 * e * ease_in_out(clamp(t / 1.3))
        ctx.rectangle(400, CHAO - h, 32, h); preencher(ctx, 'amarelo', lw=8)
        ctx.new_path(); ctx.arc(416, CHAO - 14, 70, 0, 2 * math.pi); preencher(ctx, None, lw=9, stroke=cor('ciano')); _rotulo(ctx, v.get('base', ''), 215, CHAO - 130, 62, 'ciano', largura_max=330)
        _rotulo(ctx, v.get('altura_txt', ''), 225, 640, 92, 'amarelo')
    elif m == 'balanca':
        q = ease_in_out(clamp(t / .7)); ret_arredondado(ctx, 250, 900, 580, 230, 40); preencher(ctx, 'cinza', lw=12); ret_arredondado(ctx, 330, 960, 420, 120, 20); preencher(ctx, '#0E2A1E', lw=9)
        ctx.rectangle(210, 860, 660, 44); preencher(ctx, 'branco', lw=11); ctx.save(); ctx.translate(CX, 860 - 340 * (1 - q)); ctx.rectangle(-34, -430, 68, 430); preencher(ctx, 'amarelo', lw=11)
        for y in (-150, -290):
            ctx.move_to(-34, y); ctx.line_to(34, y - 24); preencher(ctx, None, lw=6)
        ctx.restore(); texto(ctx, v.get('valor', ''), CX, 1020, 100 * (pop(t - .5, .3) if t > .5 else .02), 'verde', contorno=10)
        _rotulo(ctx, v.get('rotulo', ''), CX, 340, 62, 'ciano', largura_max=900)
    elif m == 'barras':      # alturas na mesma escala: 690 px = granito
        a, b = v['valores']; hb = 690 * ease_in_out(clamp(t / 1.2)); ha = max(4, 690 * a / b); base = 1090
        ctx.rectangle(180, base - ha, 260, ha); preencher(ctx, 'laranja', lw=5); ctx.rectangle(590, base - hb, 360, hb); preencher(ctx, 'verde', lw=12)
        ctx.move_to(100, base); ctx.line_to(980, base); preencher(ctx, None, lw=12, stroke=cor('branco'))
        texto(ctx, f'{a}', 310, base - 90, 130, 'laranja', contorno=20); texto(ctx, f'{b:,}'.replace(',', '.'), 770, base - hb / 2, 116, 'branco', contorno=20)
        _rotulo(ctx, 'no pilar', 310, base + 60, 58, 'laranja'); _rotulo(ctx, 'granito esmaga', 770, base + 60, 58, 'verde', largura_max=440)
    elif m in ('falta', 'desaba'):
        for i in range(N):
            if i == N // 2:
                continue
            lado = -1 if i < N // 2 else 1; d = abs(i - N // 2); treme = 5 * math.sin(t * 24 + i) * (d < 4)
            if m == 'falta' or d >= 4:
                _pedra(ctx, i, dx=treme if m == 'falta' else 0, dy=abs(treme) if m == 'falta' else 0); continue
            q = max(0, t - .12 - .13 * (d - 1)); meio = math.pi + (i + .5) * math.pi / N; alvo = CHAO - 62 - 60 * (d == 2) - (AY + (RI + RO) / 2 * math.sin(meio)); y = min(alvo, 1500 * q * q); s = y / alvo
            _pedra(ctx, i, dx=-lado * s * (36 + 12 * d), dy=y, giro=-lado * s * (1.1 + .3 * d))
        if m == 'falta':
            meio = AY - (RI + RO) / 2; texto(ctx, '?', CX, meio, 150 * (1 + .08 * math.sin(t * 6)), 'vermelho', contorno=22)
    elif m in ('molde', 'sobe', 'chave'):
        sai = 700 * ease_in_out(clamp((t - dur * .52) / 1.1)) if m == 'chave' else 0
        ctx.save(); ctx.rectangle(0, 0, W, CHAO - 4); ctx.clip(); _molde(ctx, (620 * (1 - k) if m == 'molde' else 0) + sai); ctx.restore()
        if m == 'molde':
            boneco(ctx, 120, AY - 60, 230, 'feliz', 'aponta', t, cor_corpo='laranja', epi=True)
        else:
            for i in range(N):
                d = N // 2 - abs(i - N // 2)      # 0 no pé, 5 na chave
                q = 1 if m == 'chave' and d < 5 else ease_in_out(clamp((t - (.05 if d == 5 else d * max(.3, (dur - .8) / 6))) / .45))
                if q > 0 and (d < 5 or m == 'chave'):
                    _pedra(ctx, i, dy=-330 * (1 - q))
        if m == 'chave' and t > .5 and t < dur * .52:
            _rotulo(ctx, 'PEDRA-CHAVE', CX, 440 - 30, 84, 'amarelo')
    elif m == 'pes':
        ctx.rectangle(-20, CHAO, W + 40, 60); preencher(ctx, cor('laranja', .15), lw=8, stroke=cor('raiox_linha')); q = ease_in_out(clamp(t / .8)); vz = ease_in_out(clamp((t - dur * .5) / .6))
        ctx.rectangle(CX - 60, 760, 120, CHAO - 760); preencher(ctx, cor('amarelo', .45), lw=9, stroke=cor('branco'))
        for lado, a in ((-1, 1), (1, vz)):
            if a > 0:
                for i in range(9):
                    _pedra(ctx, i, cx=CX + lado * 330, cy=760, ri=270, ro=390 - 60, n=9, dy=-500 * (1 - a) if lado > 0 else 0, c=cor('raiox_linha', .16), stroke=cor('raiox_linha'))
                seta(ctx, CX + lado * (330 * q + 5), 800, CX + lado * 66, 800, 'laranja' if lado < 0 else 'verde', lw=30)
        _rotulo(ctx, 'empurra', 230, 900, 66, 'laranja')
        if vz > .6:
            _rotulo(ctx, 'devolve', W - 230, 900, 66, 'verde')
    _tela(ctx, v, t, y=290, tam=96)
