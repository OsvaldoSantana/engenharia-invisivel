"""Reciprocidade (Carisma, item 6) — pauta da comunidade, opt-in.

Decisão, pesquisa e regras em ``docs/CARISMA_6_RECIPROCIDADE.md``.

Três peças, todas opt-in (ausente = nada muda, legado grandfathered):
1. ``fechamento_pauta`` — a última fala pede pauta (foto da gambiarra
   e/ou pergunta), sem prometer responder a todos;
2. ``comentario_fixado`` estruturado — pergunta binária + 2 opções,
   consistente com o campo de texto ``comentario_fixado`` que o canal
   já usa (pergunta binária + fonte) e reaproveitado na enquete de
   Stories (mesma pergunta, um toque);
3. ``episodio_resposta`` — episódio que nasce de pergunta de seguidor,
   com origem registrada e crédito/foto SÓ com consentimento
   registrado; sem consentimento, crédito genérico e nenhuma foto.

Privacidade em código: foto pedida exige aviso (sem rosto, sem placa/
endereço, uso só com autorização); dado pessoal (e-mail, telefone,
CPF, endereço) em qualquer texto do campo é recusado; promessa de
responder a todos é recusada — seleção é editorial e declarada.

Por que a validação mora aqui e não em ``roteiro.py``: mesmo motivo
dos itens 3–5 (``roteiro.py`` entra no hash de ``estoque.versao()``
de todos os vídeos). Este módulo é opt-in no hash (só entra no de
quem o importa; quem usa também depende de ``mascote.py`` e
``opiniao.py``) e os portões são ``scripts/check.py`` e a suíte.
Os textos gerados (``textos``) alimentam o pacote de publicação
(``scripts/pacote_fb_tiktok.py``), que é ato de postagem e não entra
no hash: gerar pacote não refaz vídeo aprovado.
"""
import re
from datetime import date

from . import H, W
from .desenho import fundo, largura_texto, pop, preencher, ret_arredondado, texto
from .fatos import GARANTIA
from .girias import _sem_acento
from .mascote import CORES, NOME_PROVISORIO, mascote
from .opiniao import JURIDICO, REGIAO
from .roteiro import RoteiroInvalido, bloqueios

CX = W / 2

TIPOS_FECHAMENTO = ('foto_gambiarra', 'pergunta', 'foto_ou_pergunta')
PLATAFORMAS = ('instagram', 'tiktok', 'facebook', 'youtube', 'comunidade')
CREDITOS_GENERICOS = ('seguidor anonimo', 'seguidora anonima', 'comunidade')
# Frequência editorial: fechamento/binário é padrão de episódio novo
# (meta: maioria; aviso se menos da metade), episódio-resposta é raro
# (~1 em 4) porque depende de pauta boa + consentimento, e prometer
# mais do que isso cria fila que o canal não cumpre.
FREQUENCIA_MINIMA = 1 / 2
RESPOSTA_ALVO = 1 / 4

# Templates de fechamento (o autor adapta o tema; a forma é esta).
TEMPLATES_FECHAMENTO = {
    'foto_gambiarra': ('Tem uma gambiarra aí na sua casa? Manda a foto '
                       'nos comentários, que ela pode virar a próxima conta.'),
    'pergunta': ('Ficou alguma dúvida dessa conta? Deixa a pergunta nos '
                 'comentários, que ela pode virar o próximo episódio.'),
    'foto_ou_pergunta': ('Tem uma gambiarra aí na sua casa? Manda a foto '
                         'ou a pergunta, que ela pode virar a próxima conta.'),
}
# Aviso que acompanha todo pedido de foto (legenda/comentário fixado,
# não precisa ser falado): privacidade + consentimento antes do uso.
AVISO_FOTO_PADRAO = ('Se mandar foto: sem rosto, sem placa e sem endereço '
                     'na imagem. Só uso a foto com a sua autorização, e '
                     'posso não conseguir responder a todo mundo.')
