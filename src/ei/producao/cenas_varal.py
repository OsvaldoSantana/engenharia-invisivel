"""Varal cheio de roupa molhada (EI-048) — redesenho Capitão + dinamismo.

O que mudou em relação à estreia do lote 5 (avaliação do titular:
personagem sem carisma, arte pior, vídeo menos dinâmico):

- Capitão Prancheta GRANDE (600–720 px) em cena em TODAS as cenas,
  atuando: entra pulando e fala o bordão (cena 0), aposta, duvida,
  leva susto no payoff, comemora no veredito — nunca selo no canto;
- palco inteiro (componentes.cenario palco=True): céu/telhados em
  parallax + piso em perspectiva; acabou a metade inferior vazia;
- câmera por cena (push/pull/pan/impacto) com parallax de fundo;
- física visível: flecha do fio com mola (cede e oscila quando a roupa
  cai), roupas com forma (camiseta/calça/toalha) balançando e
  esticando molhadas, gotas com gravidade e respingo na poça, fio
  vibrando sob tensão, poste fletindo, setas de tração crescendo;
- número sempre CONTANDO até o valor (10 kg, 4 m, 20 cm, 25, 250) e
  payoff grande (25 kgf ocupando a tela com raios/anéis/confete);
- fórmula corrigida na tela: 25 × 16 ÷ 1,6 = 250 (antes a cena
  mostrava "25 ÷ 16 = 250", que não fecha).

Números vêm do visual do roteiro (conferidos por fatos); constante
aqui é só proporção de desenho.
"""
import math

from . import componentes as C
from . import ritual
from .desenho import clamp, cor, ease_out_back, ease_out_cubic, pop, preencher, ret_arredondado, seta, set_cor, texto
from .mascote import mascote

CX = 540
CHAO = C.CHAO_PALCO
X0, X1, Y_FIO = 130, 950, 540
CORES_ROUPA = ['vermelho', 'ciano', 'amarelo', 'verde', 'rosa', 'laranja']
TIPOS_ROUPA = ['camiseta', 'calca', 'toalha', 'camiseta', 'vestido', 'toalha']


def _y_fio(u, flecha, t=0.0, vibra=0.0):
    """Parábola do fio + vibração de corda tensionada (modo fundamental)."""
    return (Y_FIO + flecha * (1 - (2 * u - 1) ** 2)
            + vibra * math.sin(math.pi * u) * math.sin(t * 34))


def _mola(t, alvo, inicio=0.0, rigidez=5.5):
    """Flecha cedendo sob peso: sobe até o alvo com oscilação amortecida."""
    tt = max(0.0, t - inicio)
    return alvo * (1 - math.exp(-rigidez * tt * .55)
                   * math.cos(rigidez * tt)) if tt > 0 else 0.0


def _poste(ctx, x, t, flexao=0.0):
    """Poste de madeira com travessa, gancho e flexão sob tração."""
    topo_x = x + flexao * (1 if x < CX else -1)
    ctx.move_to(x - 26, CHAO); ctx.line_to(topo_x - 20, Y_FIO - 96)
    ctx.line_to(topo_x + 20, Y_FIO - 96); ctx.line_to(x + 26, CHAO)
    ctx.close_path(); preencher(ctx, '#7A5230', lw=9)
    for i in range(3):                       # veios da madeira
        gx = x - 12 + i * 12
        ctx.move_to(gx, CHAO - 30)
        ctx.line_to(topo_x - 8 + i * 8, Y_FIO - 60)
        preencher(ctx, None, lw=4, stroke=(0, 0, 0, .25))
    ret_arredondado(ctx, topo_x - 78, Y_FIO - 118, 156, 34, 14)   # travessa
    preencher(ctx, '#8A5F38', lw=8)
    ctx.arc(topo_x, Y_FIO, 27, 0, 2 * math.pi)                    # gancho/olhal
    preencher(ctx, 'amarelo', lw=9)
    ctx.arc(topo_x, Y_FIO, 10, 0, 2 * math.pi)
    preencher(ctx, '#14102A', lw=0)
    # base: monte de terra
    ctx.save(); ctx.translate(x, CHAO + 6); ctx.scale(1, .32)
    ctx.arc(0, 0, 86, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, '#4A3560', lw=7)


