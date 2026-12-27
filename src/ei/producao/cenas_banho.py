"""Chuveiros ligados juntos. Modos: predio, cidade, um, leds, casas, dez, conta, torre, rede, relogio, grade, noite, usina, sobe, itaipus, agenda. Escala da torre: 2 px por milhão de kW."""
import math

from . import W, H
from .desenho import boneco, clamp, cor, ease_in_out, ease_out_cubic, fundo, pop, preencher, raiox_fundo, ret_arredondado, set_cor, seta, texto

CX, PI2 = W / 2, 2 * math.pi
AGUA = '#8FE3FF'


def _ducha(ctx, x, y, s, t, on=1.0, c='branco', jato=1.0):
    """(x, y) = centro da ducha; s = largura. Cano sobe para a parede."""
    lw = max(3, s * .05)
    if on > .02:
        for i in range(7):
            dx = (i - 3) * s * .12; L = s * jato
            ctx.move_to(x + dx, y + s * .2); ctx.line_to(x + dx * 1.35, y + s * .2 + L * on); ctx.set_dash([s * .16, s * .1], -t * s * 3.2); preencher(ctx, None, lw=max(2.5, s * .05), stroke=cor(AGUA)); ctx.set_dash([])
    ctx.move_to(x, y - s * .15); ctx.curve_to(x, y - s * .55, x + s * .15, y - s * .6, x + s * .62, y - s * .6); preencher(ctx, None, lw=s * .17); ctx.move_to(x, y - s * .15); ctx.curve_to(x, y - s * .55, x + s * .15, y - s * .6, x + s * .62, y - s * .6); preencher(ctx, None, lw=s * .1, stroke=cor('cinza'))
    ctx.move_to(x - s * .28, y - s * .24); ctx.line_to(x + s * .28, y - s * .24); ctx.line_to(x + s * .48, y + s * .1); ctx.line_to(x - s * .48, y + s * .1); ctx.close_path(); preencher(ctx, c, lw=lw * 1.4)
    ret_arredondado(ctx, x - s * .5, y + s * .06, s, s * .13, s * .05); preencher(ctx, 'cinza', lw=lw * 1.2)
    ctx.arc(x, y - s * .07, s * .07, 0, PI2); preencher(ctx, 'vermelho' if on > .3 else '#59607A', lw=lw * .7)


def _banhista(ctx, x, y, s, t, exp='feliz', c='ciano'):
    boneco(ctx, x, y, s, exp, None, t, cor_corpo=c)
    ctx.new_path(); ctx.arc(x, y - .86 * s + math.sin(t * 5) * s * .012, .19 * s, math.pi, PI2); ctx.close_path(); preencher(ctx, 'rosa', lw=max(4, s * .022))


def _casa(ctx, x, y, s, luz=True, c='#E8EBF5', telha='laranja'):
    lw = max(3, s * .04); ctx.rectangle(x - s * .4, y - s * .5, s * .8, s * .5); preencher(ctx, c, lw=lw); ctx.move_to(x - s * .52, y - s * .48); ctx.line_to(x, y - s * .92); ctx.line_to(x + s * .52, y - s * .48); ctx.close_path(); preencher(ctx, telha, lw=lw)
    ctx.rectangle(x - s * .28, y - s * .36, s * .22, s * .2); preencher(ctx, 'amarelo' if luz else '#2A3050', lw=lw * .8); ctx.rectangle(x + s * .06, y - s * .34, s * .2, s * .34); preencher(ctx, '#7A4A2A', lw=lw * .8)


def _turbina(ctx, x, y, r, a, c='ciano'):
    ctx.arc(x, y, r, 0, PI2); preencher(ctx, '#0B3A5C', lw=r * .08, stroke=cor(c)); ctx.save(); ctx.translate(x, y); ctx.rotate(a)
    for i in range(7):
        ctx.rotate(PI2 / 7); ctx.move_to(r * .2, 0); ctx.curve_to(r * .4, -r * .32, r * .7, -r * .3, r * .88, -r * .02); ctx.curve_to(r * .65, -r * .06, r * .45, r * .02, r * .2, r * .12); ctx.close_path(); preencher(ctx, c, lw=r * .035)
    ctx.restore(); ctx.arc(x, y, r * .22, 0, PI2); preencher(ctx, 'branco', lw=r * .06)


