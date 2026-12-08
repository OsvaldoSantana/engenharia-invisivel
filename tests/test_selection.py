import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from ei.contracts import ContractError, ROOT, load
from ei.market import build_report
from ei.panel import fingerprint
from ei.qa import validate_report
from ei.selection import ASSESSMENTS, RUBRIC, select, verify, validate_assessments, order_key

DAY='2026-12-07'


class SelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates=build_report(as_of=DAY)['candidates']
        cls.raw=load(ASSESSMENTS)
        cls.report=select(DAY)
        cls.artifact=cls.report['artifact']
        cls.rows=[r for q in cls.artifact['queues'].values() for r in q]

    def test_coverage_and_separation(self):
        self.assertEqual(len(self.rows),38)
        self.assertEqual(len({r['candidate_id'] for r in self.rows}),38)
        self.assertEqual(len(self.artifact['queues']['research']),28)
        self.assertEqual(len(self.artifact['queues']['originality_review']),10)
        self.assertTrue(all(r['originality_disposition']=='review_required' for r in self.artifact['queues']['originality_review']))
        self.assertTrue(all(r['originality_disposition']=='not_flagged_unreviewed' for r in self.artifact['queues']['research']))

    def test_unknowns_and_no_release(self):
        for r in self.rows:
            self.assertTrue(all(r[k] is None for k in ['editorial_score','demand_score','reuse_score','estimated_cost_centavos']))
            self.assertIsNone(r['ratings']['demand']);self.assertIsNone(r['ratings']['reuse'])
            self.assertEqual(r['ratings']['sources'],1)
            self.assertFalse(r['approved']);self.assertFalse(r['production_authorized'])
            self.assertIn('scientific_claims_unverified',r['blocking_reasons'])
        self.assertFalse(self.artifact['ranking_for_production_allowed'])
        self.assertFalse(self.artifact['publication_authorized'])
        self.assertEqual(self.artifact['summary']['approved'],0)

    def test_weighted_bounds(self):
        self.assertEqual(sum(RUBRIC['weights'].values()),100)
        for r in self.rows:
            expected=sum(RUBRIC['weights'][k]*v for k,v in r['ratings'].items() if v is not None)
            self.assertEqual(r['known_weighted_quarters'],expected)
            self.assertEqual(r['conditional_score_interval'],[expected/4,expected/4+35])
            self.assertLessEqual(r['conditional_score_interval'][1],100)

    def test_order_and_decision_identity(self):
        for rows in self.artifact['queues'].values():
            self.assertEqual(rows,sorted(rows,key=order_key))
            for i,r in enumerate(rows,1):
                self.assertEqual(r['queue_position'],i)
                core={k:v for k,v in r.items() if k!='decision_id'}
                self.assertEqual(r['decision_id'],'SEL-'+fingerprint({'input_hashes':self.artifact['inputs'],'record':core})[:24])
        self.assertEqual(self.report,select(DAY))

    def test_stale_candidate_assessment_rejected(self):
        cs=copy.deepcopy(self.candidates);cs[0]['question']+=' Alterado?'
        with self.assertRaises(ContractError):validate_assessments(self.raw,cs)

    def test_missing_and_duplicate_assessments(self):
        for records in [self.raw['records'][:-1],self.raw['records']+[self.raw['records'][0]]]:
            with self.assertRaises(ContractError):validate_assessments(dict(self.raw,records=records),self.candidates)

    def test_invalid_score_and_extra_fields(self):
        for v in [True,0,5,1.5,None]:
            a=copy.deepcopy(self.raw);a['records'][0]['ratings']['relevance']=v
            with self.assertRaises(ContractError):validate_assessments(a,self.candidates)
        a=copy.deepcopy(self.raw);a['records'][0]['ratings']['demand']=4
        with self.assertRaises(ContractError):validate_assessments(a,self.candidates)
        a=copy.deepcopy(self.raw);a['records'][0]['approved']=True
        with self.assertRaises(ContractError):validate_assessments(a,self.candidates)

    def test_unrecognized_provenance_and_empty_reason(self):
        with self.assertRaises(ContractError):validate_assessments(dict(self.raw,origin='verified_market'),self.candidates)
        a=copy.deepcopy(self.raw);a['records'][0]['rationales']['relevance']=' '
        with self.assertRaises(ContractError):validate_assessments(a,self.candidates)

    def test_market_counts_do_not_change_queue(self):
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'radar';shutil.copytree(ROOT/'research/radar',dest)
            p=dest/'evidence01.json';data=load(p)
            counter=next(r for r in data if r['kind']=='indexed_video_counter');counter['reported_views']+=1000000
            p.write_text(json.dumps(data),encoding='utf-8')
            changed=select(DAY,data=dest)
        self.assertNotEqual(changed['artifact_sha256'],self.report['artifact_sha256'])
        for q in self.artifact['queues']:
            self.assertEqual([r['candidate_id'] for r in self.artifact['queues'][q]],[r['candidate_id'] for r in changed['artifact']['queues'][q]])
            self.assertTrue(all(r['demand_score'] is None for r in changed['artifact']['queues'][q]))

    def test_expired_evidence_not_used(self):
        later=select('2027-01-07')
        for q in self.artifact['queues']:
            self.assertEqual([r['candidate_id'] for r in self.artifact['queues'][q]],[r['candidate_id'] for r in later['artifact']['queues'][q]])
        self.assertNotEqual(later['artifact_sha256'],self.report['artifact_sha256'])

    def test_qa_reproducibility_and_tampering(self):
        self.assertEqual(self.report['qa']['status'],'pass')
        self.assertFalse(self.report['qa']['release_authorized'])
        self.assertEqual(self.report,verify(self.report,DAY))
        changed=copy.deepcopy(self.report);changed['artifact']['queues']['research'][0]['approved']=True
        # Even a changed hash and plausible QA report do not reproduce the source inputs.
        changed['artifact_sha256']=fingerprint(changed['artifact']);changed['qa']['artifact_sha256']=changed['artifact_sha256']
        with self.assertRaises(ContractError):verify(changed,DAY)
        with self.assertRaises(ContractError):validate_report(self.report['qa'],expected_sha256='0'*64)
        with self.assertRaises(ContractError):validate_report(dict(self.report['qa'],gate_id='QG-01'),expected_sha256=self.report['artifact_sha256'])

    def test_no_cost_proxy_currency(self):
        self.assertEqual(self.artifact['summary']['cost_measured'],0)
        self.assertEqual(self.artifact['summary']['visual_complexity'],{'high':10,'low':11,'medium':17})
        self.assertTrue(all(r['cost_basis']=='unmeasured' for r in self.rows))

    def test_report_isolation_and_strict_replay(self):
        r=select(DAY);r['artifact']['rubric']['weights']['demand']=0
        self.assertEqual(RUBRIC['weights']['demand'],25)
        with self.assertRaises(ContractError):verify(r,DAY)
        r=select(DAY);r['artifact']['production_authorized']=0
        with self.assertRaises(ContractError):verify(r,DAY)