def _roupa(ctx, tipo, cor_roupa, t, fase, molhada=1.0):
    """Peça de roupa pendurada pelo topo (origem = ponto no fio)."""
    estica = 1 + .10 * molhada + .03 * math.sin(t * 2.6 + fase)
    ctx.save(); ctx.scale(1, estica)
    if tipo == 'camiseta':
        ctx.move_to(-46, 6); ctx.line_to(-86, 44); ctx.line_to(-58, 92)
        ctx.line_to(-46, 76); ctx.line_to(-46, 216); ctx.line_to(46, 216)
        ctx.line_to(46, 76); ctx.line_to(58, 92); ctx.line_to(86, 44)
        ctx.line_to(46, 6); ctx.curve_to(24, 34, -24, 34, -46, 6)
        ctx.close_path(); preencher(ctx, cor_roupa, lw=8)
        ctx.arc(0, 8, 30, math.pi * .15, math.pi * .85)
        preencher(ctx, None, lw=7, stroke=(0, 0, 0, .3))
    elif tipo == 'calca':
        ctx.move_to(-52, 4); ctx.line_to(52, 4); ctx.line_to(58, 238)
        ctx.line_to(14, 238); ctx.line_to(0, 96); ctx.line_to(-14, 238)
        ctx.line_to(-58, 238); ctx.close_path()
        preencher(ctx, cor_roupa, lw=8)
        ctx.rectangle(-52, 4, 104, 30); preencher(ctx, (0, 0, 0, .22), lw=0)
    elif tipo == 'vestido':
        ctx.move_to(-34, 4); ctx.line_to(34, 4); ctx.line_to(46, 92)
        ctx.line_to(82, 232); ctx.line_to(-82, 232); ctx.line_to(-46, 92)
        ctx.close_path(); preencher(ctx, cor_roupa, lw=8)
        ctx.rectangle(-48, 88, 96, 20); preencher(ctx, (1, 1, 1, .5), lw=0)
    else:                                    # toalha com listras
        ret_arredondado(ctx, -58, 4, 116, 226, 14)
        preencher(ctx, cor_roupa, lw=8)
        for yy in (176, 202):
            ctx.rectangle(-58, yy, 116, 15)
            preencher(ctx, (1, 1, 1, .65), lw=0)
    # parte de baixo encharcada: mais escura e pesada
    ctx.save()
    ctx.rectangle(-90, 150, 180, 110); ctx.clip()
    ctx.rectangle(-90, 150, 180, 110)
    preencher(ctx, (0.05, 0.1, 0.35, .34 * molhada), lw=0)
    ctx.restore()
    ctx.restore()
    return 238 * estica                      # altura p/ a gota nascer na barra


def _gota(ctx, x, y0, t, fase, congelada=False):
    """Gota caindo com gravidade até a poça, com respingo."""
    if congelada:
        tt = fase % 1
        gy = y0 + tt * (CHAO - y0) * .8
        ctx.save(); ctx.translate(x, gy); ctx.scale(.75, 1.3)
        ctx.arc(0, 0, 13, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, (0.5, 0.85, 1, .9), lw=5, stroke=cor('branco'))
        return
    ciclo = 1.15
    tt = ((t + fase * ciclo) % ciclo) / ciclo
    queda = CHAO - 8 - y0
    if tt < .82:                             # caindo: acelera (gravidade)
        q = tt / .82
        gy = y0 + queda * q * q
        ctx.save(); ctx.translate(x, gy); ctx.scale(.72, 1.35)
        ctx.arc(0, 0, 12 * (1 - q * .25), 0, 2 * math.pi); ctx.restore()
        preencher(ctx, (0.24, 0.78, 1, .92), lw=0)
        ctx.arc(x - 3, gy - 6, 3.5, 0, 2 * math.pi)
        preencher(ctx, (1, 1, 1, .8), lw=0)
    else:                                    # respingo: anel na poça
        q = (tt - .82) / .18
        ctx.save(); ctx.translate(x, CHAO - 4); ctx.scale(1, .3)
        ctx.arc(0, 0, 12 + q * 52, 0, 2 * math.pi); ctx.restore()
        preencher(ctx, None, lw=max(2, 7 * (1 - q)),
                  stroke=(0.4, 0.8, 1, .8 * (1 - q)))