def _torre_fio(ctx, x, y, h):
    for a, b in (((-.2, 0), (-.05, -1)), ((.2, 0), (.05, -1)), ((-.3, -.78), (.3, -.78)), ((-.15, -.3), (.1, -.65)), ((.15, -.3), (-.1, -.65))):
        ctx.move_to(x + a[0] * h, y + a[1] * h); ctx.line_to(x + b[0] * h, y + b[1] * h); preencher(ctx, None, lw=h * .035, stroke=cor('cinza'))


def _predio(ctx, t, v):
    fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False); fim = v.get('final'); ctx.rectangle(0, 1190, W, H); preencher(ctx, '#2C2450', lw=8)
    ctx.rectangle(80, 400, 920, 800); preencher(ctx, '#C9CEE0', lw=14); cs = ('ciano', 'laranja', 'verde', 'amarelo', 'roxo', 'ciano')
    for i in range(6):
        l, c = divmod(i, 3); x, y = 110 + c * 292, 430 + l * 385; on = clamp((t - .12 * i) / .25); liga = on if not fim else 1.0
        ctx.rectangle(x, y, 276, 350); preencher(ctx, cor('#1D2547') if liga < .5 else cor('#2F78B8'), lw=8)
        for j in range(1, 5):
            ctx.rectangle(x + 4, y + j * 70, 268, 3); set_cor(ctx, (1, 1, 1, .5)); ctx.fill()
        seco = fim and i != 4      # no fim, só um continua no banho
        _ducha(ctx, x + 130, y + 88, 120, t + i, 0 if seco else liga, 'branco', 1.6)
        _banhista(ctx, x + 130, y + 344, 215, t + i * .7, ('desdem' if seco else 'feliz') if fim else ('surpreso' if i % 2 else 'feliz'), cs[i])


