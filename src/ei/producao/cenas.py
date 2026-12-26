"""Biblioteca de cenas. Cada cena desenha o quadro inteiro: f(ctx, t, dur, v).

t = segundos desde o início da cena; dur = duração da cena; v = dict "visual" do roteiro.
Área útil: y de 220 a 1180. A legenda fica em ~1340 e a interface do Shorts cobre o rodapé.
"""
import math
import random

from . import W, H
from .desenho import (CONTORNO, boneco, caixa_agua, chama, copo, cor, cubo_iso, ease_in_out, ease_out_back, ease_out_cubic,
                      fundo, nuvem, pop, predio, preencher, raiox_fundo, ret_arredondado, set_cor, seta, terra,
                      texto, vaca, clamp)

CX = W / 2


def _tela(ctx, v, t, y=300, tam=104, c='amarelo'):
    if v.get('rodape'):
        texto(ctx, v['rodape'], CX, 1262, 44, 'branco', contorno=10)
    s = (v.get('tela') or '').strip()
    if not s:
        return
    k = pop(t, .4)
    ctx.save(); ctx.translate(CX, y); ctx.scale(k, k); ctx.translate(-CX, -y)
    linhas = _quebra(ctx, s, tam, 900)
    for i, l in enumerate(linhas):
        texto(ctx, l, CX, y + (i - (len(linhas) - 1) / 2) * tam * 1.05, tam, c, contorno=18, largura_max=W - 100)
    ctx.restore()


def _quebra(ctx, s, tam, larg):
    from .desenho import largura_texto
    palavras, linhas, atual = s.split(), [], ''
    for p in palavras:
        cand = (atual + ' ' + p).strip()
        if atual and largura_texto(ctx, cand, tam) > larg:
            linhas.append(atual); atual = p
        else:
            atual = cand
    if atual:
        linhas.append(atual)
    return linhas


def _num(n):
    return f'{int(round(n)):,}'.replace(',', '.')


def gancho_terra(ctx, t, dur, v):
    fundo(ctx, W, H, t=t)
    r = 300 * (0.6 + 0.4 * ease_out_back(t / .6))
    terra(ctx, CX, 800, r, rot=t * .25)
    if not v.get('final'):
        k = clamp((t - .35) / .5)
        if k > 0:
            for i, (dx, dy, rr) in enumerate([(230, -230, 120), (-260, -150, 90), (250, 160, 100), (-220, 230, 110), (0, -330, 85)]):
                kk = ease_out_back(clamp(k * 1.6 - i * .15))
                if kk > 0:
                    nuvem(ctx, CX + dx * (1 + .2 * kk), 800 + dy * (1 + .2 * kk), rr * kk, 'verde', t, seed=i + 2, alfa=.9)
    else:
        for i in range(6):
            a = t * .9 + i * math.pi / 3
            vaca(ctx, CX + math.cos(a) * 380, 800 + math.sin(a) * 380 + 40, 110, t + i)
    _tela(ctx, v, t, y=270, tam=86)


def cena_boneco(ctx, t, dur, v):
    fundo(ctx, W, H, *v.get('fundo', ('noite1', 'roxo')), t=t)
    k = pop(t, .35)
    ctx.save(); ctx.translate(CX, 1180); ctx.scale(k, k); ctx.translate(-CX, -1180)
    boneco(ctx, CX, 1180, 820, v.get('expressao', 'feliz'), v.get('acao'), t, cor_corpo=v.get('cor', 'ciano'), epi=bool(v.get('epi')))
    ctx.restore()
    if v.get('acao') == 'tapa_nariz':
        for i in range(3):
            tt = (t * .8 + i / 3) % 1
            nuvem(ctx, CX - 260 + i * 60, 900 - tt * 380, 50 + 30 * tt, 'verde', t, seed=i, alfa=1 - tt)
    _tela(ctx, v, t, y=300)


def contador(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'azul', t=t)
    k = ease_out_cubic(t / max(.6, dur * .7))
    val = v['valor'] * k
    s = _num(val) + v.get('sufixo', '')
    texto(ctx, s, CX, 560, 150, 'amarelo', contorno=20, largura_max=W - 90)
    texto(ctx, v.get('rotulo', ''), CX, 720, 72, 'branco', contorno=14, largura_max=W - 120)
    if v.get('icone') == 'multidao':
        n = 9
        for i in range(n):
            if t > i * .08:
                boneco(ctx, 120 + i * (W - 240) / (n - 1), 1150, 230, 'feliz', None, t + i, cor_corpo=['ciano', 'rosa', 'laranja', 'verde'][i % 4])
    elif v.get('icone') == 'nuvem':
        kk = pop(t, .5)
        nuvem(ctx, CX, 1000, 230 * kk, 'verde', t, seed=4)


def copinho(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'roxo', t=t)
    nivel = .95 * ease_out_cubic(t / max(.8, dur * .6))
    k = pop(t, .35)
    copo(ctx, CX, 820, 560 * k, nivel=nivel)
    texto(ctx, f"{v.get('ml', 50)} mL", CX, 300, 150, 'verde', contorno=20)
    if t > .5:
        for i in range(3):
            tt = (t * .7 + i / 3) % 1
            nuvem(ctx, CX + (i - 1) * 90, 520 - tt * 200, 35 + 20 * tt, 'verde', t, seed=i + 9, alfa=1 - tt)


def multidao(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'azul', t=t)
    rnd = random.Random(5); cols, rows = 6, 5
    for r in range(rows):
        for c in range(cols):
            x = 110 + c * (W - 220) / (cols - 1) + (35 if r % 2 else 0)
            y = 520 + r * 168
            atraso = rnd.uniform(.2, .9)
            boneco(ctx, x, y, 170, 'surpreso' if t > atraso else 'feliz', None, t + r + c,
                   cor_corpo=['ciano', 'rosa', 'laranja', 'verde', 'amarelo'][(r + c) % 5])
            if v.get('puns') and t > atraso:
                tt = clamp((t - atraso) / .8)
                nuvem(ctx, x - 45, y - 30 - 50 * tt, 26 + 30 * tt, 'verde', t, seed=r * 7 + c, alfa=1 - .6 * tt, lw=5)
    texto(ctx, '× 8 BILHÕES', CX, 250, 110, 'amarelo', contorno=18)


def cubo_predio(ctx, t, dur, v):
    """Cubo de gás em escala real ao lado de um prédio (3 m por andar)."""
    fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False)
    chao = 1180
    ctx.rectangle(0, chao, W, H - chao); preencher(ctx, '#3A9A4A', lw=0)
    ctx.move_to(0, chao); ctx.line_to(W, chao); preencher(ctx, None, lw=8)
    lado_m = v.get('lado_m', 74)
    px_m = (300 if v.get('andares') else 400) / lado_m   # aresta vertical do cubo em px
    k = ease_out_back(t / .7)
    ev = lado_m * px_m * k
    largura = ev / .58
    xc = CX - (150 if v.get('andares') else 40)
    cubo_iso(ctx, xc, chao, largura, 'verde')
    if k > .9:
        xm = max(70, xc - largura * .5 - 45); y0 = chao - .29 * largura; y1 = y0 - ev
        seta(ctx, xm, y0, xm, y1, 'amarelo', lw=10); seta(ctx, xm, y1, xm, y0, 'amarelo', lw=10)
        texto(ctx, f"{lado_m} m", max(172, xm + 40), y1 - 70, 90, 'amarelo', contorno=16)
    if v.get('andares'):
        kk = ease_out_back(clamp((t - .2) / .6))
        h_pred = v['andares'] * 3.0 * px_m * kk
        predio(ctx, CX + 310, chao, 170, h_pred, v['andares'])
        if kk > .9:
            texto(ctx, f"{v['andares']} andares", CX + 310, chao - h_pred - 50, 58, 'branco', contorno=12)