# Checklist de moderação que vai no pacote (manual, nada automático).
CHECKLIST_MODERACAO = (
    'Fixar o comentário binário logo após postar (manual, no app).',
    'Ler os comentários nas primeiras horas; responder com calma, sem '
    'prometer episódio para ninguém.',
    'Spam, ofensa e dado pessoal de terceiro: ocultar/denunciar pelas '
    'ferramentas da plataforma; não republicar.',
    'Foto de seguidor só entra em episódio com autorização registrada '
    '(episodio_resposta.consentimento); sem autorização, descrever a '
    'gambiarra sem mostrar a foto nem o autor.',
    'Crédito com @ só com consentimento; sem consentimento, crédito '
    'genérico ("pergunta de um seguidor").',
    'Seleção de pauta é editorial: pergunta repetida e conta conferível '
    'têm prioridade; nem toda pauta vira episódio.',
)

_CONVITE = re.compile(r'\b(manda|deixa|conta aqui|comenta|responde aqui|'
                      r'pergunta aqui)\b')
_PROMESSA = re.compile(
    r'\b(promet\w+|garant\w+)\b[^.?!]*\b(responder|respondo|resposta|episodio)\b|'
    r'\b(respondo|responder|resposta)\b[^.?!]*\b(todos|todas|todo mundo|'
    r'cada um|cada pergunta)\b|'
    r'\btodas as (perguntas|fotos|pautas)\b[^.?!]*\b(viram|vao virar|respondo)\b')
_DADO_PESSOAL = re.compile(
    r'[\w.+-]+@[\w-]+\.[\w.]+'                    # e-mail
    r'|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b'             # CPF
    r'|\b(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]\d{4}\b'  # telefone
    r'|\bcep\b\s*:?\s*\d{5}'
    r'|\b(rua|avenida|av\.|alameda|travessa)\s+[a-z0-9]'
    r'|https?://|www\.')
_PEDE_DADO = re.compile(r'\b(manda|envia|deixa|passa)\b[^.?!]*'
                        r'\b(endereco|telefone|whatsapp|cpf|documento)\b')
_MARCA_RESPOSTA = re.compile(
    r'\b(voces perguntaram|pergunta de (um |uma )?seguidor|'
    r'pauta de voces|mandaram essa|perguntaram (aqui|nos comentarios)|'
    r'comentario que (veio|chegou))\b')
_HANDLE = re.compile(r'@[a-z0-9._]{2,30}$')
_ID = re.compile(r'ei-\d{3}-[a-z0-9-]+$')


def _texto_limpo(falha, rotulo, t, min_c, max_c, min_p, max_p):
    if not isinstance(t, str) or not t.strip():
        falha(f'{rotulo} vazio')
    t = t.strip()
    if not min_c <= len(t) <= max_c:
        falha(f'{rotulo} com {len(t)} caracteres, fora de {min_c}..{max_c}')
    if not min_p <= len(t.split()) <= max_p:
        falha(f'{rotulo} com {len(t.split())} palavras, fora de {min_p}..{max_p}')
    sem = _sem_acento(t)
    if _DADO_PESSOAL.search(sem):
        falha(f'{rotulo} com dado pessoal (e-mail/telefone/CPF/endereço/'
              'link): reciprocidade nunca expõe dado de seguidor')
    if _PEDE_DADO.search(sem):
        falha(f'{rotulo} pede dado pessoal: pauta se pede em público, '
              'sem endereço, telefone ou documento')
    # "posso não conseguir responder a todo mundo" é o aviso correto,
    # não promessa: apaga a cláusula negada antes de conferir.
    sem_promessa = re.sub(r'\bnao\b[^.?!]*\bresponder\b[^.?!]*', '', sem)
    if _PROMESSA.search(sem_promessa):
        falha(f'{rotulo} promete responder a todos: seleção de pauta é '
              'editorial; diga "pode virar", nunca "vai virar/respondo todos"')
    if JURIDICO.search(sem):
        falha(f'{rotulo} soa como veredito jurídico/culpa')
    if REGIAO.search(sem):
        falha(f'{rotulo} com alvo pessoa/região')
    if [p for p in GARANTIA if re.search(p, sem)]:
        falha(f'{rotulo} soa como garantia de segurança')
    if bloqueios(t):
        falha(f'{rotulo} com conteúdo bloqueado pela estratégia')
    return t


