"""Caminhão com eixo que levanta. Modos: estrada, roda, bolsa, planta, carrega, pedagio, asfalto, estrago. Caminhão a ~105 px por metro; planta e asfalto sem escala."""
import math

from . import W, H
from .desenho import clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
RAIO, MOTRIZ, AUX, FRENTE, ERGUE = 64, -190, -332, 318, 46      # posições dos eixos a partir do meio do caminhão


def _roda(ctx, x, y, r, giro, alfa=1.0):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, cor('#2B2A3A', alfa), lw=9)
    ctx.new_path(); ctx.arc(x, y, r * .56, 0, 2 * math.pi); preencher(ctx, cor('cinza', alfa), lw=6)
    for i in range(5):
        a = giro + i * 2 * math.pi / 5; ctx.new_path(); ctx.arc(x + r * .36 * math.cos(a), y + r * .36 * math.sin(a), r * .09, 0, 2 * math.pi); preencher(ctx, '#2B2A3A', lw=0)
    ctx.new_path(); ctx.arc(x, y, r * .14, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=4)


def _caminhao(ctx, x, y, t, sobe=1.0, carga=0.0, anda=1.0):
    """(x, y) = meio do caminhão no chão; sobe: 1 = eixo no ar; carga: 0 a 1."""
    ctx.save(); ctx.translate(x, y); b = 3 * math.sin(t * 13) * anda + 12 * carga; g = t * 6 * anda
    ctx.rectangle(-440, -118 + b, 880, 30); preencher(ctx, '#4A4F66', lw=8)
    cx = ((-405, 0), (-277, 0), (-149, 0), (-21, 0), (-341, 1), (-213, 1), (-85, 1))      # caixas
    for i, (bx, ny) in enumerate(cx):
        k = clamp(carga * len(cx) - i)
        if k > 0:
            ctx.rectangle(bx, -258 - ny * 122 - 420 * (1 - ease_out_cubic(k)) + b, 122, 122); preencher(ctx, '#D9A066', lw=7); ctx.rectangle(bx + 50, -258 - ny * 122 - 420 * (1 - ease_out_cubic(k)) + b, 22, 122); preencher(ctx, '#B97F45', lw=0)
    ctx.rectangle(-440, -148 + b, 590, 36); preencher(ctx, 'laranja', lw=8)
    for i in range(6):
        ctx.rectangle(-440 + i * 114.5, -212 + b, 17, 66); preencher(ctx, 'laranja', lw=6)
    ctx.rectangle(-440, -222 + b, 590, 20); preencher(ctx, 'laranja', lw=7)
    ctx.move_to(190, -92 + b); ctx.line_to(190, -388 + b); ctx.line_to(372, -388 + b); ctx.line_to(432, -226 + b); ctx.line_to(440, -92 + b); ctx.close_path(); preencher(ctx, 'vermelho', lw=10)
    ctx.move_to(262, -352 + b); ctx.line_to(356, -352 + b); ctx.line_to(402, -226 + b); ctx.line_to(262, -226 + b); ctx.close_path(); preencher(ctx, '#BFE9FF', lw=8)
    ctx.new_path(); ctx.arc(425, -140 + b, 15, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=6)
    for xx in (MOTRIZ, FRENTE):
        _roda(ctx, xx, -RAIO, RAIO, g)
    _roda(ctx, AUX, -RAIO - ERGUE * sobe, RAIO, g if sobe < .05 else .4)
    ctx.restore()


def _pista(ctx, y, t, anda=1.0, faixa=True, sol=True):
    fundo(ctx, W, H, '#2C6FD1', '#8FD3FF', t=0, bolinhas=False)
    if sol:
        ctx.new_path(); ctx.arc(960, 480, 58, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=8)
    for i in range(4):
        x = (i * 420 - t * 150 * anda) % 1680 - 260; ctx.new_path(); ctx.arc(x, y + 60, 250, math.pi, 2 * math.pi); ctx.close_path(); preencher(ctx, '#4CC36B', lw=7)
    ctx.rectangle(-60, y, W + 120, H); preencher(ctx, '#4B4F63', lw=9)
    for i in range(6 if faixa else 0):
        x = (i * 260 - t * 620 * anda) % 1560 - 260; ctx.rectangle(x, y + 92, 140, 20); preencher(ctx, 'branco', lw=0)


