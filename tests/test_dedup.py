import copy
import unittest
from ei.contracts import ContractError, ROOT
from ei.dedup import benchmark, build, load_pairs, scores, screen
from ei.market import build_report
from ei.qa import validate_report


class DedupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus=build_report(as_of='2026-12-07')['candidates']
        cls.rows=load_pairs((ROOT/'research/radar/dedup_pairs.tsv').read_bytes(),cls.corpus)
        cls.result=build('2026-12-07')

    def test_benchmark_groups_and_labels(self):
        b=self.result['benchmark']
        self.assertEqual(b['split_sizes'],{'dev':24,'test':24})
        self.assertFalse(b['independent_validation'])
        self.assertFalse(b['production_calibrated'])
        for m in b['method_results'].values():
            self.assertEqual(sum(m['test'][k] for k in ('tp','fp','fn','tn')),24)

    def test_calibration_only_dev(self):
        changed=copy.deepcopy(self.rows)
        for p in changed:
            if p['split']=='test': p['duplicate']=not p['duplicate']
        a,b=benchmark(self.rows),benchmark(changed)
        for name in a['method_results']:
            self.assertEqual(a['method_results'][name]['threshold'],b['method_results'][name]['threshold'])
            self.assertEqual(a['method_results'][name]['dev'],b['method_results'][name]['dev'])

    def test_group_leakage(self):
        rows=copy.deepcopy(self.rows);rows[-1]['group']=rows[0]['group']
        with self.assertRaises(ContractError): benchmark(rows)

    def test_topic_leakage(self):
        rows=copy.deepcopy(self.rows);rows[-1]['left']=rows[0]['left']
        with self.assertRaises(ContractError): benchmark(rows)

    def test_duplicate_pair_even_reversed(self):
        row=copy.deepcopy(self.rows[0]);row['id']='extra';row['left'],row['right']=row['right'],row['left']
        with self.assertRaises(ContractError): benchmark(self.rows+[row])

    def test_invalid_label_and_anchor(self):
        raw=(ROOT/'research/radar/dedup_pairs.tsv').read_bytes()
        for changed in (raw.replace(b'\tyes\t',b'\ttrue\t',1),raw.replace(b'\twater_tank\t',b'\tunknown_anchor\t',1)):
            with self.assertRaises(ContractError): load_pairs(changed,self.corpus)

    def test_concept_paraphrase_and_hard_negative(self):
        p=self.rows[1];self.assertEqual(scores(p['left'],p['right'])['exact'],0)
        self.assertGreaterEqual(scores(p['left'],p['right'])['concept'],.75)
        p=self.rows[35];self.assertFalse(p['duplicate'])
        self.assertLess(scores(p['left'],p['right'])['concept'],.75)

    def test_pair_coverage_and_review(self):
        s=self.result['screen']; self.assertEqual(s['pairs_examined'],703)
        self.assertEqual(s['candidate_count'],38)
        self.assertGreaterEqual(len(s['flagged_pairs']),2)
        for pair in s['flagged_pairs']:
            self.assertEqual(s['candidate_dispositions'][pair['left']],'review_required')
            self.assertEqual(s['candidate_dispositions'][pair['right']],'review_required')
        self.assertEqual(s['approved_count'],0);self.assertEqual(s['automatic_deletions'],0)
        self.assertEqual(self.result['qa']['status'],'pass')
        self.assertFalse(self.result['qa']['release_authorized'])

    def test_exact_duplicate_review_never_delete(self):
        a=copy.deepcopy(self.corpus[0]); b=dict(a,candidate_id='OTHER')
        s=screen([a,b],self.result['benchmark'])['screen']
        self.assertEqual(len(s['flagged_pairs']),1)
        self.assertIn('exact',s['flagged_pairs'][0]['flags'])
        self.assertEqual(s['automatic_deletions'],0)
        with self.assertRaises(ContractError): screen([a,a],self.result['benchmark'])

    def test_invalid_threshold(self):
        b=copy.deepcopy(self.result['benchmark']);b['method_results']['concept']['threshold']=0
        with self.assertRaises(ContractError): screen(self.corpus,b)

    def test_hash_and_full_gate_block(self):
        r=self.result['qa']
        with self.assertRaises(ContractError): validate_report(r,expected_sha256='f'*64)
        with self.assertRaises(ContractError): validate_report(dict(r,gate_id='QG-01'),expected_sha256=self.result['screen_sha256'])

    def test_order_invariance(self):
        self.assertEqual(screen(list(reversed(self.corpus)),self.result['benchmark'])['screen_sha256'],self.result['screen_sha256'])