def raiox_barriga(ctx, t, dur, v):
    raiox_fundo(ctx, W, H, t)
    k = pop(t, .35)
    ctx.save(); ctx.translate(CX, 1180); ctx.scale(k, k); ctx.translate(-CX, -1180)
    boneco(ctx, CX, 1180, 860, 'surpreso', None, t, cor_corpo='#0B4F6C')
    ctx.restore()
    # véu de raio-x sobre o personagem + barriga brilhando
    set_cor(ctx, (0.02, .12, .2, .3)); ctx.rectangle(0, 0, W, H); ctx.fill()
    by = 1180 - .44 * 860
    g_r = 150 + 10 * math.sin(t * 6)
    ctx.arc(CX, by, g_r, 0, 2 * math.pi); preencher(ctx, cor('raiox_linha', .18), lw=8, stroke=cor('raiox_linha'))
    rnd = random.Random(2)
    for i in range(14):
        ang = rnd.uniform(0, 6.28) + t * rnd.uniform(.5, 1.5); rr = rnd.uniform(20, 110)
        ctx.arc(CX + math.cos(ang) * rr, by + math.sin(ang) * rr * .8, rnd.uniform(10, 24), 0, 2 * math.pi)
        preencher(ctx, cor(['verde', 'ciano', 'amarelo', 'rosa'][i % 4], .8), lw=4)
    texto(ctx, 'RAIO-X', CX, 300, 130, 'raiox_linha', contorno=16)


def raiox_bolhas(ctx, t, dur, v):
    raiox_fundo(ctx, W, H, t)
    gases = v.get('gases', [])
    cores = ['ciano', 'laranja', 'branco', 'verde']
    pos = [(300, 520), (780, 560), (320, 960), (760, 1000)]
    passo = max(.4, dur * .8 / max(1, len(gases)))
    for i, g in enumerate(gases):
        ti = t - i * passo
        if ti < 0:
            continue
        k = ease_out_back(ti / .45)
        x, y = pos[i % 4]; y += math.sin(t * 2 + i) * 18
        ctx.arc(x, y, 175 * k, 0, 2 * math.pi); preencher(ctx, cor(cores[i % 4], .85), lw=10)
        ctx.arc(x - 60 * k, y - 60 * k, 30 * k, 0, 2 * math.pi); set_cor(ctx, (1, 1, 1, .5)); ctx.fill()
        texto(ctx, g, x, y, 110 * k, 'branco' if i != 2 else '#0B2540', contorno=14 * k if k > .2 else 0)


def cena_chama(ctx, t, dur, v):
    fundo(ctx, W, H, '#2A0E2E', '#5A1A2E', t=t)
    nuvem(ctx, CX - 120, 760, 170, 'verde', t, seed=3)
    k = ease_out_back(clamp((t - .4) / .5))
    if k > 0:
        chama(ctx, CX + 120, 1000, 520 * k, t)
    boneco(ctx, CX + 360, 1180, 330, 'surpreso', None, t)


def terra_atmosfera(ctx, t, dur, v):
    zoom = v.get('zoom', 'sai')
    if zoom == 'raiox':
        raiox_fundo(ctx, W, H, t)
        r = 330
        for i in range(6):
            ctx.arc(CX, 800, r + 30 + i * 14 + 6 * math.sin(t * 3 + i), 0, 2 * math.pi)
            preencher(ctx, None, lw=4, stroke=cor('raiox_linha', .5 - i * .07))
        terra(ctx, CX, 800, r, rot=t * .2)
        _tela(ctx, v, t, y=300, tam=74, c='raiox_linha')
        return
    fundo(ctx, W, H, t=t)
    k = ease_in_out(t / max(.8, dur * .8))
    r = 30 + 330 * k
    terra(ctx, CX, 800, r, rot=t * .2)
    lado = 600 * (1 - k) + 4 * k
    if lado > 6:
        cubo_iso(ctx, CX, 800 + lado * .5, lado / 1.16, 'verde', alfa=.9)
    else:
        ctx.arc(CX + r * .3, 800 - r * .2, 4, 0, 2 * math.pi); set_cor(ctx, 'verde'); ctx.fill()


def cubo_some(ctx, t, dur, v):
    fundo(ctx, W, H, t=t)
    terra(ctx, CX, 800, 360, rot=t * .2)
    px, py = CX + 120, 700
    ctx.arc(px, py, 3, 0, 2 * math.pi); set_cor(ctx, 'verde'); ctx.fill()
    a = t * 2.2
    lx, ly = CX + math.cos(a) * 160, 760 + math.sin(a) * 120
    ctx.arc(lx, ly, 110, 0, 2 * math.pi); preencher(ctx, (1, 1, 1, .15), lw=14)
    ctx.move_to(lx + 78, ly + 78); ctx.line_to(lx + 170, ly + 170); preencher(ctx, None, lw=34)
    ctx.move_to(lx + 78, ly + 78); ctx.line_to(lx + 170, ly + 170); preencher(ctx, None, lw=18, stroke=cor('laranja'))
    texto(ctx, 'CADÊ?', CX, 300, 130, 'amarelo', contorno=18)


def dois_bonecos(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'roxo', t=t)
    boneco(ctx, CX - 230, 1180, 560, 'desdem', None, t, cor_corpo='laranja')
    boneco(ctx, CX + 230, 1180, 560, 'nojo', 'tapa_nariz', t, cor_corpo='ciano', vira=-1)
    tt = (t * .6) % 1
    nuvem(ctx, CX - 20 + 160 * tt, 880 - 120 * tt, 60 + 50 * tt, 'verde', t, seed=8, alfa=1 - .7 * tt)


def virada(ctx, t, dur, v):
    fundo(ctx, W, H, '#3A0A1E', '#7A1033', t=t)
    tremor = 10 * math.sin(t * 40) * max(0, 1 - t)
    ctx.save(); ctx.translate(tremor, 0)
    _tela(ctx, v, t, y=760, tam=130, c='amarelo')
    for i, (x, y) in enumerate([(160, 520), (920, 1000), (180, 1050), (900, 470)]):
        texto(ctx, '!', x, y + 15 * math.sin(t * 6 + i), 170, 'vermelho', contorno=16)
    ctx.restore()