def _pneu(ctx, x, y, w, h, c, alfa=1.0):
    ret_arredondado(ctx, x - w / 2, y - h / 2, w, h, 26); preencher(ctx, cor(c, alfa), lw=9, stroke=(.08, .07, .16, max(alfa, .5)))
    for i in range(1, 6):
        ctx.move_to(x - w / 2 + 10, y - h / 2 + i * h / 6); ctx.line_to(x - w / 2 + 24, y - h / 2 + i * h / 6 - 8); ctx.move_to(x + w / 2 - 10, y - h / 2 + i * h / 6); ctx.line_to(x + w / 2 - 24, y - h / 2 + i * h / 6 - 8); preencher(ctx, None, lw=5, stroke=(.08, .07, .16, .6 * alfa))


def _planta(ctx, t, v):
    ar = v.get('_ar'); c = v.get('cor', 'verde'); ctx.rectangle(CX - 95, 380, 190, 720); preencher(ctx, '#4A4F66', lw=9)
    texto(ctx, 'frente ↑', CX, 430, 42, 'branco', contorno=8)
    n = 0
    for y, no_ar in ((620, False), (890, ar)):
        ctx.rectangle(150, y - 16, W - 300, 32); preencher(ctx, cor('cinza', .35 if no_ar else 1), lw=7)
        for x in (172, 306, 774, 908):
            if no_ar:
                s = 1.03 + .03 * math.sin(t * 4); _pneu(ctx, x, y - 14, 118 * s, 210 * s, '#6B7086', .35); continue
            n += 1; conta = v.get('_conta') and t < 2.5; k = pop(t - .2 * n, .3)
            _pneu(ctx, x, y, 118, 210, c if t > .2 * n or not conta else '#6B7086')
            if conta and t < .2 * n:
                pass
            elif conta:
                texto(ctx, str(n), x, y, 92 * k, 'branco', contorno=14)
            elif v.get('por_pneu') and t > .25:
                texto(ctx, v['por_pneu'], x, y, 60 * pop(t - (2.5 if v.get('_conta') else .25), .3), 'branco', contorno=12, largura_max=96)
        if no_ar:
            texto(ctx, 'NO AR', CX, y, 74, 'ciano', contorno=14)
    if v.get('rotulo') and (t > 2.5 or not v.get('_conta')):
        texto(ctx, v['rotulo'], CX, 1130, 80, 'amarelo', contorno=16, largura_max=940)


def _camadas(ctx, y):
    for dy, h, c, a in ((0, 70, '#5B607A', 1), (70, 120, '#8A7A66', .8), (190, 160, '#8A5A34', .7), (350, 900, '#5A3A22', .7)):
        ctx.rectangle(-60, y + dy, W + 120, h); preencher(ctx, cor(c, a), lw=6, stroke=cor('raiox_linha', .7))


