"""Abertura limpa: a cena 0 dos vídeos de direção rigor, sem o que atrasa quem acabou de chegar.

Por que existe (docs/DESEMPENHO_2027-01-01.md): os 7 Reels com a cena 0 em papel claro, etiquetas, faixa e mascote
tiveram de 41,6% a 65,7% de saída nos 3 primeiros segundos; os 18 de fundo escuro, um objeto e uma pergunta, de 20,2%
a 42,9%. É associação, não prova: o experimento E2 mede. Da cena 1 em diante a direção rigor segue inteira.

O que fica: o objeto pela geometria real. O que sai só da cena 0: etiqueta, número da cena, faixa, @ e Capitão.
Opt-in por cena: ``visual.abertura == 'limpa'``. O nome começa com ``rigor`` para entrar no hash só de quem o importa.
"""
import math

import cairocffi as cairo

from . import H, W
from .desenho import cor, preencher, set_cor, texto

CHAO = 1240
AMARELO = '#FFD23F'


def limpa(v):
    return v.get('abertura') == 'limpa'


def palco(ctx, v):
    """Fundo escuro em degradê e chão liso, como nas aberturas que mais seguraram gente."""
    g = cairo.LinearGradient(0, 0, 0, CHAO)
    g.add_color_stop_rgb(0, *cor('#1D1340')); g.add_color_stop_rgb(1, *cor('#1F4E8F'))
    ctx.set_source(g); ctx.paint()
    ctx.rectangle(0, CHAO, W, H - CHAO); preencher(ctx, '#2E2A52', lw=0)
    ctx.move_to(0, CHAO); ctx.line_to(W, CHAO); set_cor(ctx, '#171233'); ctx.set_line_width(10); ctx.stroke()


def titulo(ctx, v, t):
    """A pergunta inteira na tela desde o primeiro quadro, com um pulso curto no começo."""
    k = 1 + .10 * max(0.0, 1 - t / .25)
    ctx.save(); ctx.translate(W / 2, 250); ctx.scale(k, k)
    texto(ctx, v['titulo_abertura'], 0, 0, 120, AMARELO, largura_max=860)
    ctx.restore()


def tranco(t, inicio=0.0, forca=.07, ritmo=11.0, queda=2.2):
    """Oscilação amortecida: o objeto reage ao peso já no primeiro segundo."""
    u = t - inicio
    return 0.0 if u < 0 else forca * math.exp(-queda * u) * math.cos(ritmo * u)