def _varal(ctx, t, flecha=110, roupas=6, setas=0.0, pinga=True,
           entrada_roupas=None, congelado=False, flexao=0.0):
    """O varal inteiro: postes fletindo, fio vibrando, roupas pingando.

    ``entrada_roupas``: instante em que cada roupa cai no fio (a flecha
    cede a cada uma). ``setas`` 0..1: tamanho das setas de tração.
    """
    # poça sob o varal refletindo o céu
    ctx.save(); ctx.translate(CX, CHAO + 16); ctx.scale(1, .13)
    ctx.arc(0, 0, 430, 0, 2 * math.pi); ctx.restore()
    preencher(ctx, (0.16, 0.42, 0.75, .5), lw=0)
    for i in range(3):
        tt = (t * .5 + i / 3) % 1
        ctx.save(); ctx.translate(CX - 260 + i * 260, CHAO + 14)
        ctx.scale(1, .16); ctx.arc(0, 0, 30 + tt * 90, 0, 2 * math.pi)
        ctx.restore()
        preencher(ctx, None, lw=4, stroke=(0.6, 0.85, 1, .4 * (1 - tt)))
    _poste(ctx, X0, t, flexao)
    _poste(ctx, X1, t, flexao)
    vibra = 3 + 9 * setas
    ctx.new_path()                           # fio em parábola vibrando
    for i in range(49):
        u = i / 48
        x, y = X0 + u * (X1 - X0), _y_fio(u, flecha, t, vibra)
        ctx.move_to(x, y) if i == 0 else ctx.line_to(x, y)
    preencher(ctx, None, lw=11, stroke=cor('branco'))
    ctx.new_path()                           # brilho do fio tensionado
    for i in range(49):
        u = i / 48
        x, y = X0 + u * (X1 - X0), _y_fio(u, flecha, t, vibra) - 3
        ctx.move_to(x, y) if i == 0 else ctx.line_to(x, y)
    preencher(ctx, None, lw=3, stroke=(1, 1, 1, .55))
    for i in range(roupas):
        u = (i + .5) / roupas
        x = X0 + u * (X1 - X0)
        y = _y_fio(u, flecha, t, vibra)
        queda = 0.0
        if entrada_roupas is not None:       # roupa caindo no fio c/ quique
            tt = clamp((t - entrada_roupas[i]) / .5)
            if tt <= 0:
                continue
            queda = -330 * (1 - ease_out_back(tt))
        balanco = 0.045 * math.sin(t * 2.1 + i * 1.35) if not congelado else .03
        ctx.save(); ctx.translate(x, y + queda); ctx.rotate(balanco)
        altura = _roupa(ctx, TIPOS_ROUPA[i % len(TIPOS_ROUPA)],
                        CORES_ROUPA[i % len(CORES_ROUPA)], t, i * 1.3)
        for dx in (-38, 38):                 # prendedores
            ret_arredondado(ctx, dx - 11, -26, 22, 52, 8)
            preencher(ctx, CORES_ROUPA[(i + 2) % len(CORES_ROUPA)], lw=6)
        ctx.restore()
        if pinga:
            _gota(ctx, x + 26 * math.sin(balanco * 8), y + altura,
                  t, i / roupas, congelada=congelado)
    if setas > 0:                            # tração puxando as pontas
        pulso = setas * (1 + .13 * math.sin(t * 7))
        seta(ctx, X0 + 24, Y_FIO, X0 - 96 * pulso, Y_FIO + 74 * pulso,
             'vermelho', lw=int(24 * pulso) + 6)
        seta(ctx, X1 - 24, Y_FIO, X1 + 96 * pulso, Y_FIO + 74 * pulso,
             'vermelho', lw=int(24 * pulso) + 6)
        seta(ctx, CX, _y_fio(.5, flecha) + 268, CX,
             _y_fio(.5, flecha) + 268 + 130 * pulso, 'amarelo', lw=22)