def vaca_contador(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False)
    ctx.rectangle(0, 1180, W, H - 1180); preencher(ctx, '#3A9A4A', lw=0)
    vaca(ctx, CX - 80, 1180, 560, t, boca_aberta=True)
    for i in range(4):
        tt = (t * .55 + i / 4) % 1
        nuvem(ctx, CX + 260 + 40 * tt, 820 - 330 * tt, 40 + 60 * tt, 'verde', t, seed=i + 20, alfa=1 - tt)
    k = ease_out_cubic(t / max(.8, dur * .7))
    texto(ctx, _num(v['valor'] * k), CX, 300, 140, 'amarelo', contorno=20, largura_max=W - 90)
    texto(ctx, v.get('rotulo', ''), CX, 430, 64, 'branco', contorno=12, largura_max=W - 100)


def barras(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'azul', t=t)
    texto(ctx, v.get('rotulo_a', ''), 230, 330, 64, 'branco', contorno=12, largura_max=380)
    cubo_iso(ctx, 230, 560, 70 * pop(t, .4), 'verde')
    texto(ctx, '1×', 230, 650, 80, 'verde', contorno=14)
    texto(ctx, v.get('rotulo_b', ''), 720, 330, 64, 'branco', contorno=12, largura_max=560)
    for x, k_, l in ((230, 'sub_a', 380), (720, 'sub_b', 560)):
        texto(ctx, v.get(k_, ''), x, 390, 46, 'cinza', contorno=9, largura_max=l)
    n = v.get('b', 700); cols = 25
    k = ease_out_cubic(t / max(.8, dur * .75))
    mostrar = int(n * k)
    tam = 17
    for i in range(mostrar):
        r, c = divmod(i, cols)
        x = 480 + c * tam + (r % 2) * 4; y = 440 + r * tam
        ctx.rectangle(x, y, tam - 4, tam - 4); set_cor(ctx, cor('verde', .95)); ctx.fill()
    texto(ctx, f'{mostrar}×', 720, 1050, 120, 'amarelo', contorno=18)


def vaca_arroto(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False)
    ctx.rectangle(0, 1180, W, H - 1180); preencher(ctx, '#3A9A4A', lw=0)
    vaca(ctx, CX - 140, 1180, 620, t, boca_aberta=True)
    k = ease_out_back(clamp((t - .3) / .5))
    if k > 0:
        nuvem(ctx, CX + 300, 640, 210 * k, 'verde', t, seed=31)
        texto(ctx, 'BURP!', CX + 300, 640, 110 * k, 'amarelo', contorno=16 * k)
    boneco(ctx, CX + 420, 1180, 240, 'surpreso', None, t, vira=-1)


def placar(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'roxo', t=t)
    ret_arredondado(ctx, 90, 260, W - 180, 300, 40); preencher(ctx, '#101020', lw=10)
    texto(ctx, 'HUMANIDADE', 300, 340, 60, 'ciano', contorno=10, largura_max=380)
    texto(ctx, 'VACAS', 780, 340, 60, 'rosa', contorno=10)
    texto(ctx, '0', 300, 460, 140, 'branco', contorno=14)
    texto(ctx, '×', CX, 460, 100, 'cinza', contorno=12)
    texto(ctx, '1', 780, 460, 140, 'amarelo', contorno=14)
    boneco(ctx, 290, 1180, 500, 'derrota', 'derrota', t, cor_corpo='ciano')
    vaca(ctx, 700, 1180, 420, t)
    rnd = random.Random(9)
    for i in range(30):
        x = rnd.uniform(0, W); y = (rnd.uniform(-H, 0) + t * rnd.uniform(300, 600)) % (H * .7)
        ctx.rectangle(x, y, 14, 24); set_cor(ctx, cor(['amarelo', 'rosa', 'ciano', 'verde'][i % 4])); ctx.fill()


# ---------------------------------------------------------------- F2: "Isso aguenta?"
CHAO = 1180
PAREDE_E, PAREDE_D = 200, 880        # eixos das paredes (px)
LAJE_Y, LAJE_E = 700, 36             # face superior e espessura da laje
PX_M = (PAREDE_D - PAREDE_E) / 4.0   # vão de 4 m
DIVISORIA = 610


def _casa(ctx, flecha_px=0.0, rachar=False, t=0.0):
    """Corte de uma casa: chão, duas paredes e a laje (com flecha no meio do vão)."""
    ctx.rectangle(0, CHAO, W, H - CHAO); preencher(ctx, '#7A5230', lw=0)
    ctx.move_to(0, CHAO); ctx.line_to(W, CHAO); preencher(ctx, None, lw=8)
    for xp in (PAREDE_E, PAREDE_D):
        ctx.rectangle(xp - 28, LAJE_Y + LAJE_E, 56, CHAO - LAJE_Y - LAJE_E); preencher(ctx, '#E0835A', lw=8)
        for j in range(8):
            yy = LAJE_Y + LAJE_E + 18 + j * 54
            ctx.move_to(xp - 28, yy); ctx.line_to(xp + 28, yy); preencher(ctx, None, lw=3, stroke=(0.08, 0.07, 0.16, .45))
    # laje como faixa deformada (seno no vão)
    n = 40; x0, x1 = PAREDE_E - 60, PAREDE_D + 60
    def yb(x):
        if PAREDE_E < x < PAREDE_D:
            return flecha_px * math.sin(math.pi * (x - PAREDE_E) / (PAREDE_D - PAREDE_E))
        return 0.0
    pts = [(x0 + (x1 - x0) * i / n) for i in range(n + 1)]
    ctx.move_to(pts[0], LAJE_Y + yb(pts[0]))
    for x in pts[1:]:
        ctx.line_to(x, LAJE_Y + yb(x))
    for x in reversed(pts):
        ctx.line_to(x, LAJE_Y + LAJE_E + yb(x))
    ctx.close_path(); preencher(ctx, '#B9BED1', lw=8)
    if rachar:
        for k, dx in enumerate((-60, 0, 55)):
            xc = CX + dx; yy = LAJE_Y + LAJE_E + yb(xc)
            ctx.move_to(xc, yy)
            for j in range(4):
                ctx.line_to(xc + (8 if j % 2 else -8), yy - 7 * (j + 1))
            preencher(ctx, None, lw=6, stroke=cor('vermelho'))
    return yb


