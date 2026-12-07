"""Offline EI-01 acceptance. A clean Git checkout and installed requirements are required."""
import argparse
import json
import os
import platform
import re
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from ei.operational import Store, restore


def run(*args):
    result = subprocess.run(args, cwd=ROOT, capture_output=True, encoding='utf-8',
                            errors='replace', timeout=180,
                            env={**os.environ, 'PYTHONUTF8': '1'})
    if result.returncode:
        raise RuntimeError(f'{args[0]} failed ({result.returncode}):\n{result.stdout}\n{result.stderr}')
    return result.stdout + result.stderr


def snapshot(path):
    with closing(sqlite3.connect(path)) as db:
        return {table: db.execute(f'SELECT * FROM {table} ORDER BY 1').fetchall()
                for table in ('metadata', 'episodes', 'jobs', 'costs', 'audit')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--require-windows312', action='store_true')
    args = parser.parse_args()
    report = args.report.resolve()
    if report.exists(): raise SystemExit('Choose a new report path; no overwrite.')
    report.parent.mkdir(parents=True, exist_ok=True)
    evidence = {'protocol': 'EI-01.2-v1', 'started_at': datetime.now(timezone.utc).isoformat(),
                'os': platform.system(), 'python': platform.python_version(),
                'sqlite': sqlite3.sqlite_version, 'architecture': platform.machine(),
                'status': 'failed', 'synthetic_only': True}
    try:
        if args.require_windows312 and (platform.system() != 'Windows' or sys.version_info[:2] != (3, 12)):
            raise RuntimeError('Windows / Python 3.12 required for this acceptance.')
        if run('git', 'status', '--porcelain').strip(): raise RuntimeError('Clean Git checkout required.')
        evidence['commit'] = run('git', 'rev-parse', 'HEAD').strip()
        evidence['tree'] = run('git', 'rev-parse', 'HEAD^{tree}').strip()
        output = run(sys.executable, 'scripts/check.py')
        match = re.search(r'Ran (\d+) tests? in ', output)
        if not match: raise RuntimeError('Test count missing.')
        evidence['tests_passed'] = int(match.group(1))
        with tempfile.TemporaryDirectory(prefix='ei01-accept-') as tmp:
            db, backup, restored = (Path(tmp) / n for n in ('demo.db', 'backup.db', 'restored.db'))
            run(sys.executable, 'scripts/ei01_demo.py', '--db', str(db), '--backup', str(backup))
            before = snapshot(db)
            run(sys.executable, 'scripts/ei01_demo.py', '--db', str(db))
            if snapshot(db) != before: raise RuntimeError('Demo replay changed state.')
            restore(backup, restored)
            if Store(restored).state('FIX-EP-001') != 'QA_APPROVED': raise RuntimeError('Restore state mismatch.')
            if snapshot(restored) != before: raise RuntimeError('Restore content mismatch.')
            if len(before['jobs']) != 8 or any(row[5] != 'SUCCEEDED' for row in before['jobs']):
                raise RuntimeError('Expected eight successful fixture jobs.')
            if before['costs']: raise RuntimeError('Unexpected financial records.')
            evidence.update(fixture_jobs=8, replay_equal=True, restore_equal=True,
                            financial_records=0, audit_events=len(before['audit']))
        if run('git', 'rev-parse', 'HEAD').strip() != evidence['commit'] or run('git', 'status', '--porcelain').strip():
            raise RuntimeError('Checkout changed during validation.')
        evidence['status'] = 'passed'
    except Exception as exc:
        evidence['error'] = str(exc)
    evidence['finished_at'] = datetime.now(timezone.utc).isoformat()
    with report.open('x', encoding='utf-8') as handle:
        json.dump(evidence, handle, indent=2, ensure_ascii=False)
        handle.write('\n')
    print(json.dumps(evidence, indent=2, ensure_ascii=False))
    return 0 if evidence['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
