"""Quadros de detalhe por cima do mundo: cada um explica uma conta ou uma coisa pequena demais para aparecer no corte."""
import math
import random

from ..producao.cenas_junta import carro
from ..producao.desenho import boneco, clamp, cor, ease_in_out, ease_out_back, preencher, ret_arredondado, seta, set_cor, texto

INK = (.08, .07, .16)


def _moldura(ctx, x, y, w, h, t, titulo, desenho):
    q = ease_out_back(clamp(t / .4)); ctx.save(); ctx.translate(x, y); ctx.scale(q, q)
    ret_arredondado(ctx, -w / 2 + 10, -h / 2 + 12, w, h, 34); set_cor(ctx, (0, 0, 0, .35)); ctx.fill()
    ret_arredondado(ctx, -w / 2, -h / 2, w, h, 34); preencher(ctx, '#F4F1E6', lw=10)
    ctx.save(); ret_arredondado(ctx, -w / 2 + 6, -h / 2 + 6, w - 12, h - 12, 28); ctx.clip(); desenho(ctx, w, h); ctx.restore()
    if titulo:
        ret_arredondado(ctx, -w / 2 + 24, -h / 2 - 30, w - 48, 62, 18); preencher(ctx, '#1B1340', lw=7); texto(ctx, titulo, 0, -h / 2 + 1, 34, 'amarelo', contorno=0, largura_max=w - 90)
    ctx.restore()


def encaixe(ctx, t, dur):
    def d(c, w, h):
        k = ease_in_out(clamp((t - .6) / max(1, dur * .5)))
        for i, tom in enumerate(('#9FB2C8', '#7D93AD', '#9FB2C8')):
            dx = -230 + i * 190 + (1 - k) * 230 * (i == 2); dy = (1 - k) * -60 * (i == 2); s = 1 if i % 2 else -1
            c.move_to(dx - 80, dy + s * -66); c.line_to(dx - 40, dy + s * -66); c.line_to(dx + 40, dy + s * 66); c.line_to(dx + 96, dy + s * 66)
            set_cor(c, INK); c.set_line_width(42); c.stroke_preserve(); set_cor(c, tom); c.set_line_width(26); c.stroke()
        for i in range(2):
            x = -134 + i * 190; y = 66 if i == 0 else -66; y = -66 * (1 if i == 0 else -1) * -1
            if i == 0 or k > .96:
                c.arc(x, (-66 if i == 0 else 66), 30, 0, 7); set_cor(c, 'vermelho'); c.set_line_width(7); c.stroke()
        texto(c, 'visto de cima', 0, h / 2 - 44, 34, '#5A5F78', contorno=0)
    _moldura(ctx, 1380, 420, 680, 420, t, 'O ENCAIXE DAS CHAPAS', d)


def carros(ctx, t, dur):
    def d(c, w, h):
        c.rectangle(-w / 2, h / 2 - 78, w, 80); set_cor(c, '#C9CEDB'); c.fill()
        ret_arredondado(c, -84, h / 2 - 92, 168, 26, 6); preencher(c, '#FF5D8F', lw=6); texto(c, '1 m²', 190, h / 2 - 46, 44, '#1B1340', contorno=0)
        cores = ('vermelho', 'ciano', 'amarelo', 'verde', 'roxo', 'laranja', 'rosa', 'azul', 'branco', 'cinza')
        for i in range(10):
            q = clamp((t - .35 - i * .22) / .22)
            if q > 0:
                carro(c, 5 * math.sin(i * 2.1 + t * 2) * i / 5, h / 2 - 90 - i * 50 - (1 - q) ** 2 * 420, 128, cores[i])
        n = int(clamp((t - .35) / 2.2) * 10); texto(c, f'{n}', -210, -40, 130, '#FF3B3B', contorno=0); texto(c, 'carros', -210, 52, 44, '#1B1340', contorno=0)
    _moldura(ctx, 1390, 440, 620, 700, t, '10 TONELADAS', d)


def pesos(ctx, t, dur):
    def d(c, w, h):
        k = ease_in_out(clamp((t - .4) / 1.2))
        for x, v, tom, r, cima in ((-150, 13, '#FF3B3B', 'água', True), (150, 7.2, '#5A5F78', 'tampa', False)):
            a = v * 21 * k; ret_arredondado(c, x - 70, 150 - a, 140, a, 10); preencher(c, tom, lw=7)
            if k > .5:
                seta(c, x, 110, x, 150 - a + 46, 'branco', lw=18) if cima else seta(c, x, 150 - a + 30, x, 120, 'branco', lw=18)
            texto(c, f'{v:.0f} t', x, 150 - a - 44, 62, tom, contorno=0); texto(c, r, x, 192, 42, '#1B1340', contorno=0)
    _moldura(ctx, 1420, 420, 640, 560, t, 'EM CADA METRO QUADRADO', d)


