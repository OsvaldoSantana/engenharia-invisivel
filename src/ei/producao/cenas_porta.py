"""Porta e torque. Modos: frente, cima, empurra, compara, conta, arco, chave, gangorra. Escala da planta: 9 px por cm."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, seta, texto

CX = W / 2
PX, EX, EY = 9.0, 190, 760      # dobradiça na planta


def _planta(ctx, ang, eixo='amarelo'):
    ctx.rectangle(-20, EY - 26, EX - 10, 52); preencher(ctx, '#6B7086', lw=8); ctx.rectangle(EX + 80 * PX + 14, EY - 26, 300, 52); preencher(ctx, '#6B7086', lw=8)
    ctx.save(); ctx.translate(EX, EY); ctx.rotate(-ang); ctx.rectangle(0, -18, 80 * PX, 36); preencher(ctx, '#C98B4E', lw=9)
    ctx.arc(75 * PX, -30, 16, 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=6); ctx.restore()
    ctx.arc(EX, EY, 26, 0, 2 * math.pi); preencher(ctx, eixo, lw=9)


def _mao(ctx, d, ang, tam, c='vermelho', valor=''):
    x, y = EX + d * PX * math.cos(ang), EY - d * PX * math.sin(ang); nx, ny = math.sin(ang), math.cos(ang)      # empurra por baixo
    seta(ctx, x + nx * (tam + 34), y + ny * (tam + 34), x + nx * 34, y + ny * 34, c, lw=24)
    if valor:
        texto(ctx, valor, min(max(x + nx * (tam + 90), 170), 880), y + ny * (tam + 100), 92, c, contorno=16)


def porta(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'frente'); k = ease_out_cubic(t / .7); d = v.get('d', 75)
    raiox_fundo(ctx, W, H, t) if m == 'conta' else fundo(ctx, W, H, 'noite1', '#1E5AA8' if m in ('frente', 'gangorra') else 'roxo', t=t, bolinhas=m not in ('frente', 'gangorra'))
    if m == 'frente':
        ctx.rectangle(0, 1160, W, H); preencher(ctx, '#4A3560', lw=8)
        ctx.rectangle(400, 420, 420, 740); preencher(ctx, '#C98B4E', lw=12)
        for y in (470, 800):
            ctx.rectangle(445, y, 330, 260); preencher(ctx, None, lw=7, stroke=(.08, .07, .16, .5))
        for y in (520, 1040):
            ctx.rectangle(384, y, 34, 80); preencher(ctx, 'cinza', lw=7)
        ctx.arc(780, 800, 24 * (1 + .2 * math.sin(t * 6)), 0, 2 * math.pi); preencher(ctx, 'amarelo', lw=8)
        texto(ctx, 'dobradiça', 370, 640, 50, 'ciano', ancora='direita', contorno=10); boneco(ctx, 960, 1160, 420, 'surpreso', None, t)
    elif m == 'cima':
        _planta(ctx, .75 * ease_in_out(clamp((t - .3) / 1.2)) if v.get('gira') else 0); texto(ctx, 'A PORTA VISTA DE CIMA', CX, 1060, 56, 'branco', contorno=12)
        texto(ctx, 'dobradiça', EX + 20, EY + 100, 54, 'amarelo', contorno=10)
    elif m == 'empurra':
        a = 0 if d == 0 else (.03 if v.get('_dura') else .32) * ease_in_out(clamp((t - .5) / 1.0)); _planta(ctx, a)
        _mao(ctx, d, a, v.get('tam', 90), 'vermelho' if d < 75 else 'verde', v.get('valor', ''))
        if v.get('medida'):
            seta(ctx, EX + d * PX / 2, EY - 330, EX, EY - 330, 'ciano', lw=10); seta(ctx, EX + d * PX / 2, EY - 330, EX + d * PX, EY - 330, 'ciano', lw=10)
            texto(ctx, f'{d} cm', max(EX + d * PX / 2, 260), EY - 400, 84, 'ciano', contorno=14)
        if d == 0:
            texto(ctx, 'NÃO GIRA', CX + 60, 1080, 120, 'vermelho', contorno=20)
    elif m == 'compara':
        for y, dd, c, val, tam in ((640, 75, 'verde', '2 kgf', 80), (1010, 15, 'vermelho', '10 kgf', 160)):
            ctx.save(); ctx.translate(0, y - EY); _planta(ctx, 0); _mao(ctx, dd, 0, tam * k + 8, c); ctx.restore(); texto(ctx, val, 520 if dd == 15 else 690, y + 100, 100, c, contorno=16)
    elif m == 'conta':
        for y, a, b, c in ((640, '2 kgf', '75 cm', 'verde'), (900, '10 kgf', '15 cm', 'vermelho')):
            texto(ctx, a, 300, y, 104, c, contorno=16, largura_max=360); texto(ctx, '×', 530, y, 84, 'branco', contorno=12); texto(ctx, b, 760, y, 104, 'ciano', contorno=16, largura_max=360)
            if v.get('igual') and t > .5:
                texto(ctx, '= ' + v['igual'], CX, y + 105, 84 * pop(t - .5, .3), 'amarelo', contorno=16)
        texto(ctx, 'FORÇA × DISTÂNCIA', CX, 440, 74, 'branco', contorno=12); texto(ctx, 'empurrando em ângulo reto (90°)', CX, 520, 46, 'branco', contorno=10)
        if v.get('si') and t > .9:
            texto(ctx, 'ou ' + v['si'], CX, 1120, 58, 'branco', contorno=12)
    elif m == 'arco':
        a = .7 * ease_in_out(clamp((t - .2) / 1.2)); _planta(ctx, a)
        for dd, c in ((75, 'verde'), (15, 'vermelho')):
            ctx.new_path(); ctx.arc_negative(EX, EY, dd * PX, 0, -max(a, .02)); preencher(ctx, None, lw=16, stroke=cor(c))
        texto(ctx, 'anda mais, força menor', 640, 1000, 58, 'verde', contorno=12); texto(ctx, 'anda menos, força maior', 640, 1090, 58, 'vermelho', contorno=12)
    elif m == 'chave':
        g = .25 - .5 * ease_in_out(clamp(t / 1.4)); ctx.save(); ctx.translate(250, 780); ctx.rotate(g)
        ret_arredondado(ctx, 0, -34, 640, 68, 30); preencher(ctx, 'cinza', lw=10); ctx.arc(0, 0, 105, 0, 2 * math.pi); preencher(ctx, 'cinza', lw=10); ctx.restore()
        ctx.save(); ctx.translate(250, 780); ctx.rotate(g); ctx.move_to(62, 0)
        for i in range(1, 6):
            ctx.line_to(62 * math.cos(i * math.pi / 3), 62 * math.sin(i * math.pi / 3))
        ctx.close_path(); preencher(ctx, 'amarelo', lw=9); ctx.restore()
        x, y = 250 + 600 * math.cos(g), 780 + 600 * math.sin(g); seta(ctx, x, y + 230, x, y + 60, 'verde', lw=24)
    elif m == 'gangorra':
        ctx.rectangle(0, 1160, W, H); preencher(ctx, '#3A9A4A', lw=8); g = .05 * math.sin(t * 3); ctx.move_to(420, 960); ctx.line_to(340, 1160); ctx.line_to(500, 1160); ctx.close_path(); preencher(ctx, 'laranja', lw=9)
        ctx.save(); ctx.translate(420, 950); ctx.rotate(g); ctx.rectangle(-300, -20, 860, 40); preencher(ctx, '#C98B4E', lw=9)
        boneco(ctx, -170, -20, 420, 'feliz', None, t); boneco(ctx, 510, -20, 210, 'feliz', None, t + 1, cor_corpo='rosa'); ctx.restore()
        texto(ctx, 'perto', 250, 1220, 60, 'ciano', contorno=12); texto(ctx, 'longe', 900, 1220, 60, 'rosa', contorno=12)
    _tela(ctx, v, t, y=290)
