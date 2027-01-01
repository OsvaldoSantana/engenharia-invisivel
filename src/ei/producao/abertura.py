"""Abertura: o que toda cena 0 nova precisa ter, e em que estilo cada vídeo abriu.

Portão de QA de roteiro (não desenha nada, mora em ``estoque.FORA``). Números e limites em docs/DESEMPENHO_2027-01-01.md.
Nos 27 Reels lidos em 01/01/2027, a saída nos 3 primeiros segundos foi de 20% a 43% quando a cena 0 era um objeto em
fundo escuro com a pergunta dita no quadro zero, e de 37% a 66% quando vinha bordão, mascote, papel claro ou etiqueta.

Regras, para roteiro do EI-054 em diante e variante nova:
1. a primeira frase é a pergunta ou traz um número, e o bordão não aparece na cena 0;
2. a primeira frase inteira cabe em ``MAX_PERGUNTA_S`` segundos;
3. roteiro de direção rigor declara ``abertura: limpa`` na cena 0 (EI-058 a 061 e a variante do EI-001 foram
   homologados antes da regra: o painel os marca como ``papel``).
"""
import re

from .planos import PALAVRAS_POR_S
from .ritual import BORDAO_FALADO, BORDAO_VOZ_NOVA
from .roteiro import RoteiroInvalido

MAX_PERGUNTA_S = 4.5      # a mais longa que funcionou: EI-002, ~4,4 s e a menor saída de todas (20,2%)
DESDE = 54
HOMOLOGADOS_ANTES = {'ei-058-predio-pesa-quantos-carros', 'ei-059-pilar-do-terreo', 'ei-060-pressao-da-caixa',
                     'ei-061-vento-na-fachada'}
ESTILOS = ('antiga', 'capitao', 'papel', 'limpa')
# O que foi ao ar difere do roteiro: estes três saíram pelos scripts render_rigor_*, com a arte nova.
NO_AR_COMO = {'ei-005-fresta-da-ponte': 'papel', 'ei-029-chuveiro-pouca-agua': 'papel',
              'ei-032-ponte-de-pedra-sem-cola': 'papel'}


def estilo(r):
    """antiga (fundo escuro, um objeto), capitao (mascote e bordão sobre a antiga), papel (direção rigor) ou limpa."""
    visual = ((r.get('cenas') or [{}])[0].get('visual') or {})
    if r.get('id') in NO_AR_COMO:
        return NO_AR_COMO[r['id']]
    if visual.get('abertura') == 'limpa':
        return 'limpa'
    return 'papel' if r.get('direcao_arte') else 'capitao' if r.get('capitao') else 'antiga'


NUMERO = re.compile(r'\d|\b(dois|duas|tr[êe]s|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|quinze|vinte|trinta|quarenta|cinquenta|'
                    r'sessenta|setenta|oitenta|noventa|cem|cento|duzent\w+|trezent\w+|quatrocent\w+|quinhent\w+|seiscent\w+|'
                    r'setecent\w+|oitocent\w+|novecent\w+|mil|milh\w+|bilh\w+)\b', re.I)
VARIANTES_ANTES = {'ei-010-macaneta-curto', 'ei-027-torre-de-pisa-curto', 'ei-001-pum-variante'}


def obrigatorio(r, variante=False):
    if variante:
        return r.get('id') not in VARIANTES_ANTES
    m = re.match(r'ei-(\d+)', r.get('id', ''))
    return bool(m) and DESDE <= int(m[1]) < 900      # EI-900 em diante é demo, não vai ao ar


def validar(r, variante=False):
    if not obrigatorio(r, variante):
        return []
    def falha(msg):
        raise RoteiroInvalido(f"{r['id']}: abertura {msg}")
    cena = r['cenas'][0]; fala = cena['fala'].strip()
    if any(b.rstrip('!').lower() in fala.lower() for b in (BORDAO_FALADO, BORDAO_VOZ_NOVA)):
        falha('tem o bordão na cena 0: ali só cabe a pergunta ou o número')
    primeira = re.split(r'(?<=[?!.])\s', fala)[0]
    if '?' not in primeira and not NUMERO.search(primeira):
        falha('não começa por pergunta nem por número')
    dur = len(primeira.split()) / PALAVRAS_POR_S
    if dur > MAX_PERGUNTA_S:
        falha(f'leva ~{dur:.1f} s para terminar a primeira frase (teto {MAX_PERGUNTA_S} s)')
    if r.get('direcao_arte') and r['id'] not in HOMOLOGADOS_ANTES:
        if cena['visual'].get('abertura') != 'limpa':
            falha('de direção rigor sem "abertura": "limpa" na cena 0')
        if not str(cena['visual'].get('titulo_abertura') or '').strip():
            falha('limpa sem titulo_abertura')
    return []
