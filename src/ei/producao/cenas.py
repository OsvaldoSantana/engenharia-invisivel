"""Biblioteca de cenas. Cada cena desenha o quadro inteiro: f(ctx, t, dur, v).

t = segundos desde o início da cena; dur = duração da cena; v = dict "visual" do roteiro.
Área útil: y de 220 a 1180. A legenda fica em ~1340 e a interface do Shorts cobre o rodapé.
"""
import math
import random

from . import W, H
from .desenho import (CONTORNO, boneco, chama, copo, cor, cubo_iso, ease_in_out, ease_out_back, ease_out_cubic,
                      fundo, nuvem, pop, predio, preencher, raiox_fundo, ret_arredondado, set_cor, seta, terra,
                      texto, vaca, clamp)

CX = W / 2


def _tela(ctx, v, t, y=300, tam=104, c='amarelo'):
    s = (v.get('tela') or '').strip()
    if not s:
        return
    k = pop(t, .4)
    ctx.save(); ctx.translate(CX, y); ctx.scale(k, k); ctx.translate(-CX, -y)
    linhas = _quebra(ctx, s, tam, W - 120)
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
    _tela(ctx, v, t, y=290)


def cena_boneco(ctx, t, dur, v):
    fundo(ctx, W, H, 'noite1', 'roxo', t=t)
    k = pop(t, .35)
    ctx.save(); ctx.translate(CX, 1180); ctx.scale(k, k); ctx.translate(-CX, -1180)
    boneco(ctx, CX, 1180, 820, v.get('expressao', 'feliz'), v.get('acao'), t)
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
    s = _num(val)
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
    nivel = .45 * ease_out_cubic(t / max(.8, dur * .6))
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
            y = 470 + r * 175
            atraso = rnd.uniform(.2, .9)
            boneco(ctx, x, y, 170, 'surpreso' if t > atraso else 'feliz', None, t + r + c,
                   cor_corpo=['ciano', 'rosa', 'laranja', 'verde', 'amarelo'][(r + c) % 5])
            if v.get('puns') and t > atraso:
                tt = clamp((t - atraso) / .8)
                nuvem(ctx, x - 45, y - 30 - 50 * tt, 26 + 30 * tt, 'verde', t, seed=r * 7 + c, alfa=1 - .6 * tt, lw=5)
    texto(ctx, '× 8 BILHÕES', CX, 300, 110, 'amarelo', contorno=18)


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
        texto(ctx, f"{lado_m} m", max(150, xm + 40), y1 - 70, 90, 'amarelo', contorno=16)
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
    n = v.get('b', 700); cols = 25
    k = ease_out_cubic(t / max(.8, dur * .75))
    mostrar = int(n * k)
    tam = 17
    for i in range(mostrar):
        r, c = divmod(i, cols)
        x = 480 + c * tam + (r % 2) * 4; y = 420 + r * tam
        ctx.rectangle(x, y, tam - 4, tam - 4); set_cor(ctx, cor('verde', .95)); ctx.fill()
    texto(ctx, f'{mostrar}×', 720, 1000, 120, 'amarelo', contorno=18)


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


CENAS = {
    'gancho_terra': gancho_terra, 'boneco': cena_boneco, 'contador': contador, 'copinho': copinho,
    'multidao': multidao, 'cubo_predio': cubo_predio, 'raiox_barriga': raiox_barriga, 'raiox_bolhas': raiox_bolhas,
    'chama': cena_chama, 'terra_atmosfera': terra_atmosfera, 'cubo_some': cubo_some, 'dois_bonecos': dois_bonecos,
    'virada': virada, 'vaca_contador': vaca_contador, 'barras': barras, 'vaca_arroto': vaca_arroto, 'placar': placar,
}
