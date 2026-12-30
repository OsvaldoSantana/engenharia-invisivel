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
    from ei.producao import entonacao, humor, opiniao, qa_planos, reciprocidade, vulnerabilidade
    from ei.producao.roteiro import carregar
    avisos, total, com_vuln, com_humor, com_rec, episodios, ids = [], 0, 0, 0, 0, [], set()
    cenas_dirigidas, avisos_entonacao = 0, []
    com_planos, lote5_sem_planos = 0, []
    for pasta in ('roteiros', 'roteiros/variantes', 'roteiros/demo'):
        for arq in sorted((ROOT / pasta).glob('*.json')):
            ids.add(carregar(arq)['id'])  # callback do humor referencia id existente
    for pasta in ('roteiros', 'roteiros/variantes', 'roteiros/demo'):
        for arq in sorted((ROOT / pasta).glob('*.json')):
            r = carregar(arq)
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
            # QA de planos (qa_planos.py): quem declara plano/recurso/
            # estímulo (ou marca qa_planos) é cobrado por inteiro —
            # declaração parcial/ruim reprova aqui. Lote 5 (EI-048–057)
            # sem declaração ainda é aviso até a re-anotação entrar;
            # legado fora do lote 5 sem declaração não é cobrado.
            if qa_planos.declara(r) or r.get('qa_planos'):
                com_planos += 1
                rel = qa_planos.validar(r)
                if not rel['aprovado']:
                    raise AssertionError(
                        f"{r['id']}: QA de planos reprovou: "
                        + ' | '.join(rel['problemas']))
            elif qa_planos.lote5(r) and pasta == 'roteiros':
                lote5_sem_planos.append(r['id'])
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
    print(f'QA de planos: {com_planos} roteiros com declaração aprovados; '
          f'lote 5 sem declaração (aviso até re-anotar): '
          f'{len(lote5_sem_planos)} {lote5_sem_planos}.', flush=True)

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