def laje_carga(ctx, t, dur, v):
    raiox = v.get('raiox')
    (raiox_fundo(ctx, W, H, t) if raiox else fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False))
    pos = v.get('posicao', 'meio')
    flecha = 0.0
    if pos == 'meio':
        flecha = 46 * v.get('flecha', 0.25 if not v.get('gancho') else 0.6) * ease_out_cubic(t / .8)
    rachar = v.get('rachar')      # o gancho pergunta o peso; não insinua que a laje vai ceder
    yb = _casa(ctx, flecha, rachar and t > .4, t)
    if pos == 'parede':      # divisória: fina e sem fundação
        ctx.rectangle(DIVISORIA - 12, LAJE_Y + LAJE_E, 24, CHAO - LAJE_Y - LAJE_E); preencher(ctx, '#F0C9A8', lw=6)
        texto(ctx, v.get('etiqueta', ''), 405, 850, 50, 'branco', contorno=11, largura_max=330); seta(ctx, 480, 890, DIVISORIA - 18, 940, 'amarelo', lw=10)
    # pessoas (carga de uso) sobre a laje
    if v.get('gente'):
        for i, x in enumerate((300, 430, 560, 690, 800)):
            boneco(ctx, x, LAJE_Y - 2, 140, 'feliz', None, t + i, cor_corpo=['ciano', 'rosa', 'laranja', 'verde', 'amarelo'][i])
    # caixa
    larg = 1.16 * PX_M
    if pos in ('meio', 'parede'):
        if v.get('move'):
            k = ease_in_out(clamp((t - .2) / 1.0)); xc = CX - 130 + (DIVISORIA - CX + 130) * k
        else:
            xc = CX if pos == 'meio' else DIVISORIA
        queda = 0.0
        if v.get('gancho') and not v.get('final'):
            queda = (1 - ease_out_cubic(t / .45)) * -170      # entra por baixo do título
        topo = caixa_agua(ctx, xc, LAJE_Y + yb(xc) + queda, larg)
        texto(ctx, '1.000 L', xc, topo - 40, 56, 'branco', contorno=12)
        if raiox:
            # caminho do peso, só qualitativo: laje, apoios e fundação; não aponta lugar seguro
            etapa = v.get('caminho', 1); y = LAJE_Y + LAJE_E / 2
            for xp, sinal in ((PAREDE_E, -1), (PAREDE_D, 1)):
                k = ease_out_cubic(t / .8) if etapa == 1 else 1
                seta(ctx, xc + sinal * 40, y, xc + (xp - xc) * max(.25, .92 * k), y, 'raiox_linha', lw=12)
                if etapa > 1:
                    seta(ctx, xp, LAJE_Y + 50, xp, LAJE_Y + 50 + (CHAO + 50 - LAJE_Y - 50) * max(.2, ease_out_cubic(t / .9)), 'amarelo', lw=14)
                    ctx.rectangle(xp - 70, CHAO + 60, 140, 50); preencher(ctx, cor('raiox_linha', .35), lw=6, stroke=cor('raiox_linha'))
    # morador olhando
    if pos == 'meio' and (v.get('rachar') or v.get('gancho')):
        boneco(ctx, CX - 180, CHAO, 230, 'surpreso', None, t)
    elif pos != 'nenhuma' and not v.get('gente'):
        boneco(ctx, CX - 160, CHAO, 230, v.get('cara', 'feliz'), None, t)
    if v.get('esquema'):
        texto(ctx, 'esquema sem escala', W - 64, CHAO - 26, 40, 'cinza', ancora='direita', contorno=8)
    if v.get('tela'):
        _tela(ctx, v, t, y=250, tam=110)


def balanca_caixa(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'azul', t=t)
    grande = v.get('grande')
    larg = 420 if not grande else 560
    if v.get('pessoas'):      # a caixa de um lado, o grupo do outro: o visor pesa só a caixa
        return _caixa_contra_pessoas(ctx, t, v)
    # balança
    ret_arredondado(ctx, CX - 330, 1040, 660, 120, 30); preencher(ctx, '#B9BED1', lw=9)
    ret_arredondado(ctx, CX - 190, 1070, 380, 64, 16); preencher(ctx, '#101020', lw=6)
    k = ease_out_cubic(t / max(.5, min(1.0, dur * .25)))      # o número para antes de ser falado
    texto(ctx, f"{_num(v['kg'] * k)} kg", CX, 1102, 52, 'verde', contorno=0)
    if v.get('rotulo'):
        texto(ctx, v['rotulo'], CX, 1215, 60, 'ciano', contorno=12)
    k2 = ease_out_back(t / .5)
    caixa_agua(ctx, CX, 1040, larg * k2)
    texto(ctx, f"{_num(v['kg'] * k)} kg", CX, 330, 150, 'amarelo', contorno=20)


def _caixa_contra_pessoas(ctx, t, v):
    n = v['pessoas']; x = 300
    ret_arredondado(ctx, x - 240, 1030, 480, 110, 30); preencher(ctx, '#B9BED1', lw=9); ret_arredondado(ctx, x - 140, 1056, 280, 60, 16); preencher(ctx, '#101020', lw=6)
    texto(ctx, f"{_num(v['kg'])} kg", x, 1087, 50, 'verde', contorno=0); caixa_agua(ctx, x, 1030, 300); texto(ctx, v.get('rotulo', ''), x, 1190, 50, 'ciano', contorno=11, largura_max=480)
    texto(ctx, '>', 590, 860, 190, 'verde', contorno=20)
    texto(ctx, f'PESA MAIS QUE {n} PESSOAS', CX, 270, 84, 'amarelo', contorno=18, largura_max=W - 110); texto(ctx, v.get('rodape', ''), CX, 365, 44, 'branco', contorno=10)
    for i in range(n):
        if t > .2 + i * .05:
            fila, col = divmod(i, 4)
            boneco(ctx, 700 + col * 95 + (45 if fila % 2 else 0), 640 + fila * 165, 175, 'surpreso', None, t + i, cor_corpo=['ciano', 'rosa', 'laranja', 'verde', 'amarelo'][i % 5])


def medida_base(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'roxo', t=t)
    d = v.get('diametro_m', 1.16); r = 330 * ease_out_back(t / .5)
    ctx.arc(CX, 760, r, 0, 2 * math.pi); preencher(ctx, '#2F7BF5', lw=10)
    ctx.arc(CX, 760, r * .8, 0, 2 * math.pi); preencher(ctx, None, lw=5, stroke=(0.08, 0.07, 0.16, .4))
    texto(ctx, 'BASE MAIOR QUE O FUNDO' if v.get('base') else 'VISTA DE CIMA', CX, 250 if v.get('base') else 300, 60, 'verde' if v.get('base') else 'branco', contorno=12)
    if t > .4:
        seta(ctx, CX - r + 20, 760, CX + r - 20, 760, 'amarelo', lw=12); seta(ctx, CX + r - 20, 760, CX - r + 20, 760, 'amarelo', lw=12)
        texto(ctx, f"{str(d).replace('.', ',')} m", CX, 700, 90, 'amarelo', contorno=16)
    if v.get('base'):
        ctx.rectangle(CX - 430, 330, 860, 860); preencher(ctx, None, lw=16, stroke=cor('verde'))
    if v.get('area') and t > .3:
        area = math.pi * (d / 2) ** 2
        k = pop(t - .3, .4)
        texto(ctx, f"{area:.2f} m²".replace('.', ','), CX, 860, 110 * k, 'branco', contorno=18)
        texto(ctx, '≈ 1 tonelada aqui', CX, 1150, 70, 'vermelho', contorno=14)


def veredito(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'roxo', t=t)
    k = ease_out_back(t / .35)
    ctx.save(); ctx.translate(CX, 760); ctx.rotate(-.12); ctx.scale(k * (1 + .1 * max(0, .3 - t)), k)
    linhas = _quebra(ctx, v.get('texto', ''), 130, 820); meia = max(170, len(linhas) * 70 + 50)
    ret_arredondado(ctx, -470, -meia, 940, 2 * meia, 40); preencher(ctx, None, lw=26, stroke=cor(v.get('cor', 'amarelo')))
    for i, l in enumerate(linhas):
        texto(ctx, l, 0, (i - (len(linhas) - 1) / 2) * 140, 130, v.get('cor', 'amarelo'), contorno=18)
    ctx.restore()


