"""EI-04.2b: one bounded, manually operated, non-production Claude pilot.

Real transport is opt-in at the CLI; tests use isolated fixture journals. A
local cap is not a provider invoice limit. Never recreate a lost live journal.
No production state transitions, ambient API keys, retries, or secret logging.
"""
import argparse
import copy
import getpass
import hashlib
import json
import os
import random
import re
import sqlite3
import ssl
import warnings
from contextlib import closing, contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPSHandler, HTTPRedirectHandler, build_opener

from .contracts import ROOT, ContractError, check, load
from .knowledge import fields, text
from .narrative import RUBRIC
from .panel import fingerprint, write_new
from .qa import validate_report
from . import provider as sim

APPROVAL = ROOT/'research/narrative/pilot_budget01.json'
DB = ROOT/'state/ei042b-pilot01.sqlite3'
APPROVAL_ID = 'EI-042B-20261208-01'
MODEL = 'claude-sonnet-5-5'
CAP = 300000
MAX_CALLS = 9
RESERVE = sim.cost_micro(MODEL, sim.MAX_INPUT, sim.MAX_OUTPUT)
VERSION = 'EI-CLAUDE-LIVE-PILOT-1'
HOLD = {'SUBMITTING','RECONCILIATION_REQUIRED','OVER_CAP','REJECTED_CHARGED'}
STATUSES = HOLD | {'REVIEW_REQUIRED'}
DDL = (
    'CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)',
    "CREATE TABLE attempts (seq INTEGER PRIMARY KEY CHECK(seq BETWEEN 1 AND 9), status TEXT NOT NULL, reserve_micro INTEGER NOT NULL CHECK(reserve_micro>=0), estimated_input INTEGER NOT NULL, started_at TEXT NOT NULL, finished_at TEXT, request_id TEXT UNIQUE, message_id TEXT UNIQUE, usage_micro INTEGER CHECK(usage_micro>=0), detail TEXT NOT NULL)",
    'CREATE TABLE events (id INTEGER PRIMARY KEY, at TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL)',
    "CREATE TABLE confirmations (stage TEXT PRIMARY KEY CHECK(stage IN ('canary','close')), detail TEXT NOT NULL)",
)


def now():
    return datetime.now(timezone.utc).isoformat()


def approval():
    a = load(APPROVAL)
    check(a == {'approval_id':APPROVAL_ID,'approved_on':'2026-12-08','valid_through':'2026-12-15',
                'scope':'one hook-only Claude Sonnet 5.5 experiment; nine requests including canary',
                'approved_budget_micro_usd':CAP,'model':MODEL,'max_message_calls':MAX_CALLS,
                'baseline_as_of':'2026-12-07','publication_authorized':False,
                'recurring_spend_authorized':False}, 'approval scope changed')
    return a


def plan():
    a = approval()
    old, baseline = sim.make_plan(a['baseline_as_of'], MODEL)
    jobs = []
    for n, j in enumerate(old['jobs'], 1):
        w, c = copy.deepcopy(j['request']), copy.deepcopy(j['count_request'])
        # Sonnet 5.5 rejects disabled thinking. The no-tools between_tools
        # configuration avoids up-front thinking and locks effort on both requests.
        for wire in (w,c):
            wire['body']['thinking'] = {'type':'between_tools'}
            wire['body']['output_config']['effort'] = 'low'
        jobs.append({'seq':n,'baseline_sha256':j['baseline_sha256'],
                     'request':w,'count_request':c,'request_sha256':fingerprint(w),
                     'count_sha256':fingerprint(c),'reserve_micro_usd':RESERVE})
    check(len(jobs)==MAX_CALLS and MAX_CALLS*RESERVE<=CAP,'pilot envelope inconsistent')
    x = {'version':VERSION,'approval':a,'baseline_sha256':baseline['artifact_sha256'],
         'prompt_sha256':old['prompt_sha256'],'schema_sha256':old['local_schema_sha256'],
         'price_snapshot':old['price_snapshot'],'planned_reserve_micro_usd':MAX_CALLS*RESERVE,
         'jobs':jobs,'production_authorized':False,'publication_authorized':False}
    return dict(x,plan_sha256=fingerprint(x)), baseline


def check_window():
    today = datetime.now(timezone.utc).date()
    a = approval()
    check(date.fromisoformat(a['approved_on'])<=today<=date.fromisoformat(a['valid_through']),
          'approval/price window expired; refresh scope and price before any call')


def workspace_ok(value):
    return isinstance(value,str) and re.fullmatch(r'wrkspc_[A-Za-z0-9_-]{8,100}',value) is not None