def validar(r, ids_conhecidos=None):
    """Valida o campo reciprocidade quando presente (opt-in).

    Ausente devolve [] sem aviso. Presente e inválido levanta
    RoteiroInvalido acionável. ``ids_conhecidos`` confere o episódio
    de origem do episódio-resposta (padrão: qualquer id bem formado
    diferente do próprio; ``check.py`` passa todos os ids do repo)."""
    def falha(msg):
        raise RoteiroInvalido(f"{r.get('id', '?')}: reciprocidade {msg}")

    rec = r.get('reciprocidade')
    if rec is None:
        return []
    if not isinstance(rec, dict):
        falha('deve ser objeto {"fechamento_pauta": ..., '
              '"comentario_fixado": ...}, não texto solto')
    extras = set(rec) - {'fechamento_pauta', 'comentario_fixado',
                         'episodio_resposta'}
    if extras:
        falha(f'chaves desconhecidas: {sorted(extras)} (só '
              'fechamento_pauta, comentario_fixado, episodio_resposta)')
    if not rec:
        falha('vazio: declare ao menos fechamento_pauta ou comentario_fixado')
    if 'fechamento_pauta' in rec:
        _validar_fechamento(r, rec['fechamento_pauta'], falha)
    if 'comentario_fixado' in rec:
        _validar_binario(r, rec['comentario_fixado'], falha)
    if 'episodio_resposta' in rec:
        _validar_resposta(r, rec['episodio_resposta'], ids_conhecidos, falha)
    return []


def _validar_fechamento(r, f, falha):
    if r.get('sensivel'):
        falha('fechamento_pauta proibido em caso real sensível: não se '
              'pede foto/pauta em cima de vítima ou investigação')
    if not isinstance(f, dict):
        falha('fechamento_pauta deve ser objeto {"tipo": ..., "texto": ...}')
    extras = set(f) - {'tipo', 'texto', 'aviso_privacidade'}
    if extras:
        falha(f'fechamento_pauta com chaves desconhecidas: {sorted(extras)}')
    tipo = f.get('tipo')
    if tipo not in TIPOS_FECHAMENTO:
        falha(f'fechamento_pauta tipo {tipo!r} inválido: use {TIPOS_FECHAMENTO}')
    t = _texto_limpo(falha, 'fechamento_pauta texto', f.get('texto'),
                     40, 220, 8, 34)
    sem = _sem_acento(t)
    if not _CONVITE.search(sem):
        falha('fechamento_pauta texto sem convite ("manda", "deixa", '
              '"conta aqui"…): fechamento de reciprocidade pede pauta')
    if 'foto' in tipo and 'foto' not in sem:
        falha(f'fechamento_pauta tipo {tipo} mas o texto não pede foto')
    if tipo in ('pergunta', 'foto_ou_pergunta') and not re.search(
            r'\b(pergunta|duvida|comentarios?)\b', sem):
        falha(f'fechamento_pauta tipo {tipo} mas o texto não pede '
              'pergunta/comentário')
    if 'pode virar' not in sem:
        falha('fechamento_pauta texto sem "pode virar": a pauta PODE '
              'virar episódio — seleção editorial, sem promessa')
    falas = [c.get('fala', '').strip() for c in r.get('cenas') or []]
    if not falas or falas[-1] != t:
        falha('fechamento_pauta texto não é a fala exata da cena final: '
              'o pedido de pauta é o fechamento falado, não só legenda')
    if 'foto' in tipo:
        aviso = f.get('aviso_privacidade')
        if not isinstance(aviso, str) or not aviso.strip():
            falha('fechamento_pauta que pede foto exige aviso_privacidade '
                  '(sem rosto/placa/endereço + uso só com autorização); '
                  f'padrão: {AVISO_FOTO_PADRAO!r}')
        a = _sem_acento(aviso)
        if 'sem rosto' not in a or not ('placa' in a or 'endereco' in a) \
                or 'autoriza' not in a:
            falha('aviso_privacidade incompleto: precisa dizer sem rosto, '
                  'sem placa/endereço e uso só com autorização do seguidor')
        _texto_limpo(falha, 'aviso_privacidade', aviso, 40, 300, 8, 45)