# ---------------------------------------------------------------- F1: caso real (Ciclovia Tim Maia)
AGUA_Y, DECK_Y, DECK_E = 1030, 690, 40
PILARES = (150, 520, 890)


def _mar(ctx, t, agitado=1.0):
    ctx.move_to(0, AGUA_Y)
    for x in range(0, W + 20, 20):
        ctx.line_to(x, AGUA_Y + agitado * (14 * math.sin(x / 70 + t * 2.2) + 8 * math.sin(x / 31 - t * 3.1)))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    preencher(ctx, '#1B6FB3', lw=8)


def _costao(ctx):
    ctx.move_to(560, H); ctx.line_to(600, 1120); ctx.line_to(700, 1060); ctx.line_to(820, 1000); ctx.line_to(930, 930)
    ctx.line_to(1010, 860); ctx.line_to(W, 820); ctx.line_to(W, H); ctx.close_path()
    preencher(ctx, '#6B5B4B', lw=8)
    for x, y, r in ((700, 1090, 30), (850, 1010, 38), (980, 900, 34)):
        ctx.arc(x, y, r, 0, 2 * math.pi); preencher(ctx, '#857160', lw=6)


def _pilares(ctx, contorno=None):
    for x in PILARES:
        ctx.rectangle(x - 30, DECK_Y + DECK_E + 14, 60, H - DECK_Y); preencher(ctx, contorno or '#C9CCD8', lw=8)
        ctx.rectangle(x - 46, DECK_Y + DECK_E, 92, 16); preencher(ctx, contorno or '#B0B4C4', lw=6)


def _tabuleiro(ctx, x0, x1, dy=0.0, ang=0.0, pivo=None, c='#D9DCE6'):
    ctx.save()
    if ang:
        px, py = pivo or (x0, DECK_Y)
        ctx.translate(px, py + dy); ctx.rotate(ang); ctx.translate(-px, -py)
    else:
        ctx.translate(0, dy)
    ctx.rectangle(x0 + 4, DECK_Y, x1 - x0 - 8, DECK_E); preencher(ctx, c, lw=8)
    ctx.move_to(x0 + 30, DECK_Y + 10); ctx.line_to(x1 - 30, DECK_Y + 10); preencher(ctx, None, lw=4, stroke=cor('amarelo'))
    ctx.restore()


def _jato(ctx, t, forca=1.0, x0=640, x1=820, topo=None):
    topo = DECK_Y + DECK_E if topo is None else topo
    rnd = random.Random(4)
    for i in range(46):
        fase = (t * 2.4 + rnd.random()) % 1
        x = x0 + rnd.random() * (x1 - x0) + 12 * math.sin(t * 5 + i)
        y = AGUA_Y - (AGUA_Y - topo) * fase * forca
        r = 14 + 26 * (1 - fase)
        ctx.arc(x, y, r, 0, 2 * math.pi); set_cor(ctx, cor('branco', .85 * (1 - .5 * fase))); ctx.fill()
    if forca > .9:
        for k in range(6):
            a = math.pi + k * math.pi / 5
            ctx.arc(x0 + (x1 - x0) / 2 + math.cos(a) * 120, topo + 10 + math.sin(a) * -20, 12, 0, 2 * math.pi)
            set_cor(ctx, cor('branco', .8)); ctx.fill()


def _bike(ctx, x, y):
    for dx in (-50, 50):
        ctx.arc(x + dx, y - 38, 36, 0, 2 * math.pi); preencher(ctx, None, lw=8, stroke=cor('branco'))
    ctx.move_to(x - 50, y - 38); ctx.line_to(x - 8, y - 84); ctx.line_to(x + 50, y - 38); ctx.move_to(x - 8, y - 84); ctx.line_to(x - 20, y - 38)
    ctx.move_to(x - 8, y - 84); ctx.line_to(x + 34, y - 92)
    preencher(ctx, None, lw=8, stroke=cor('laranja'))


