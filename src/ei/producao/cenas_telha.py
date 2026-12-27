"""Telha ondulada. Modos: telha, duas, papel, balanca, dobra, copinho, flexao, secao, chapa, conta, enrola, apoios, papelao, conteiner, amassa. Sem escala, menos a chapa de 0,5 mm e a onda de 40 mm (12 px por mm)."""
import math

from . import W, H
from .desenho import CONTORNO, clamp, copo, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, set_cor, seta, texto

CX = W / 2


def _perfil(forma, a, n):
    """Altura da onda (-1 a 1) na fração a da largura, com n ondas."""
    p = (a * n) % 1
    if forma == 'onda':
        return math.sin(2 * math.pi * p)
    z = 4 * p - 1 if p < .5 else 3 - 4 * p
    return z if forma == 'zigue' else clamp(z * 2.1, -1, 1)      # zigue-zague ou trapézio


def _traco(ctx, pts, lw, c=CONTORNO):
    ctx.move_to(*pts[0])
    for x in pts[1:]:
        ctx.line_to(*x)
    preencher(ctx, None, lw=lw, stroke=c)


def _malha(ctx, O, U, V, forma='zigue', amp=0.0, n=8, c='branco', barriga=0.0, prof=None, passos=None, dobras=True, lw=8):
    """Folha: U = lado das ondas, V = lado ao longo das ondas. barriga = quanto o meio desce; prof(a) troca a posição do ponto (para enrolar)."""
    N = passos or n * (24 if forma == 'onda' else 20); M = 14 if barriga else 1; base = cor(c)

    def P(a, b):
        x, y = prof(a) if prof else (O[0] + U[0] * a, O[1] + U[1] * a - amp * _perfil(forma, a, n)); return x + V[0] * b, y + V[1] * b + barriga * 4 * b * (1 - b)
    linhas = [[P(i / N, b) for i in range(N + 1)] for b in (0, 1)] + [[P(a, j / M) for j in range(M + 1)] for a in (0, 1)]
    if prof:      # enrolada: borda de trás e pontas ficam por baixo
        for l in linhas[1:]:
            _traco(ctx, l, lw)
    for i in sorted(range(N), key=(lambda i: -abs(i + .5 - N / 2)) if prof else None):
        a, b = i / N, (i + 1) / N; p, q = P(a, 0), P(b, 0); ang = math.atan2(q[1] - p[1], abs(q[0] - p[0]) + 1e-6); k = clamp(.93 - .27 * ang / 1.0, .62, 1.0)
        for j in range(M):
            c0, c1 = j / M, (j + 1) / M; ctx.move_to(*P(a, c0)); ctx.line_to(*P(b, c0)); ctx.line_to(*P(b, c1)); ctx.line_to(*P(a, c1)); ctx.close_path(); set_cor(ctx, tuple(x * k for x in base)); ctx.fill_preserve(); ctx.set_line_width(2); ctx.stroke()
    if prof:
        linhas = linhas[:1]
    if dobras and amp > 4:
        linhas += [[P((i + (0 if forma == 'zigue' else .25)) / (2 * n), j / M) for j in range(M + 1)] for i in range(1, 2 * n)]
    for i, l in enumerate(linhas):
        _traco(ctx, l, lw if i < 4 else lw * .45, CONTORNO if i < 4 else (.08, .07, .16, .55))


def _linha(ctx, forma, x0, x1, y, amp, n, esp, c, cont=True):
    for w, k in ((esp + 14, CONTORNO), (esp, cor(c))) if cont else ((esp, cor(c)),):
        for i in range(n * 24 + 1):
            a = i / (n * 24); (ctx.line_to if i else ctx.move_to)(x0 + (x1 - x0) * a, y - amp * _perfil(forma, a, n))
        preencher(ctx, None, lw=w, stroke=k)