def grossa(ctx, t, dur):
    def d(c, w, h):
        k = ease_in_out(clamp((t - .4) / 1.4)); a = 428 * k
        c.rectangle(-170, 210 - a, 190, a); preencher(c, '#D3D7E2', lw=8); rnd = random.Random(3)
        for _ in range(70):
            x, y = rnd.uniform(-160, 10), 210 - rnd.uniform(6, 420)
            if y > 214 - a:
                c.arc(x, y, rnd.uniform(4, 10), 0, 7); set_cor(c, '#A9AFC0'); c.fill()
        c.move_to(62, 210); c.line_to(62, 210 - a); set_cor(c, '#FF3B3B'); c.set_line_width(8); c.stroke(); texto(c, '7,1 m', 160, 0, 66, '#FF3B3B', contorno=0)
        boneco(c, -230, 212, 102, 'surpreso', None, t, 'ciano', epi=True)
    _moldura(ctx, 1420, 430, 640, 560, t, 'SÓ PARA FAZER PESO', d)


def sangue(ctx, t, dur):
    def d(c, w, h):
        c.rectangle(-w / 2, -h / 2, w, h); set_cor(c, '#B8324A'); c.fill(); rnd = random.Random(7)
        for i in range(26):
            x = (rnd.uniform(0, w) + t * 60) % (w + 80) - w / 2 - 40; y = rnd.uniform(-h / 2, h / 2); c.save(); c.translate(x, y); c.rotate(t * .5 + i); c.scale(1.3, .9); c.arc(0, 0, 30, 0, 7); c.restore(); preencher(c, '#E0526A', lw=5)
            c.arc(x, y, 11, 0, 7); set_cor(c, '#B8324A'); c.fill()
        k = ease_in_out(clamp((t - 1) / max(1.5, dur * .6)))
        for i in range(24):
            x, y = rnd.uniform(-w / 2 + 30, w / 2 - 30), rnd.uniform(-h / 2 + 40, h / 2 - 30); r = (6 + 34 * k * rnd.uniform(.4, 1)) * clamp(k * 30 - i + 1); y -= 14 * math.sin(t * 2 + i)
            if r > 1:
                c.arc(x, y, r, 0, 7); set_cor(c, (1, 1, 1, .35)); c.fill_preserve(); set_cor(c, 'branco'); c.set_line_width(5); c.stroke(); c.arc(x - r * .3, y - r * .3, r * .2, 0, 7); set_cor(c, 'branco'); c.fill()
    _moldura(ctx, 1390, 430, 660, 560, t, 'BOLHAS DE NITROGÊNIO', d)


def emily(ctx, t, dur):
    def d(c, w, h):
        c.rectangle(-w / 2, -h / 2, w, h); set_cor(c, '#E9C99A'); c.fill(); c.rectangle(-w / 2, 130, w, h); set_cor(c, '#8A5A33'); c.fill()
        c.rectangle(-w / 2 + 40, -170, 190, 190); preencher(c, '#F7D9A0', lw=10)      # janela com a torre
        c.rectangle(-w / 2 + 84, -110, 26, 126); c.rectangle(-w / 2 + 160, -110, 26, 126); c.rectangle(-w / 2 + 76, -126, 118, 22); set_cor(c, '#7E6A52'); c.fill()
        boneco(c, -w / 2 + 150, 176, 250, 'triste', None, t, 'cinza')      # Washington, atrás do cobertor
        ret_arredondado(c, -w / 2 + 30, 62, 300, 120, 20); preencher(c, '#6E5A8C', lw=8); ret_arredondado(c, -w / 2 + 12, -6, 36, 196, 10); preencher(c, '#5E3A1E', lw=7)
        x = 70 + 110 * ease_in_out(clamp((t - 1.2) / max(1, dur * .6))); y = 196
        c.move_to(x - 30, y - 150); c.line_to(x + 30, y - 150); c.line_to(x + 92, y + 6); c.line_to(x - 92, y + 6); c.close_path()
        by = y + math.sin(t * 5) * 3.1      # o cabelo acompanha o balanço do boneco
        c.arc(x, by - 262, 26, 0, 7); preencher(c, '#5E3A1E', lw=7); c.arc(x, by - 204, 64, 0, 7); preencher(c, '#5E3A1E', lw=7)
        boneco(c, x, y, 260, 'falando', None, t, '#2F5FA8')
        c.arc(x, by - 206, 60, math.pi * 1.04, math.pi * 1.96); c.curve_to(x + 40, by - 246, x - 40, by - 246, x - 59, by - 214); c.close_path(); preencher(c, '#5E3A1E', lw=6)
        c.move_to(x - 40, y - 128); c.line_to(x + 40, y - 128); c.line_to(x + 96, y + 4); c.line_to(x - 96, y + 4); c.close_path(); preencher(c, '#2F5FA8', lw=8)
        c.save(); c.translate(x + 74, y - 128); c.rotate(.08 * math.sin(t * 3)); c.rectangle(-36, -48, 74, 92); preencher(c, 'branco', lw=6)
        for i in range(4):
            c.move_to(-22, -28 + i * 18); c.line_to(24, -28 + i * 18)
        set_cor(c, '#3A6BFF'); c.set_line_width(5); c.stroke(); c.restore()
    _moldura(ctx, 1370, 430, 720, 560, t, 'EMILY ROEBLING', d)