def ciclovia(ctx, t, dur, v):
    modo = v.get('modo', 'calma')
    raiox = modo in ('raiox', 'forcas')
    if raiox:
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, '#0E1A2B', '#2A4A73' if modo != 'queda' else '#1A2A40', t=t, bolinhas=False)
    agit = 1.6 if modo in ('gancho', 'costao', 'jato', 'vira') else 1.0
    if not raiox:
        _mar(ctx, t, agit); _costao(ctx)
    linha = cor('raiox_linha') if raiox else None
    _pilares(ctx, cor('raiox_linha', .25) if raiox else None)
    a, b, c_ = PILARES
    # tabuleiro A sempre no lugar
    _tabuleiro(ctx, a, b, c=cor('raiox_linha', .25) if raiox else '#D9DCE6')
    # tabuleiro B conforme o modo
    if modo in ('gancho', 'vira'):
        k = clamp((t - (.25 if modo == 'gancho' else .4)) / .9)
        _jato(ctx, t, 1.0)
        dy = -260 * math.sin(math.pi * min(k, .5)) + (900 * (k - .5) ** 2 * 4 if k > .5 else 0)
        _tabuleiro(ctx, b, c_, dy=dy, ang=-1.1 * ease_in_out(k), pivo=(c_, DECK_Y))
    elif modo in ('queda', 'laudo'):
        for i, (x, y) in enumerate(((650, AGUA_Y + 40), (790, AGUA_Y + 20))):
            ctx.save(); ctx.translate(x, y); ctx.rotate(.3 - i * .5); ctx.rectangle(-70, -14, 140, 28); preencher(ctx, '#9DA1B0', lw=6); ctx.restore()
    else:
        tremor = 4 * math.sin(t * 40) if (modo == 'ancorada' and v.get('jato')) else 0
        _tabuleiro(ctx, b, c_, dy=tremor, c=cor('raiox_linha', .25) if raiox else '#D9DCE6')
    if modo == 'calma':
        _bike(ctx, 330 + (t * 60) % 120, DECK_Y)
    if modo in ('estrutura',):
        texto(ctx, 'TABULEIRO', (a + b) / 2, DECK_Y - 60, 60, 'amarelo', contorno=12)
        texto(ctx, 'PILAR', b + 210, 900, 56, 'branco', contorno=12)
        seta(ctx, b + 95, 900, b + 40, 900, 'branco', lw=8)
    if modo == 'apoio':
        ctx.arc(b, DECK_Y + 30, 150, 0, 2 * math.pi); preencher(ctx, (1, 1, 1, .12), lw=12, stroke=cor('amarelo'))
        texto(ctx, 'SÓ ENCAIXADA', b, DECK_Y - 170, 84, 'amarelo', contorno=16)
        for dx in (-10, 10):
            ctx.move_to(b + dx, DECK_Y + 4); ctx.line_to(b + dx, DECK_Y + DECK_E + 14); preencher(ctx, None, lw=4, stroke=cor('vermelho'))
    if modo == 'peso':
        for x in ((a + b) / 2, (b + c_) / 2):
            seta(ctx, x, DECK_Y - 220, x, DECK_Y - 20, 'verde', lw=16)
        texto(ctx, 'PESO', CX, DECK_Y - 280, 90, 'verde', contorno=16)
        texto(ctx, '✓', CX + 260, DECK_Y - 280, 120, 'verde', contorno=14)
    if modo == 'costao':
        for i in range(8):
            fase = (t * 1.3 + i / 8) % 1
            ctx.arc(820 + 120 * math.cos(i), 1000 - 160 * fase, 20 * (1 - fase) + 6, 0, 2 * math.pi); set_cor(ctx, cor('branco', 1 - fase)); ctx.fill()
    if modo == 'jato':
        _jato(ctx, t, min(1.0, .3 + t / 1.2))
    if modo == 'raiox':
        _jato(ctx, t, 1.0)
        seta(ctx, 730, AGUA_Y - 20, 730, DECK_Y + DECK_E + 10, 'vermelho', lw=22)
        texto(ctx, 'RAIO-X', CX, 300, 130, 'raiox_linha', contorno=16)
    if modo == 'forcas':
        _jato(ctx, t, 1.0)
        cima = v.get('cima', 0); baixo = v.get('baixo', 0)
        k = ease_out_cubic(t / .7)
        h_up = 70 * cima * k
        seta(ctx, 760, DECK_Y + 60 + h_up, 760, DECK_Y + 60, 'vermelho', lw=26)
        texto(ctx, f"{str(round(cima * k, 1)).replace('.', ',')} tf/m²", 760, DECK_Y + 120 + h_up, 76, 'vermelho', contorno=14)
        texto(ctx, 'EMPURRA PRA CIMA', CX, 360, 64, 'vermelho', contorno=12); texto(ctx, 'conta de exemplo, sem escala', CX, 290, 44, 'branco', contorno=9)
        if baixo:
            seta(ctx, 620, DECK_Y - 40 - 70 * baixo * 3, 620, DECK_Y - 10, 'verde', lw=20)
            texto(ctx, f"{str(baixo).replace('.', ',')} tf/m²", 470, DECK_Y - 90, 64, 'verde', contorno=12)
            texto(ctx, 'PESO DA PLACA', CX, 460, 56, 'verde', contorno=12)
    if modo == 'laudo':      # quem disse o quê; nada de processo ou culpa
        ret_arredondado(ctx, 120, 280, W - 240, 260, 36); preencher(ctx, '#101020', lw=10, stroke=cor('amarelo'))
        for n, (l, tam, c) in enumerate(zip(v['linhas'], (60, 54), ('amarelo', 'branco'))):
            texto(ctx, l, CX, 360 + n * 100, tam, c, contorno=12, largura_max=W - 320)
    if modo == 'ancorada':
        for x in PILARES:
            for dx in (-22, 22):
                ctx.move_to(x + dx, DECK_Y - 14); ctx.line_to(x + dx, DECK_Y + DECK_E + 50); preencher(ctx, None, lw=10, stroke=cor('amarelo'))
                ctx.arc(x + dx, DECK_Y - 14, 9, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=4)
        texto(ctx, 'PRESA NO PILAR', CX, DECK_Y - 220, 92, 'amarelo', contorno=16); texto(ctx, 'ilustração da ideia, não é projeto', CX, DECK_Y - 130, 44, 'branco', contorno=9)
        if v.get('jato'):
            _jato(ctx, t, 1.0)
    if v.get('tela'):
        _tela(ctx, v, t, y=280, tam=100)


# ---------------------------------------------------------------- fotos reais (licença livre, ver scripts/fotos_commons.py)
_FOTOS = {}


def _carrega_foto(caminho):
    import cairocffi as cairo
    if caminho not in _FOTOS:
        _FOTOS[caminho] = cairo.ImageSurface.create_from_png(caminho)
    return _FOTOS[caminho]


def foto(ctx, t, dur, v):
    """Foto real em tela cheia com aproximação lenta, marcação opcional e crédito obrigatório.

    v: arquivo (File: do Commons), centro [x, y] e altura [inicio, fim] da janela, em fração da foto;
    marca {x, y, r, texto} opcional; tela opcional. A montagem injeta _png e _credito.
    """
    caminho = v.get('_png')
    if not caminho:  # sem a foto baixada (testes): quadro neutro, nunca vai ao ar (a montagem exige _png)
        fundo(ctx, W, H, '#2A2D3A', '#3A3E50', t=t, bolinhas=False)
        texto(ctx, 'FOTO', CX, H * .42, 120, 'cinza', contorno=0)
        _tela(ctx, v, t, y=280, tam=100)
        return
    img = _carrega_foto(caminho)
    iw, ih = img.get_width(), img.get_height()
    cx, cy = v.get('centro', [.5, .5])
    a0, a1 = v.get('altura', [1.0, .88])
    k = ease_in_out(clamp(t / max(dur, .1)))
    alt = ih * (a0 + (a1 - a0) * k)
    larg = alt * W / H
    if larg > iw:
        larg = iw; alt = larg * H / W
    x0 = min(max(cx * iw - larg / 2, 0), iw - larg)
    y0 = min(max(cy * ih - alt / 2, 0), ih - alt)
    esc = H / alt
    ctx.save()
    ctx.scale(esc, esc); ctx.translate(-x0, -y0)
    ctx.set_source_surface(img, 0, 0); ctx.paint()
    m = v.get('marca')
    if m:
        kk = ease_out_back(clamp((t - .35) / .45))
        if kk > 0.01:
            ctx.arc(m['x'] * iw, m['y'] * ih, m['r'] * ih * kk, 0, 2 * math.pi)
            set_cor(ctx, cor('amarelo')); ctx.set_line_width(10 / esc); ctx.stroke()
    ctx.restore()
    # véu inferior para a legenda e o crédito
    import cairocffi as cairo
    g = cairo.LinearGradient(0, H * .55, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, .65)
    ctx.rectangle(0, H * .55, W, H * .45); ctx.set_source(g); ctx.fill()
    if m and m.get('texto') and t > .55:
        mx = (m['x'] * iw - x0) * esc; my = (m['y'] * ih - y0) * esc - m['r'] * ih * esc - 70
        texto(ctx, m['texto'], min(max(mx, 300), W - 300), max(my, 200), 64, 'amarelo', contorno=14, largura_max=W - 160)
    texto(ctx, v.get('_credito', ''), CX, H - 70, 30, 'branco', contorno=6, largura_max=W - 80)
    _tela(ctx, v, t, y=280, tam=100)


# ---------------------------------------------------------------- Duelo: duas peças lado a lado (reutilizável)
DUELO_X, DUELO_CHAO = (290, 790), 1140
DUELO_COR = {'quadrado': 'laranja', 'redondo': 'ciano'}


def _placas(ctx, pecas, perde=None, y=1215):
    for x, p in zip(DUELO_X, pecas):
        texto(ctx, p.upper(), x, y, 62, 'cinza' if p == perde else DUELO_COR[p], contorno=12, largura_max=440)


