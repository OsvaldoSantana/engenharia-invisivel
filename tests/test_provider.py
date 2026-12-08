import copy
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from ei.contracts import ContractError, ROOT, load
from ei.panel import fingerprint
from ei.provider import (API, API_VERSION, GATE, MAX_OUTPUT, SIM_BUDGET, FixtureTransport, Journal,
    canonical, comparison_packet, cost_micro, http_request, make_plan, parse_json,
    prepare_wire, proposal_from, run, simulate_job, submit_live, usage_of, validate_count)
from ei.qa import validate_report

DATE='2026-12-07'

class ProviderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan,cls.baseline=make_plan(DATE)
        cls.jobs=cls.plan['jobs'];cls.drafts={d['draft_sha256']:d for d in cls.baseline['artifact']['drafts']}
        cls.first=cls.jobs[0];cls.draft=cls.drafts[cls.first['baseline_sha256']]
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'sim.sqlite'
    def step(self,journal,job,scenario='success',transport=None):
        return simulate_job(journal,job,self.drafts[job['baseline_sha256']],self.plan['model'],scenario,transport or FixtureTransport())
    def one(self,scenario):
        f=FixtureTransport();j=Journal(self.path,self.plan,{self.first['job_id']:scenario});r=self.step(j,self.first,scenario,f);return j,r,f
    def valid_response(self):
        _,_,raw=FixtureTransport().message(self.first['request'],self.first,self.draft,'success');return parse_json(raw)

    def test_wire_and_frozen_plan(self):
        self.assertEqual(len(self.jobs),9);self.assertEqual(len({j['job_id'] for j in self.jobs}),9)
        for j in self.jobs:
            r=http_request(j['request']);c=http_request(j['count_request']);self.assertEqual(r.full_url,API+'/v1/messages');self.assertEqual(c.full_url,API+'/v1/messages/count_tokens')
            self.assertEqual(r.get_method(),'POST');self.assertEqual(r.get_header('Anthropic-version'),API_VERSION)
            self.assertIsNone(r.get_header('Authorization'));self.assertIsNone(r.get_header('X-api-key'))
            a,b=parse_json(r.data),parse_json(c.data);self.assertEqual(a['max_tokens'],MAX_OUTPUT);self.assertIs(a['stream'],False)
            self.assertEqual({k:v for k,v in a.items() if k not in ('max_tokens','stream')},b)
            self.assertNotIn('tools',a);self.assertNotIn('cache_control',a)
            self.assertEqual(j['request_sha256'],fingerprint(j['request']));self.assertEqual(j['reserve_micro_usd'],1256)
        self.assertFalse(self.plan['live_authorized']);self.assertEqual(self.plan['actual_authorized_micro_usd'],0)
        self.assertEqual(self.plan['planned_max_micro_usd_simulated'],11304)

    def test_wire_redirect_or_credentials_rejected(self):
        for change in ({'url':'https://example.com/v1/messages'},{'headers':{'authorization':'fixture-key'}},{'method':'GET'}):
            with self.assertRaises(ContractError):http_request(dict(self.first['request'],**change))

    def test_pricing_exact_roundup_and_high_tier(self):
        self.assertEqual(cost_micro('claude-haiku-5-5',1,0),1)
        self.assertEqual(cost_micro('claude-haiku-5-5',1200,160),200)
        self.assertEqual(cost_micro('claude-haiku-5-5',100001,1),50003)
        self.assertEqual(cost_micro('claude-sonnet-5-5',10000,512),25120)
        for model,i,o in [('invalid',1,1),('claude-haiku-5-5',True,2),('claude-haiku-5-5',-1,2),('claude-haiku-5-5',1,0.1)]:
            with self.assertRaises(ContractError):cost_micro(model,i,o)

    def test_live_denied_even_pilot(self):
        policy=load(ROOT/'config/policy.json')
        with self.assertRaises(ContractError):submit_live(policy)
        pilot=dict(policy,mode='pilot',monthly_budget_centavos=100,episode_budget_centavos=100,budget_approval_id='FIX-APPROVAL')
        with self.assertRaisesRegex(ContractError,'live transport'):submit_live(pilot)

    def test_json_strict(self):
        for raw in [b'{"a":1,"a":2}',b'{"a":NaN}',b'\xff',b'['*100000,b'not json']:
            with self.subTest(raw=raw[:20]),self.assertRaises(ContractError):parse_json(raw)

    def test_count_margin(self):
        self.assertEqual(validate_count(b'{"input_tokens":1200}'),1200)
        for n in (0,True,-1,9000,1.5):
            with self.assertRaises(ContractError):validate_count(canonical({'input_tokens':n}).encode())

    def test_success_replay_no_network_and_blind(self):
        f=FixtureTransport()
        with patch('socket.create_connection',side_effect=AssertionError('network forbidden')),patch('socket.socket',side_effect=AssertionError('network forbidden')):
            report=run(DATE,self.path,transport=f);self.assertEqual(f.count_calls,9);self.assertEqual(f.message_calls,9)
            again=FixtureTransport();replay=run(DATE,self.path,transport=again)
        self.assertEqual(report,replay);self.assertEqual((again.count_calls,again.message_calls),(0,0))
        a=report['artifact'];s=a['summary'];self.assertEqual(s['review_required'],9);self.assertEqual(s['simulated_charged_micro_usd'],1800)
        self.assertEqual(s['actual_spend_micro_usd'],0);self.assertEqual(s['real_provider_responses'],0);self.assertEqual(s['approved_scripts'],0)
        self.assertEqual(report['qa']['status'],'pass');self.assertEqual(report['qa']['gate_id'],GATE);self.assertFalse(report['qa']['release_authorized'])
        p,key=comparison_packet(report,DATE);self.assertEqual(len(p['groups']),9);self.assertEqual(len(key['mapping']),18);self.assertIsNone(p['winner']);self.assertEqual(p['ratings_received'],0);self.assertNotIn('mapping',p)
        for row in a['results']:
            prop=row['detail']['proposal'];d=self.drafts[prop['baseline_sha256']]
            self.assertEqual(prop['review_narration'].split('\n\n')[1:],d['narration'].split('\n\n')[1:]);self.assertEqual(prop['scientific_entailment'],'unverified');self.assertFalse(prop['production_authorized'])
            self.assertNotEqual(prop['proposed_hook'],d['script']['segments'][0]['text'])

    def test_sonnet_simulated_budget(self):
        r=run(DATE,self.path,model='claude-sonnet-5-5');s=r['artifact']['summary']
        self.assertEqual(r['artifact']['plan']['planned_max_micro_usd_simulated'],226080)
        self.assertEqual(s['simulated_charged_micro_usd'],36000);self.assertEqual(s['actual_spend_micro_usd'],0)

    def test_zero_budget_no_submission(self):
        f=FixtureTransport();r=run(DATE,self.path,budget_micro=0,transport=f)
        self.assertEqual(f.message_calls,0);self.assertEqual(r['qa']['status'],'blocked');self.assertEqual(r['artifact']['summary']['durable_attempts'],0)
        self.assertTrue(all(x['status']=='BLOCKED_BUDGET' for x in r['artifact']['results']))

    def test_remaining_budget_atomic(self):
        plan,_=make_plan(DATE,budget_micro=1256);j=Journal(self.path,plan,{})
        r=self.step(j,self.first);self.assertEqual(r['charged_micro'],200)
        self.assertEqual(self.step(j,self.jobs[1])['status'],'BLOCKED_BUDGET')
        self.assertEqual(len(j.rows()),1)

    def test_count_failure_no_message(self):
        for scenario in ('count_failure','count_excess'):
            with self.subTest(scenario=scenario):
                path=Path(self.tmp.name)/f'{scenario}.sqlite';j=Journal(path,self.plan,{});f=FixtureTransport();r=self.step(j,self.first,scenario,f)
                self.assertEqual(r['status'],'PRECHECK_REJECTED');self.assertEqual(r['charged_micro'],0);self.assertEqual(f.message_calls,0)

    def test_timeout_holds_reservation_and_blocks(self):
        j,r,f=self.one('timeout');self.assertEqual(r['status'],'RECONCILIATION_REQUIRED');self.assertIsNone(r['charged_micro']);self.assertEqual(r['reserve_micro'],1256)
        self.assertEqual(self.step(j,self.first,'timeout',f),r);self.assertEqual(f.message_calls,1)
        self.assertEqual(self.step(j,self.jobs[1],transport=f)['status'],'BLOCKED_UNCERTAINTY');self.assertEqual(f.message_calls,1)

    def test_http_errors_conservative_hold(self):
        for status in ('401','429','529'):
            with self.subTest(status=status):
                j=Journal(Path(self.tmp.name)/f'{status}.sqlite',self.plan,{});r=self.step(j,self.first,status)
                self.assertEqual(r['status'],'RECONCILIATION_REQUIRED');self.assertEqual(r['detail']['http_status'],int(status));self.assertIsNone(r['charged_micro']);self.assertTrue(r['receipt'])

    def test_invalid_json_refusal_wrong_claim_charged(self):
        for scenario in ('invalid_json','refusal','wrong_claim','invalid_hook'):
            with self.subTest(scenario=scenario):
                j=Journal(Path(self.tmp.name)/f'{scenario}.sqlite',self.plan,{});r=self.step(j,self.first,scenario)
                self.assertEqual(r['status'],'REJECTED_CHARGED');self.assertEqual(r['charged_micro'],200);self.assertNotIn('proposal',r['detail'])
                self.assertEqual(self.step(j,self.jobs[1])['status'],'REVIEW_REQUIRED')

    def test_unrecognized_usage_or_model_holds(self):
        for scenario in ('invalid_usage','wrong_model'):
            j=Journal(Path(self.tmp.name)/f'{scenario}.sqlite',self.plan,{});r=self.step(j,self.first,scenario)
            self.assertEqual(r['status'],'RECONCILIATION_REQUIRED');self.assertIsNone(r['charged_micro'])
        r=self.valid_response();r['usage']['cache_creation_input_tokens']=1
        with self.assertRaises(ContractError):usage_of(r,self.plan['model'])
        r=self.valid_response();r['usage']['unrecognized_charge']=0
        with self.assertRaises(ContractError):usage_of(r,self.plan['model'])

    def test_over_cap_retains_charge_and_stops(self):
        j,r,f=self.one('overrun');self.assertEqual(r['status'],'OVER_CAP');self.assertGreater(r['charged_micro'],r['reserve_micro'])
        self.assertEqual(self.step(j,self.jobs[1],transport=f)['status'],'BLOCKED_UNCERTAINTY');self.assertEqual(f.message_calls,1)

    def test_duplicate_receipt_holds(self):
        j=Journal(self.path,self.plan,{});a=self.step(j,self.first,'duplicate_receipt');b=self.step(j,self.jobs[1],'duplicate_receipt')
        self.assertEqual(a['status'],'REVIEW_REQUIRED');self.assertEqual(b['status'],'RECONCILIATION_REQUIRED');self.assertIsNone(b['charged_micro']);self.assertEqual(b['detail']['conflicting_receipt'],a['receipt'])

    def test_reconcile_preserves_receipt_replay_conflict(self):
        j,r,f=self.one('429');kw={'settlement_ref':'FIX-SETTLE-1','charged_micro':100,'process_stopped':True}
        with self.assertRaises(ContractError):j.reconcile_fixture(self.first['job_id'],**dict(kw,process_stopped=False))
        a=j.reconcile_fixture(self.first['job_id'],**kw);self.assertEqual(a['status'],'RECONCILED_FIXTURE');self.assertEqual(a['receipt'],r['receipt']);self.assertEqual(a['detail']['previous_detail'],r['detail'])
        self.assertEqual(a,j.reconcile_fixture(self.first['job_id'],**kw));self.assertEqual(self.step(j,self.first,'429',f),a)
        with self.assertRaises(ContractError):j.reconcile_fixture(self.first['job_id'],**dict(kw,charged_micro=101))
        self.assertEqual(f.message_calls,1);self.assertEqual(self.step(j,self.jobs[1])['status'],'REVIEW_REQUIRED')

    def test_interrupted_subprocess_no_replay(self):
        code='from ei.provider import make_plan,Journal;import os,sys;p,_=make_plan("2026-12-07");j=Journal(sys.argv[1],p,{});j.start(p["jobs"][0]["job_id"],estimate=1200);os._exit(23)'
        env=dict(os.environ,PYTHONPATH=str(ROOT/'src'))
        ret=subprocess.run([sys.executable,'-c',code,str(self.path)],env=env,capture_output=True,timeout=30)
        self.assertEqual(ret.returncode,23,ret.stderr.decode())
        j=Journal(self.path,self.plan,{});f=FixtureTransport();self.assertEqual(self.step(j,self.first,transport=f)['status'],'SUBMITTING')
        self.assertEqual(self.step(j,self.jobs[1],transport=f)['status'],'BLOCKED_UNCERTAINTY');self.assertEqual(f.message_calls,0)
        s=j.reconcile_fixture(self.first['job_id'],settlement_ref='FIX-SETTLE-ABSENT',charged_micro=0,process_stopped=True)
        self.assertEqual(s['status'],'RELEASED_FIXTURE');self.assertEqual(self.step(j,self.first,transport=f),s);self.assertEqual(f.message_calls,0)

    def test_concurrent_reserve_only_one_owner(self):
        j=Journal(self.path,self.plan,{});job=self.first['job_id']
        with ThreadPoolExecutor(max_workers=6) as ex:results=list(ex.map(lambda _:j.start(job,estimate=1200),range(6)))
        self.assertEqual(sum(a for a,_ in results),1);self.assertEqual(len(j.rows()),1)

    def test_foreign_journal_and_scope(self):
        with closing(sqlite3.connect(self.path)) as c:c.execute('CREATE TABLE wrong(id)');c.commit()
        with self.assertRaises(ContractError):Journal(self.path,self.plan,{})
        p=Path(self.tmp.name)/'other.sqlite';Journal(p,self.plan,{})
        with self.assertRaises(ContractError):Journal(p,self.plan,{self.first['job_id']:'timeout'})

    def test_false_premise_not_semantically_approved(self):
        r=self.valid_response();p=json.loads(r['content'][0]['text']);p['hook']='A agua fica mais pesada quando passa por um tubo estreito?';r['content'][0]['text']=canonical(p)
        result=proposal_from(r,self.draft)
        self.assertEqual(result['scientific_entailment'],'unverified');self.assertEqual(result['status'],'review_required');self.assertFalse(result['production_authorized'])
        # A question can contain a false premise even with valid IDs. Structural
        # QA is not a scientific judgment, and never unlocks QG-02/QG-03.

    def test_extra_fields_and_false_ids(self):
        for mutate in (lambda x:x.update(status='approved'),lambda x:x.update(draft_sha256='0'*64),lambda x:x.update(claim_ids=['A','B']),lambda x:x.update(hook='Veja isso em https://example.com agora?')):
            r=self.valid_response();p=json.loads(r['content'][0]['text']);mutate(p);r['content'][0]['text']=canonical(p)
            with self.assertRaises(ContractError):proposal_from(r,self.draft)

    def test_tampered_persisted_success_rejected(self):
        run(DATE,self.path)
        with closing(sqlite3.connect(self.path)) as c:c.execute('UPDATE attempts SET charged_micro=0 WHERE job_id=?',(self.first['job_id'],));c.commit()
        with self.assertRaises(ContractError):run(DATE,self.path)

    def test_tampered_packet_even_rehashed_rejected(self):
        r=run(DATE,self.path);p=r['artifact']['results'][0]['detail']['proposal'];p['review_narration']='forged';p['proposal_sha256']=fingerprint({k:v for k,v in p.items() if k!='proposal_sha256'})
        r['artifact_sha256']=fingerprint(r['artifact']);r['qa']['artifact_sha256']=r['artifact_sha256']
        with self.assertRaises(ContractError):comparison_packet(r,DATE)

    def test_full_gate_cannot_pass(self):
        r=run(DATE,self.path)
        for gate in ('QG-02','QG-03','QG-07'):
            with self.assertRaises(ContractError):validate_report(dict(r['qa'],gate_id=gate),expected_sha256=r['artifact_sha256'])
        with self.assertRaises(ContractError):validate_report(dict(r['qa'],release_authorized=True),expected_sha256=r['artifact_sha256'])

    def test_comparison_intake_pairing_and_no_promotion(self):
        from ei.provider import record_comparison_review, RUBRIC
        r=run(DATE,self.path);packet,key=comparison_packet(r,DATE)
        rows=[{'blind_id':bid,'scores':dict.fromkeys(RUBRIC,5 if v['arm']=='fixture_challenger' else 1),
               'factual_safety':'pass','reason':'Synthetic test, not a judgment.'} for bid,v in key['mapping'].items()]
        rows[0]['factual_safety']='uncertain'
        s={'schema_version':1,'packet_sha256':packet['packet_sha256'],'reviewer_ref':'FIXTURE-ONLY',
           'conflict_declaration':'conflict_declared','ratings':rows}
        result=record_comparison_review(r,DATE,s);self.assertEqual(result['paired_descriptive_counts'],{'fixture_higher':8,'local_higher':0,'tie':0,'safety_hold':1})
        self.assertFalse(result['ai_improvement_demonstrated']);self.assertFalse(result['production_authorized']);self.assertIsNone(result['winner'])
        for bad in (dict(s,ratings=rows[:-1]),dict(s,ratings=rows[:-1]+[rows[0]]),dict(s,packet_sha256='0'*64)):
            with self.assertRaises(ContractError):record_comparison_review(r,DATE,bad)
        bad=copy.deepcopy(s);bad['ratings'][0]['scores']['hook_interest']=True
        with self.assertRaises(ContractError):record_comparison_review(r,DATE,bad)
