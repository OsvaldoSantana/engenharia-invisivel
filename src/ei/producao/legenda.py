"""Legenda palavra por palavra: blocos de até 3 palavras, palavra falada em destaque."""
from .desenho import largura_texto, texto

Y_LEGENDA = 1350
TAM = 96
MAX_CHARS = 16


def blocos(palavras):
    """palavras: [(p, t0, t1)] → [[(p, t0, t1), ...], ...] com até 3 palavras e ~16 caracteres."""
    out, atual = [], []
    for w in palavras:
        cand = ' '.join(x[0] for x in atual + [w])
        fecha_frase = atual and atual[-1][0][-1:] in '.?!:,'
        if atual and (len(atual) >= 3 or len(cand) > MAX_CHARS or fecha_frase):
            out.append(atual); atual = []
        atual.append(w)
    if atual:
        out.append(atual)
    return out


def desenhar(ctx, grupos, t, largura):
    """Desenha o bloco ativo no instante t (segundos desde o início da cena)."""
    ativo = None
    for g in grupos:
        if g[0][1] - 0.05 <= t < g[-1][2] + 0.05:
            ativo = g
    if ativo is None:
        # entre blocos: mantém o último já falado, para não piscar
        passados = [g for g in grupos if g[0][1] <= t]
        if not passados:
            return
        ativo = passados[-1]
    pals = [w[0].upper() for w in ativo]
    larg = [largura_texto(ctx, p, TAM) for p in pals]
    esp = TAM * .42 + .05 * max(larg)      # a palavra falada cresce 10%: sem esta folga ela encosta na vizinha
    total = sum(larg) + esp * (len(pals) - 1)
    escala = min(1.0, (largura - 200) / total) if total else 1
    x = largura / 2 - total * escala / 2
    for p, w, (_, t0, t1) in zip(pals, larg, ativo):
        falando = t0 <= t < t1 + 0.04
        tam = TAM * escala * (1.1 if falando else 1.0)
        texto(ctx, p, x + w * escala / 2, Y_LEGENDA, tam, 'amarelo' if falando else 'branco', contorno=20 * escala)
        x += (w + esp) * escala