def _pilar(ctx, peca, x, y0, y1, larg, curva=0.0, vidro=False):
    """Pilar em elevação de y0 (topo) a y1 (base), com barriga lateral `curva` em px. Redondo ganha brilho vertical."""
    n = 24
    eixo = [(x + curva * math.sin(math.pi * i / n), y0 + (y1 - y0) * i / n) for i in range(n + 1)]
    ctx.move_to(eixo[0][0] - larg / 2, y0)
    for a, b in eixo:
        ctx.line_to(a - larg / 2, b)
    for a, b in reversed(eixo):
        ctx.line_to(a + larg / 2, b)
    ctx.close_path()
    preencher(ctx, cor(DUELO_COR[peca], .28 if vidro else 1), lw=9, stroke=cor('raiox_linha') if vidro else CONTORNO)
    if not vidro:
        dx, l, c = (-larg * .24, larg * .16, (1, 1, 1, .45)) if peca == 'redondo' else (larg * .34, larg * .3, (0, 0, 0, .18))
        ctx.move_to(eixo[1][0] + dx, eixo[1][1])
        for a, b in eixo[2:-1]:
            ctx.line_to(a + dx, b)
        set_cor(ctx, c); ctx.set_line_width(l); ctx.stroke()


def _secao(ctx, peca, x, y, lado, c=None, lw=10, stroke=CONTORNO):
    """Corte visto de cima, os dois com a MESMA área: círculo com d = 2·lado/√π."""
    if peca == 'redondo':
        ctx.arc(x, y, lado / math.sqrt(math.pi), 0, 2 * math.pi)
    else:
        ctx.rectangle(x - lado / 2, y - lado / 2, lado, lado)
    preencher(ctx, c if c is not None else DUELO_COR[peca], lw=lw, stroke=stroke)


def _carga(ctx, x, y, larg, rotulo):
    ret_arredondado(ctx, x - larg / 2, y - 150, larg, 150, 18); preencher(ctx, '#5A6078', lw=9)
    texto(ctx, rotulo, x, y - 75, 58, 'branco', contorno=10, largura_max=larg - 24)


