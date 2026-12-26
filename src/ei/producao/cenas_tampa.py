"""Tampa de bueiro. Modos: rua, lados, diagonal, cair, larguras, rolar, encaixe, reuleaux. Tampa 60 cm, buraco 56 cm."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_back, fundo, pop, preencher, raiox_fundo, seta, texto

CX = W / 2
PX = 9.0        # px por cm


def _tampa(ctx, x, y, r, forma='redonda', giro=0.0, achata=1.0, c='#8D93A8'):
    ctx.save(); ctx.translate(x, y); ctx.scale(1, achata); ctx.rotate(giro)
    if forma == 'redonda':
        ctx.arc(0, 0, r, 0, 2 * math.pi)
    else:
        ctx.rectangle(-r, -r, 2 * r, 2 * r)
    preencher(ctx, c, lw=10)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if math.hypot(i, j) < 2.6 or forma != 'redonda':
                ctx.rectangle(i * r * .32 - r * .09, j * r * .32 - r * .09, r * .18, r * .18); preencher(ctx, '#6B7086', lw=0)
    ctx.restore()


def _buraco(ctx, x, y, r, forma='redonda', achata=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(1, achata)
    if forma == 'redonda':
        ctx.arc(0, 0, r, 0, 2 * math.pi)
    else:
        ctx.rectangle(-r, -r, 2 * r, 2 * r)
    preencher(ctx, '#0B0B16', lw=10); ctx.restore()


def _medida(ctx, x1, y1, x2, y2, s, c, tx, ty, tam=72):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    seta(ctx, mx, my, x1, y1, c, lw=11); seta(ctx, mx, my, x2, y2, c, lw=11); texto(ctx, s, tx, ty, tam, c, contorno=14)


def tampa(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'rua'); f = v.get('forma', 'redonda'); k = ease_in_out(clamp(t / .9))
    if m in ('cair', 'larguras') and v.get('raiox'):
        raiox_fundo(ctx, W, H, t)
    else:
        fundo(ctx, W, H, 'noite1', '#1E5AA8' if m in ('rua', 'rolar') else 'roxo', t=t, bolinhas=m not in ('rua', 'rolar'))
    if m == 'rua':
        ctx.rectangle(0, 760, W, H); preencher(ctx, '#3A3D4F', lw=8)
        for x in range(-60, W, 260):
            ctx.rectangle(x, 800, 150, 16); preencher(ctx, '#E8E2C8', lw=0)
        _tampa(ctx, CX + 90, 1050, 250 * (pop(t, .4) if not v.get('final') else 1), f, achata=.42)
        boneco(ctx, 180, 1010, 380, 'surpreso', 'aponta', t)
    elif m == 'lados':
        _buraco(ctx, CX, 780, 28 * PX, f)
        if v.get('tampa', True):
            y = 780 - 420 * (1 - k) if v.get('desce') else 780
            _tampa(ctx, CX, y, 30 * PX, f)
        if v.get('medida') == 'tampa':
            _medida(ctx, CX - 270, 1100, CX + 270, 1100, '60 cm', 'amarelo', CX, 1170)
        elif v.get('medida') == 'buraco':
            _medida(ctx, CX - 252, 780, CX + 252, 780, '56 cm', 'ciano', CX, 700)
            texto(ctx, 'O BURACO', CX, 1130, 66, 'ciano', contorno=12)
    elif m == 'diagonal':
        r = 28 * PX; _buraco(ctx, CX, 780, r, 'quadrada'); q = max(.05, k)
        _medida(ctx, CX - r * q, 780 + r * q, CX + r * q, 780 - r * q, '', 'verde', 0, 0)
        if v.get('valor'):
            _medida(ctx, CX - r, 1090, CX + r, 1090, '56 cm', 'ciano', CX, 1160)
            texto(ctx, '79 cm', CX + 60, 850, 120 * pop(t - .4, .3) if t > .4 else 1, 'verde', contorno=20)
    elif m == 'cair':
        # corte de lado: a tampa em pé desce pela diagonal do buraco (79 cm de vão, 60 cm de tampa)
        vao = 79 * PX; bor = cor('raiox_linha') if v.get('raiox') else (.08, .07, .16); chao = cor('ciano', .18) if v.get('raiox') else '#3A3D4F'
        for a, b in ((-20, CX - vao / 2), (CX + vao / 2, W + 20)):
            ctx.rectangle(a, 700, b - a, 640); preencher(ctx, chao, lw=8, stroke=bor)
        y = 480 + 440 * ease_in_out(clamp((t - .3) / 1.3)); _p = 30 * PX
        ctx.rectangle(CX - _p, y - 36, 2 * _p, 72) if v.get('deitada') else ctx.rectangle(CX - _p, y - _p, 2 * _p, 2 * _p)
        preencher(ctx, cor('laranja', .75), lw=9, stroke=bor)
        texto(ctx, 'NA DIAGONAL DO BURACO', CX, 400, 58, 'branco', contorno=12)
        _medida(ctx, CX - vao / 2 + 8, 1215, CX + vao / 2 - 8, 1215, '', 'verde', 0, 0)
    elif m == 'larguras':
        r = 30 * PX; ang = t * 1.1; _tampa(ctx, CX, 790, r, giro=ang * .4)
        for i in range(4):
            a = ang + i * math.pi / 4; c = ('amarelo', 'verde', 'rosa', 'ciano')[i]
            ctx.move_to(CX - r * math.cos(a), 790 - r * math.sin(a)); ctx.line_to(CX + r * math.cos(a), 790 + r * math.sin(a)); preencher(ctx, None, lw=12, stroke=cor(c))
        texto(ctx, 'SEMPRE 60 cm', CX, 1140, 86, 'amarelo', contorno=16)
        if v.get('buraco'):
            texto(ctx, 'BURACO: SEMPRE 56 cm', CX, 420, 66, 'ciano', contorno=14)
    elif m == 'rolar':
        ctx.rectangle(0, 1130, W, H); preencher(ctx, '#3A3D4F', lw=8); x = 420 + 460 * clamp(t / max(dur, 1)); r = 220
        _tampa(ctx, x, 1130 - r, r, giro=(x - 420) / r); boneco(ctx, x - 330, 1130, 420, 'feliz', 'aponta', t, cor_corpo='laranja', epi=True)
    elif m == 'encaixe':
        for x, forma, g in ((290, 'redonda', t * 1.6), (790, 'quadrada', .5 + .12 * math.sin(t * 5))):
            _buraco(ctx, x, 780, 185, forma); _tampa(ctx, x, 780 if forma == 'redonda' else 760, 198, forma, giro=g)
            texto(ctx, 'QUALQUER GIRO' if forma == 'redonda' else 'TEM QUE ACERTAR', x, 1110, 56, 'verde' if forma == 'redonda' else 'laranja', contorno=12, largura_max=440)
    elif m == 'reuleaux':
        L = 480; a0 = t * .7; h = L / math.sqrt(3); p = [(CX + h * math.cos(a0 + i * 2 * math.pi / 3), 790 + h * math.sin(a0 + i * 2 * math.pi / 3)) for i in range(3)]
        ctx.new_path()
        for i in range(3):
            a, b, o = p[i], p[(i + 1) % 3], p[(i + 2) % 3]
            ctx.arc(o[0], o[1], L, math.atan2(a[1] - o[1], a[0] - o[0]), math.atan2(b[1] - o[1], b[0] - o[0]))
        ctx.close_path(); preencher(ctx, 'laranja', lw=10)
        ys = [790 + h * math.sin(a0 + i * 2 * math.pi / 3) for i in range(3)]; topo, base = _extremos(p, L)
        for y in (topo, base):
            ctx.move_to(180, y); ctx.line_to(900, y); preencher(ctx, None, lw=8, stroke=cor('ciano'))
        _medida(ctx, 960, topo, 960, base, '', 'amarelo', 0, 0); texto(ctx, 'SEMPRE A MESMA LARGURA', CX, 1180, 62, 'amarelo', contorno=12)
    if v.get('nota'):
        texto(ctx, v['nota'], CX, 470, 42, 'branco', contorno=9)
    _tela(ctx, v, t, y=290)


def _extremos(p, L):
    """Topo e base do triângulo de largura constante, por amostragem dos três arcos."""
    ys = []
    for i in range(3):
        a, b, o = p[i], p[(i + 1) % 3], p[(i + 2) % 3]; t0 = math.atan2(a[1] - o[1], a[0] - o[0])
        ys += [o[1] + L * math.sin(t0 + math.pi / 3 * j / 60) for j in range(61)]
    return min(ys), max(ys)
