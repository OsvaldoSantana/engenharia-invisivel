import copy
import importlib.util
import tempfile
import unittest
from pathlib import Path
from ei.contracts import ROOT, ContractError
from ei.dedup_review import corpus, review_kit, compare_reviews, evaluate_scores, tfidf_scores

spec=importlib.util.spec_from_file_location('benchmark_embeddings', ROOT/'scripts/benchmark_embeddings.py')
emb=importlib.util.module_from_spec(spec);spec.loader.exec_module(emb)

class DedupReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs,cls.flagged,cls.sha=corpus('2026-12-07')
        cls.bundle=review_kit('2026-12-07',2402)

    def test_review_kit_is_blind_and_deterministic(self):
        b=self.bundle;self.assertEqual(b,review_kit('2026-12-07',2402));self.assertEqual(len(b['kit']['cards']),53)
        self.assertEqual(len(b['private_mapping']['mapping']),53);self.assertFalse(b['release_authorized'])
        for c in b['kit']['cards']: self.assertEqual(set(c),{'pair_id','left','right'})
        self.assertNotEqual(b['kit_sha256'],review_kit('2026-12-07',2403)['kit_sha256'])

    def reviews(self):
        labels={c['pair_id']:'distinct' for c in self.bundle['kit']['cards']}
        a={'kit_sha256':self.bundle['kit_sha256'],'reviewer_id':'A','labels':labels}
        return a,dict(copy.deepcopy(a),reviewer_id='B')

    def test_agreement_requires_adjudication_for_uncertain(self):
        a,b=self.reviews();keys=list(a['labels']);a['labels'][keys[0]]=b['labels'][keys[0]]='uncertain';b['labels'][keys[1]]='equivalent'
        r=compare_reviews(self.bundle['kit'],a,b);self.assertEqual(r['adjudication_required'],sorted(keys[:2]));self.assertFalse(r['independence_verified']);self.assertFalse(r['release_authorized'])

    def test_review_identity_hash_and_coverage(self):
        a,b=self.reviews()
        for bad in (dict(b,reviewer_id='A'),dict(b,kit_sha256='0'*64),dict(b,labels={}),dict(b,labels=dict(b['labels'],EXTRA='distinct'))):
            with self.assertRaises(ContractError): compare_reviews(self.bundle['kit'],a,bad)

    def test_scores_calibration_ignores_test_labels(self):
        scores={p['id']:.8 if p['duplicate'] else .2 for p in self.pairs} # synthetic harness, not evidence
        result=evaluate_scores(self.pairs,scores,[.3,.5,.7]);changed=copy.deepcopy(self.pairs)
        for p in changed:
            if p['split']=='test': p['duplicate']=not p['duplicate']
        other=evaluate_scores(changed,scores,[.3,.5,.7]);self.assertEqual(result['threshold'],other['threshold']);self.assertEqual(result['dev'],other['dev']);self.assertNotEqual(result['test'],other['test'])

    def test_score_coverage_and_nonfinite(self):
        scores={p['id']:.5 for p in self.pairs}
        for bad in ({},dict(scores,EXTRA=.5),dict(scores,**{self.pairs[0]['id']:float('nan')})):
            with self.assertRaises(ContractError): evaluate_scores(self.pairs,bad,[.5])

    def test_snapshot_checks(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);files={}
            for n in ('config.json','tokenizer_config.json','tokenizer.json','model.safetensors'):
                p=folder/n;p.write_bytes(b'fixture only');files[n]=emb.file_hash(p)
            manifest={'model_id':emb.MODEL,'revision':'a'*40,'files':files}
            self.assertEqual(len(emb.validate_snapshot(folder,manifest)),64)
            (folder/'model.safetensors').write_bytes(b'changed')
            with self.assertRaises(ContractError):emb.validate_snapshot(folder,manifest)
            with self.assertRaises(ContractError):emb.validate_snapshot(folder,dict(manifest,revision='main'))
            with self.assertRaises(ContractError):emb.validate_snapshot(folder,dict(manifest,files=dict(files,**{'evil.py':'a'*64})))

    @unittest.skipUnless(importlib.util.find_spec('sklearn'), 'optional sklearn unavailable')
    def test_optional_tfidf_real_scores(self):
        scores,version=tfidf_scores(self.pairs);r=evaluate_scores(self.pairs,scores,[.1,.3,.5]);self.assertTrue(version);self.assertEqual(sum(r['test'][k] for k in ('tp','fp','fn','tn')),24);self.assertFalse(r['release_authorized'])
