"""Offline validation entry point; exit non-zero on any failure."""
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from ei.contracts import validate, validate_slice, load
from ei.policy import authorize_effect

def main():
    records=validate_slice(ROOT/'fixtures')
    policy=validate('policy',load(ROOT/'config/policy.json'))
    authorize_effect(policy,'local_validation')
    print(f'Validated {len(records)+1} contracts (synthetic slice + default policy).',flush=True)
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1
if __name__=='__main__': raise SystemExit(main())