def receipt_ok(value, prefix='req_'):
    return isinstance(value,str) and re.fullmatch(re.escape(prefix)+r'[A-Za-z0-9_-]{3,160}',value) is not None


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # No credential ever follows a redirect, including to the same host.
        return None


class CredentialFormatError(ContractError):
    """A locally rejected credential, before any network request."""


class ClaudeHTTPS:
    """Exactly one HTTP request per call. Default TLS verification, no SDK retries.

    Standard urllib proxy settings remain in effect: use only an authorized network.
    The key is supplied from a hidden terminal prompt, not inherited environment.
    """
    def __init__(self, key, workspace):
        # Console personal Developer keys use sk-ant-usr-. Keep legacy keys
        # and reject administrative/setup/OAuth formats. The provider, not this
        # syntactic check, authenticates identity and workspace authorization.
        if not isinstance(key,str) or re.fullmatch(r'sk-ant-(?:api[0-9]+|usr)-[A-Za-z0-9_-]{20,300}',key) is None:
            raise CredentialFormatError('invalid Developer API key format')
        check(workspace_ok(workspace),'invalid workspace ID')
        self._key=key
        self.workspace=workspace
        self.opener=build_opener(NoRedirect(),HTTPSHandler(context=ssl.create_default_context()))
    def __repr__(self): return '<ClaudeHTTPS redacted>'
    def send(self, wire):
        req=sim.http_request(wire)
        req.add_header('x-api-key',self._key)
        req.add_header('anthropic-workspace-id',self.workspace)
        req.add_header('accept','application/json')
        try:
            response=self.opener.open(req,timeout=45)
        except HTTPError as exc:
            # Never echo body/error message or exception containing request details.
            with closing(exc):
                rid=exc.headers.get('request-id') if exc.headers else None
                return exc.code,rid,None,b''
        with closing(response):
            status=response.getcode()
            rid=response.headers.get('request-id')
            ws=response.headers.get('anthropic-workspace-id')
            # Read at most the configured bound; no automatic follow-up.
            raw=response.read(sim.MAX_WIRE_BYTES+1)
            return status,rid,ws,raw


def live_usage(response):
    """Recognize documented no-cache, no-tools, standard global usage only.

    New billing dimensions never silently become zero. Cost is calculated from
    reported usage, not independently confirmed billing.
    """
    check(isinstance(response,dict) and response.get('type')=='message' and response.get('model')==MODEL,'unknown message/model')
    check(receipt_ok(response.get('id'),'msg_'),'missing message ID')
    u=response.get('usage');check(isinstance(u,dict),'missing usage')
    allowed={'input_tokens','output_tokens','cache_creation_input_tokens','cache_read_input_tokens',
             'cache_creation','inference_geo','output_tokens_details','server_tool_use','service_tier','speed'}
    check({'input_tokens','output_tokens'}<=set(u)<=allowed,'unknown usage dimension')
    for key in ('cache_creation_input_tokens','cache_read_input_tokens'):
        v=u.get(key);check(v is None or type(v) is int and v==0,'unexpected cache usage')
    for key,names in [('cache_creation',{'ephemeral_1h_input_tokens','ephemeral_5m_input_tokens'}),
                      ('server_tool_use',{'web_fetch_requests','web_search_requests'})]:
        v=u.get(key)
        check(v is None or isinstance(v,dict) and set(v)<=names and all(type(n) is int and n==0 for n in v.values()),'unexpected nested usage')
    for key,standard in [('inference_geo','global'),('service_tier','standard'),('speed','standard')]:
        check(u.get(key) in (None,standard),'unexpected pricing tier')
    inp,out=u['input_tokens'],u['output_tokens']
    cost=sim.cost_micro(MODEL,inp,out)
    v=u.get('output_tokens_details')
    check(v is None or isinstance(v,dict) and set(v)<={'thinking_tokens'} and all(type(n) is int and 0<=n<=out for n in v.values()),'unknown output usage')
    return inp,out,cost


def live_proposal(response,draft,origin):
    # API 2026-10-21 text blocks may include citations:null. No citations or
    # additional block types accepted: account cost before rejecting content.
    r=copy.deepcopy(response)
    blocks=r.get('content')
    check(isinstance(blocks,list) and len(blocks)==1 and isinstance(blocks[0],dict),'unexpected content blocks')
    check(blocks[0].get('citations') in (None,[]),'unexpected citations')
    blocks[0].pop('citations',None)
    p=sim.proposal_from(r,draft)
    p.pop('proposal_sha256');p['origin']=origin
    return dict(p,proposal_sha256=fingerprint(p))