def eixo(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'estrada'); k = ease_out_cubic(clamp(t / .8)); Y = 1080
    if m == 'estrada':
        _pista(ctx, Y, t, sol=not v.get('_icones')); s = ease_in_out(clamp((t - .15) / .8)) if v.get('_ergue') else v.get('_sobe', 1); x = CX - 40 * (1 - k) + 10; _caminhao(ctx, x, Y, t, s, v.get('_carga', 0))
        if v.get('_aponta'):
            p = 12 * math.sin(t * 7); seta(ctx, x + AUX, 640 + p, x + AUX, 790 + p, 'amarelo', lw=26)
            ctx.new_path(); ctx.arc(x + AUX, Y - RAIO - ERGUE, 88 + 5 * math.sin(t * 7), 0, 2 * math.pi); preencher(ctx, None, lw=10, stroke=cor('amarelo'))
        if v.get('_icones'):
            for i, ix in enumerate((330, 690)):
                q = pop(t - .15 - .25 * i, .35) if t > .15 + .25 * i else .001; ctx.save(); ctx.translate(ix, 490); ctx.scale(q, q)
                if i == 0:
                    _roda(ctx, 0, 0, 92, t)
                else:
                    ctx.new_path(); ctx.move_to(0, -110); ctx.curve_to(30, -50, 78, -10, 78, 36); ctx.arc(0, 36, 78, 0, math.pi); ctx.curve_to(-78, -10, -30, -50, 0, -110); ctx.close_path(); preencher(ctx, 'laranja', lw=10)
                texto(ctx, ('PNEU', 'DIESEL')[i], 0, 152, 62, 'branco', contorno=13); ctx.restore(); seta(ctx, ix + 135, 420 + 10 * math.sin(t * 6), ix + 135, 555 + 10 * math.sin(t * 6), 'verde', lw=24)
    elif m == 'roda':      # de perto: o eixo sobe e desce
        z = 1.72 if v.get('_carga') else 2.15; s = .5 - .5 * math.cos(t * 2.6) if v.get('_vai') else v.get('_sobe', 1); ctx.save(); ctx.translate(CX, 1090); ctx.scale(z, z); ctx.translate(255, 0); ctx.translate(-CX, -Y); _pista(ctx, Y, t, 0, False); _caminhao(ctx, CX, Y, t, s, v.get('_carga', 0), 0); ctx.restore()
        x = CX + (AUX + 255) * z
        if s > .5:
            texto(ctx, 'NO AR', x, 1150, 66, 'ciano', contorno=14)
    elif m == 'bolsa':      # alavanca: a bolsa empurra um lado, o eixo sobe do outro
        raiox_fundo(ctx, W, H, t); L = cor('raiox_linha'); e = ease_in_out(clamp((t - .4) / 1.3)); a = .2 - .4 * e
        ctx.rectangle(-60, 470, W + 120, 70); preencher(ctx, cor('raiox_linha', .18), lw=8, stroke=L); texto(ctx, 'CHASSI', 860, 505, 48, 'branco', contorno=10)
        for rr, a1 in ((190, .16), (105, 0)):      # a outra roda do par fica no chão, por trás
            ctx.new_path(); ctx.arc(700, 900, rr, 0, 2 * math.pi); preencher(ctx, cor('cinza', a1) if a1 else None, lw=11, stroke=cor('cinza', .85))
        px, py = 590, 840; ctx.move_to(px - 60, 540); ctx.line_to(px, py); ctx.line_to(px + 60, 540); preencher(ctx, cor('raiox_linha', .18), lw=9, stroke=L)
        ex, ey = px - 300 * math.cos(a), py + 300 * math.sin(a); bx, by = px + 230 * math.cos(a), py - 230 * math.sin(a)
        ctx.rectangle(-60, 1090, W + 120, 40); preencher(ctx, cor('cinza', .5), lw=8, stroke=L)
        r = 1090 - (py + 300 * math.sin(.2)); ctx.new_path(); ctx.arc(ex, ey, r, 0, 2 * math.pi); preencher(ctx, cor('ciano', .16), lw=12, stroke=L); ctx.new_path(); ctx.arc(ex, ey, r * .55, 0, 2 * math.pi); preencher(ctx, None, lw=7, stroke=L)
        ctx.move_to(ex, ey); ctx.line_to(bx, by); preencher(ctx, None, lw=40); ctx.move_to(ex, ey); ctx.line_to(bx, by); preencher(ctx, None, lw=26, stroke=cor('amarelo'))
        for x, y, rr in ((px, py, 24), (ex, ey, 34)):
            ctx.new_path(); ctx.arc(x, y, rr, 0, 2 * math.pi); preencher(ctx, 'branco', lw=9)
        hb = by - 18 - 540; w = 150 + 60 * e; ret_arredondado(ctx, bx - w / 2, 544, w, hb, 46); preencher(ctx, cor('laranja', .9), lw=9); texto(ctx, 'AR', bx, 544 + hb / 2, 40 + 34 * e, 'branco', contorno=12)
        if e > .1:
            seta(ctx, ex - r - 50, 960, ex - r - 50, 960 - 190 * e, 'verde', lw=24)
        texto(ctx, 'esquema, sem escala', CX, 1190, 46, 'branco', contorno=10)
    elif m == 'planta':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t); _planta(ctx, t, v)
    elif m == 'carrega':
        _pista(ctx, Y, t, 0, sol=not v.get('rotulo')); q = ease_in_out(clamp((t - .1) / max(1.2, dur * .42))) if not v.get('_cheio') else 1
        q = 0 if v.get('_vazio') else q
        s = v.get('_sobe', 1) if not v.get('_desce') else 1 - ease_in_out(clamp((t - v.get('_espera', .3)) / .9)); _caminhao(ctx, CX + 10, Y, t, s, q, 0)
        if v.get('_desce') and .02 < s < .98:
            x = CX + 10 + AUX; seta(ctx, x - 100, 850, x - 100, 850 + 130 * (1 - s) + 40, 'verde', lw=22)
        ini = v.get('_peso_em', 0)
        if v.get('rotulo'):      # o peso sai do próprio chassi e desce pela roda que ficou no chão
            x = CX + 10 + MOTRIZ; texto(ctx, v['rotulo'], CX, 440, 84, 'branco', contorno=16, largura_max=920); texto(ctx, v['peso'], x, 640, 150 * pop(t - .2, .35), 'amarelo', contorno=20); f = ease_out_cubic((t - .2) / .7)
            seta(ctx, x, Y - 118, x, Y - 50 + 130 * f + 7 * math.sin(t * 6), 'vermelho', lw=34)
        elif v.get('peso') and t > ini:
            p = 8 * math.sin(t * 6); x = CX + 10 + (MOTRIZ + AUX) / 2; fim = 680; seta(ctx, x, fim - 190 + p, x, fim + p, 'vermelho', lw=30); texto(ctx, v['peso'], x + 40, fim - 275, 120 * pop(t - ini, .35), 'amarelo', contorno=18)
    elif m == 'pedagio':
        _pista(ctx, Y, t * .4, sol=False); z = .8; ctx.rectangle(-60, 380, W + 120, 120); preencher(ctx, '#3A6BFF', lw=10); texto(ctx, 'PEDÁGIO', CX, 440, 84, 'branco', contorno=14)
        for x in (70, 1010):
            ctx.rectangle(x - 26, 500, 52, Y - 500); preencher(ctx, 'cinza', lw=9)
        ctx.save(); x = CX - 260 * (1 - k); ctx.translate(x, Y); ctx.scale(z, z); _caminhao(ctx, 0, 0, t, 1, 0); ctx.restore()
        a = pop(t - .5, .4) if t > .5 else .001; xx = x + AUX * z; ctx.save(); ctx.translate(xx + 30, 640); ctx.scale(a, a); ret_arredondado(ctx, -190, -62, 380, 124, 26); preencher(ctx, 'verde', lw=10); texto(ctx, 'NÃO PAGA', 0, 0, 62, 'branco', contorno=12); ctx.restore()
        if t > .7:
            seta(ctx, xx, 716, xx, 850, 'verde', lw=20)
    elif m == 'asfalto':
        raiox_fundo(ctx, W, H, t); y = 860; _camadas(ctx, y); f = v.get('_forca', 1) if not v.get('_dobra') else 1 + ease_in_out(clamp((t - .3) / .9)); p = 6 * math.sin(t * 8)
        for i in range(4, 0, -1):      # a pressão se espalha no pavimento
            r = (55 + 62 * i) * (f ** .5) * (.55 + .45 * k); ctx.save(); ctx.rectangle(-60, y, W + 120, 900); ctx.clip(); ctx.translate(CX, y); ctx.scale(1.05, 1); ctx.new_path(); ctx.arc(0, 0, r, 0, 2 * math.pi); preencher(ctx, cor('vermelho' if f > 1 else 'amarelo', .2 + .05 * math.sin(t * 5 + i)), lw=0); ctx.restore()
        for dx in (-78, 78):
            ret_arredondado(ctx, CX + dx - 66, y - 262, 132, 262, 34); preencher(ctx, '#2B2A3A', lw=9, stroke=cor('raiox_linha'))
        L = 100 * f; seta(ctx, CX, y - 285 - L + p, CX, y - 285 + p, 'vermelho' if f > 1 else 'amarelo', lw=24 + 10 * (f - 1))
        texto(ctx, 'esquema, sem escala', CX, 1165, 46, 'branco', contorno=10)
        if f > 1 and not v.get('_dobra'):
            for sx in (-1, 1):
                ctx.move_to(CX + sx * 40, y + 4)
                for j in range(1, 6):
                    ctx.line_to(CX + sx * (40 + j * 34 * k), y + 4 + j * 26 * k + (16 if j % 2 else -14))
                preencher(ctx, None, lw=9, stroke=cor('branco'))
    elif m == 'estrago':      # cada quadradinho é o estrago de uma passada de um eixo com a carga dividida
        fundo(ctx, W, H, 'noite1', 'roxo', t=t); a, lado, d = v.get('n', 1), 118, 132
        texto(ctx, v.get('lado_a', 'DIVIDINDO'), 220, 470, 58, 'verde', contorno=12, largura_max=350); texto(ctx, v.get('lado_b', 'EIXO SOZINHO'), 720, 470, 58, 'vermelho', contorno=12, largura_max=520)
        for i in range(a):
            ctx.rectangle(220 - lado / 2, 1066 - lado - i * d, lado, lado); preencher(ctx, 'verde', lw=9)
        for i in range(16):
            q = clamp((t - .15 - i * .055) / .2) if not v.get('_todos') else 1
            if q > 0:
                s = max(.001, pop(q * .3, .3)); x, y = 522 + (i % 4) * d, 1066 - lado / 2 - (i // 4) * d; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rectangle(-lado / 2, -lado / 2, lado, lado); preencher(ctx, 'vermelho', lw=9)
                ctx.move_to(-30, -lado / 2 + 8); ctx.line_to(8, -12); ctx.line_to(-14, 14); ctx.line_to(24, lado / 2 - 8); preencher(ctx, None, lw=7); ctx.restore()
        ctx.move_to(60, 1078); ctx.line_to(1020, 1078); preencher(ctx, None, lw=9, stroke=cor('branco'))
        texto(ctx, 'cada quadrado = mesmo estrago', CX, 1140, 48, 'branco', contorno=10)
    _tela(ctx, v, t, y=270)