def duelo(ctx, t, dur, v):
    """Modos: frente, corte, carga, flamba, aperto, agua, forma, placar, campeao."""
    m = v.get('modo', 'frente'); pecas = v.get('pecas', ['quadrado', 'redondo']); k = ease_out_cubic(t / .7)
    if m == 'aperto':
        raiox_fundo(ctx, W, H, t)
    elif m == 'agua':
        fundo(ctx, W, H, '#0B3C6E', '#1669A8', t=t, bolinhas=False)
    else:
        fundo(ctx, W, H, 'noite1', 'roxo' if m in ('corte', 'placar') else '#1E5AA8', t=t, bolinhas=m in ('corte', 'placar'))
    if m in ('frente', 'carga', 'flamba', 'forma', 'campeao'):
        ctx.rectangle(0, DUELO_CHAO, W, H - DUELO_CHAO); preencher(ctx, '#4A3560', lw=0)
    if m == 'frente':
        for i, (x, p) in enumerate(zip(DUELO_X, pecas)):
            kk = ease_out_back(clamp((t - i * .12) / .4)) if not v.get('final') else 1
            _pilar(ctx, p, x, DUELO_CHAO - 640 * max(kk, .02), DUELO_CHAO, 170 if p == 'quadrado' else 192)
        texto(ctx, 'X', CX, 830, 150 * pop(t - .25, .35) if not v.get('final') else 150, 'vermelho', contorno=20)
        _placas(ctx, pecas)
    elif m == 'corte':
        texto(ctx, 'VISTO DE CIMA', CX, 460, 58, 'branco', contorno=12)
        lado = 330
        for i, (x, p) in enumerate(zip(DUELO_X, pecas)):
            _secao(ctx, p, x, 760, lado * ease_out_back(clamp((t - i * .15) / .45)) + 1)
            if t > .7:
                meia = lado / 2 if p == 'quadrado' else lado / math.sqrt(math.pi)
                seta(ctx, x + meia * .2, 1000, x - meia, 1000, 'amarelo', lw=9); seta(ctx, x - meia * .2, 1000, x + meia, 1000, 'amarelo', lw=9)
                texto(ctx, v.get('medidas', ['30 cm', '34 cm'])[i], x, 1080, 76, 'amarelo', contorno=14)
        if t > .4:
            texto(ctx, '=', CX, 760, 170 * pop(t - .4, .3), 'branco', contorno=18)
        _placas(ctx, pecas)
    elif m == 'carga':
        for i, (x, p) in enumerate(zip(DUELO_X, pecas)):
            topo = 640 + 8 * math.sin(t * 30) * max(0, 1 - t * 1.4)
            _pilar(ctx, p, x, topo, DUELO_CHAO, 170 if p == 'quadrado' else 192)
            _carga(ctx, x, topo - (1 - ease_out_cubic(t / .4)) * 380, 400, v.get('rotulos', ['', ''])[i])
        if v.get('empate') and t > .6:
            texto(ctx, 'EMPATE', CX, 860, 170 * pop(t - .6, .35), 'amarelo', contorno=26)
        _placas(ctx, pecas)
    elif m == 'flamba':
        for x, p, c in zip(DUELO_X, pecas, v.get('curvas', [52, 60])):
            if v.get('apoios'):      # pinos no topo e na base: os mesmos apoios para os dois
                for ya in (560, DUELO_CHAO):
                    ctx.arc(x, ya, 30, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=8)
            _pilar(ctx, p, x, 560, DUELO_CHAO, 84 if p == 'quadrado' else 95, curva=c * 2 * k * (1 + .06 * math.sin(t * 5)))
            _carga(ctx, x, 560, 300, 'PESO')
        if v.get('vantagem') and t > .6:
            texto(ctx, v['vantagem'], DUELO_X[0], 850, 120 * pop(t - .6, .3), 'verde', contorno=20)
        _placas(ctx, pecas)
    elif m == 'aperto':
        texto(ctx, 'CORTE EM RAIO-X', CX, 450, 58, 'raiox_linha', contorno=12); texto(ctx, 'um aro simples em cada · ilustrativo', CX, 508, 42, 'branco', contorno=9)
        incha = 1 + .05 * k * (1 + .3 * math.sin(t * 6)); lado = 340
        for x, p in zip(DUELO_X, pecas):
            if p == 'redondo':
                r = lado / math.sqrt(math.pi) * incha
                ctx.arc(x, 780, r, 0, 2 * math.pi); preencher(ctx, cor('verde', .75), lw=16, stroke=cor('raiox_linha'))
                for j in range(8):
                    a = j * math.pi / 4 + .2
                    seta(ctx, x + math.cos(a) * (r + 62), 780 + math.sin(a) * (r + 62), x + math.cos(a) * (r + 6), 780 + math.sin(a) * (r + 6), 'amarelo', lw=10)
            else:
                h = lado / 2; b = 46 * k * (1 + .2 * math.sin(t * 6)); pts = [(-h, -h), (h, -h), (h, h), (-h, h)]
                ctx.move_to(x - h, 780 - h)
                for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                    nx, ny = (ax + bx) / 2, (ay + by) / 2; nn = math.hypot(nx, ny); ox, oy = nx / nn * b, ny / nn * b
                    ctx.curve_to(x + ax * .4 + nx * .6 + ox, 780 + ay * .4 + ny * .6 + oy, x + bx * .4 + nx * .6 + ox, 780 + by * .4 + ny * .6 + oy, x + bx, 780 + by)
                ctx.close_path(); preencher(ctx, cor('vermelho', .55), lw=16, stroke=cor('raiox_linha'))
                # miolo que o aço consegue apertar: arcos entre os quatro cantos
                ctx.move_to(x - h, 780 - h)
                for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                    nx, ny = (ax + bx) / 2 * .55, (ay + by) / 2 * .55
                    ctx.curve_to(x + (ax + nx * 2) / 3, 780 + (ay + ny * 2) / 3, x + (bx + nx * 2) / 3, 780 + (by + ny * 2) / 3, x + bx, 780 + by)
                ctx.close_path(); preencher(ctx, cor('verde', .85), lw=0)
                for ax, ay in pts:
                    seta(ctx, x + ax * 1.38, 780 + ay * 1.38, x + ax * 1.04, 780 + ay * 1.04, 'amarelo', lw=10)
        _placas(ctx, pecas)
    elif m == 'agua':
        texto(ctx, 'RIO VISTO DE CIMA', CX, 425, 54, 'branco', contorno=12); texto(ctx, 'setas ilustrativas, sem escala', CX, 474, 38, 'cinza', contorno=8)
        for x, p, f in zip(DUELO_X, pecas, v.get('forcas', [1.0, .5])):
            r = 105
            for j in range(-4, 5):
                ctx.move_to(x + j * 50, 500)
                for yy in range(510, 1170, 10):
                    d = (yy - 820) / (150 if p == 'redondo' else 100)
                    des = (r + 26) * math.exp(-d * d) * max(0, 1 - abs(j) / 5) * (1 if j >= 0 else -1)
                    if p == 'quadrado' and yy > 820:
                        des = (r + 26) * max(0, 1 - abs(j) / 5) * (1 if j >= 0 else -1) * max(.25, 1 - (yy - 820) / 500) + 9 * math.sin(yy / 22 - t * 9 + j)
                    ctx.line_to(x + j * 50 + des, yy)
                ctx.set_dash([46, 26], -t * 230); preencher(ctx, None, lw=6, stroke=cor('#9ADCFF', .8)); ctx.set_dash([])
            _secao(ctx, p, x, 820, 180)
            comp = 230 * f * k
            if comp > 40:
                seta(ctx, x, 700 - comp + 10, x, 712, 'vermelho', lw=8 + 22 * f)
        _placas(ctx, pecas)
    elif m == 'forma':
        x = CX; topo = 520
        if v.get('peca') == 'redondo':
            _pilar(ctx, 'redondo', x, topo, DUELO_CHAO, 230)
            for j in range(7):
                kk = ease_out_back(clamp((t - j * .09) / .3)); xx = x - 150 + j * 50
                ctx.rectangle(xx - 21, DUELO_CHAO - 560 * kk, 42, 560 * kk + 1); preencher(ctx, '#C98B4E', lw=6)
            for yy in (640, 840, 1040):
                ctx.rectangle(x - 185, yy, 370, 26); preencher(ctx, '#B9BED1', lw=6)
        else:
            _pilar(ctx, 'quadrado', x, topo, DUELO_CHAO, 200)
            for lado_ in (-1, 1):
                d = 330 * (1 - ease_out_cubic(clamp((t - .15) / .5)))
                ctx.rectangle(x + lado_ * (110 + d) - (44 if lado_ < 0 else 0), topo + 20, 44, DUELO_CHAO - topo - 20); preencher(ctx, '#C98B4E', lw=8)
            if t > .7:
                ctx.rectangle(x - 110, topo + 60, 220, DUELO_CHAO - topo - 60); preencher(ctx, '#C98B4E', lw=8)
        boneco(ctx, 180, DUELO_CHAO, 300, 'feliz' if v.get('peca') != 'redondo' else 'surpreso', 'aponta', t)
    elif m == 'placar':
        linhas = v.get('linhas', []); a, b = pecas
        for x, p in zip((560, 860), pecas):
            _secao(ctx, p, x, 520, 110)
        for i, (nome, vence) in enumerate(linhas):
            y = 680 + i * 130; kk = pop(t - .1 - i * .22, .3)
            if kk <= 0:
                continue
            ret_arredondado(ctx, 60, y - 54, W - 120, 108, 26); preencher(ctx, '#101020', lw=6)
            texto(ctx, nome, 100, y, 56, 'branco', ancora='esquerda', contorno=8, largura_max=360)
            for x, p in zip((560, 860), pecas):
                if vence in (p, 'empate'):
                    ctx.arc(x, y, 34 * kk, 0, 2 * math.pi); preencher(ctx, 'amarelo' if vence == 'empate' else 'verde', lw=7)
                else:
                    ctx.move_to(x - 24, y); ctx.line_to(x + 24, y); preencher(ctx, None, lw=8, stroke=cor('cinza', .6))
    elif m == 'campeao':
        p = v['peca']; larg = 210 if p == 'quadrado' else 235
        _pilar(ctx, p, CX, DUELO_CHAO - 600 * ease_out_back(clamp(t / .4)), DUELO_CHAO, larg)
        for lado_ in (-1, 1):
            boneco(ctx, CX + lado_ * 330, DUELO_CHAO, 280, 'feliz', None, t + lado_, cor_corpo='verde' if lado_ > 0 else 'rosa')
        texto(ctx, v.get('rotulo', ''), CX, 1215, 72, DUELO_COR[p], contorno=14, largura_max=W - 100)
    _tela(ctx, v, t, y=270, tam=100)


CENAS = {
    'duelo': duelo, 'gancho_terra': gancho_terra, 'boneco': cena_boneco, 'contador': contador, 'copinho': copinho,
    'multidao': multidao, 'cubo_predio': cubo_predio, 'raiox_barriga': raiox_barriga, 'raiox_bolhas': raiox_bolhas,
    'chama': cena_chama, 'terra_atmosfera': terra_atmosfera, 'cubo_some': cubo_some, 'dois_bonecos': dois_bonecos,
    'virada': virada, 'vaca_contador': vaca_contador, 'barras': barras, 'vaca_arroto': vaca_arroto, 'placar': placar,
    'laje_carga': laje_carga, 'ciclovia': ciclovia, 'foto': foto, 'balanca_caixa': balanca_caixa, 'medida_base': medida_base, 'veredito': veredito,
}


def _registrar_modulos():
    """Cada cenas_X.py traz a cena X. Assim, cena nova não altera este arquivo nem refaz os vídeos prontos."""
    import importlib
    from pathlib import Path
    for p in sorted(Path(__file__).parent.glob('cenas_*.py')):
        nome = p.stem[6:]
        CENAS[nome] = getattr(importlib.import_module(f'.{p.stem}', __package__), nome)


_registrar_modulos()