def cristal(ctx, t, dur):
    def d(c, w, h):
        c.rectangle(-w / 2, -h / 2, w, h); set_cor(c, '#2E6FB0'); c.fill(); rnd = random.Random(15); k = ease_in_out(clamp((t - .8) / max(2, dur * .65)))
        for gx, gy, r in ((-210, -90, 92), (40, -130, 74), (220, 20, 100), (-70, 110, 108), (-290, 150, 70), (260, 200, 60)):
            for i in range(34):
                a = rnd.uniform(0, 6.3); L = rnd.uniform(60, 150) * k; w2 = rnd.uniform(4, 9)
                c.move_to(gx + r * .8 * math.cos(a), gy + r * .8 * math.sin(a)); c.line_to(gx + (r + L) * math.cos(a), gy + (r + L) * math.sin(a)); set_cor(c, cor('#E9F2FF' if i % 2 else '#BFD8F5', .92)); c.set_line_width(w2); c.stroke()
            n = 9
            for j in range(n):
                a = j / n * 6.283; rr = r * rnd.uniform(.86, 1.05); (c.line_to if j else c.move_to)(gx + rr * math.cos(a), gy + rr * math.sin(a))
            c.close_path(); preencher(c, rnd.choice(['#C79A5B', '#8D93A8', '#A3A9BD']), lw=7)
        for i in range(20):
            x, y = rnd.uniform(-w / 2, w / 2), rnd.uniform(-h / 2, h / 2); a = 1 - k
            if a > .05:
                c.arc(x + 8 * math.sin(t * 3 + i), y, 13 * a + 3, 0, 7); set_cor(c, cor('ciano', .8 * a)); c.fill()
    _moldura(ctx, 1380, 430, 700, 600, t, 'POR DENTRO DO CONCRETO', d)


def conferencia(ctx, t, dur):
    def d(c, w, h):
        c.rectangle(-w / 2, 170, w, h); set_cor(c, '#C9CEDB'); c.fill()
        for i in range(6):           # gaiola de ferro
            q = clamp((t - .3 - i * .12) / .3); c.move_to(-250 + i * 40, 170); c.line_to(-250 + i * 40, 170 - 330 * q); set_cor(c, '#B0531F'); c.set_line_width(9); c.stroke()
        for i in range(8):
            q = clamp((t - .9 - i * .1) / .25); c.move_to(-262, 140 - i * 42); c.line_to(-262 + 224 * q, 140 - i * 42); set_cor(c, '#E07B39'); c.set_line_width(8); c.stroke()
        for i in range(4):           # forma de madeira
            q = ease_in_out(clamp((t - 1.8 - i * .2) / .35)); c.rectangle(10 + i * 30, 170 - 300 * q, 26, 300 * q); preencher(c, '#D9953F', lw=6)
        boneco(c, 220, 172, 220, 'falando', None, t, 'verde', vira=-1, epi=True); ret_arredondado(c, 128, 10, 62, 80, 8); preencher(c, 'branco', lw=6)
        for i in range(3):
            if t > 2.4 + i * .5:
                y = 30 + i * 21; c.move_to(140, y); c.line_to(147, y + 8); c.line_to(162, y - 8); set_cor(c, '#3FA34D'); c.set_line_width(6); c.stroke()
    _moldura(ctx, 1360, 430, 700, 560, t, 'FERRO, FORMA E CONFERÊNCIA', d)


def pancadas(ctx, t, dur):
    def d(c, w, h):
        for i, (nome, n, tom) in enumerate((('lama', 2, '#7F5A46'), ('areia firme', 30, '#C79A5B'), ('quase rocha', 50, '#5A5F78'))):
            q = ease_in_out(clamp((t - .5 - i * max(.9, dur * .22)) / .9)); y = -140 + i * 140
            texto(c, nome, -w / 2 + 40, y, 40, '#1B1340', ancora='esquerda', contorno=0); ret_arredondado(c, -60, y - 34, max(4, 5.4 * n * q), 68, 10); preencher(c, tom, lw=6)
            if q > .1:
                texto(c, f'{round(n * q)}' + ('+' if n == 50 and q > .99 else ''), -60 + 5.4 * n * q + (76 if n == 50 else 50), y, 54, '#1B1340', contorno=0)
        texto(c, 'pancadas para entrar 30 cm (exemplo)', 0, h / 2 - 46, 30, '#5A5F78', contorno=0)
    _moldura(ctx, 1400, 440, 720, 560, t, 'QUANTAS PANCADAS?', d)


INSETS = {f.__name__: f for f in (encaixe, carros, pesos, grossa, sangue, emily, cristal, conferencia, pancadas)}