class PilotJournal:
    def __init__(self,path,p,*,workspace=None,initialize=False,fixture=False):
        check(type(fixture) is bool,'invalid origin')
        self.path=Path(path).resolve();self.plan=p;self.origin='fixture_not_claude' if fixture else 'live_claude_pilot'
        # CLI cannot choose a second path, change approval, or recreate silently.
        check(fixture or self.path==DB.resolve(),'live pilot must use canonical journal')
        if initialize:
            check(workspace_ok(workspace),'workspace ID required')
            self.path.parent.mkdir(parents=True,exist_ok=True)
            fd=os.open(self.path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.close(fd)
            with closing(self.connect()) as db:
                db.execute('BEGIN IMMEDIATE')
                for stmt in DDL:db.execute(stmt)
                db.executemany('INSERT INTO meta VALUES (?,?)',[('version',VERSION),('origin',self.origin),('plan',p['plan_sha256']),('workspace',workspace)])
                db.execute('PRAGMA user_version=1')
                self.event(db,'initialized',{'approval_id':APPROVAL_ID})
                db.commit()
        check(self.path.is_file(),'missing journal; do not recreate lost state')
        with closing(self.connect()) as db:
            self.guard(db)
            check(db.execute('PRAGMA quick_check').fetchone()[0]=='ok','journal integrity failed')
            self.workspace=dict(db.execute('SELECT key,value FROM meta'))['workspace']
        if workspace is not None:check(workspace==self.workspace,'workspace mismatch')
    def connect(self):
        check(self.path.is_file(),'missing journal')
        db=sqlite3.connect(self.path.as_uri()+'?mode=rw',uri=True,timeout=10,isolation_level=None)
        db.row_factory=sqlite3.Row;db.execute('PRAGMA synchronous=FULL');return db
    def guard(self,db):
        schema={r[0]:r[1] for r in db.execute("SELECT name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'")}
        check(schema=={s.split()[2]:s for s in DDL} and db.execute('PRAGMA user_version').fetchone()[0]==1,'foreign journal schema')
        check(self.plan['plan_sha256']==fingerprint({k:v for k,v in self.plan.items() if k!='plan_sha256'}),'plan content changed')
        m=dict(db.execute('SELECT key,value FROM meta'))
        check(m=={'version':VERSION,'origin':self.origin,'plan':self.plan['plan_sha256'],'workspace':m.get('workspace')} and workspace_ok(m.get('workspace')),'journal scope changed')
        if hasattr(self,'workspace'):check(m['workspace']==self.workspace,'workspace changed')
    @contextmanager
    def tx(self):
        with closing(self.connect()) as db:
            db.execute('BEGIN IMMEDIATE')
            try:self.guard(db);yield db;db.commit()
            except BaseException:db.rollback();raise
    @staticmethod
    def row(r):
        x=dict(r);x['detail']=json.loads(x['detail']);return x
    @staticmethod
    def event(db,kind,detail):db.execute('INSERT INTO events(at,kind,detail) VALUES (?,?,?)',(now(),kind,sim.canonical(detail)))
    @staticmethod
    def _rows(db):return [PilotJournal.row(r) for r in db.execute('SELECT * FROM attempts ORDER BY seq')]
    @staticmethod
    def _confirmations(db):
        records={r['stage']:json.loads(r['detail']) for r in db.execute('SELECT * FROM confirmations')}
        for record in records.values():
            check(record.get('record_sha256')==fingerprint({k:v for k,v in record.items() if k!='record_sha256'}),'confirmation integrity failed')
        return records
    def snapshot(self):
        with self.tx() as db:return self._rows(db),self._confirmations(db)
    def audit_snapshot(self):
        with self.tx() as db:
            return self._rows(db),self._confirmations(db),[self.row(r) for r in db.execute('SELECT * FROM events ORDER BY id')]
    def _next(self,db,stage):
        rows=self._rows(db);confirm=self._confirmations(db)
        check(stage in ('canary','remaining'),'invalid stage')
        check([r['seq'] for r in rows]==list(range(1,len(rows)+1)) and all(r['status'] in STATUSES and r['reserve_micro']==RESERVE for r in rows),'invalid persisted attempts')
        if 'close' in confirm or any(r['status'] in HOLD for r in rows):return None
        if stage=='canary':return 1 if not rows else None
        check('canary' in confirm and rows and rows[0]['status']=='REVIEW_REQUIRED','canary billing and review not confirmed')
        d=confirm['canary']['declaration']
        check(d['approval_id']==APPROVAL_ID and d['plan_sha256']==self.plan['plan_sha256'] and d['workspace_id']==self.workspace and d['request_ids']==[rows[0]['request_id']] and d['factual_review']=='pass' and type(d['observed_micro_usd']) is int and rows[0]['usage_micro']<=d['observed_micro_usd']<=RESERVE,'canary confirmation mismatch')
        if len(rows)>=MAX_CALLS:return None
        committed=sum(max(r['reserve_micro'],r['usage_micro'] or 0) for r in rows)
        if committed+RESERVE>CAP:return None
        return len(rows)+1
    def next(self,stage):
        with self.tx() as db:return self._next(db,stage)
    def precheck_failure(self,seq,reason,status=None,receipt=None):
        with self.tx() as db:self.event(db,'count_rejected',{'seq':seq,'reason':reason,'http_status':status if type(status) is int else None,'request_id':receipt if receipt_ok(receipt) else None})
    def reserve(self,seq,estimate,stage,*,count_receipt=None):
        check((self.origin=='fixture_not_claude' and count_receipt is None) or receipt_ok(count_receipt),'preflight receipt required')
        sim.validate_count(sim.canonical({'input_tokens':estimate}).encode())
        with self.tx() as db:
            if self._next(db,stage)!=seq:return False
            db.execute('INSERT INTO attempts VALUES (?,?,?,?,?,?,?,?,?,?)',(seq,'SUBMITTING',RESERVE,estimate,now(),None,None,None,None,'{}'))
            self.event(db,'reserved_before_dispatch',{'seq':seq,'reserve_micro_usd':RESERVE,'request_sha256':self.plan['jobs'][seq-1]['request_sha256'],'count_sha256':self.plan['jobs'][seq-1]['count_sha256'],'count_request_id':count_receipt,'estimated_input_tokens':estimate})
            return True
    def finish(self,seq,status,rid,mid,cost,detail):
        check(status in STATUSES-{'SUBMITTING'},'invalid status')
        check((status=='RECONCILIATION_REQUIRED' and cost is None) or (status!='RECONCILIATION_REQUIRED' and type(cost) is int and cost>=0),'invalid usage settlement')
        check(rid is None or receipt_ok(rid),'invalid request ID')
        check(mid is None or receipt_ok(mid,'msg_'),'invalid message ID')
        check(status=='RECONCILIATION_REQUIRED' or rid and mid,'missing receipts')
        with self.tx() as db:
            r=db.execute('SELECT status FROM attempts WHERE seq=?',(seq,)).fetchone();check(r and r[0]=='SUBMITTING','attempt not in flight')
            if db.execute('SELECT 1 FROM attempts WHERE request_id=? OR message_id=?',(rid,mid)).fetchone():
                detail={'reason':'duplicate_receipt','conflicting_request_id':rid,'conflicting_message_id':mid,'previous_detail':detail}
                status,rid,mid,cost='RECONCILIATION_REQUIRED',None,None,None
            db.execute('UPDATE attempts SET status=?,finished_at=?,request_id=?,message_id=?,usage_micro=?,detail=? WHERE seq=?',(status,now(),rid,mid,cost,sim.canonical(detail),seq))
            self.event(db,'result_recorded',{'seq':seq,'status':status,'request_id':rid,'usage_estimate_micro_usd':cost})
    def confirm(self,stage,decl,evidence_path):
        # Human declaration bound to actual local evidence bytes. Neither identity
        # nor authenticity of the billing document is verified by software.
        check(stage in ('canary','close'),'invalid confirmation stage')
        fields(decl,{'approval_id','plan_sha256','workspace_id','request_ids','observed_micro_usd','reviewer_ref','factual_review','brl_centavos','brl_basis'})
        check(decl['approval_id']==APPROVAL_ID and decl['plan_sha256']==self.plan['plan_sha256'] and decl['workspace_id']==self.workspace,'declaration scope changed')
        check(type(decl['observed_micro_usd']) is int and 0<=decl['observed_micro_usd']<=CAP,'invalid observed charge')
        check(text(decl['reviewer_ref']) and len(decl['reviewer_ref'])<=128,'reviewer reference required')
        check(decl['factual_review'] in ('pass','fail','uncertain'),'review verdict required')
        b=decl['brl_centavos'];basis=decl['brl_basis']
        check((b is None and basis is None) or (type(b) is int and 0<=b<=100000 and text(basis) and len(basis)<=300),'BRL basis required for conversion')
        ep=Path(evidence_path);check(ep.is_file() and 0<ep.stat().st_size<=20*1024*1024,'billing evidence required (max 20MB)')
        ev=hashlib.sha256(ep.read_bytes()).hexdigest();record={'declaration':decl,'evidence_sha256':ev,'authenticity_verified':False,'independence_verified':False}
        record['record_sha256']=fingerprint(record)
        with self.tx() as db:
            rows=self._rows(db);old=self._confirmations(db)
            if stage in old:check(old[stage]==record,'conflicting confirmation');return old[stage]
            check('close' not in old and rows and all(r['status']=='REVIEW_REQUIRED' for r in rows),'uncertain or rejected attempt; manual investigation required')
            if stage=='canary':check(len(rows)==1 and decl['factual_review']=='pass','one reviewed canary required')
            else:check('canary' in old and len(rows)==MAX_CALLS,'full run and canary confirmation required')
            check(decl['request_ids']==[r['request_id'] for r in rows],'receipt coverage mismatch')
            total=sum(r['usage_micro'] for r in rows)
            if stage=='close':
                total=old['canary']['declaration']['observed_micro_usd']+sum(r['usage_micro'] for r in rows[1:])
            check(total<=decl['observed_micro_usd']<=len(rows)*RESERVE,'billing mismatch; stop and investigate')
            db.execute('INSERT INTO confirmations VALUES (?,?)',(stage,sim.canonical(record)))
            self.event(db,'billing_review_declared',{'stage':stage,'observed_micro_usd':decl['observed_micro_usd'],'evidence_sha256':ev})
            return record


def execute_one(journal,stage,transport,baseline):
    if journal.origin=='live_claude_pilot':
        check_window();check(type(transport) is ClaudeHTTPS and transport.workspace==journal.workspace,'live transport/workspace required')
    else:check(type(transport) is FixtureHTTP,'fixture journal cannot access real API')
    # Reconstruct already accepted results before *any* further paid effect.
    report(journal,baseline)
    seq=journal.next(stage)
    if seq is None:return False
    job=journal.plan['jobs'][seq-1];draft=next(d for d in baseline['artifact']['drafts'] if d['draft_sha256']==job['baseline_sha256'])
    status=rid=None
    try:
        status,rid,ws,raw=transport.send(job['count_request'])
        check(status==200 and ws==journal.workspace and receipt_ok(rid),'count endpoint/workspace unverified')
        estimate=sim.validate_count(raw)
    except Exception:
        journal.precheck_failure(seq,'count_or_workspace_unverified',status,rid);return False
    if not journal.reserve(seq,estimate,stage,count_receipt=rid):return False
    # No automatic retry or resubmission, even if the process dies here.
    try:status,rid,ws,raw=transport.send(job['request'])
    except Exception:
        journal.finish(seq,'RECONCILIATION_REQUIRED',None,None,None,{'reason':'transport_uncertain'});return False
    rid=rid if receipt_ok(rid) else None
    detail={'http_status':status,'response_sha256':hashlib.sha256(raw).hexdigest(),'response_workspace_id':ws if workspace_ok(ws) else None}
    if status!=200 or ws!=journal.workspace or rid is None:
        journal.finish(seq,'RECONCILIATION_REQUIRED',rid,None,None,dict(detail,reason='http_or_workspace_uncertain'));return False
    try:
        r=sim.parse_json(raw);inp,out,cost=live_usage(r);mid=r['id']
    except (ContractError,ValueError,TypeError):
        journal.finish(seq,'RECONCILIATION_REQUIRED',rid,None,None,dict(detail,reason='usage_unverified'));return False
    detail.update(input_tokens_reported=inp,output_tokens_reported=out,reported_usage=r['usage'])
    if inp>sim.MAX_INPUT or out>sim.MAX_OUTPUT or cost>RESERVE:
        journal.finish(seq,'OVER_CAP',rid,mid,cost,dict(detail,reason='token_or_cost_overrun'));return False
    try:p=live_proposal(r,draft,journal.origin)
    except (ContractError,ValueError,TypeError,UnicodeError):
        journal.finish(seq,'REJECTED_CHARGED',rid,mid,cost,dict(detail,reason='proposal_contract_rejected'));return False
    # Store the bounded response locally for QA reproduction. No request headers.
    journal.finish(seq,'REVIEW_REQUIRED',rid,mid,cost,dict(detail,proposal=p,response_utf8=raw.decode('utf-8')))
    return True


def report(journal,baseline):
    rows,confirm,events=journal.audit_snapshot();drafts={d['draft_sha256']:d for d in baseline['artifact']['drafts']}
    public=[]
    check([r['seq'] for r in rows]==list(range(1,len(rows)+1)) and all(r['status'] in STATUSES and r['reserve_micro']==RESERVE for r in rows),'invalid attempt sequence/state/reserve')
    for row in rows:
        check((row['usage_micro'] is None)==(row['status'] in ('SUBMITTING','RECONCILIATION_REQUIRED')),'invalid settled usage state')
        if row['status'] not in ('SUBMITTING','RECONCILIATION_REQUIRED'):
            check(receipt_ok(row['request_id']) and receipt_ok(row['message_id'],'msg_'),'missing receipt')
        x=copy.deepcopy(row);detail=x['detail'];raw=detail.pop('response_utf8',None)
        if row['status']=='REVIEW_REQUIRED':
            check(isinstance(raw,str) and hashlib.sha256(raw.encode()).hexdigest()==detail['response_sha256'],'response integrity failed')
            r=sim.parse_json(raw.encode());inp,out,cost=live_usage(r)
            job=journal.plan['jobs'][row['seq']-1];d=drafts[job['baseline_sha256']]
            check(detail['response_workspace_id']==journal.workspace and detail['http_status']==200 and cost==row['usage_micro'] and r['id']==row['message_id'] and detail['input_tokens_reported']==inp and detail['output_tokens_reported']==out and detail['reported_usage']==r['usage'] and live_proposal(r,d,journal.origin)==detail['proposal'],'persisted response mismatch')
        public.append(x)
    total=sum(r['usage_micro'] or 0 for r in rows)
    committed=sum(max(r['reserve_micro'],r['usage_micro'] or 0) for r in rows)
    final=confirm.get('close',{}).get('declaration',{})
    a={'origin':journal.origin,'approval_id':APPROVAL_ID,'plan_sha256':journal.plan['plan_sha256'],
       'model':MODEL,'workspace_id':journal.workspace,'budget_micro_usd':CAP,'planned_reserve_micro_usd':MAX_CALLS*RESERVE,
       'attempts':public,'confirmations':confirm,'events':events,'summary':{'attempted':len(rows),'review_required':sum(r['status']=='REVIEW_REQUIRED' for r in rows),
       'uncertain_or_blocked':sum(r['status'] in HOLD for r in rows),'usage_estimate_micro_usd':total,
       'conservatively_committed_micro_usd':committed,'remaining_local_envelope_micro_usd':max(0,CAP-committed),
       'provider_billed_micro_usd_declared':final.get('observed_micro_usd'),'brl_centavos_declared':final.get('brl_centavos'),
       'billing_independently_verified':False,'actual_spend_micro_usd':0 if journal.origin=='fixture_not_claude' or not rows else None,
       'real_provider_responses':0 if journal.origin=='fixture_not_claude' else sum(r['status']=='REVIEW_REQUIRED' for r in rows)},
       'decision':'retain_local_baseline_pending_evidence','qg02':'blocked','qg03':'blocked','production_authorized':False,'publication_authorized':False}
    sha=fingerprint(a);complete=journal.origin=='live_claude_pilot' and len(rows)==MAX_CALLS and all(r['status']=='REVIEW_REQUIRED' for r in rows)
    flags={'frozen_plan':'pass','workspace_bound':'pass' if complete else 'pending',
           'bounded_attempts':'pass' if committed<=CAP else 'fail','usage_recognized':'pass' if complete else 'pending',
           'proposals_reconstructed':'pass' if complete else 'pending','no_release':'pass'}
    qa={'schema_version':1,'gate_id':'QG-NARRATIVE-PROVIDER-LIVE-STRUCTURE','artifact_sha256':sha,
        'review_kind':'automated_self_check','criteria':[{'id':k,'result':v,'evidence':'local journal revalidation; no independent billing or factual approval'} for k,v in flags.items()],
        'status':'pass' if all(v=='pass' for v in flags.values()) else 'blocked','release_authorized':False}
    validate_report(qa,expected_sha256=sha)
    return dict(a,artifact_sha256=sha,qa=qa)


def paired_packet(journal,baseline):
    r=report(journal,baseline);rows=r['attempts'];check(len(rows)==MAX_CALLS and all(x['status']=='REVIEW_REQUIRED' for x in rows),'incomplete or rejected pilot; no complete paired comparison')
    drafts={d['draft_sha256']:d for d in baseline['artifact']['drafts']};rng=random.Random(20261208);groups=[];mapping={}
    for row in rows:
        seq=row['seq'];job=journal.plan['jobs'][seq-1];d=drafts[job['baseline_sha256']]
        pair=[('local',d['narration']),('challenger',row['detail']['proposal']['review_narration'])];rng.shuffle(pair)
        gid=f'P{seq:02}';cards=[]
        for i,(arm,narration) in enumerate(pair,1):
            bid=f'{gid}-{i}';cards.append({'blind_id':bid,'narration':narration});mapping[bid]={'arm':arm,'baseline_sha256':d['draft_sha256']}
        groups.append({'pair_id':gid,'cards':cards})
    rng.shuffle(groups)
    a={'protocol':'EI-042B-HOOK-COMPARISON-1','origin':journal.origin,'source_artifact_sha256':fingerprint({'plan_sha256':r['plan_sha256'],'origin':r['origin'],'attempts':r['attempts']}),'groups':groups,'rubric':list(RUBRIC),'ratings_received':0,'winner':None,'production_authorized':False}
    packet=dict(a,packet_sha256=fingerprint(a));return packet,{'packet_sha256':packet['packet_sha256'],'mapping':mapping}


def evaluate(packet,key,submission):
    check(packet['packet_sha256']==fingerprint({k:v for k,v in packet.items() if k!='packet_sha256'})==key['packet_sha256'],'packet mismatch')
    fields(submission,{'packet_sha256','reviewer_ref','conflict_declaration','ratings'})
    check(submission['packet_sha256']==packet['packet_sha256'] and text(submission['reviewer_ref']) and len(submission['reviewer_ref'])<=128,'review scope mismatch')
    check(submission['conflict_declaration'] in ('none_declared','conflict_declared','unknown'),'conflict declaration required')
    check(isinstance(submission['ratings'],list),'ratings required');seen={}
    for row in submission['ratings']:
        fields(row,{'blind_id','scores','factual_safety','reason'});bid=row['blind_id']
        check(bid in key['mapping'] and bid not in seen,'unknown or duplicate card')
        fields(row['scores'],RUBRIC);check(all(type(n) is int and 1<=n<=5 for n in row['scores'].values()),'invalid score')
        check(row['factual_safety'] in ('pass','fail','uncertain') and text(row['reason']) and len(row['reason'])<=2000,'factual verdict required');seen[bid]=row
    check(set(seen)==set(key['mapping']),'incomplete comparison')
    counts={'challenger_higher':0,'local_higher':0,'tie':0,'safety_hold':0}
    for group in packet['groups']:
        pair={key['mapping'][c['blind_id']]['arm']:seen[c['blind_id']] for c in group['cards']};x,y=pair['challenger'],pair['local']
        if x['factual_safety']!='pass' or y['factual_safety']!='pass':counts['safety_hold']+=1
        elif x['scores']['hook_interest']>y['scores']['hook_interest']:counts['challenger_higher']+=1
        elif x['scores']['hook_interest']<y['scores']['hook_interest']:counts['local_higher']+=1
        else:counts['tie']+=1
    return {'origin':packet['origin'],'packet_sha256':packet['packet_sha256'],'submission_sha256':fingerprint(submission),'counts':counts,'independence_verified':False,'winner':None,'decision':'retain_local_baseline_pending_independent_evidence','production_authorized':False}


class FixtureHTTP:
    """Only for explicit fixture journal; no sockets, no account or real usage."""
    def __init__(self,workspace,baseline,scenario='success'):
        self.workspace=workspace;self.baseline=baseline;self.scenario=scenario;self.counts=0;self.messages=0
    def send(self,wire):
        sim.http_request(wire)
        if wire['url'].endswith('/count_tokens'):
            self.counts+=1
            return 200,'req_fixture_count',self.workspace,sim.canonical({'input_tokens':9000 if self.scenario=='count_excess' else 1200}).encode()
        self.messages+=1
        if self.scenario=='timeout':raise TimeoutError('synthetic timeout')
        if self.scenario=='http_error':return 529,'req_fixture_error',None,b''
        u=json.loads(wire['body']['messages'][0]['content']);d=next(x for x in self.baseline['artifact']['drafts'] if x['draft_sha256']==u['draft_sha256'])
        seq=self.baseline['artifact']['drafts'].index(d)+1
        p={'draft_sha256':u['draft_sha256'],'strategy_id':u['strategy_id'],'claim_ids':u['claim_ids'],
           'hook':sim.HOOKS[d['script']['topic_id']][d['script']['strategy_id']],'rationale':'Fixture; no Claude inference.'}
        if self.scenario=='invalid_hook':p['hook']='999?'
        r={'type':'message','id':f'msg_fixture_{seq}','role':'assistant','model':MODEL,'stop_reason':'end_turn',
           'content':[{'type':'text','text':sim.canonical(p),'citations':None}],
           'usage':{'input_tokens':15000 if self.scenario=='overrun' else 1200,'output_tokens':160,
                    'cache_creation_input_tokens':0,'cache_read_input_tokens':0,
                    'cache_creation':{'ephemeral_1h_input_tokens':0,'ephemeral_5m_input_tokens':0},
                    'output_tokens_details':{'thinking_tokens':0},'server_tool_use':{'web_fetch_requests':0,'web_search_requests':0},
                    'inference_geo':'global','service_tier':'standard','speed':'standard'}}
        if self.scenario=='unknown_usage':r['usage']['other_fee']=1
        if self.scenario=='wrong_workspace':return 200,f'req_fixture_{seq}','wrkspc_different01',sim.canonical(r).encode()
        return 200,f'req_fixture_{seq}',self.workspace,sim.canonical(r).encode()


def declaration_template(journal,baseline,stage):
    r=report(journal,baseline);rows=r['attempts']
    check(stage in ('canary','close') and len(rows)==(1 if stage=='canary' else MAX_CALLS) and all(x['status']=='REVIEW_REQUIRED' for x in rows),'not ready for declared reconciliation')
    return {'approval_id':APPROVAL_ID,'plan_sha256':r['plan_sha256'],'workspace_id':r['workspace_id'],
            'request_ids':[x['request_id'] for x in rows],'observed_micro_usd':None,'reviewer_ref':'',
            'factual_review':'uncertain','brl_centavos':None,'brl_basis':None}


def get_key():
    # getpass fallback may echo when stdin is not an interactive terminal. Fail closed.
    with warnings.catch_warnings():
        warnings.simplefilter('error',getpass.GetPassWarning)
        return getpass.getpass('Cole agora a NOVA chave Anthropic (entrada oculta). Enter so depois de colar: ')


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    x=sub.add_parser('init');x.add_argument('--workspace',required=True);x.add_argument('--confirm-isolated-workspace',action='store_true')
    for name in ('canary','remaining','status'):
        x=sub.add_parser(name);x.add_argument('--report',required=True,type=Path)
    for name in ('confirm-canary','close'):
        x=sub.add_parser(name);x.add_argument('--declaration',required=True,type=Path);x.add_argument('--evidence',required=True,type=Path)
    x=sub.add_parser('template');x.add_argument('--stage',choices=('canary','close'),required=True);x.add_argument('--output',type=Path,required=True)
    x=sub.add_parser('packet');x.add_argument('--packet',required=True,type=Path);x.add_argument('--review-key',required=True,type=Path)
    x=sub.add_parser('evaluate');x.add_argument('--submission',required=True,type=Path);x.add_argument('--report',required=True,type=Path)
    args=p.parse_args();pl,base=plan()
    try:
        if args.command=='init':
            check_window();check(args.confirm_isolated_workspace,'confirm exclusive workspace, price and no prior pilot state')
            PilotJournal(DB,pl,workspace=args.workspace,initialize=True);print('Journal initialized. No API call.');return 0
        j=PilotJournal(DB,pl)
        if args.command in ('canary','remaining','status'):
            check(not args.report.exists(),'report path must be new')
            if args.command!='status' and j.next(args.command) is not None:
                check_window();transport=ClaudeHTTPS(get_key(),j.workspace)
                if args.command=='canary':execute_one(j,'canary',transport,base)
                else:
                    for _ in range(MAX_CALLS-1):
                        if not execute_one(j,'remaining',transport,base):break
            r=report(j,base);write_new(args.report,r);print(json.dumps(r['summary'],indent=2))
            return 0 if args.command=='status' or (r['summary']['review_required']>0 and not r['summary']['uncertain_or_blocked'] and (args.command=='canary' or r['summary']['review_required']==MAX_CALLS)) else 1
        if args.command=='template':
            write_new(args.output,declaration_template(j,base,args.stage));return 0
        if args.command in ('confirm-canary','close'):
            report(j,base);j.confirm('canary' if args.command=='confirm-canary' else 'close',load(args.declaration),args.evidence);print('Declared evidence recorded; no external call.');return 0
        packet,key=paired_packet(j,base)
        if args.command=='packet':
            write_new(args.packet,packet);write_new(args.review_key,key);return 0
        write_new(args.report,evaluate(packet,key,load(args.submission)));return 0
    except CredentialFormatError:
        # Fixed diagnostic; never include the supplied secret or exception text.
        print('Chave ausente ou formato nao aceito. Nenhuma chamada API nesta execucao. Consulte status; use uma Developer API key nova do workspace dedicado.')
        return 1
    except (getpass.GetPassWarning,EOFError):
        print('Entrada oculta indisponivel. Nenhuma chamada API nesta execucao. Use um terminal interativo e consulte status.')
        return 1
    except (ContractError,OSError,ValueError,KeyboardInterrupt,sqlite3.Error):
        # Do not print exceptions which may include credentials/remote body.
        print('Pilot stopped. Inspect local status; do not recreate journal or retry an uncertain charge.');return 1


if __name__=='__main__':raise SystemExit(main())