def _cidade(ctx, t):
    fundo(ctx, W, H, '#0A0A24', '#26347A', t=t, bolinhas=False); ap = clamp((t - 1.0) / .7)
    ctx.rectangle(0, 1120, W, H); preencher(ctx, '#171536', lw=8)
    hs = (420, 610, 330, 700, 480, 560); xs = (105, 280, 450, 610, 790, 960)
    for i, (x, h) in enumerate(zip(xs, hs)):
        ctx.rectangle(x - 78, 1120 - h, 156, h); preencher(ctx, '#3A4378', lw=9)
        for r in range(int(h // 90)):
            for c in range(3):
                ac = (i * 5 + r * 3 + c * 7) % 11 / 11 > ap or ap == 0; pisca = .5 < t < 1.1 and int(t * 16 + i + r) % 3 == 0
                ctx.rectangle(x - 60 + c * 44, 1120 - h + 26 + r * 88, 32, 46); set_cor(ctx, cor('amarelo') if ac and not pisca else cor('#1A1D3F')); ctx.fill()
    if t > 1.2:
        texto(ctx, 'APAGOU!', CX, 330, 150 * pop(t - 1.2, .3), 'vermelho', contorno=22)
    else:
        texto(ctx, 'LIGA TUDO!', CX, 330, 130, 'amarelo', contorno=20)


def _torre(ctx, t, v):
    fundo(ctx, W, H, 'noite1', 'roxo', t=t); base = 1120; cols = v['cols']; esc = 2.0 if len(cols) > 1 else 4.2; xs = {1: (CX,), 2: (300, 770)}[len(cols)]
    ctx.rectangle(0, base, W, H); preencher(ctx, '#2C2450', lw=8); D = {'r': ('recorde', 112.186, 'amarelo', 'RECORDE'), 'b': ('banho', 305.3, 'ciano', 'BANHO'), 'u': ('usinas', 274.478, 'laranja', 'TODAS AS USINAS')}
    for i, (q, x) in enumerate(zip(cols, xs)):
        chave, val, c, nome = D[q]; novo = q == 'b' or len(cols) == 1 or q == 'u'; k = ease_out_cubic((t - (.5 if q == 'b' and 'u' in cols else .1)) / 1.0) if novo else 1; h = max(4, val * esc * k)
        ctx.rectangle(x - 130, base - h, 260, h); preencher(ctx, c, lw=12)
        if q == 'b':
            for j in range(int(h // 90)):
                _ducha(ctx, x, base - 45 - j * 90, 62, t + j, .5, 'branco', .35)
        texto(ctx, v[chave].split()[0], x, base - h - 125, 120, c, contorno=18); texto(ctx, 'milhões de kW', x, base - h - 45, 50, 'branco', contorno=11)
        texto(ctx, nome, x, base + 60, 60, c, contorno=13, largura_max=470)
    if v.get('mes'):
        texto(ctx, v['mes'], CX, base - 60, 46, 'branco', contorno=11); texto(ctx, 'O BRASIL INTEIRO', CX, 330, 96, 'branco', contorno=16)
        for i in range(8):
            if t > .3 + i * .1:
                lx = 90 + (i % 2) * 150 + (i // 4) * 660; _casa(ctx, lx, base - (i // 2 % 2) * 190, 150 * min(1.1, pop(t - .3 - i * .1, .3)), int(t * 3 + i) % 4 != 0)
    elif 'r' in cols:
        for n in (1, 2):
            if t > .3 + .4 * n:
                y = base - 112.186 * esc * n; ctx.move_to(440 if n == 1 else 600, y); ctx.line_to(940, y); ctx.set_dash([26, 18]); preencher(ctx, None, lw=9, stroke=cor('vermelho')); ctx.set_dash([]); texto(ctx, f'{n}×', 990, y, 66, 'vermelho', contorno=13)
    else:
        y = base - 274.478 * esc; ctx.move_to(150, y); ctx.line_to(1000, y); ctx.set_dash([26, 18]); preencher(ctx, None, lw=9, stroke=cor('vermelho')); ctx.set_dash([])


def _rede(ctx, t, perde):
    raiox_fundo(ctx, W, H, t); f = 1 - .75 * ease_in_out(clamp((t - .6) / 2.2)) if perde else 1; base = 900
    ang = t * 5 if not perde else 5 * (t if t < .6 else .6 + (t - .6) - .75 * (min(t - .6, 2.2) ** 2 / 4.4 + max(0, t - 2.8)))
    xs = (440, 660, 830) if not perde else (400, 580, 745)
    for x in xs[:2]:
        _torre_fio(ctx, x, base, 330)
    for y0, dy in ((base - 262, 0), (base - 262, 34)):
        ctx.move_to(280, base - 170 + dy * .3)
        for a, b in ((280, xs[0]), (xs[0], xs[1]), (xs[1], xs[2])):
            ya, yb = (base - 170 if a == 280 else y0), (base - 190 if b == xs[2] else y0); ctx.move_to(a, ya + dy * .3); ctx.curve_to(a + 60, ya + 40, b - 60, yb + 40, b, yb + dy * .3); preencher(ctx, None, lw=7, stroke=cor('raiox_linha', .6))
    _turbina(ctx, 185, base - 130, 145, ang, 'ciano' if not perde or t < 1.4 else 'vermelho')
    for i in range(5):
        u = (t * (.6 if not perde else .6 * f + .1) + i / 5) % 1; x = 330 + (xs[2] - 350) * u; ctx.arc(x, base - 225, 15, 0, PI2); preencher(ctx, 'amarelo', lw=5)
    if not perde:
        ctx.rectangle(820, base - 330, 210, 420); preencher(ctx, '#0B3A5C', lw=8, stroke=cor('raiox_linha')); _ducha(ctx, 915, base - 225, 125, t, 1, 'branco', 1.7); _banhista(ctx, 915, base + 82, 215, t)
        texto(ctx, 'LIGOU AQUI', 860, base + 160, 62, 'amarelo', contorno=13); texto(ctx, 'GIRA LÁ', 190, base + 90, 70, 'ciano', contorno=14); texto(ctx, 'QUASE NA HORA', CX, 380, 104, 'branco', contorno=18)
    else:
        for i in range(6):
            fora = i in (1, 3, 4) and t > 1.9 + .35 * (1, 3, 4).index(i); _casa(ctx, 800 + (i % 2) * 165, base - 190 + (i // 2) * 165, 150, not fora, '#E8EBF5' if not fora else '#3A4060', 'laranja' if not fora else '#4A4560')
        texto(ctx, 'PERDE RITMO', 230, base + 95, 60, 'vermelho', contorno=13, largura_max=400)
        if t > 2.3:
            texto(ctx, 'DESLIGA UMA PARTE', CX, 380, 92 * pop(t - 2.3, .3), 'amarelo', contorno=18)
        else:
            texto(ctx, 'CONSUMO DEMAIS', CX, 380, 92, 'vermelho', contorno=18)


def _relogio(ctx, t, dur):
    fundo(ctx, W, H, 'noite1', '#1E7A6A', t=t); x, y, r = CX, 500, 215; hora = 20 + 17 * clamp(t / max(dur, 1))      # mostrador de 24 horas
    ctx.arc(x, y, r, 0, PI2); preencher(ctx, 'branco', lw=16)
    for i in range(24):
        a = i * PI2 / 24 - math.pi / 2; k = .86 if i % 6 else .76; ctx.move_to(x + r * k * math.cos(a), y + r * k * math.sin(a)); ctx.line_to(x + r * .93 * math.cos(a), y + r * .93 * math.sin(a)); preencher(ctx, None, lw=8)
    a = -math.pi / 2 + PI2 * hora / 24; ctx.move_to(x, y); ctx.line_to(x + r * .68 * math.cos(a), y + r * .68 * math.sin(a)); preencher(ctx, None, lw=20, stroke=cor('vermelho')); ctx.arc(x, y, 24, 0, PI2); preencher(ctx, 'vermelho', lw=8)
    for bx, h0, nome, c in ((200, 7, 'CEDO', 'laranja'), (540, 12.5, 'ALMOÇO', 'verde'), (880, 20, 'NOITE', 'roxo')):
        on = min(abs(hora - h0), abs(hora - 24 - h0)) < 2.7; ctx.rectangle(bx - 145, 790, 290, 370); preencher(ctx, '#2F78B8' if on else '#1D2547', lw=9)
        _ducha(ctx, bx, 880, 120, t, 1 if on else 0, 'branco', 1.6); _banhista(ctx, bx, 1152, 230, t + h0, 'feliz' if on else 'desdem', c); texto(ctx, nome, bx, 1210, 58, 'amarelo' if on else 'branco', contorno=12)


def _barragem(ctx, t, dur):
    raiox_fundo(ctx, W, H, t); ab = .25 + .75 * ease_in_out(clamp((t - .7) / 1.5)); vel = 4 * t if t < .7 else 2.8 + 4 * (t - .7) + 3 * max(0, t - .7) ** 1.5 * .5
    ctx.rectangle(-20, 430, 420, 720); preencher(ctx, cor('oceano', .9), lw=0)
    for i in range(3):
        ctx.move_to(-20, 445 + i * 40)
        for q in range(0, 440, 20):
            ctx.line_to(q - 20, 445 + i * 40 + 8 * math.sin(q * .05 + t * 3 + i))
        preencher(ctx, None, lw=5, stroke=cor(AGUA, .6))
    ctx.move_to(340, 370); ctx.line_to(470, 370); ctx.line_to(800, 1150); ctx.line_to(340, 1150); ctx.close_path(); preencher(ctx, '#8D94AC', lw=12)      # barragem
    ctx.rectangle(-20, 1150, W + 40, H); preencher(ctx, '#3B3152', lw=10)
    p = ((330, 640), (470, 640), (640, 985), (850, 985)); esp = 104      # conduto
    for w_, c in ((esp + 22, (.08, .07, .16)), (esp, cor('#0B3A5C')), (max(8, esp * ab), cor('ciano'))):
        ctx.move_to(*p[0]); [ctx.line_to(*q) for q in p[1:]]; ctx.set_line_join(1); ctx.set_line_cap(0); ctx.set_line_width(w_); set_cor(ctx, c); ctx.stroke()
    seg = [(p[i], p[i + 1], math.dist(p[i], p[i + 1])) for i in range(3)]; tot = sum(s[2] for s in seg)
    for i in range(9):
        d = ((t * (260 + 300 * ab) + i * tot / 9) % tot)
        for a, b, L in seg:
            if d <= L:
                xx, yy = a[0] + (b[0] - a[0]) * d / L, a[1] + (b[1] - a[1]) * d / L; ctx.arc(xx, yy, 11, 0, PI2); preencher(ctx, 'branco', lw=0); break
            d -= L
    _turbina(ctx, 880, 965, 130, vel, 'amarelo'); ctx.rectangle(850, 1095, 60, 60); preencher(ctx, 'ciano', lw=0); ctx.rectangle(840, 1150, 260, 34); preencher(ctx, 'ciano', lw=0)
    hy = 640 - 60 - 110 * (ab - .25) / .75; ctx.rectangle(392, hy - 60, 30, 118); preencher(ctx, 'vermelho', lw=8)      # comporta sobe
    if ab > .3:
        seta(ctx, 480, 560, 480, 470, 'verde', lw=16)
    texto(ctx, 'ABRE A PASSAGEM', 660, 320, 76, 'verde', contorno=15, largura_max=700)
    if t > 1.6:
        texto(ctx, 'GERA MAIS', 850, 760, 84 * pop(t - 1.6, .3), 'amarelo', contorno=16)


def _dam(ctx, x, y, s, f, t):
    """Barragem de frente; f = fração acesa."""
    ctx.move_to(x - s * .5, y - s * .55); ctx.line_to(x + s * .5, y - s * .55); ctx.line_to(x + s * .42, y); ctx.line_to(x - s * .42, y); ctx.close_path(); preencher(ctx, '#59607A', lw=9)
    ctx.save(); ctx.rectangle(x - s * .5, y - s * .55, s * f, s * .56); ctx.clip(); ctx.move_to(x - s * .5, y - s * .55); ctx.line_to(x + s * .5, y - s * .55); ctx.line_to(x + s * .42, y); ctx.line_to(x - s * .42, y); ctx.close_path(); preencher(ctx, '#C9CEE0', lw=9)
    for i in range(6):
        xx = x - s * .33 + i * s * .13; ctx.move_to(xx, y - s * .4); ctx.line_to(xx, y + 4); ctx.set_dash([30, 14], -t * 130); preencher(ctx, None, lw=s * .06, stroke=cor('ciano')); ctx.set_dash([])
    ctx.restore()


def banho(ctx, t, dur, v):
    from .cenas import _tela
    m = v.get('modo', 'predio')
    if m == 'predio':
        _predio(ctx, t, v)
    elif m == 'cidade':
        _cidade(ctx, t)
    elif m == 'um':
        fundo(ctx, W, H, '#0E3A66', '#2B8AC6', t=t); _ducha(ctx, 480, 560, 420, t, ease_out_cubic(t / .4), 'branco', 1.45)
        ctx.move_to(560, 440); ctx.curve_to(720, 470, 760, 640, 1090, 640); preencher(ctx, None, lw=30); ctx.move_to(560, 440); ctx.curve_to(720, 470, 760, 640, 1090, 640); preencher(ctx, None, lw=18, stroke=cor('vermelho'))
        for i in range(4):
            u = 1 - (t * .9 + i / 4) % 1; a = (560, 440), (720, 470), (760, 640), (1090, 640); q = 1 - u; x, y = (q ** 3 * a[0][k] + 3 * q * q * u * a[1][k] + 3 * q * u * u * a[2][k] + u ** 3 * a[3][k] for k in (0, 1)); ctx.arc(x, y, 17, 0, PI2); preencher(ctx, 'amarelo', lw=5)
        texto(ctx, v['valor'], 540, 1080, 190 * pop(t - .2, .35), 'amarelo', contorno=26)
    elif m == 'leds':
        fundo(ctx, W, H, '#0A0A24', 'noite2', t=t, bolinhas=False); n = int(600 * ease_out_cubic(t / 1.6)); _ducha(ctx, 200, 1080, 190, t, 1, 'branco', .7)
        for i in range(600):
            r, c = divmod(i, 30); x, y = 90 + c * 31, 420 + r * 27; ctx.arc(x, y, 9.5, 0, PI2); set_cor(ctx, cor('amarelo') if i < n else cor('#3A3560')); ctx.fill()
        texto(ctx, '1 CHUVEIRO', 640, 1040, 88, 'branco', contorno=15); texto(ctx, '= tudo isso em led de 9 W', 640, 1135, 50, 'amarelo', contorno=11)
    elif m == 'casas':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False); z = 1.9 - 1.3 * ease_in_out(clamp(t / 2.0)); ctx.save(); ctx.rectangle(0, 400, W, 810); ctx.clip(); ctx.rectangle(0, 400, W, 900); set_cor(ctx, '#2F8F4E'); ctx.fill(); ctx.translate(CX, 830); ctx.scale(z, z); ctx.translate(-CX, -830)
        for r in range(-4, 12):
            for c in range(-5, 14):
                _casa(ctx, 60 + c * 150 + (r % 2) * 70, 500 + r * 120, 122, (r * 7 + c * 3) % 5 != 0, '#E8EBF5', ('laranja', 'vermelho', '#C98B4E')[(r + 2 * c) % 3])
        ctx.restore()
    elif m == 'dez':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False)
        for i in range(10):
            r, c = divmod(i, 5); x, y = 130 + c * 205, 690 + r * 370; tem = i < 7; k = pop(t - .25 - .12 * i, .3) if t > .25 + .12 * i else 0; _casa(ctx, x, y, 200, True, '#E8EBF5' if tem else '#9AA2BC', 'laranja' if tem else '#6B7086')
            if tem and k > .01:
                ctx.save(); ctx.translate(x, y - 50); ctx.scale(k, k); ctx.rectangle(-74, -52, 148, 98); preencher(ctx, '#2F78B8', lw=6); _ducha(ctx, -12, -14, 58, t + i, 1, 'branco', .75); ctx.restore()
        texto(ctx, '7 PRA CADA 10', CX, 330, 116, 'amarelo', contorno=20)
        texto(ctx, 'na média do Brasil', CX, 1190, 58, 'branco', contorno=12)
    elif m == 'conta':
        fundo(ctx, W, H, 'noite1', '#0E5A7A', t=t)
        for i in range(9):
            _ducha(ctx, 110 + i * 108, 320, 84, t + i, 1, 'branco', .7)
        for i, (l, nome, cc) in enumerate(zip(v['linhas'], ('casas', 'chuveiro elétrico por casa', 'cada chuveiro'), ('branco', 'ciano', 'amarelo'))):
            k = pop(t - .35 * i, .3) if t > .35 * i else 0
            if k:
                texto(ctx, l, CX, 475 + i * 168, 108 * k, cc, contorno=18); texto(ctx, nome, CX, 556 + i * 168, 50 * min(k, 1), 'branco', contorno=11)
        if t > 1.2:
            ctx.rectangle(190, 962, 700, 12); preencher(ctx, 'branco', lw=5); k = pop(t - 1.2, .35); texto(ctx, v['total'], CX, 1058, 122 * k, 'verde', contorno=22, largura_max=960); texto(ctx, v['sub'], CX, 1150, 80 * k, 'verde', contorno=16)
    elif m == 'torre':
        _torre(ctx, t, v)
    elif m == 'rede':
        _rede(ctx, t, v.get('perde'))
    elif m == 'relogio':
        _relogio(ctx, t, dur)
    elif m == 'grade':
        fundo(ctx, W, H, 'noite1', '#1E7A6A', t=t); viva = (11 + int(t / .8) * 13) % 48
        for i in range(48):
            r, c = divmod(i, 8); on = i == viva; x, y = 110 + c * 123, 480 + r * 122
            if on:
                ret_arredondado(ctx, x - 58, y - 66, 116, 126, 20); preencher(ctx, 'amarelo', lw=7)
            _ducha(ctx, x - 8, y - 4, 74, t, 1 if on else 0, 'branco' if on else '#7C86A6', .55)
    elif m == 'noite':
        k = ease_in_out(clamp(t / 3.2)); fundo(ctx, W, H, '#241A5A', '#FF8C42', t=t, bolinhas=False); ctx.arc(800, 640 + 560 * k, 120, 0, PI2); preencher(ctx, 'amarelo', lw=10); ctx.rectangle(0, 0, W, H); set_cor(ctx, (.05, .04, .2, .55 * k)); ctx.fill()
        ctx.rectangle(0, 1130, W, H); preencher(ctx, '#2C2450', lw=8); ctx.rectangle(110, 800, 560, 340); preencher(ctx, '#E8EBF5', lw=12); ctx.move_to(50, 810); ctx.line_to(230, 560); ctx.line_to(560, 560); ctx.line_to(730, 810); ctx.close_path(); preencher(ctx, '#C4573A', lw=12)
        ctx.move_to(240, 590); ctx.line_to(540, 590); ctx.line_to(620, 770); ctx.line_to(165, 770); ctx.close_path(); preencher(ctx, cor('#2F5BD0') if k < .7 else cor('#1C2452'), lw=9)
        for i in range(1, 4):
            u = i / 4; ctx.move_to(240 + 300 * u, 590); ctx.line_to(165 + 455 * u, 770); preencher(ctx, None, lw=5, stroke=cor('branco', .7))
        ctx.move_to(203, 680); ctx.line_to(580, 680); preencher(ctx, None, lw=5, stroke=cor('branco', .7))
        ctx.rectangle(160, 850, 250, 280); preencher(ctx, '#2F78B8' if k > .3 else '#59607A', lw=9); _ducha(ctx, 280, 915, 100, t, clamp((k - .3) * 5), 'branco', 1.5); _banhista(ctx, 280, 1126, 165, t); ctx.rectangle(480, 870, 140, 130); preencher(ctx, 'amarelo' if k > .3 else '#59607A', lw=9)
        if k < .75:
            seta(ctx, 770, 560 + 480 * k, 610, 640 + 60 * k, cor_seta(k), lw=16)
    elif m == 'usina':
        _barragem(ctx, t, dur)
    elif m == 'sobe':
        fundo(ctx, W, H, 'noite1', '#0E5A7A', t=t); u = ease_in_out(clamp((t - .1) / 2.0)); pts = [(100 + 8.8 * i, 1040 - 420 * ease_in_out(clamp((i - 25) / 50))) for i in range(101)]; n = max(2, int(100 * u))
        ctx.move_to(100, 1130); [ctx.line_to(*p) for p in pts[:n + 1]]; ctx.line_to(pts[n][0], 1130); ctx.close_path(); preencher(ctx, cor('ciano', .55), lw=0); ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:n + 1]]; preencher(ctx, None, lw=22, stroke=cor('ciano'))
        ctx.move_to(80, 1130); ctx.line_to(1000, 1130); preencher(ctx, None, lw=10, stroke=cor('branco')); _turbina(ctx, pts[n][0], pts[n][1], 74, t * 7, 'amarelo'); texto(ctx, 'tarde', 180, 1190, 58, 'branco', contorno=12); texto(ctx, 'noite', 900, 1190, 58, 'branco', contorno=12)
        texto(ctx, v['valor'], CX, 330, 130 * pop(t, .35), 'amarelo', contorno=22); texto(ctx, v['sub'], CX, 440, 74, 'branco', contorno=14); texto(ctx, 'HIDRELÉTRICAS', CX, 1190, 62, 'ciano', contorno=13)
    elif m == 'itaipus':
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t, bolinhas=False)
        for i, f in enumerate((1, 1, .79)):
            k = clamp((t - .15 - .35 * i) / .3)
            if k > 0:
                s = 520 * (.6 + .4 * ease_out_cubic(k)); y = 660 + 272 * i; ctx.move_to(60, y + 6); ctx.line_to(110, y - 270); ctx.line_to(970, y - 270); ctx.line_to(1020, y + 6); ctx.close_path(); preencher(ctx, '#2F7A48', lw=8); _dam(ctx, 400, y, s, f, t); texto(ctx, 'ITAIPU', 830, y - 140, 74, 'branco' if f == 1 else 'amarelo', contorno=14)
    elif m == 'agenda':
        fundo(ctx, W, H, 'noite1', 'roxo', t=t); ret_arredondado(ctx, 110, 410, 860, 780, 36); preencher(ctx, 'branco', lw=14); ret_arredondado(ctx, 400, 370, 280, 84, 26); preencher(ctx, 'cinza', lw=10); n = int(48 * ease_out_cubic(t / 1.8))
        for i in range(48):
            hh = 170 + 90 * math.exp(-((i - 28) / 9) ** 2) + 330 * math.exp(-((i - 39) / 5.5) ** 2)
            if i <= n:
                ctx.rectangle(152 + i * 16.2, 1090 - hh, 12, hh); set_cor(ctx, 'laranja' if 36 <= i <= 43 else 'azul'); ctx.fill()
        for h_, tx in ((0, '0h'), (24, '12h'), (47, '24h')):
            texto(ctx, tx, 170 + h_ * 15.6, 1135, 50, 'azul', contorno=0)
        texto(ctx, 'uma barrinha a cada meia hora', CX, 500, 48, '#3A3560', contorno=0)
        x = 158 + clamp((t - .1) / 1.8) * 760; ctx.move_to(x, 560); ctx.line_to(x, 1095); preencher(ctx, None, lw=8, stroke=cor('vermelho'))
    _tela(ctx, v, t, y=290)


def cor_seta(k):
    return 'amarelo' if k < .5 else 'laranja'
