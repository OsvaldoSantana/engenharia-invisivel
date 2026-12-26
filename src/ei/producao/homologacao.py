"""Homologação de um MP4 por QA independente. Sem ela, nada é enviado, mesmo com o QA técnico verde.

dados/homologacoes.json guarda, por ID do roteiro, o parecer sobre um arquivo exato (sha256). Mudou um byte do vídeo,
do roteiro ou do relatório, ou o parecer foi revogado, a homologação não vale. Quem produz não homologa.
O arquivo registra quem revisou; ele não prova identidade. Só entra por PR, com o parecer que o sustenta.
"""
import re
from datetime import datetime

PRODUTOR = 'claude-gestor'
ITENS = ('fatos', 'audiovisual', 'direitos')
HEX = re.compile(r'[0-9a-f]{64}')


def _hash(v):
    return isinstance(v, str) and bool(HEX.fullmatch(v))


def motivos(h, manifesto, revisores):
    """O que impede o envio (vazio = homologado). `manifesto` é o item de dados/estoque.json."""
    if not isinstance(h, dict):
        return ['sem homologação independente']
    m = manifesto if isinstance(manifesto, dict) else {}
    try:
        data = datetime.fromisoformat(str(h.get('em')).replace('Z', '+00:00')).tzinfo is not None
    except ValueError:
        data = False
    regras = {
        'homologação revogada': h.get('revogada', False) is False,
        'revisor não autorizado ou igual ao produtor': h.get('revisor') in revisores and h.get('revisor') != PRODUTOR,
        'data da revisão ausente ou inválida': data,
        'sem hash do parecer': _hash(h.get('parecer_sha256')),
        **{f'parecer sem aprovação de {k}': (h.get('itens') or {}).get(k) == 'aprovado' for k in ITENS},
        'QA técnico não aprovado': m.get('aprovado') is True,
        **{f'{k} diferente do homologado': _hash(h.get(k)) and h.get(k) == m.get(k)
           for k in ('sha256', 'roteiro_sha256', 'relatorio_sha256')},
    }
    return [k for k, ok in regras.items() if not ok]