def _validar_binario(r, c, falha):
    if not isinstance(c, dict):
        falha('comentario_fixado deve ser objeto {"pergunta": ..., '
              '"opcoes": ["...", "..."]}')
    extras = set(c) - {'pergunta', 'opcoes'}
    if extras:
        falha(f'comentario_fixado com chaves desconhecidas: {sorted(extras)}')
    p = _texto_limpo(falha, 'comentario_fixado pergunta', c.get('pergunta'),
                     15, 140, 4, 20)
    if not p.endswith('?') or re.search(r'[.!?…]', p[:-1]):
        falha('comentario_fixado pergunta deve ser UMA pergunta terminada em ?')
    opcoes = c.get('opcoes')
    if not isinstance(opcoes, list) or len(opcoes) != 2:
        falha('comentario_fixado opcoes deve ter exatamente 2 opções '
              '(binário: um toque, sem terceira via que trava a resposta)')
    limpas = []
    for o in opcoes:
        o = _texto_limpo(falha, 'comentario_fixado opção', o, 2, 28, 1, 4)
        if re.search(r'\d', o):
            falha('comentario_fixado opção com número: opção binária é '
                  'qualitativa; número mora nas cenas de conta')
        limpas.append(_sem_acento(o))
    if limpas[0] == limpas[1]:
        falha('comentario_fixado opções iguais: binário precisa de dois lados')
    sem_p = _sem_acento(p)
    if ' ou ' not in sem_p and set(limpas) != {'sim', 'nao'}:
        falha('comentario_fixado pergunta sem "ou" (e opções não são '
              'sim/não): pergunta binária apresenta os dois lados')
    # Consistência com o campo de texto que o canal já publica/fixa:
    fixado = r.get('comentario_fixado')
    if not isinstance(fixado, str) or not fixado.strip():
        falha('exige o campo de texto comentario_fixado do roteiro '
              '(pergunta binária + "Fonte: ..."), que é o que se fixa '
              'no app; o estruturado aqui gera enquete e pacote')
    sem_f = _sem_acento(fixado)
    if _sem_acento(p.rstrip('?')) not in sem_f:
        falha('comentario_fixado (texto) não contém a pergunta estruturada: '
              'o fixado no app e a enquete têm de ser a mesma pergunta')
    for o in limpas:
        if o not in sem_f:
            falha(f'comentario_fixado (texto) não contém a opção {o!r}: '
                  'os dois lados aparecem no comentário fixado')
    if 'fonte:' not in sem_f:
        falha('comentario_fixado (texto) sem "Fonte:": convenção do canal '
              'é pergunta binária + fonte no comentário fixado')


