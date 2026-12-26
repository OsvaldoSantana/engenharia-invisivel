"""Homologação de um MP4 por QA independente. Sem ela, nada é enviado, mesmo com o QA técnico verde.

dados/homologacoes.json guarda, por ID do roteiro, o parecer sobre um arquivo exato (sha256). O parecer fica em
dados/pareceres/, com o hash conferido, e precisa citar o hash do MP4. Mudou um byte, passou da validade ou foi
revogado: não vale. Quem produz não homologa.
Limite: isto prova que existe um parecer sobre aquele arquivo, não quem o escreveu. A autoria se confere no PR.
"""
import hashlib
import re
from datetime import datetime, timedelta, timezone

PRODUTOR = 'claude-gestor'
ITENS = ('fatos', 'audiovisual', 'direitos')
VALIDADE = timedelta(days=80)          # o artefato do GitHub vence em 90
HEX = re.compile(r'[0-9a-f]{64}')
PARECER = re.compile(r'dados/pareceres/[A-Za-z0-9._-]+\.md')


def _hash(v):
    return isinstance(v, str) and bool(HEX.fullmatch(v)) and len(set(v)) > 4


def quando(v):
    try:
        d = datetime.fromisoformat(v.replace('Z', '+00:00'))
    except (AttributeError, ValueError):
        return None
    return d if d.tzinfo else None


def artefato_valido(m, agora):
    """O MP4 tem origem identificada e ainda pode ser baixado."""
    em = quando(m.get('em'))
    return bool(em and em <= agora < em + VALIDADE and re.fullmatch(r'\d+', str(m.get('execucao') or ''))
                and re.fullmatch(r'estoque-\d+', str(m.get('artefato') or '')))


def motivos(h, manifesto, revisores, ler=None, agora=None):
    """O que impede o envio (vazio = homologado). `ler(caminho)` devolve os bytes do parecer; sem ele, reprova."""
    if not isinstance(h, dict):
        return ['sem homologação independente']
    m = manifesto if isinstance(manifesto, dict) else {}; agora = agora or datetime.now(timezone.utc)
    em, feito = quando(h.get('em')), quando(m.get('em')); caminho = h.get('parecer')
    corpo = ler(caminho) if ler and isinstance(caminho, str) and PARECER.fullmatch(caminho) else None
    itens = h.get('itens') if isinstance(h.get('itens'), dict) else {}
    regras = {
        'homologação revogada': h.get('revogada', False) is False,
        'revisor não autorizado ou igual ao produtor': isinstance(h.get('revisor'), str) and h['revisor'] in revisores and h['revisor'] != PRODUTOR,
        'data da revisão ausente, futura ou anterior ao vídeo': bool(em and feito and feito <= em <= agora),
        'parecer ausente ou com hash diferente': corpo is not None and hashlib.sha256(corpo).hexdigest() == h.get('parecer_sha256'),
        'parecer não cita o hash deste MP4': corpo is not None and _hash(h.get('sha256')) and h['sha256'].encode() in corpo,
        **{f'parecer sem aprovação de {k}': itens.get(k) == 'aprovado' for k in ITENS},
        'QA técnico não aprovado': m.get('aprovado') is True,
        'MP4 sem origem identificada ou vencido': artefato_valido(m, agora),
        **{f'{k} diferente do homologado': _hash(h.get(k)) and h.get(k) == m.get(k)
           for k in ('sha256', 'roteiro_sha256', 'relatorio_sha256')},
    }
    return [k for k, ok in regras.items() if not ok]
