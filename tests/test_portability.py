"""Cross-platform text provenance regressions. No API requests or paid effects."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from ei.contracts import ROOT, ContractError, repository_text_bytes
from ei.radar import digest

# Frozen from the exact LF tree of the merged PR #13, not regenerated.
EXPECTED = {
    'market': 'd8c2453479163a6f01938d8401b1ef7f474057812329542eced68eeaa912ae96',
    'selection': 'a7e05fc392bdc4fc186a2bb8cb35b83aa59aee61cd9ecef43674e23a9d37eb81',
    'knowledge': 'b68fdb3a2901aae8cee034069f1e17a078ab706f2edc6302d4450814e6ef3e0d',
    'science': '6d745b9345d9113efc3b87a570067a4b0599e79a00605e7f7126ae6481782761',
    'narrative': 'bbe7dfeaa1fbb22406eda18005c54327ee0f809cfdb61721873531d5117e579e',
    'provider': '3d77a6f740c7dfa7ee5745b306478584232a43681bde2d2f18a483ffb4f4b6ba',
    'live': '0e015d61b9171092074b32c05a6903f4979b1ea78f61a65a762d27693c177662',
}
PROBE = '''
import json
from ei.market import build_report
from ei.panel import fingerprint
from ei.selection import select
from ei.knowledge import build
from ei.scientific_review import build as science
from ei.narrative import build as narrative
from ei.provider import make_plan
from ei.live_pilot import plan
D = '2026-12-07'
print(json.dumps({'market': fingerprint(build_report(as_of=D)),
 'selection': select(D)['artifact_sha256'], 'knowledge': build(D)['artifact_sha256'],
 'science': science(D)['artifact_sha256'], 'narrative': narrative(D)['artifact_sha256'],
 'provider': make_plan(D,'claude-sonnet-5-5')[0]['plan_sha256'],
 'live': plan()[0]['plan_sha256']}))
'''

class PortabilityTests(unittest.TestCase):
    def test_normalize_only_crlf_and_preserve_real_edits(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'sample.json'
            lf = b'{"x":"a b"}\n'
            p.write_bytes(lf)
            self.assertEqual(repository_text_bytes(p), lf)
            p.write_bytes(lf.replace(b'\n', b'\r\n'))
            self.assertEqual(digest(repository_text_bytes(p)), hashlib.sha256(lf).hexdigest())
            p.write_bytes(lf.replace(b'a b', b'ab'))
            self.assertNotEqual(digest(repository_text_bytes(p)), digest(lf))
            p.write_bytes(lf.replace(b'\n', b'\r'))
            with self.assertRaises(ContractError): repository_text_bytes(p)
            p.write_bytes(b'\xff')
            with self.assertRaises(UnicodeDecodeError): repository_text_bytes(p)

    def test_full_handoff_and_live_plan_preserve_lf_ids_with_crlf(self):
        # Copy the repository inputs; never rewrite the user's checkout.
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            for name in ('src','schemas','research','config','fixtures'):
                shutil.copytree(ROOT/name, r/name, ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
            env = dict(os.environ, PYTHONPATH=str(r/'src'), PYTHONUTF8='1')
            def probe():
                return json.loads(subprocess.check_output([sys.executable,'-c',PROBE],cwd=r,env=env,text=True,encoding='utf-8',timeout=90))
            # The current checkout may already have CRLF. Normalize explicitly.
            paths = [p for p in r.rglob('*') if p.is_file() and p.suffix in ('.py','.json','.tsv')]
            for p in paths: p.write_bytes(p.read_bytes().replace(b'\r\n',b'\n'))
            self.assertEqual(probe(), EXPECTED)
            for p in paths: p.write_bytes(p.read_bytes().replace(b'\n',b'\r\n'))
            self.assertEqual(probe(), EXPECTED)