def _cota(ctx, x0, y0, x1, y1, c, lw=16):
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 60:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for w, k in ((lw + 8, CONTORNO), (lw, cor(c))):
        ctx.move_to(x0 + ux * lw * 1.6, y0 + uy * lw * 1.6); ctx.line_to(x1 - ux * lw * 1.6, y1 - uy * lw * 1.6); preencher(ctx, None, lw=w, stroke=k)
    for x, y, v in ((x0, y0, 1), (x1, y1, -1)):
        bx, by = x + v * ux * lw * 2.4, y + v * uy * lw * 2.4; ctx.move_to(x, y); ctx.line_to(bx - uy * lw * 1.4, by + ux * lw * 1.4); ctx.line_to(bx + uy * lw * 1.4, by - ux * lw * 1.4); ctx.close_path(); preencher(ctx, c, lw=6)


def _copos(ctx, y=1080):
    ctx.rectangle(0, 1180, W, H); preencher(ctx, '#8A5A34', lw=10)
    for x in (190, 850):
        copo(ctx, x + 40, y - 45, 210, nivel=0); copo(ctx, x, y, 230, nivel=0)


def telha(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'telha'); k = ease_out_cubic(t / .6)
    if m in ('flexao', 'secao', 'conta', 'chapa'):
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, *(('#2A7FD6', '#A9E1FF') if m in ('telha', 'apoios', 'conteiner', 'amassa') else ('noite1', 'roxo')), t=t, bolinhas=m not in ('telha', 'apoios', 'conteiner', 'amassa'))
    if m == 'telha':      # a chapa lisa vira telha
        e = ease_in_out(clamp((t - .1) / .9)); g = 14 * math.sin(t * 2.2)
        _malha(ctx, (90, 1040 + g), (720 + 40 * (1 - e), 0), (150, -520), 'onda', 62 * e, 6, '#E8683F', lw=11)
    elif m == 'duas':      # mesmo peso, mesmo vão: a lisa cede, a dobrada quase não
        e = ease_out_cubic((t - .15) / .6)
        for y, liso in ((640, True), (1010, False)):
            for x in (130, 800):
                ctx.rectangle(x, y, 150, 150); preencher(ctx, '#7B86A8', lw=10)
            b = (110 * e + 6 * math.sin(t * 5)) if liso else 3 * e; _malha(ctx, (150, y), (34 if liso else 88, -90), (740 if liso else 690, 0), 'zigue', 0 if liso else 24, 1 if liso else 5, 'cinza', barriga=b, passos=2 if liso else None, lw=9)
            yb = y - 48 + b - (0 if liso else 22); ret_arredondado(ctx, CX - 60, yb - 105, 130, 110, 16); preencher(ctx, 'vermelho', lw=10); ctx.arc(CX + 5, yb - 118, 26, math.pi, 2 * math.pi); preencher(ctx, None, lw=16)
    elif m == 'papel':
        cai = v.get('cai'); q = clamp((t - .35) / .75) if cai else 0; _copos(ctx)
        _malha(ctx, (150, 965), (34, -90), (740, 0), 'zigue', 0, 1, '#FFF0A8', barriga=(40 + 150 * min(q * 1.6, 1)) if cai else 28 + 10 * math.sin(t * 3), passos=2, lw=9) if q < .62 or not cai else _malha(ctx, (270, 1150), (30, -60), (460, 0), 'zigue', 0, 1, '#FFF0A8', barriga=-22, passos=2, lw=9)
        if not cai:
            texto(ctx, 'uma folha só', CX, 620, 66, 'branco', contorno=14)
    elif m == 'dobra':
        e = ease_in_out(clamp((t - .2) / 1.3)); L = 760 * (1 - .22 * e); _malha(ctx, (CX - L / 2 - 50, 1000), (L, 0), (100, -430), 'zigue', 40 * e, 6, '#FFF0A8', lw=9)
        for d in (-1, 1):
            x = CX + d * (L / 2 + 70); seta(ctx, x + d * 130, 790, x + d * 20, 790, 'ciano', lw=22)
    elif m == 'copinho':
        _copos(ctx); d = 10 * math.exp(-3 * max(t - .75, 0)) * abs(math.sin(t * 16)) if t > .75 else 0; _malha(ctx, (150, 985), (92, -98), (690, 0), 'zigue', 28, 5, '#FFF0A8', barriga=d, lw=8)
        yc = 800 - 500 * (1 - ease_in_out(clamp((t - .25) / .5))) + d; copo(ctx, CX + 10, yc, 210, nivel=.75, c_liq='laranja')
    elif m == 'balanca':
        g = .07 * math.exp(-1.6 * t) * math.cos(t * 7); ctx.move_to(CX, 560); ctx.line_to(CX, 1110); preencher(ctx, None, lw=36); ctx.move_to(CX, 560); ctx.line_to(CX, 1110); preencher(ctx, None, lw=22, stroke=cor('cinza')); ret_arredondado(ctx, CX - 170, 1100, 340, 60, 20); preencher(ctx, 'cinza', lw=10)
        ctx.save(); ctx.translate(CX, 560); ctx.rotate(g); ret_arredondado(ctx, -330, -18, 660, 36, 16); preencher(ctx, 'amarelo', lw=10); ctx.restore(); ctx.arc(CX, 560, 30, 0, 2 * math.pi); preencher(ctx, 'laranja', lw=9)
        for d in (-1, 1):
            x, y = CX + d * 300 * math.cos(g), 560 + d * 300 * math.sin(g)
            for q in (-1, 1):
                ctx.move_to(x, y); ctx.line_to(x + q * 180, y + 330); preencher(ctx, None, lw=8)
            _malha(ctx, (x - 160, y + (318 if d < 0 else 304)), (270 if d < 0 else 230, 0), (50, -110), 'zigue', 0 if d < 0 else 18, 5, '#FFF0A8', lw=7); ret_arredondado(ctx, x - 200, y + 325, 400, 34, 16); preencher(ctx, 'ciano', lw=9)
    elif m == 'flexao':      # viga grossa entortando: rosa = espremido, ciano = esticado
        f = 90 * ease_out_cubic((t - .15) / .9) + 5 * math.sin(t * 4); h = 230; X0, X1 = 130, 950

        def Y(x, z):
            return 780 + z + f * (1 - ((x - CX) / 410) ** 2)
        for i in range(12):
            z0, z1 = -h / 2 + h * i / 12, -h / 2 + h * (i + 1) / 12; r = (i + .5) / 6 - 1; base = cor('rosa' if r < 0 else 'ciano'); a = abs(r) ** 1.2; cc = tuple(.16 + (b - .16) * a for b in base)
            for j in range(33):
                x = X0 + (X1 - X0) * j / 32; (ctx.line_to if j else ctx.move_to)(x, Y(x, z0))
            for j in range(32, -1, -1):
                x = X0 + (X1 - X0) * j / 32; ctx.line_to(x, Y(x, z1))
            ctx.close_path(); set_cor(ctx, cc); ctx.fill_preserve(); ctx.set_line_width(2); ctx.stroke()
        for z in (-h / 2, h / 2):
            for j in range(33):
                x = X0 + (X1 - X0) * j / 32; (ctx.line_to if j else ctx.move_to)(x, Y(x, z))
            preencher(ctx, None, lw=10, stroke=cor('raiox_linha'))
        for x in (X0, X1):
            ctx.move_to(x, Y(x, -h / 2)); ctx.line_to(x, Y(x, h / 2)); preencher(ctx, None, lw=10, stroke=cor('raiox_linha'))
        if v.get('meio'):
            for j in range(16):
                x = X0 + 30 + (X1 - X0 - 60) * j / 16; ctx.move_to(x, Y(x, 0)); ctx.line_to(x + 26, Y(x + 26, 0)); preencher(ctx, None, lw=9, stroke=cor('branco'))
            texto(ctx, 'meio: quase nada', CX, 1130, 76, 'branco', contorno=16)
        else:
            q = 16 * math.sin(t * 6)
            for d in (-1, 1):
                seta(ctx, CX + d * (270 + q), Y(CX + d * 270, -80), CX + d * (90 + q), Y(CX + d * 90, -80), 'branco', lw=18); seta(ctx, CX + d * (90 + q), Y(CX + d * 90, 78), CX + d * (270 + q), Y(CX + d * 270, 78), 'branco', lw=18)
            texto(ctx, 'ESPREME', CX, 590, 84, 'rosa', contorno=16); texto(ctx, 'ESTICA', CX, 1110, 84, 'ciano', contorno=16)
        seta(ctx, CX, 420, CX, 530, 'amarelo', lw=26)
    elif m == 'secao':      # corte: chapa lisa e chapa dobrada, com a linha do meio
        e = ease_in_out(clamp((t - .5) / .9))
        for y in (560, 900):
            for i in range(20):
                ctx.move_to(70 + i * 48, y); ctx.line_to(94 + i * 48, y); preencher(ctx, None, lw=6, stroke=(1, 1, 1, .6))
        _linha(ctx, 'zigue', 110, 970, 560, 0, 6, 20, 'cinza'); _linha(ctx, 'zigue', 110 + 90 * e, 970 - 90 * e, 900, 120 * e, 6, 20, 'laranja')
        texto(ctx, 'LISA: colada no meio', CX, 460, 64, 'branco', contorno=14); texto(ctx, 'DOBRADA: longe do meio', CX, 1120, 64, 'laranja', contorno=14)
    elif m == 'chapa':      # 12 px por mm: 0,5 mm = 6 px e 40 mm = 480 px
        if v.get('onda'):
            _linha(ctx, 'zigue', 250, 1050, 740, 240 * k, 2, 6, 'laranja')
            for y in (500, 980):
                ctx.move_to(130, y); ctx.line_to(1040, y); preencher(ctx, None, lw=4, stroke=(1, 1, 1, .55))
            _cota(ctx, 160, 740 - 240 * k, 160, 740 + 240 * k, 'ciano', 18); texto(ctx, v['onda'], 300, 1090, 110, 'ciano', contorno=18)
            if v.get('vezes') and t > .8:
                texto(ctx, v['vezes'], 770, 1090, 110 * min(pop(t - .8, .35), 1.1), 'amarelo', contorno=18)
        else:
            _linha(ctx, 'zigue', -40, 1120, 740, 0, 2, 6, 'laranja'); r = 230; ctx.save(); ctx.translate(CX, 740); z = max(.001, pop(t - .2, .4)) if t > .2 else .001; ctx.scale(z, z); ctx.arc(0, 0, r, 0, 2 * math.pi); preencher(ctx, '#0B2B45', lw=0); ctx.save(); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.clip()
            ctx.rectangle(-300, -45, 600, 90); preencher(ctx, 'laranja', lw=10); ctx.restore(); ctx.new_path(); ctx.arc(0, 0, r, 0, 2 * math.pi); preencher(ctx, None, lw=22, stroke=cor('raiox_linha')); ctx.rotate(.8); ctx.rectangle(r + 6, -24, 190, 48); preencher(ctx, 'cinza', lw=10); ctx.rotate(-.8)
            _cota(ctx, -110, -45, -110, 45, 'ciano', 9); texto(ctx, v['esp'], 10, -115, 70, 'ciano', contorno=14); ctx.restore(); texto(ctx, 'vista de lado, na lupa', CX, 1140, 60, 'branco', contorno=14)
    elif m == 'conta':
        texto(ctx, v['a'], CX, 620, 190 * min(pop(t, .35), 1.1), 'ciano', contorno=26, largura_max=900)
        if t > .7:
            texto(ctx, '= ' + v['b'], CX, 850, 190 * min(pop(t - .7, .35), 1.1), 'amarelo', contorno=26, largura_max=900); texto(ctx, 'vezes mais rígida', CX, 1000, 88, 'branco', contorno=16)
        texto(ctx, 'altura ÷ espessura, ao quadrado', CX, 460, 54, 'branco', contorno=12)
        _linha(ctx, 'zigue', 200, 880, 1130, 34 * k, 8, 12, 'laranja')
    elif m == 'enrola':
        e = .03 + .6 * ease_in_out(clamp((t - .2) / 1.3)) + .012 * math.sin(t * 3); L = 820; R = L / (e * 2 * math.pi)

        def prof(a):      # o lado das ondas vira um arco cada vez mais fechado
            th = (a - .5) * L / R; q = R + 20 * _perfil('onda', a, 12); return CX - 60 + q * math.sin(th), 800 + R - q * math.cos(th)
        _malha(ctx, (0, 0), (0, 0), (120, -300), 'onda', 20, 12, '#E8683F', prof=prof, dobras=False, lw=9)
    elif m == 'apoios':
        for x in (110, 700):
            ctx.move_to(x + 90, 880); ctx.line_to(x + 260, 660); ctx.line_to(x + 260, 860); ctx.line_to(x + 90, 1080); ctx.close_path(); preencher(ctx, '#6E4322', lw=9); ctx.rectangle(x, 880, 90, 200); preencher(ctx, '#9A6233', lw=10)
        _malha(ctx, (70, 860), (190, -245), (760, 0), 'onda', 26, 5, '#E8683F', lw=9); seta(ctx, 230, 985, 230 + 180 + 260 * k, 985, 'amarelo', lw=28)
        texto(ctx, 'apoio', 155, 1140, 58, 'branco', contorno=12); texto(ctx, 'apoio', 745, 1140, 58, 'branco', contorno=12)
    elif m == 'papelao':
        c1 = '#C99A5B'; z = pop(t, .45); ctx.save(); ctx.translate(CX, 780); ctx.scale(z, z); ctx.rectangle(-420, -190, 840, 380); preencher(ctx, '#5B3A1E', lw=0); _linha(ctx, 'onda', -420, 420, 0, 128, 5, 30, '#E0B878'); ctx.restore()
        for y in (780 - 165, 780 + 165):
            ctx.rectangle(CX - 440 * z, y - 24, 880 * z, 48); preencher(ctx, c1, lw=10)
        texto(ctx, 'caixa de papelão, de pertinho', CX, 1090, 60, 'branco', contorno=14)
    elif m == 'conteiner':
        ctx.rectangle(0, 1130, W, H); preencher(ctx, '#6B7086', lw=10); d = 60 * (1 - k); ctx.save(); ctx.translate(d, 0)
        _malha(ctx, (90, 1090), (690, 0), (0, -470), 'trapezio', 16, 11, '#2FA38C', lw=10); ctx.move_to(780, 1090); ctx.line_to(985, 1000); ctx.line_to(985, 560); ctx.line_to(780, 620); ctx.close_path(); preencher(ctx, '#23806E', lw=10)
        ctx.move_to(90, 620); ctx.line_to(300, 560); ctx.line_to(985, 560); ctx.line_to(780, 620); ctx.close_path(); preencher(ctx, '#46C2A9', lw=10); ctx.move_to(882, 1045); ctx.line_to(882, 590); preencher(ctx, None, lw=8)
        for x, a, b in ((835, 1060, 612), (930, 1018, 585)):
            ctx.move_to(x, a); ctx.line_to(x, b); preencher(ctx, None, lw=9, stroke=cor('cinza'))
        for y, h in ((600, 38), (1072, 38)):
            ctx.rectangle(80, y, 710, h); preencher(ctx, '#1F7565', lw=9)
        ctx.restore(); g = (t * 420) % 1100 - 100; ctx.save(); ctx.rectangle(95 + d, 640, 685, 430); ctx.clip(); ctx.move_to(g, 640); ctx.line_to(g + 90, 640); ctx.line_to(g + 10, 1072); ctx.line_to(g - 80, 1072); ctx.close_path(); set_cor(ctx, (1, 1, 1, .22)); ctx.fill(); ctx.restore()
    elif m == 'amassa':      # crista amassada, só o objeto
        q = ease_out_cubic((t - .5) / .4); N = 120

        def z(a):
            p = _perfil('trapezio', a, 3); return p - (1.15 * q * math.exp(-((a - .5) / .06) ** 2) if p > 0 else 0)
        for w, c in ((40, CONTORNO), (26, cor('#E8683F'))):
            for i in range(N + 1):
                a = i / N; (ctx.line_to if i else ctx.move_to)(60 + 960 * a, 860 - 120 * z(a))
            preencher(ctx, None, lw=w, stroke=c)
        yp = 720 + 130 * q; seta(ctx, CX, yp - 200, CX, yp - 6, 'vermelho', lw=34); texto(ctx, 'chapa fina amassa', CX, 1110, 72, 'branco', contorno=16)
    _tela(ctx, v, t, y=290)
