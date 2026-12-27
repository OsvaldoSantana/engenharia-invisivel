"""Offline validation entry point; exit non-zero on any failure."""
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from ei.contracts import validate, validate_slice, load
from ei.policy import authorize_effect

def validar_roteiros():
    # Portão do campo opiniao (Carisma item 3, docs/CARISMA_3_OPINIAO.md):
    # obrigatório em roteiro novo, aviso em legado. Mora aqui e não em
    # roteiro.py porque roteiro.py entra no hash de estoque de todos os
    # vídeos; check.py é o portão de merge e não entra no hash.
    from ei.producao import opiniao
    from ei.producao.roteiro import carregar
    avisos, total = [], 0
    for pasta in ('roteiros', 'roteiros/variantes', 'roteiros/demo'):
        for arq in sorted((ROOT / pasta).glob('*.json')):
            avisos += opiniao.validar(carregar(arq)); total += 1
    print(f'Roteiros validados: {total} ({len(avisos)} legados sem opiniao, '
          'grandfathered com aviso).', flush=True)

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