def _validar_resposta(r, e, ids_conhecidos, falha):
    if r.get('sensivel'):
        falha('episodio_resposta proibido em caso real sensível')
    if not isinstance(e, dict):
        falha('episodio_resposta deve ser objeto {"origem": ..., '
              '"consentimento": ..., "usa_foto": false}')
    extras = set(e) - {'origem', 'consentimento', 'usa_foto'}
    if extras:
        falha(f'episodio_resposta com chaves desconhecidas: {sorted(extras)}')
    origem = e.get('origem')
    if not isinstance(origem, dict):
        falha('episodio_resposta origem deve ser objeto {plataforma, '
              'episodio_origem, autor_credito, pergunta_resumo}')
    extras = set(origem) - {'plataforma', 'episodio_origem',
                            'autor_credito', 'pergunta_resumo'}
    if extras:
        falha(f'origem com chaves desconhecidas: {sorted(extras)}')
    if origem.get('plataforma') not in PLATAFORMAS:
        falha(f'origem plataforma {origem.get("plataforma")!r} inválida: '
              f'use {PLATAFORMAS}')
    ep = origem.get('episodio_origem')
    if not isinstance(ep, str) or not _ID.fullmatch(ep):
        falha(f'origem episodio_origem {ep!r} inválido: id ei-NNN-slug '
              'do episódio onde a pergunta chegou')
    if ep == r.get('id'):
        falha('origem episodio_origem é o próprio episódio: resposta '
              'nasce de episódio ANTERIOR')
    if ids_conhecidos is not None and ep not in set(ids_conhecidos):
        falha(f'origem episodio_origem {ep!r} inexistente: origem se '
              'registra de episódio que existe, não inventado')
    _texto_limpo(falha, 'origem pergunta_resumo',
                 origem.get('pergunta_resumo'), 20, 200, 5, 30)
    credito = origem.get('autor_credito')
    if not isinstance(credito, str) or not credito.strip():
        falha('origem autor_credito vazio: "@handle" com consentimento '
              f'ou crédito genérico {CREDITOS_GENERICOS}')
    credito = credito.strip()
    generico = _sem_acento(credito) in CREDITOS_GENERICOS
    if not generico and not _HANDLE.fullmatch(credito):
        falha(f'origem autor_credito {credito!r} inválido: só "@handle" '
              f'ou crédito genérico {CREDITOS_GENERICOS} — nome, e-mail '
              'e dado pessoal nunca entram no registro')
    cons = e.get('consentimento')
    if not isinstance(cons, dict):
        falha('episodio_resposta consentimento deve ser objeto '
              '{credito_autorizado, foto_autorizada, registrado_em}')
    extras = set(cons) - {'credito_autorizado', 'foto_autorizada',
                          'registrado_em'}
    if extras:
        falha(f'consentimento com chaves desconhecidas: {sorted(extras)}')
    for campo in ('credito_autorizado', 'foto_autorizada'):
        if not isinstance(cons.get(campo), bool):
            falha(f'consentimento {campo} deve ser true/false explícito')
    usa_foto = e.get('usa_foto', False)
    if not isinstance(usa_foto, bool):
        falha('episodio_resposta usa_foto deve ser true/false')
    if usa_foto and not cons['foto_autorizada']:
        falha('usa_foto sem foto_autorizada: foto de seguidor só entra '
              'com autorização registrada (LGPD/direito de imagem); '
              'sem ela, descreva a gambiarra sem mostrar a foto')
    if not generico and not cons['credito_autorizado']:
        falha('autor_credito com @ sem credito_autorizado: sem '
              'consentimento o crédito é genérico ("seguidor anonimo")')
    registrado = cons.get('registrado_em')
    if cons['credito_autorizado'] or cons['foto_autorizada']:
        try:
            date.fromisoformat(registrado)
        except (TypeError, ValueError):
            falha('consentimento autorizado exige registrado_em em data '
                  'ISO (AAAA-MM-DD): consentimento sem registro não '
                  'se prova depois')
    falas = [_sem_acento(c.get('fala', '')) for c in r.get('cenas') or []]
    if not any(_MARCA_RESPOSTA.search(f) for f in falas[:2]):
        falha('episodio_resposta sem marca de origem nas 2 primeiras '
              'cenas ("vocês perguntaram", "pergunta de um seguidor"…): '
              'quem chega precisa saber que a pauta veio da comunidade')


