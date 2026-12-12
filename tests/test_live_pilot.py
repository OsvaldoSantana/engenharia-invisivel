import copy
import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from ei.contracts import ContractError
from ei import live_pilot as live
from ei import provider as sim
from ei.narrative import RUBRIC

WORKSPACE='wrkspc_fixture_ei01'


class TestLivePilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p,cls.baseline=live.plan()
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.path=self.root/'pilot.sqlite3'
        self.j=live.PilotJournal(self.path,self.p,workspace=WORKSPACE,initialize=True,fixture=True)
        self.t=live.FixtureHTTP(WORKSPACE,self.baseline)
        self.evidence=self.root/'fixture-cost.txt';self.evidence.write_text('SYNTHETIC TEST evidence; not a provider record',encoding='utf-8')
    def run_one(self,stage='canary'):
        return live.execute_one(self.j,stage,self.t,self.baseline)
    def decl(self,*,review='pass',observed=None):
        rows,_=self.j.snapshot()
        return {'approval_id':live.APPROVAL_ID,'plan_sha256':self.p['plan_sha256'],'workspace_id':WORKSPACE,
                'request_ids':[r['request_id'] for r in rows],
                'observed_micro_usd':sum(r['usage_micro'] or 0 for r in rows) if observed is None else observed,
                'reviewer_ref':'fixture-only','factual_review':review,'brl_centavos':None,'brl_basis':None}
    def confirm(self):
        return self.j.confirm('canary',self.decl(),self.evidence)
    def full(self):
        self.assertTrue(self.run_one());self.confirm()
        for _ in range(8):self.assertTrue(self.run_one('remaining'))
    def test_plan_scope(self):
        self.assertEqual(self.p['approval']['approved_budget_micro_usd'],300000)
        self.assertEqual(self.p['planned_reserve_micro_usd'],226080)
        self.assertEqual(len(self.p['jobs']),9)
        self.assertFalse(self.p['production_authorized'])
        for j in self.p['jobs']:
            self.assertEqual(j['request']['body']['thinking'],{'type':'between_tools'})
            self.assertEqual(j['request']['body']['output_config']['effort'],'low')
            self.assertNotIn('tools',j['request']['body'])
            self.assertEqual({k:v for k,v in j['request']['body'].items() if k not in ('max_tokens','stream')},j['count_request']['body'])
    def test_first_only_and_idempotent_replay(self):
        self.assertTrue(self.run_one());self.assertFalse(self.run_one())
        r=live.report(self.j,self.baseline)
        self.assertEqual((self.t.counts,self.t.messages),(1,1))
        self.assertEqual(r['summary']['usage_estimate_micro_usd'],4000)
        self.assertEqual(r['summary']['conservatively_committed_micro_usd'],25120)
        self.assertEqual(r['summary']['actual_spend_micro_usd'],0)
        self.assertEqual(r['summary']['real_provider_responses'],0)
        self.assertEqual(r['qa']['status'],'blocked');self.assertFalse(r['qa']['release_authorized'])
        self.assertEqual(r['summary']['provider_billed_micro_usd_declared'],None)
    def test_no_remaining_before_confirm(self):
        with self.assertRaises(ContractError):self.run_one('remaining')
        self.assertTrue(self.run_one())
        with self.assertRaises(ContractError):self.run_one('remaining')
        self.assertEqual(self.t.messages,1)
    def test_canary_billing_and_factual_rejection(self):
        self.run_one()
        for decl in [self.decl(review='uncertain'),self.decl(review='fail'),self.decl(observed=0),self.decl(observed=25121)]:
            with self.assertRaises(ContractError):self.j.confirm('canary',decl,self.evidence)
        d=self.decl();d['request_ids']=['req_other']
        with self.assertRaises(ContractError):self.j.confirm('canary',d,self.evidence)
        with self.assertRaises(ContractError):self.j.confirm('canary',self.decl(),self.root/'missing')
        self.assertEqual(self.j.snapshot()[1],{})
    def test_confirmation_replay_and_conflict(self):
        self.run_one();a=self.confirm();self.assertEqual(a,self.confirm())
        d=self.decl(observed=4001)
        with self.assertRaises(ContractError):self.j.confirm('canary',d,self.evidence)
        self.assertFalse(a['authenticity_verified']);self.assertFalse(a['independence_verified'])
    def test_full_run_close_and_no_tenth_call(self):
        self.full();self.assertFalse(self.run_one('remaining'))
        self.assertFalse(self.run_one());self.assertEqual(self.t.messages,9)
        r=live.report(self.j,self.baseline)
        self.assertEqual(r['summary']['usage_estimate_micro_usd'],36000)
        self.assertEqual(r['summary']['conservatively_committed_micro_usd'],226080)
        self.j.confirm('close',self.decl(),self.evidence)
        r=live.report(self.j,self.baseline)
        self.assertEqual(r['summary']['provider_billed_micro_usd_declared'],36000)
        self.assertIsNone(r['summary']['brl_centavos_declared']);self.assertFalse(r['summary']['billing_independently_verified'])
        self.assertEqual(r['decision'],'retain_local_baseline_pending_evidence')
        self.assertEqual(r['qa']['status'],'blocked')
        self.assertFalse(self.run_one('remaining'))
    def test_unknown_usage_holds(self):
        self.t.scenario='unknown_usage';self.assertFalse(self.run_one());self.assertFalse(self.run_one())
        r=live.report(self.j,self.baseline);self.assertEqual(r['attempts'][0]['status'],'RECONCILIATION_REQUIRED')
        self.assertEqual(r['summary']['conservatively_committed_micro_usd'],25120)
        self.assertIsNone(r['attempts'][0]['usage_micro']);self.assertEqual(self.t.messages,1)
    def test_timeout_holds(self):
        self.t.scenario='timeout';self.assertFalse(self.run_one());self.assertFalse(self.run_one())
        self.assertEqual(self.j.snapshot()[0][0]['status'],'RECONCILIATION_REQUIRED');self.assertEqual(self.t.messages,1)
    def test_wrong_workspace_holds_after_dispatch(self):
        self.t.scenario='wrong_workspace';self.assertFalse(self.run_one());self.assertEqual(self.j.snapshot()[0][0]['status'],'RECONCILIATION_REQUIRED')
    def test_http_error_holds(self):
        self.t.scenario='http_error';self.assertFalse(self.run_one());row=self.j.snapshot()[0][0]
        self.assertEqual(row['status'],'RECONCILIATION_REQUIRED');self.assertEqual(row['request_id'],'req_fixture_error')
    def test_overrun_records_cost_and_stops(self):
        self.t.scenario='overrun';self.assertFalse(self.run_one());r=live.report(self.j,self.baseline)
        self.assertEqual(r['attempts'][0]['status'],'OVER_CAP');self.assertGreater(r['summary']['conservatively_committed_micro_usd'],25120)
        self.assertFalse(self.run_one())
    def test_charged_rejection_stops(self):
        self.t.scenario='invalid_hook';self.assertFalse(self.run_one());r=live.report(self.j,self.baseline)
        self.assertEqual(r['attempts'][0]['status'],'REJECTED_CHARGED');self.assertEqual(r['attempts'][0]['usage_micro'],4000)
        self.assertFalse(self.run_one())
    def test_count_excess_no_paid_attempt(self):
        self.t.scenario='count_excess';self.assertFalse(self.run_one());self.assertEqual(self.j.snapshot()[0],[]);self.assertEqual(self.t.messages,0)
    def test_duplicate_receipt_quarantined(self):
        self.run_one();self.confirm()
        self.assertTrue(self.j.reserve(2,1200,'remaining'))
        self.j.finish(2,'REVIEW_REQUIRED','req_fixture_1','msg_fixture_2',4000,{})
        rows,_=self.j.snapshot();self.assertEqual(rows[1]['status'],'RECONCILIATION_REQUIRED');self.assertEqual(rows[1]['detail']['conflicting_request_id'],'req_fixture_1')
        self.assertIsNone(self.j.next('remaining'))
    def test_concurrent_reserve(self):
        outcomes=[];barrier=threading.Barrier(2)
        def worker():
            barrier.wait();outcomes.append(self.j.reserve(1,1200,'canary'))
        ts=[threading.Thread(target=worker) for _ in range(2)]
        for t in ts:t.start()
        for t in ts:t.join()
        self.assertCountEqual(outcomes,[True,False]);self.assertEqual(self.j.snapshot()[0][0]['status'],'SUBMITTING')
    def test_abrupt_process_exit_does_not_replay(self):
        script='from ei.live_pilot import *;import os,sys;p,b=plan();j=PilotJournal(sys.argv[1],p,fixture=True);assert j.reserve(1,1200,"canary");os._exit(27)'
        env=dict(os.environ,PYTHONPATH=str(live.ROOT/'src'))
        r=subprocess.run([sys.executable,'-c',script,str(self.path)],env=env,check=False)
        self.assertEqual(r.returncode,27);self.assertFalse(self.run_one());self.assertEqual(self.t.messages,0)
        self.assertEqual(self.j.snapshot()[0][0]['status'],'SUBMITTING')
    def test_missing_and_existing_journal_fail(self):
        with self.assertRaises(ContractError):live.PilotJournal(self.root/'missing.sqlite3',self.p,fixture=True)
        with self.assertRaises(FileExistsError):live.PilotJournal(self.path,self.p,workspace=WORKSPACE,initialize=True,fixture=True)
        with self.assertRaises(ContractError):live.PilotJournal(self.path,self.p,fixture=False)
    def test_fixture_never_uses_real_transport(self):
        client=live.ClaudeHTTPS('sk-ant-api03-'+('A'*30),WORKSPACE)
        with self.assertRaises(ContractError):live.execute_one(self.j,'canary',client,self.baseline)
        self.assertEqual(self.j.snapshot()[0],[])
    def test_foreign_plan_and_workspace_fail(self):
        p=copy.deepcopy(self.p);p['plan_sha256']='0'*64
        with self.assertRaises(ContractError):live.PilotJournal(self.path,p,fixture=True)
        with self.assertRaises(ContractError):live.PilotJournal(self.path,self.p,fixture=True,workspace='wrkspc_otherfixture')
    def test_report_tampering_detected(self):
        self.run_one()
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('UPDATE attempts SET usage_micro=1');db.commit()
        with self.assertRaises(ContractError):live.report(self.j,self.baseline)
    def test_packet_and_review_safety(self):
        self.full();packet,key=live.paired_packet(self.j,self.baseline)
        self.assertEqual(len(packet['groups']),9);self.assertEqual(len(key['mapping']),18)
        self.assertEqual(packet['origin'],'fixture_not_claude')
        self.assertFalse(packet['production_authorized'])
        rows=[]
        for bid in key['mapping']:
            rows.append({'blind_id':bid,'scores':{r:4 for r in RUBRIC},'factual_safety':'pass','reason':'fixture rating'})
        rows[0]['factual_safety']='uncertain'
        d={'packet_sha256':packet['packet_sha256'],'reviewer_ref':'fixture-only','conflict_declaration':'unknown','ratings':rows}
        out=live.evaluate(packet,key,d);self.assertEqual(out['counts'],{'challenger_higher':0,'local_higher':0,'tie':8,'safety_hold':1});self.assertIsNone(out['winner'])
        d['ratings'].pop()
        with self.assertRaises(ContractError):live.evaluate(packet,key,d)
    def test_final_billing_never_below_canary_plus_remaining(self):
        self.run_one();self.j.confirm('canary',self.decl(observed=5000),self.evidence)
        for _ in range(8):self.assertTrue(self.run_one('remaining'))
        with self.assertRaises(ContractError):self.j.confirm('close',self.decl(observed=36000),self.evidence)
        self.j.confirm('close',self.decl(observed=37000),self.evidence)
    def test_corrupted_previous_result_prevents_new_charge(self):
        self.run_one();self.confirm()
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('UPDATE attempts SET usage_micro=1');db.commit()
        with self.assertRaises(ContractError):self.run_one('remaining')
        self.assertEqual(self.t.messages,1)
    def test_corrupted_confirmation_prevents_new_charge(self):
        self.run_one();self.confirm()
        with closing(sqlite3.connect(self.path)) as db:
            r=json.loads(db.execute('SELECT detail FROM confirmations').fetchone()[0]);r['declaration']['factual_review']='fail'
            db.execute('UPDATE confirmations SET detail=?',(json.dumps(r),));db.commit()
        with self.assertRaises(ContractError):self.run_one('remaining')
        self.assertEqual(self.t.messages,1)
    def test_admin_key_rejected(self):
        with self.assertRaises(ContractError):live.ClaudeHTTPS('sk-ant-admin-'+('A'*40),WORKSPACE)
    def test_personal_developer_key_uses_scoped_transport(self):
        key='sk-ant-usr-'+('A'*50)  # invented, never a real secret
        client=live.ClaudeHTTPS(key,WORKSPACE)
        response=Mock();response.getcode.return_value=200
        response.headers={'request-id':'req_mock_count','anthropic-workspace-id':WORKSPACE}
        response.read.return_value=b'{"input_tokens":1200}'
        client.opener=Mock();client.opener.open.return_value=response
        self.assertEqual(client.send(self.p['jobs'][0]['count_request']),(200,'req_mock_count',WORKSPACE,b'{"input_tokens":1200}'))
        req=client.opener.open.call_args.args[0]
        headers={k.lower():v for k,v in req.header_items()}
        self.assertEqual(headers['x-api-key'],key)
        self.assertEqual(headers['anthropic-workspace-id'],WORKSPACE)
        self.assertNotIn(key,repr(client));self.assertNotIn(key.encode(),req.data)
        self.assertEqual(client.opener.open.call_count,1)

    def test_invalid_credentials_never_dispatch_or_print_secret(self):
        path=self.root/'local-key-rejection.sqlite3';out=self.root/'report.json'
        with patch.object(live,'DB',path),patch.object(live,'check_window'):
            j=live.PilotJournal(path,self.p,workspace=WORKSPACE,initialize=True)
            for key in ('','sk-ant-oat01-'+('Z'*50),'sk-ant-admin-'+('B'*50),'sk-ant-usr-short','sk-ant-usr-'+('A'*30)+'\n'):
                with self.subTest(format_only=True),patch.object(live,'get_key',return_value=key),patch.object(live.ClaudeHTTPS,'send') as send,patch.object(sys,'argv',['pilot','canary','--report',str(out)]),redirect_stdout(io.StringIO()) as stdout:
                    self.assertEqual(live.main(),1);send.assert_not_called()
                    self.assertIn('Nenhuma chamada API',stdout.getvalue())
                    if key:self.assertNotIn(key,stdout.getvalue())
                    self.assertEqual(j.snapshot()[0],[])
            self.assertFalse(out.exists())
            for error in (live.getpass.GetPassWarning('echo'),EOFError()):
                with patch.object(live,'get_key',side_effect=error),patch.object(live.ClaudeHTTPS,'send') as send,patch.object(sys,'argv',['pilot','canary','--report',str(out)]),redirect_stdout(io.StringIO()) as stdout:
                    self.assertEqual(live.main(),1);send.assert_not_called()
                    self.assertIn('Entrada oculta indisponivel',stdout.getvalue())
                    self.assertEqual(j.snapshot()[0],[])

    def test_preflight_audit_and_safe_declaration_template(self):
        self.run_one();r=live.report(self.j,self.baseline)
        reserved=next(e['detail'] for e in r['events'] if e['kind']=='reserved_before_dispatch')
        self.assertEqual(reserved['count_request_id'],'req_fixture_count')
        self.assertEqual(reserved['estimated_input_tokens'],1200)
        d=live.declaration_template(self.j,self.baseline,'canary')
        self.assertIsNone(d['observed_micro_usd']);self.assertEqual(d['factual_review'],'uncertain')
        with self.assertRaises(ContractError):self.j.confirm('canary',d,self.evidence)
    def test_packet_stable_after_financial_close(self):
        self.full();a,key=live.paired_packet(self.j,self.baseline)
        self.j.confirm('close',self.decl(),self.evidence)
        self.assertEqual((a,key),live.paired_packet(self.j,self.baseline))
    def test_http_tls_and_headers_no_real_network(self):
        client=live.ClaudeHTTPS('sk-ant-api03-'+('A'*30),WORKSPACE)
        mock=Mock();mock.getcode.return_value=200;mock.headers={'request-id':'req_mock_response','anthropic-workspace-id':WORKSPACE};mock.read.return_value=b'{}';client.opener=Mock();client.opener.open.return_value=mock
        status,rid,ws,raw=client.send(self.p['jobs'][0]['request'])
        self.assertEqual((status,rid,ws,raw),(200,'req_mock_response',WORKSPACE,b'{}'))
        req=client.opener.open.call_args.args[0]
        self.assertEqual(req.full_url,'https://api.anthropic.com/v1/messages');self.assertEqual(req.get_method(),'POST')
        headers={k.lower():v for k,v in req.header_items()};self.assertEqual(headers['anthropic-workspace-id'],WORKSPACE);self.assertEqual(headers['anthropic-version'],sim.API_VERSION)
        self.assertTrue(headers['x-api-key'].startswith('sk-ant-'));self.assertNotIn(headers['x-api-key'],repr(client));self.assertNotIn(b'sk-ant-',req.data)
        self.assertEqual(client.opener.open.call_count,1)
        self.assertIsNone(live.NoRedirect().redirect_request(req,None,302,'redirect',{},'https://untrusted.invalid'))
    def test_real_code_path_with_mocked_http_and_isolated_state(self):
        # Exercise the exact CLI transport class using MOCK HTTP only. Never
        # export this test database or label it as an actual provider response.
        path=self.root/'mock-live.sqlite3'
        client=live.ClaudeHTTPS('sk-ant-api03-'+('A'*30),WORKSPACE)
        def mocked_open(req,timeout):
            wire={'method':'POST','url':req.full_url,'headers':{'anthropic-version':sim.API_VERSION,'content-type':'application/json'},'body':sim.parse_json(req.data)}
            code,rid,ws,raw=self.t.send(wire);m=Mock();m.getcode.return_value=code;m.headers={'request-id':rid,'anthropic-workspace-id':ws};m.read.return_value=raw;return m
        client.opener=Mock();client.opener.open.side_effect=mocked_open
        with patch.object(live,'DB',path), patch.object(live,'check_window'):
            j=live.PilotJournal(path,self.p,workspace=WORKSPACE,initialize=True)
            self.assertTrue(live.execute_one(j,'canary',client,self.baseline))
            self.assertFalse(live.execute_one(j,'canary',client,self.baseline))
            self.assertEqual(client.opener.open.call_count,2)
            self.assertEqual(j.snapshot()[0][0]['status'],'REVIEW_REQUIRED')
            self.assertEqual(live.report(j,self.baseline)['qa']['status'],'blocked')
            with self.assertRaises(ContractError):live.execute_one(j,'remaining',client,self.baseline)
    def test_bad_workspace_preflight_makes_no_message(self):
        original=live.FixtureHTTP.send
        def wrong_count(transport,wire):
            code,rid,ws,raw=original(transport,wire)
            return (code,rid,'wrkspc_wrongfixture',raw) if wire['url'].endswith('/count_tokens') else (code,rid,ws,raw)
        with patch.object(live.FixtureHTTP,'send',wrong_count):self.assertFalse(self.run_one())
        self.assertEqual(self.t.messages,0);self.assertEqual(self.j.snapshot()[0],[])
    def test_hidden_key_prompt_fails_on_echo_fallback(self):
        import warnings
        def fallback(_):
            warnings.warn('echo fallback',live.getpass.GetPassWarning);return 'should-not-read'
        with patch.object(live.getpass,'getpass',fallback):
            with self.assertRaises(live.getpass.GetPassWarning):live.get_key()
    def test_usage_metadata_rejects_cache_and_unknown(self):
        status,rid,ws,raw=self.t.send(self.p['jobs'][0]['request']);r=sim.parse_json(raw)
        self.assertEqual(live.live_usage(r),(1200,160,4000))
        for key,val in [('cache_read_input_tokens',1),('speed','fast'),('inference_geo','us'),('other_fee',0),('output_tokens_details',{'thinking_tokens':999})]:
            x=copy.deepcopy(r);x['usage'][key]=val
            with self.assertRaises(ContractError):live.live_usage(x)

if __name__=='__main__':unittest.main()