def _cap(ctx, t, dur, expr, x=262, s=680, vira=1, olhar=None, falando=True):
    mascote(ctx, x, CHAO, s, t, expressao=expr, vira=vira, entrada=False,
            falando=falando and t < dur - .3, olhar=olhar)


def _num(s):
    return float(str(s).replace('.', '').replace(',', '.').split()[0])


def varal(ctx, t, dur, v):
    m = v.get('modo', 'abertura')
    raiox = m in ('corte', 'conta', 'formula', 'comparador', 'grafico')
    # câmera por cena: cada modo tem movimento próprio
    cam = {'abertura': 'pull', 'aposta_capitao': 'push', 'aposta': 'deriva',
           'pausa': 'deriva', 'roupa': 'push', 'vao': 'pan_dir',
           'flecha': 'push', 'conta': 'push', 'corte': 'impacto',
           'formula': 'push', 'barra': 'impacto', 'veredito': 'pull',
           'comparador': 'pull', 'grafico': 'pan_esq', 'callback': 'deriva',
           'correcao': 'impacto', 'opiniao': 'deriva', 'ressalva': 'pan_dir',
           'resumo': 'pull', 'fechamento': 'pull'}.get(m, 'deriva')
    desloc = 60 * math.sin(t * .4) if cam.startswith('pan') else 0
    C.cenario(ctx, t, 'raiox' if raiox else 'normal', palco=True, desloc=desloc)

    with C.camera(ctx, t, dur, cam, centro=(540, 900)):
        if m == 'abertura':
            # roupas caem no fio uma a uma e a flecha cede a cada queda;
            # hook grande desde t=0, Capitão entra pulando falando o bordão
            entradas = [.15 + i * .32 for i in range(6)]
            flecha = 26 + sum(_mola(t, 17, e) for e in entradas)
            _varal(ctx, t, flecha=flecha, entrada_roupas=entradas)
            ritual.abertura(ctx, t, titulo=v.get('tela', 'ISSO AGUENTA?'),
                            fundo_cena=False)
            return
        if m == 'fechamento':
            _varal(ctx, t, flecha=110 + 8 * math.sin(t * 2), setas=.55)
            C.confete(ctx, t, y=760, n=30)
            ritual.fechamento(ctx, t, v.get('texto', 'MAIS QUE O DOBRO'),
                              fundo_cena=False)
            return
        if m == 'aposta_capitao':
            _varal(ctx, t, flecha=42)        # na aposta dele o fio nem cede
            _cap(ctx, t, dur, 'aposta', x=300, s=720, olhar=(.7, -.4))
            # balão de pensamento: "só um pedacinho" + peninha
            q = ease_out_back(clamp((t - .5) / .45))
            ctx.save(); ctx.translate(760, 560); ctx.scale(q, q)
            for dx, dy, r in ((-190, 150, 26), (-130, 96, 40)):
                ctx.arc(dx, dy, r, 0, 2 * math.pi)
                preencher(ctx, 'branco', lw=8)
            ctx.save(); ctx.scale(1.35, .82)
            ctx.arc(0, 0, 168, 0, 2 * math.pi); ctx.restore()
            preencher(ctx, 'branco', lw=9)
            texto(ctx, 'só um', 0, -52, 62, '#14102A', contorno=0)
            texto(ctx, 'pedacinho…', 0, 22, 62, '#14102A', contorno=0)
            ctx.restore()
            C.cartao(ctx, 740, 300, 560, 150, 'MINHA APOSTA:', 'amarelo',
                     tam=70, t=t)
        elif m in ('aposta', 'pausa'):
            _varal(ctx, t, flecha=80, congelado=(m == 'pausa'))
            C.pausa_binaria(ctx, t, [('METADE', 'ciano'),
                                     ('MAIS QUE O DOBRO', 'vermelho')],
                            y=640, pergunta='CADA PONTA SENTE QUANTO?'
                            if m == 'aposta' else None,
                            pausa=(m == 'pausa'))
            if m == 'pausa':
                # anel de tempo ao redor do símbolo de pausa
                ctx.arc(CX, 850, 168, -math.pi / 2,
                        -math.pi / 2 + 2 * math.pi * clamp(t / dur))
                preencher(ctx, None, lw=17, stroke=cor('ciano'))
            _cap(ctx, t, dur, 'aposta', x=238, s=600, olhar=(.5, -.5))
        elif m == 'roupa':
            entradas = [.2 + i * .42 for i in range(6)]
            flecha = 22 + sum(_mola(t, 18, e) for e in entradas)
            _varal(ctx, t, flecha=flecha, entrada_roupas=entradas)
            expr = 'espanto' if t > 1.9 else 'neutro'
            _cap(ctx, t, dur, expr, x=262, s=680, olhar=(.8, -.6))
            # cesto de roupa aos pés dele
            ctx.move_to(452, CHAO - 8); ctx.line_to(482, CHAO - 128)
            ctx.line_to(662, CHAO - 128); ctx.line_to(692, CHAO - 8)
            ctx.close_path(); preencher(ctx, '#B07B45', lw=9)
            for i in range(4):
                ctx.move_to(478 + i * 52, CHAO - 122)
                ctx.line_to(468 + i * 56, CHAO - 16)
                preencher(ctx, None, lw=7, stroke=(0, 0, 0, .3))
            C.numero_contando(ctx, t, v.get('valor', '10 kg'), 828, 1010,
                              tam=150, cor_num='amarelo', dur=2.4, atraso=.2)
            texto(ctx, 'DE ROUPA MOLHADA', 828, 1136, 50, 'branco', contorno=12)
        elif m == 'vao':
            _varal(ctx, t, flecha=95)
            # trena esticando de poste a poste; Capitão acompanha segurando
            q = ease_out_cubic(clamp(t / (dur * .72)))
            tx = X0 + (X1 - X0) * q
            ctx.rectangle(X0, 922, tx - X0, 40)
            preencher(ctx, '#FFD23F', lw=8)
            for i in range(17):
                mx = X0 + (X1 - X0) * i / 16
                if mx < tx:
                    ctx.move_to(mx, 922); ctx.line_to(mx, 922 + (30 if i % 4 == 0 else 18))
                    preencher(ctx, None, lw=5, stroke=cor('#14102A'))
            ret_arredondado(ctx, tx - 52, 898, 104, 88, 22)
            preencher(ctx, 'vermelho', lw=9)
            _cap(ctx, t, dur, 'neutro', x=262 + 430 * q, s=640,
                 olhar=(.8, .2))
            C.cota(ctx, X0, X1, 1160, rotulo=v.get('valor', ''), t=t, tam=92)
        elif m == 'flecha':
            flecha = _mola(t, 128, .15)
            _varal(ctx, t, flecha=flecha)
            ctx.move_to(X0, Y_FIO); ctx.line_to(X1, Y_FIO)
            for i in range(24):              # linha reta tracejada
                if i % 2 == 0:
                    ctx.move_to(X0 + i * (X1 - X0) / 24, Y_FIO)
                    ctx.line_to(X0 + (i + 1) * (X1 - X0) / 24, Y_FIO)
                    preencher(ctx, None, lw=7, stroke=cor('cinza', .9))
            yb = _y_fio(.5, flecha)
            seta(ctx, CX + 210, Y_FIO + 14, CX + 210, yb - 8, 'ciano', lw=15)
            seta(ctx, CX + 210, yb - 14, CX + 210, Y_FIO + 8, 'ciano', lw=15)
            _cap(ctx, t, dur, 'duvida', x=262, s=680, olhar=(.8, -.7))
            C.numero_contando(ctx, t, v.get('valor', '20 cm'), 820, 920,
                              tam=148, cor_num='ciano', dur=1.3, atraso=.3)
            texto(ctx, 'DE BARRIGA', 820, 1036, 54, 'branco', contorno=12)
        elif m == 'corte':
            _varal(ctx, t, flecha=46, setas=clamp(t / 1.2), flexao=26)
            texto(ctx, 'FIO QUASE RETO PUXA DE LADO', CX, 320, 76,
                  'branco', contorno=17, largura_max=980)
            # rachaduras abrindo no poste esquerdo sob a tração
            for i, (dx, dy, comp) in enumerate(((0, 0, 90), (14, 60, 70),
                                                (-10, 130, 96))):
                q = clamp((t - .7 - i * .3) / .5)
                if q > 0:
                    ctx.move_to(X1 + dx, Y_FIO + 120 + dy)
                    ctx.line_to(X1 + dx - 26 * q, Y_FIO + 120 + dy + comp * q * .5)
                    ctx.line_to(X1 + dx + 12 * q, Y_FIO + 120 + dy + comp * q)
                    preencher(ctx, None, lw=8, stroke=cor('#14102A'))
            _cap(ctx, t, dur, 'susto', x=300, s=680, olhar=(.9, -.5))
        elif m in ('conta', 'formula'):
            _varal(ctx, t, flecha=95, roupas=6, pinga=(m == 'conta'))
            if m == 'conta':                 # peso distribuído: setas ao longo
                for i in range(7):
                    u = (i + .5) / 7
                    x = X0 + u * (X1 - X0)
                    q = ease_out_back(clamp((t - i * .13) / .4))
                    if q > 0:
                        seta(ctx, x, _y_fio(u, 95) + 250, x,
                             _y_fio(u, 95) + 250 + 105 * q, 'amarelo', lw=17)
            valores = v.get('valores', ['', ''])
            cores = ['ciano', 'rosa', 'verde'][:len(valores)]
            C.conta_na_tela(ctx, t, list(zip(valores, cores)),
                            operador=v.get('operador', '÷'),
                            resultado=v.get('resultado', ''), y=848,
                            nota=v.get('nota', ''))
            _cap(ctx, t, dur, 'neutro', x=232, s=590, olhar=(.8, -.3))
        elif m == 'barra':                   # PAYOFF: número gigante + susto
            _varal(ctx, t, flecha=118, setas=clamp((t - .9) / .8), flexao=20)
            frac = C.payoff_grande(ctx, t, v.get('valor', '25 kgf'),
                                   x=618, y=612, tam=184, cor_num='vermelho',
                                   dur_contagem=1.25, atraso=.25,
                                   rotulo_cima=v.get('titulo', 'TRAÇÃO NO FIO'),
                                   rotulo_baixo='2,5× O PESO DA ROUPA')
            if frac >= 1:
                C.confete(ctx, t - 1.5, x=618, y=612, n=36)
            C.barra_carga(ctx, t, valor=_num(v.get('valor', '25')),
                          maximo=30, marca=10,
                          marca_rotulo=v.get('marca_rotulo', ''), y=972)
            expr = 'susto' if frac >= 1 else 'duvida'
            _cap(ctx, t, dur, expr, x=238, s=640, olhar=(.9, -.6),
                 falando=frac < 1)
        elif m == 'veredito':
            _varal(ctx, t, flecha=110, setas=.7)
            C.veredito(ctx, t, v.get('texto', 'MAIS QUE O DOBRO'), y=492)
            C.confete(ctx, t, y=640)
            _cap(ctx, t, dur, 'vitoria', x=262, s=700)
            C.cartao(ctx, 720, 1130, 620, 150, 'SEGUE PRA PRÓXIMA CONTA',
                     'verde', tam=54, t=t, atraso=.7)
        elif m == 'comparador':
            valores = v.get('valores', ['0', '0'])
            C.comparador_escala(ctx, t, [
                {'rotulo': 'PESO DA ROUPA', 'valor': _num(valores[0]),
                 'texto': valores[0], 'cor': 'ciano'},
                {'rotulo': 'TRAÇÃO NO FIO', 'valor': _num(valores[1]),
                 'texto': valores[1], 'cor': 'vermelho'}],
                base=1146, altura_max=500, nota='')
            C.payoff_grande(ctx, t, '2,5×', x=470, y=330, tam=148,
                            cor_num='amarelo', dur_contagem=1.0, atraso=.9,
                            rotulo_baixo=v.get('nota', ''))
            _cap(ctx, t, dur, 'aposta', x=918, s=510, vira=-1, olhar=(-.8, -.4))
        elif m == 'grafico':
            C.grafico_sensibilidade(
                ctx, t,
                [{'rotulo': 'TRAÇÃO', 'cor': 'vermelho',
                  'pontos': [(0, .95), (.25, .62), (.5, .42), (.75, .3),
                             (1, .22)]}],
                eixo_x='BARRIGA DO FIO →', eixo_y='TRAÇÃO',
                nota='desenho sem escala: barriga menor, tração maior',
                caixa=(100, 400, 880, 540))
            # mini-varal cuja barriga encolhe em loop, sincronizado à curva
            flecha_mini = 14 + 62 * (0.5 + 0.5 * math.cos(t * 1.5))
            mx0, mx1, my = 430, 950, 1062
            for mx in (mx0, mx1):
                ret_arredondado(ctx, mx - 13, my - 46, 26, 300, 10)
                preencher(ctx, '#7A5230', lw=7)
                ctx.arc(mx, my, 15, 0, 2 * math.pi)
                preencher(ctx, 'amarelo', lw=6)
            ctx.new_path()
            for i in range(33):
                u = i / 32
                x = mx0 + u * (mx1 - mx0)
                y = my + flecha_mini * (1 - (2 * u - 1) ** 2)
                ctx.move_to(x, y) if i == 0 else ctx.line_to(x, y)
            preencher(ctx, None, lw=8, stroke=cor('branco'))
            for i in range(3):
                u = (i + .5) / 3
                x = mx0 + u * (mx1 - mx0)
                y = my + flecha_mini * (1 - (2 * u - 1) ** 2)
                ctx.save(); ctx.translate(x, y); ctx.scale(.52, .52)
                ctx.rotate(.05 * math.sin(t * 2.4 + i * 1.4))
                _roupa(ctx, TIPOS_ROUPA[i], CORES_ROUPA[i], t, i)
                ctx.restore()
            expr = 'susto' if flecha_mini < 48 else 'duvida'
            _cap(ctx, t, dur, expr, x=214, s=520, olhar=(.8, -.5))
        elif m == 'callback':
            _varal(ctx, t, flecha=100, roupas=4)
            # prateleira de livros do EI-042 sofrendo igual (inset)
            q = ease_out_back(clamp((t - .4) / .5))
            ctx.save(); ctx.translate(770, 880); ctx.scale(q, q)
            ret_arredondado(ctx, -240, -210, 480, 420, 26)
            preencher(ctx, (0.05, 0.03, 0.16, .6), lw=0)
            for prateleira in (-40, 130):
                ctx.move_to(-215, prateleira)
                ctx.curve_to(-70, prateleira + 34, 70, prateleira + 34,
                             215, prateleira)
                preencher(ctx, None, lw=20, stroke=cor('#8A5F38'))
                for i in range(7):
                    bx = -195 + i * 56
                    ctx.save(); ctx.translate(bx, prateleira + 22 * (1 - (bx / 215) ** 2))
                    ctx.rotate(bx / 900)
                    ret_arredondado(ctx, -22, -128, 44, 128, 7)
                    preencher(ctx, CORES_ROUPA[i % 6], lw=6)
                    ctx.restore()
            texto(ctx, 'EI-042: A PRATELEIRA', 0, 258, 44, 'branco', contorno=11)
            ctx.restore()
            _cap(ctx, t, dur, 'ironia', x=270, s=680, olhar=(.8, -.3))
            C.cartao(ctx, 720, 330, 520, 150, 'DE NOVO?!', 'amarelo',
                     tam=82, t=t)
        elif m == 'correcao':
            _varal(ctx, t, flecha=112, setas=.85, flexao=18)
            expr = 'susto' if t < 1.1 else 'ironia'
            _cap(ctx, t, dur, expr, x=300, s=700, olhar=(.8, -.5))
            # X vermelho sobre a aposta errada
            q = clamp((t - 1.0) / .4)
            if q > 0:
                for a, b in (((560, 470), (920, 760)), ((920, 470), (560, 760))):
                    ctx.move_to(*a)
                    ctx.line_to(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
                    preencher(ctx, None, lw=30, stroke=cor('vermelho'))
            C.cartao(ctx, 724, 960, 520, 160, 'APOSTEI ERRADO', 'vermelho',
                     tam=64, t=t, atraso=1.2)
        elif m == 'opiniao':
            # varal com barriga folgada balançando suave: o preferido dele
            _varal(ctx, t, flecha=168 + 12 * math.sin(t * 1.6))
            _cap(ctx, t, dur, 'vitoria' if t > 2.2 else 'neutro',
                 x=270, s=680, olhar=(.6, -.4))
            C.cartao(ctx, 730, 340, 500, 150, 'EU ACHO:', 'amarelo',
                     tam=80, t=t)
            texto(ctx, 'barriga folgada, fio tranquilo', 768, 1090, 54,
                  'branco', contorno=13, largura_max=620)
        elif m == 'ressalva':
            _varal(ctx, t, flecha=105)
            itens = [('GANCHO', 'amarelo'), ('PAREDE', 'ciano'),
                     ('NÓ', 'rosa'), ('VENTO', 'verde')]
            for i, (rotulo, c) in enumerate(itens):
                x = 604 + (i % 2) * 282
                y = 930 + (i // 2) * 200
                C.cartao(ctx, x, y, 268, 150, rotulo, c, tam=56, t=t,
                         atraso=.25 + i * .3)
                if t > .8 + i * .3:          # check do Capitão conferindo
                    ctx.move_to(x - 128, y + 52); ctx.line_to(x - 104, y + 76)
                    ctx.line_to(x - 62, y + 18)
                    preencher(ctx, None, lw=15, stroke=cor('verde'))
            _cap(ctx, t, dur, 'neutro', x=240, s=640, olhar=(.8, -.2))
            texto(ctx, 'DEPENDE DE TUDO ISSO', CX, 330, 68, 'branco',
                  contorno=15, largura_max=940)
        elif m == 'resumo':
            _varal(ctx, t, flecha=112, setas=.8)
            C.payoff_grande(ctx, t, '2,5×', x=736, y=640, tam=178,
                            cor_num='amarelo', dur_contagem=1.1, atraso=.3,
                            rotulo_cima='ROUPA LEVE, TRAÇÃO PESADA',
                            rotulo_baixo='25 kgf PUXANDO AS PONTAS')
            _cap(ctx, t, dur, 'vitoria', x=258, s=690, olhar=(.7, -.5))
        else:
            _varal(ctx, t)
            _cap(ctx, t, dur, 'neutro')
    C.tela(ctx, v, t, y=290)