def avaliar_frequencia(roteiros):
    """Metas de pauta (avisos, não erros; janela < 6 não avisa):
    reciprocidade na maioria dos episódios novos, episódio-resposta
    ~1 em 4 no máximo."""
    rs = list(roteiros)
    if len(rs) < 6:
        return []
    avisos = []
    com = sum(1 for r in rs if r.get('reciprocidade'))
    if com / len(rs) < FREQUENCIA_MINIMA:
        avisos.append(
            f'reciprocidade em {com} de {len(rs)} roteiros '
            f'({com / len(rs):.0%}): abaixo do padrão de fechamento/'
            'binário na maioria dos episódios novos (item 6 do carisma)')
    resp = sum(1 for r in rs
               if (r.get('reciprocidade') or {}).get('episodio_resposta'))
    if resp / len(rs) > RESPOSTA_ALVO + 1 / 6:
        avisos.append(
            f'episodio_resposta em {resp} de {len(rs)} roteiros '
            f'({resp / len(rs):.0%}): acima da meta de ~1 em 4 — '
            'resposta depende de pauta boa e consentimento; prometer '
            'mais cria fila que o canal não cumpre')
    return avisos


def credito_linha(r):
    """Linha de crédito publicável do episódio-resposta (ou None)."""
    e = (r.get('reciprocidade') or {}).get('episodio_resposta')
    if not e:
        return None
    credito = e['origem']['autor_credito'].strip()
    if _sem_acento(credito) in CREDITOS_GENERICOS:
        return 'Pauta da comunidade: pergunta de um seguidor.'
    return f'Pauta da comunidade: pergunta de {credito} (crédito autorizado).'


def textos(r):
    """Textos prontos p/ o pacote de publicação (nada é postado aqui).

    Devolve dict com fechamento, legenda_pauta (linha p/ legenda),
    comentario_fixado (texto a fixar), stories_enquete {pergunta,
    opcoes, texto}, credito e checklist de moderação. Sem o campo,
    devolve None — pacote de legado fica byte a byte igual."""
    if not r.get('reciprocidade'):
        return None
    validar(r)
    rec = r['reciprocidade']
    out = {'checklist_moderacao': list(CHECKLIST_MODERACAO)}
    f = rec.get('fechamento_pauta')
    if f:
        out['fechamento'] = f['texto'].strip()
        linha = f['texto'].strip()
        if f.get('aviso_privacidade'):
            linha += ' ' + f['aviso_privacidade'].strip()
        out['legenda_pauta'] = linha
    c = rec.get('comentario_fixado')
    if c:
        out['comentario_fixado'] = r['comentario_fixado'].strip()
        pergunta, opcoes = c['pergunta'].strip(), [o.strip() for o in c['opcoes']]
        out['stories_enquete'] = {
            'pergunta': pergunta,
            'opcoes': opcoes,
            'texto': (f'Enquete de Stories (adesivo de enquete, 2 opções):\n'
                      f'{pergunta}\n[ {opcoes[0]} ]   [ {opcoes[1]} ]\n'
                      'Postar no dia do episódio; resultado pode virar '
                      'pauta, sem promessa de resposta a todos.'),
        }
    credito = credito_linha(r)
    if credito:
        out['credito'] = credito
        out['origem_registro'] = {
            'plataforma': rec['episodio_resposta']['origem']['plataforma'],
            'episodio_origem': rec['episodio_resposta']['origem']['episodio_origem'],
            'autor_credito': rec['episodio_resposta']['origem']['autor_credito'],
            'usa_foto': rec['episodio_resposta'].get('usa_foto', False),
            'consentimento': dict(rec['episodio_resposta']['consentimento']),
        }
    return out


def cena_fechamento(r):
    """Cena pronta do fechamento (fala validada, visual existente)."""
    validar(r)
    f = r['reciprocidade']['fechamento_pauta']
    return {'fala': f['texto'].strip(),
            'visual': {'tipo': 'boneco', 'expressao': 'feliz',
                       'acao': 'aponta', 'tela': 'MANDA A PAUTA'},
            'som': ['pop']}


