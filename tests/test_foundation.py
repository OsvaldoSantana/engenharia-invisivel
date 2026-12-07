import copy
import json
import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timezone
from ei.contracts import ROOT, ContractError, load, validate, validate_slice
from ei.policy import authorize_effect, authorize_data_use, episode_transition, publication_transition

class Foundation(unittest.TestCase):
    def setUp(self): self.policy=load(ROOT/'config/policy.json')
    def rec(self,k): return load(ROOT/'fixtures'/f'{k}.json')
    def bad(self,k,**kw):
        d=self.rec(k); d.update(kw)
        with self.assertRaises(ContractError): validate(k,d)
    def test_slice(self): self.assertEqual(len(validate_slice(ROOT/'fixtures')),10)
    def test_extra_fields(self): self.bad('topic',extra=True)
    def test_source_url(self): self.bad('source',url='file:///etc/passwd')
    def test_verified_source_timestamp(self): self.bad('source',verification_status='verified')
    def test_claim_sources(self): self.bad('claim',source_ids=[])
    def test_script_duration(self): self.bad('script',target_duration_seconds=30)
    def test_duplicate_segment(self):
        d=self.rec('script'); d['segments'].append(d['segments'][-1]); self.bad('script',segments=d['segments'])
    def test_unknown_action(self):
        d=self.rec('scene_manifest'); d['shots'][0]['action']='exec'; self.bad('scene_manifest',shots=d['shots'])
    def test_invalid_params(self):
        d=self.rec('scene_manifest'); d['shots'][0]['params']['fraction']=2; self.bad('scene_manifest',shots=d['shots'])
    def test_gap(self):
        d=self.rec('scene_manifest'); d['shots'][1]['start_frame']+=1; self.bad('scene_manifest',shots=d['shots'])
    def test_overlap(self):
        d=self.rec('scene_manifest'); d['shots'][1]['start_frame']-=1; self.bad('scene_manifest',shots=d['shots'])
    def test_coverage(self): self.bad('scene_manifest',frame_count=1801)
    def test_unit(self):
        d=self.rec('scene_manifest'); d['shots'][-1]['params']['unit']='m'; self.bad('scene_manifest',shots=d['shots'])
    def test_asset(self): self.bad('scene_manifest',assets=['other'])
    def test_unavailable_zero(self): self.bad('metric_observation',value=0)
    def test_available_without_value(self): self.bad('metric_observation',status='available')
    def test_negative_count(self): self.bad('metric_observation',status='available',value=-1,collected_at='2026-12-07T12:00:00Z')
    def test_external_training_no_grant(self): self.bad('metric_observation',origin='platform',permitted_uses=['model_training'])
    def test_fixture_learning(self): self.bad('metric_observation',permitted_uses=['internal_experiment'])
    def test_attempt_limit(self): self.bad('job',attempt=3,max_attempts=2)
    def test_running_without_lease(self): self.bad('job',status='RUNNING')
    def test_receipt_required(self): self.bad('publication',status='PUBLISHED')
    def test_unpublished_receipt(self): self.bad('publication',external_id='unexpected')
    def test_no_promotion_without_evidence(self): self.bad('decision',status='approved')
    def test_rollback(self): self.bad('decision',rollback_version=2)
    def test_negative_cost(self): self.bad('cost_event',amount_centavos=-1)
    def test_local_ok(self): self.assertTrue(authorize_effect(self.policy,'local_validation'))
    def test_all_external_blocked(self):
        for op in ('paid_provider','collection','publication','generative_image'):
            with self.subTest(op=op), self.assertRaises(ContractError): authorize_effect(self.policy,op)
    def test_paid_local_invalid(self):
        with self.assertRaises(ContractError): authorize_effect(self.policy,'local_validation',1)
    def test_policy_positive_needs_approval(self):
        with self.assertRaises(ContractError): validate('policy',{**self.policy,'mode':'pilot','monthly_budget_centavos':1})
    def test_policy_foundation_fail_closed(self):
        with self.assertRaises(ContractError): validate('policy',{**self.policy,'publication_enabled':True,'publication_approval_id':'X'})
    def test_budget_limit(self):
        p={**self.policy,'mode':'pilot','monthly_budget_centavos':100,'episode_budget_centavos':30,'budget_approval_id':'SYNTHETIC-TEST'}
        self.assertTrue(authorize_effect(p,'paid_provider',10,90,20))
        with self.assertRaises(ContractError): authorize_effect(p,'paid_provider',11,90,20)
        with self.assertRaises(ContractError): authorize_effect(p,'paid_provider',11,0,20)
    def test_unknown_effect(self):
        with self.assertRaises(ContractError): authorize_effect(self.policy,'shell')
    def test_episode_next(self): self.assertEqual(episode_transition('RENDERED','QA_APPROVED'),'QA_APPROVED')
    def test_episode_skip(self):
        with self.assertRaises(ContractError): episode_transition('DISCOVERED','QA_APPROVED')
    def test_reconciliation(self):
        with self.assertRaises(ContractError): publication_transition('RECONCILIATION_REQUIRED','DRAFT')
        self.assertEqual(publication_transition('RECONCILIATION_REQUIRED','DRAFT',True),'DRAFT')
    def test_no_repeat_uncertain(self):
        with self.assertRaises(ContractError): publication_transition('RECONCILIATION_REQUIRED','SUBMITTING')
    def test_data_grant_expired(self):
        p={**self.policy,'mode':'pilot','approved_platform_uses':[dict(approval_id='SYNTHETIC',provider='youtube_analytics',purposes=['authorized_reporting'],expires_at='2026-12-08T00:00:00Z')]}
        d={**self.rec('metric_observation'),'origin':'platform','status':'available','value':10,'collected_at':'2026-12-07T12:00:00Z','approval_id':'SYNTHETIC','permitted_uses':['authorized_reporting']}
        self.assertTrue(authorize_data_use(p,d,'authorized_reporting',datetime(2026,12,7,tzinfo=timezone.utc)))
        with self.assertRaises(ContractError): authorize_data_use(p,d,'authorized_reporting',datetime(2026,12,9,tzinfo=timezone.utc))
        with self.assertRaises(ContractError): authorize_data_use(p,d,'model_training',datetime(2026,12,7,tzinfo=timezone.utc))
    def test_data_fixture_denied(self):
        d={**self.rec('metric_observation'),'status':'available','value':10,'collected_at':'2026-12-07T12:00:00Z'}
        with self.assertRaises(ContractError): authorize_data_use(self.policy,d,'internal_experiment')
    def test_json_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'data.json';p.write_text('{"a": 1, "a": 2}')
            with self.assertRaises(ContractError): load(p)
    def test_json_nonfinite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'data.json';p.write_text('{"a": NaN}')
            with self.assertRaises(ContractError): load(p)
    def test_cross_contract_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp)
            for p in (ROOT/'fixtures').glob('*.json'): (t/p.name).write_bytes(p.read_bytes())
            d=self.rec('script');d['topic_id']='wrong';(t/'script.json').write_text(json.dumps(d))
            with self.assertRaises(ContractError):validate_slice(t)
