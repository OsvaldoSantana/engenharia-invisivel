"""Offline validation entry point; exit non-zero on any failure."""
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from ei.contracts import validate, validate_slice, load
from ei.policy import authorize_effect

def validar_roteiros():
    # Portões dos campos opiniao (Carisma item 3, docs/CARISMA_3_OPINIAO.md)
    # vulnerabilidade (item 4, docs/CARISMA_4_VULNERABILIDADE.md) e
    # humor (item 5, docs/CARISMA_5_HUMOR.md), reciprocidade
    # (item 6, docs/CARISMA_6_RECIPROCIDADE.md) e entonacao
    # (item 7, docs/CARISMA_7_ENTONACAO.md):
    # obrigatório em roteiro novo, aviso em legado. Mora aqui e não em
    # roteiro.py porque roteiro.py entra no hash de estoque de todos os
    # vídeos; check.py é o portão de merge e não entra no hash.
    from ei.producao import (abertura, direcao_arte, entonacao, humor, opiniao, planos,
                             reciprocidade, roteiro_qa, trama, vulnerabilidade)
    from ei.producao.roteiro import carregar
    avisos, total, com_vuln, com_humor, com_rec, episodios, ids = [], 0, 0, 0, 0, [], set()
    cenas_dirigidas, avisos_entonacao, com_direcao, com_qa, com_trama = 0, [], 0, 0, 0
    for pasta in ('roteiros', 'roteiros/variantes', 'roteiros/demo'):
        for arq in sorted((ROOT / pasta).glob('*.json')):
            ids.add(carregar(arq)['id'])  # callback do humor referencia id existente
    for pasta in ('roteiros', 'roteiros/variantes', 'roteiros/demo'):
        for arq in sorted((ROOT / pasta).glob('*.json')):
            r = carregar(arq)
            # Formato "obra que dá errado" (docs/FORMATO_OBRA.md): o portão
            # de trama substitui o molde de 29 e 30/12 (veredito em 5 s,
            # opinião, humor, planos). O resto da validação é o mesmo.
            if trama.obra(r):
                trama.validar(r); com_trama += 1; total += 1
                continue
            avisos += opiniao.validar(r)
            # Vulnerabilidade (Carisma item 4): opt-in, validada quando
            # presente; frequência ~1 em 3 é meta de pauta (aviso).
            vulnerabilidade.validar(r)
            # Humor (Carisma item 5): opt-in, validado quando presente
            # (callback conferido contra todos os ids do repo);
            # frequência ~1 em 2 / callback ~1 em 4 é meta de pauta.
            humor.validar(r, ids_conhecidos=ids)
            # Reciprocidade (Carisma item 6): opt-in, validada quando
            # presente (origem do episódio-resposta conferida contra
            # todos os ids); padrão na maioria, resposta ~1 em 4.
            reciprocidade.validar(r, ids_conhecidos=ids)
            # Entonação (Carisma item 7): opt-in por cena, validada
            # quando presente (schema/faixas = erro; segmentação
            # 6–14 palavras = aviso, legado sem direção = silêncio).
            avisos_entonacao += [f"{r['id']}: {a}"
                                 for a in entonacao.validar(r)]
            cenas_dirigidas += sum(entonacao.tem_direcao(c)
                                   for c in r['cenas'])
            # Planos (regra de 29/12/2026, docs/QA_PLANOS.md):
            # declaração plano/recurso/estímulo por cena obrigatória
            # do EI-049 em diante; legado sem declaração é silêncio,
            # declaração parcial ou inválida é erro.
            planos.validar(r)
            # Direção de arte com rigor (regra de 30/12/2026,
            # docs/DIRECAO_ARTE_RIGOR.md): declaração objeto_central/
            # assinatura_marca obrigatória do EI-050 em diante;
            # EI-049 (prova aprovada) e legados sem declaração são
            # silêncio, declaração parcial ou inválida é erro.
            direcao_arte.validar(r)
            com_direcao += bool(r.get('direcao_arte'))
            # Abertura (regra de 01/01/2027, docs/DESEMPENHO_2027-01-01.md):
            # pergunta ou número antes do bordão, do EI-054 em diante.
            abertura.validar(r, variante=pasta.endswith('variantes'))
            # QA de roteiro PESQ-36/37 + objeto-documento/fonte
            # (regra de 30/12/2026, docs/PADRAO_PESQ36_37.md):
            # declaração roteiro_qa obrigatória para roteiro novo
            # (EI-058+ e variantes novas); EI-050–057 grandfathered
            # nesta regra (re-render paralelo do lote 5), legados
            # sem declaração são silêncio, parcial/inválida é erro.
            roteiro_qa.validar(r, variante=pasta.endswith('variantes'))
            com_qa += bool(r.get('roteiro_qa'))
            if pasta == 'roteiros' and not opiniao.legado(r):
                # frequência conta só roteiro novo: legado grandfathered
                # não entra na meta de pauta
                episodios.append(r)
                com_vuln += bool(r.get('vulnerabilidade'))
                com_humor += bool(r.get('humor'))
                com_rec += bool(r.get('reciprocidade'))
            total += 1
    print(f'Roteiros validados: {total} ({len(avisos)} legados sem opiniao, '
          'grandfathered com aviso).', flush=True)
    print(f'Formato obra (docs/FORMATO_OBRA.md): {com_trama} roteiros.', flush=True)
    print(f'Direção de arte (EI-050+ obrigatório): {com_direcao} '
          'roteiros com declaração direcao_arte.', flush=True)
    print(f'QA de roteiro PESQ-36/37 (EI-058+/variante nova '
          f'obrigatório; EI-050–057 grandfathered): {com_qa} '
          'roteiros com declaração roteiro_qa.', flush=True)
    print(f'Vulnerabilidade (opt-in): {com_vuln} de {len(episodios)} '
          'episódios novos (meta ~1 em 3; legados e demos fora da conta).',
          flush=True)
    for aviso in vulnerabilidade.avaliar_frequencia(episodios):
        print(f'  aviso de pauta: {aviso}', flush=True)
    print(f'Humor (opt-in): {com_humor} de {len(episodios)} '
          'episódios novos (meta ~1 em 2, callback ~1 em 4; legados e '
          'demos fora da conta).', flush=True)
    for aviso in humor.avaliar_frequencia(episodios):
        print(f'  aviso de pauta: {aviso}', flush=True)
    print(f'Reciprocidade (opt-in): {com_rec} de {len(episodios)} '
          'episódios novos (padrão na maioria, episódio-resposta ~1 em 4; '
          'legados e demos fora da conta).', flush=True)
    for aviso in reciprocidade.avaliar_frequencia(episodios):
        print(f'  aviso de pauta: {aviso}', flush=True)
    print(f'Entonação (opt-in): {cenas_dirigidas} cenas dirigidas '
          f'({len(avisos_entonacao)} avisos de segmentação/escrita; '
          'legado sem direção não avisa).', flush=True)
    for aviso in avisos_entonacao:
        print(f'  aviso de entonação: {aviso}', flush=True)

def main():
    validar_roteiros()
    records=validate_slice(ROOT/'fixtures')
    policy=validate('policy',load(ROOT/'config/policy.json'))
    authorize_effect(policy,'local_validation')
    print(f'Validated {len(records)+1} contracts (synthetic slice + default policy).',flush=True)
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1
if __name__=='__main__': raise SystemExit(main())