def rotulo(r):
    rec = r['reciprocidade']
    partes = []
    if rec.get('fechamento_pauta'):
        partes.append(f"fechamento {rec['fechamento_pauta']['tipo']}")
    if rec.get('comentario_fixado'):
        partes.append('binário ' + ' ou '.join(rec['comentario_fixado']['opcoes']))
    if rec.get('episodio_resposta'):
        partes.append('resposta a '
                      + rec['episodio_resposta']['origem']['episodio_origem'])
    return f"{NOME_PROVISORIO} pede pauta: " + '; '.join(partes)


# --- desenho opt-in do fechamento ---------------------------------------

def _quebra(ctx, s, tam, larg):
    linhas, atual = [], ''
    for p in s.split():
        cand = (atual + ' ' + p).strip()
        if atual and largura_texto(ctx, cand, tam) > larg:
            linhas.append(atual); atual = p
        else:
            atual = cand
    if atual:
        linhas.append(atual)
    return linhas


def desenhar_fechamento(ctx, t, r, fundo_cena=True):
    """Quadro opt-in do fechamento: selo + pedido de pauta em balão +
    opções binárias como pílulas A/B + mascote. Nenhum roteiro
    existente o usa; render atual não muda."""
    validar(r)
    rec = r['reciprocidade']
    if fundo_cena:
        fundo(ctx, W, H, 'noite1', '#1E5AA8', t=t)
    k = pop(t, .35)
    ctx.save(); ctx.translate(CX, 300); ctx.scale(k, k); ctx.translate(-CX, -300)
    ret_arredondado(ctx, CX - 380, 232, 760, 136, 68)
    preencher(ctx, CORES['acento_verde'], lw=10)
    texto(ctx, 'MANDA A PAUTA', CX, 300, 68, 'branco', contorno=0,
          largura_max=700)
    ctx.restore()
    frase = (rec.get('fechamento_pauta') or {}).get('texto', '').strip()
    if frase and t > .2:
        kb = pop(t - .2, .35)
        linhas = _quebra(ctx, frase, 54, 720)
        h = len(linhas) * 70 + 56
        ctx.save(); ctx.translate(CX, 580); ctx.scale(kb, kb)
        ret_arredondado(ctx, -420, -h / 2, 840, h, 44)
        preencher(ctx, 'branco', lw=9)
        for i, l in enumerate(linhas):
            texto(ctx, l, 0, (i - (len(linhas) - 1) / 2) * 70, 54,
                  '#14102A', contorno=0)
        ctx.restore()
    c = rec.get('comentario_fixado')
    if c and t > .45:
        for i, opcao in enumerate(c['opcoes']):
            x = CX + (-260 if i == 0 else 260)
            kp = pop(t - .45 - i * .15, .35)
            ctx.save(); ctx.translate(x, 980); ctx.scale(kp, kp)
            ret_arredondado(ctx, -240, -70, 480, 140, 70)
            preencher(ctx, CORES['capacete'] if i == 0
                      else CORES['acento_vermelho'], lw=9)
            texto(ctx, f"{'A' if i == 0 else 'B'} · {opcao.upper()}", 0, 0,
                  52, 'branco', contorno=0, largura_max=430)
            ctx.restore()
        texto(ctx, c['pergunta'].strip(), CX, 860, 50, 'branco',
              contorno=12, largura_max=W - 160)
    mascote(ctx, CX - 60, 1560, 460, t, expressao='neutro', entrada=False)
    aviso = (rec.get('fechamento_pauta') or {}).get('aviso_privacidade')
    if aviso:
        texto(ctx, 'Foto: sem rosto, sem placa, sem endereço — só uso '
                   'com a sua autorização.', CX, 1800, 42, 'branco',
              contorno=12, largura_max=W - 140)
