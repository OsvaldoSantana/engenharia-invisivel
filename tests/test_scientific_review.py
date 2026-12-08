import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from ei.contracts import ContractError, load
from ei.panel import fingerprint
from ei.scientific_review import (DATA, GATE, CRITERIA, build, verify,
                                  compile_outline, review_packet, record_review, adversarial_checks)
from ei.qa import validate_report

DATE='2026-12-07'


class ScientificReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=build(DATE)
        cls.raw=load(DATA)
        cls.packet=review_packet(cls.report,DATE)

    def altered_data(self,mutation):
        raw=copy.deepcopy(self.raw);mutation(raw)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'data.json';p.write_text(json.dumps(raw,ensure_ascii=False),encoding='utf-8')
            with self.assertRaises(ContractError):build(DATE,data=p)

    def plan(self,i=0):
        p=self.report['artifact']['handoffs'][i]
        return {'candidate_id':p['candidate_id'],'handoff_sha256':p['handoff_sha256'],
                'block_ids':['question']+[b['id'] for b in p['blocks'] if b['kind']=='claim']+
                [next(b['id'] for b in p['blocks'] if b['kind']=='illustrative_case'),'limits']}

    def submission(self):
        return {'schema_version':1,'artifact_sha256':self.packet['artifact_sha256'],
                'reviewer_ref':'fixture-reviewer-not-a-real-specialist','conflict_declaration':'none_declared',
                'judgments':[{'claim_id':c['claim_id'],'entry_sha256':c['entry_sha256'],'verdict':'supported',
                              'criteria':dict.fromkeys(CRITERIA,'pass'),'evidence_note':'Synthetic test only; no real review.'}
                             for c in self.packet['claims']]}

    def test_scope_and_sources(self):
        a=self.report['artifact'];self.assertEqual(a['summary'],{'packs':3,'claims_with_additional_support':6,'additional_sources':5,'independently_verified_claims':0,'scientifically_approved':0})
        self.assertEqual(len(a['source_catalog']),10);self.assertEqual(a['qg02'],'blocked')
        self.assertEqual(self.report['qa']['gate_id'],GATE);self.assertEqual(self.report['qa']['status'],'pass')
        self.assertFalse(self.report['qa']['release_authorized']);self.assertFalse(a['production_authorized'])
        self.assertTrue(all(x['original_entry']['claim']['verification_status']=='pending' for x in a['assessments']))

    def test_adversarial_controls(self):
        rows=adversarial_checks();self.assertEqual(len(rows),11);self.assertTrue(all(r['status']=='pass' for r in rows))
        with patch('ei.scientific_review.evaluate',return_value={'p_pa':42,'torque_nm':42,'travel2_m':.1,'force2_n':42,'work1_j':1,'work2_j':1}):
            with self.assertRaises(ContractError):adversarial_checks()

    def test_stale_claim(self):
        self.altered_data(lambda d:d['assessments'][0].update(entry_sha256='0'*64))

    def test_foreign_source(self):
        self.altered_data(lambda d:d['assessments'][0].update(additional_source_ids=['NASA-TOR-01']))
        self.altered_data(lambda d:d['sources'][0].update(url='https://example.org/republished'))

    def test_duplicate_and_incomplete(self):
        self.altered_data(lambda d:d['assessments'].append(d['assessments'][0]))
        self.altered_data(lambda d:d['assessments'].pop())
        self.altered_data(lambda d:d['sources'].pop())

    def test_no_asserted_independence(self):
        self.altered_data(lambda d:d['assessments'][0].update(assessment='independently_verified'))
        self.altered_data(lambda d:d['assessments'][0].update(mandatory_limit=''))
        with self.assertRaises(ContractError):validate_report(dict(self.report['qa'],gate_id='QG-02'),expected_sha256=self.report['artifact_sha256'])

    def test_compile_all_three(self):
        for i in range(3):
            p=self.plan(i);out=compile_outline(self.report,DATE,p)
            self.assertEqual(len(out['blocks']),5);self.assertEqual(out['blocks'][0]['kind'],'question')
            self.assertEqual(out['blocks'][-1]['kind'],'limits');self.assertFalse(out['scientific_approval'])
            self.assertFalse(out['production_authorized']);self.assertFalse(out['publication_authorized'])
            self.assertTrue(all(x['conditions'] and x['mandatory_limit'] and x['claim_status']=='pending' for x in out['blocks'] if x['kind']=='claim'))

    def test_reorder_only_claims(self):
        p=self.plan();p['block_ids'][1:3]=reversed(p['block_ids'][1:3]);out=compile_outline(self.report,DATE,p)
        self.assertEqual([x['id'] for x in out['blocks']],p['block_ids'])

    def test_invented_text_even_with_valid_claim_id(self):
        p=self.plan();p['narration']='A pressao do chuveiro dobra com a distancia horizontal.'
        with self.assertRaises(ContractError):compile_outline(self.report,DATE,p)

    def test_foreign_example(self):
        p=self.plan();p['block_ids'][-2]=self.plan(1)['block_ids'][-2]
        with self.assertRaises(ContractError):compile_outline(self.report,DATE,p)

    def test_omission_or_reordering_of_limits(self):
        p=self.plan();p['block_ids'].pop()
        with self.assertRaises(ContractError):compile_outline(self.report,DATE,p)
        p=self.plan();p['block_ids'][1],p['block_ids'][-1]=p['block_ids'][-1],p['block_ids'][1]
        with self.assertRaises(ContractError):compile_outline(self.report,DATE,p)

    def test_stale_handoff(self):
        p=self.plan();p['handoff_sha256']='0'*64
        with self.assertRaises(ContractError):compile_outline(self.report,DATE,p)

    def test_rehashed_report_tampering(self):
        r=copy.deepcopy(self.report);r['artifact']['handoffs'][0]['blocks'][1]['text']='A pressao estatica depende da cor da tubulacao.'
        r['artifact']['handoffs'][0]['handoff_sha256']=fingerprint({k:v for k,v in r['artifact']['handoffs'][0].items() if k!='handoff_sha256'})
        r['artifact_sha256']=fingerprint(r['artifact']);r['qa']['artifact_sha256']=r['artifact_sha256']
        with self.assertRaises(ContractError):verify(r,DATE)

    def test_packet_contains_original_claims(self):
        self.assertEqual(len(self.packet['claims']),6)
        for c in self.packet['claims']:
            self.assertEqual(c['entry_sha256'],fingerprint(c['original_entry']))
            self.assertEqual(set(c['required_criteria']),set(CRITERIA))

    def test_complete_declared_review_still_blocked(self):
        s=self.submission();r=record_review(self.report,DATE,s)
        self.assertEqual(r['declared_counts']['supported'],6);self.assertFalse(r['independence_verified'])
        self.assertEqual(r['review_authentication'],'unverified');self.assertEqual(r['qg02'],'blocked')
        self.assertFalse(r['production_authorized']);self.assertFalse(r['publication_authorized'])

    def test_reviewer_cannot_bypass_criteria(self):
        s=self.submission();s['judgments'][0]['criteria']['source_support']='fail'
        with self.assertRaises(ContractError):record_review(self.report,DATE,s)

    def test_incomplete_or_stale_review(self):
        s=self.submission();s['judgments'].pop()
        with self.assertRaises(ContractError):record_review(self.report,DATE,s)
        s=self.submission();s['artifact_sha256']='0'*64
        with self.assertRaises(ContractError):record_review(self.report,DATE,s)

    def test_conflict_does_not_promote(self):
        s=self.submission();s['conflict_declaration']='conflict_declared';r=record_review(self.report,DATE,s)
        self.assertEqual(r['qg02'],'blocked');self.assertFalse(r['independence_verified'])
