"""EI-04.2a: Messages wire protocol, isolated fixture transport and simulated USD journal.

No network, credential loading, provider billing or production transitions exist here.
The public live entry point fails closed even under a pilot policy. Provider text is
untrusted review material, never a script contract or a release approval.
"""
import argparse
import copy
import hashlib
import json
import random
import re
import sqlite3
import unicodedata
from contextlib import closing, contextmanager
from pathlib import Path
from urllib.request import Request
from .contracts import ROOT, ContractError, check, load, validate
from .knowledge import fields, text
from .narrative import build as baseline_build, duration, words, RUBRIC
from .panel import fingerprint, write_new
from .policy import authorize_effect
from .qa import validate_report

PROMPT = ROOT/'research/narrative/provider_prompt01.json'
API = 'https://api.anthropic.com'
API_VERSION = '2026-10-21'
VERSION = 'EI-CLAUDE-SIM-1'
GATE = 'QG-NARRATIVE-PROVIDER-SIM'
# USD per million tokens, expressed as integer nanodollars per token.
# Standard synchronous, global, no caching/tools; source snapshot 2026-12-08.
RATES = {'claude-haiku-5-5': (100, 500), 'claude-sonnet-5-5': (2000, 10000)}
PRICE_DATE = '2026-12-08'
PRICE_URL = 'https://platform.claude.com/docs/en/about-claude/pricing'
MAX_INPUT = 10000
MAX_OUTPUT = 512
MAX_WIRE_BYTES = 65536
# Simulated envelope only, not an authorization or provider-side hard cap.
SIM_BUDGET = 300000  # USD 0.30 in microdollars
# Simple provider-compatible schema; local validator adds lengths, enum and uniqueness.
WIRE_SCHEMA = {'type':'object','additionalProperties':False,
    'properties':{'draft_sha256':{'type':'string'},'strategy_id':{'type':'string'},
                  'claim_ids':{'type':'array','items':{'type':'string'}},
                  'hook':{'type':'string'},'rationale':{'type':'string'}},
    'required':['draft_sha256','strategy_id','claim_ids','hook','rationale']}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def parse_json(raw):
    check(isinstance(raw,bytes) and len(raw)<=MAX_WIRE_BYTES,'invalid wire size/type')
    def pairs(items):
        out={}
        for k,v in items:
            check(k not in out,'duplicate JSON key');out[k]=v
        return out
    def invalid(_): raise ContractError('nonfinite JSON constant')
    try:
        return json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=invalid)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise ContractError('invalid JSON') from exc


def cost_micro(model, input_tokens, output_tokens):
    check(isinstance(model,str) and model in RATES,'model not in price snapshot')
    check(all(type(v) is int and 0<=v<=10000000 for v in (input_tokens,output_tokens)),'invalid token count')
    # Outside the low-context tier, Haiku has different prices; record rather than underbill.
    ri,ro=RATES[model] if model!='claude-haiku-5-5' or input_tokens<=100000 else (500,2500)
    return (ri*input_tokens+ro*output_tokens+999)//1000


def prepare_wire(draft, model, *, count=False):
    check(model in RATES,'model not allowlisted')
    prompt=load(PROMPT);fields(prompt,{'schema_version','prompt_version','system'})
    check(prompt['schema_version']==1 and prompt['prompt_version']=='EI-CLAUDE-HOOK-1' and text(prompt['system']),'invalid prompt')
    script=draft['script'];hook=script['segments'][0]
    # Only curated narrative context. No personal data, analytics, credentials or tools.
    user={'draft_sha256':draft['draft_sha256'],'strategy_id':script['strategy_id'],
          'claim_ids':hook['claim_ids'],'baseline_hook':hook['text'],
          'locked_narration':[s['text'] for s in script['segments'][1:]],
          'scientific_blocks':draft['scientific_blocks']}
    body={'model':model,'system':prompt['system'],'messages':[{'role':'user','content':canonical(user)}],
          'output_config':{'format':{'type':'json_schema','schema':copy.deepcopy(WIRE_SCHEMA)}}}
    if not count: body.update(max_tokens=MAX_OUTPUT,stream=False)
    check(len(canonical(body).encode('utf-8'))<=MAX_WIRE_BYTES,'request too large')
    return {'method':'POST','url':API+('/v1/messages/count_tokens' if count else '/v1/messages'),
            'headers':{'anthropic-version':API_VERSION,'content-type':'application/json'},'body':body}


def http_request(wire):
    """Construct actual HTTP request bytes, without credentials or dispatch."""
    check(wire['method']=='POST' and wire['url'] in (API+'/v1/messages',API+'/v1/messages/count_tokens'),'unknown endpoint')
    check(wire['headers']=={'anthropic-version':API_VERSION,'content-type':'application/json'},'unexpected wire headers')
    body=canonical(wire['body']).encode('utf-8')
    check(len(body)<=MAX_WIRE_BYTES,'wire size limit')
    return Request(wire['url'],data=body,headers=wire['headers'],method='POST')


def submit_live(policy):
    # Future EI-04.2b must integrate approved BRL ledger/FX, provider-side limit,
    # scoped key, HTTPS transport and reconciler. No flag or secret can unlock this.
    authorize_effect(policy,'paid_provider',amount_centavos=0)
    raise ContractError('live transport is not implemented/authorized in EI-04.2a')


def make_plan(as_of, model='claude-haiku-5-5', budget_micro=SIM_BUDGET):
    check(type(budget_micro) is int and 0<=budget_micro<=SIM_BUDGET,'invalid simulated budget')
    check(model in RATES,'model not allowlisted')
    baseline=baseline_build(as_of)
    jobs=[]
    for d in baseline['artifact']['drafts']:
        request=prepare_wire(d,model); count=prepare_wire(d,model,count=True)
        job={'baseline_sha256':d['draft_sha256'],'request_sha256':fingerprint(request),'count_sha256':fingerprint(count),
             'request':request,'count_request':count,'reserve_micro_usd':cost_micro(model,MAX_INPUT,MAX_OUTPUT)}
        jobs.append(dict(job,job_id='SIM-'+fingerprint(job)[:24]))
    a={'version':VERSION,'as_of':as_of,'baseline_artifact_sha256':baseline['artifact_sha256'],
       'prompt_sha256':fingerprint(load(PROMPT)),'local_schema_sha256':fingerprint(load(ROOT/'schemas/provider_hook.json')),
       'model':model,'price_snapshot':{'date':PRICE_DATE,'url':PRICE_URL,'rates_nanodollars_per_token':list(RATES[model]),
            'mode':'standard_global_no_tools_no_cache','high_context_haiku_rates':[500,2500]},
       'max_input_tokens_assumed':MAX_INPUT,'max_output_tokens':MAX_OUTPUT,'budget_micro_usd_simulated':budget_micro,
       'planned_max_micro_usd_simulated':sum(j['reserve_micro_usd'] for j in jobs),'jobs':jobs,
       'actual_authorized_micro_usd':0,'live_authorized':False,'scope':'synthetic_transport_only'}
    return dict(a,plan_sha256=fingerprint(a)),baseline


def validate_count(raw):
    a=parse_json(raw);fields(a,{'input_tokens'})
    n=a['input_tokens'];check(type(n) is int and n>0,'invalid preflight count')
    # Count is an estimate. Reserve the fixed whole ceiling, not this estimate.
    check((n*125+99)//100+256<=MAX_INPUT,'estimated input exceeds safety margin')
    return n


def usage_of(response, model):
    check(isinstance(response,dict) and response.get('type')=='message' and response.get('model')==model,'unrecognized message/model')
    u=response.get('usage');check(isinstance(u,dict),'missing usage')
    check({'input_tokens','output_tokens'}<=set(u),'missing token fields')
    # Unknown billing dimensions fail closed. Accept explicit zero/null cache
    # counters in this no-cache simulation; detailed provider usage requires review.
    allowed={'input_tokens','output_tokens','cache_creation_input_tokens','cache_read_input_tokens'}
    check(set(u)<=allowed,'unexpected usage dimension')
    for k in set(u)-{'input_tokens','output_tokens'}:
        check(u[k] is None or (type(u[k]) is int and u[k]==0),'unsupported cached usage')
    inp,out=u['input_tokens'],u['output_tokens']
    amount=cost_micro(model,inp,out)
    return inp,out,amount


def proposal_from(response, draft):
    check(response.get('role')=='assistant' and response.get('stop_reason')=='end_turn','incomplete/refused message')
    blocks=response.get('content');check(isinstance(blocks,list) and len(blocks)==1,'unexpected content blocks')
    fields(blocks[0],{'type','text'});check(blocks[0]['type']=='text' and isinstance(blocks[0]['text'],str),'non-text response')
    p=validate('provider_hook',parse_json(blocks[0]['text'].encode('utf-8')))
    original=draft['script']['segments'][0]
    check(p['draft_sha256']==draft['draft_sha256'] and p['strategy_id']==draft['script']['strategy_id'],'stale or mismatched proposal')
    check(p['claim_ids']==original['claim_ids'],'claim references changed')
    hook=p['hook'];check(hook==hook.strip() and hook.endswith('?') and hook.count('?')==1 and 6<=words(hook)<=20,'hook format')
    check(not re.search(r'\d|https?://|www\.',hook,re.I) and not any(unicodedata.category(c).startswith('C') for c in hook),'hook contains prohibited syntax')
    norm=lambda s: ' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',s).casefold()))
    check(norm(hook)!=norm(original['text']),'identical hook')
    check(text(p['rationale']),'empty rationale')
    locked=[s['text'] for s in draft['script']['segments'][1:]]
    narration='\n\n'.join([hook,*locked]);timing=duration(narration)
    check(timing['within_window_at_all_assumed_rates'],'estimated duration out of bounds')
    # Not a ScriptVersion. Free text may still contain a false premise. Preserve
    # core exactly, quarantine wording, require independent entailment and safety.
    a={'origin':'synthetic_fixture_not_claude','baseline_sha256':draft['draft_sha256'],
       'strategy_id':p['strategy_id'],'claim_ids':p['claim_ids'],'proposed_hook':hook,
       'rationale_untrusted':p['rationale'],'locked_narration_sha256':fingerprint(locked),
       'review_narration':narration,'timing':timing,'status':'review_required',
       'scientific_entailment':'unverified','qg02':'blocked','qg03':'blocked',
       'production_authorized':False,'publication_authorized':False}
    return dict(a,proposal_sha256=fingerprint(a))


HOOKS={
 'RAD-dd5f62a8e8c78e54986b':{'curiosity':'O que realmente determina a pressão da água antes de abrir o chuveiro?',
  'contrast':'Uma caixa perto do chuveiro basta para explicar a força do jato?',
  'demonstration':'Se a água estiver parada, onde entra a altura da caixa no cálculo?'},
 'RAD-ba3c34d10c4ecf284e57':{'curiosity':'O que muda quando você empurra a porta perto ou longe da dobradiça?',
  'contrast':'Por que empurrar longe do eixo nem sempre faz a porta girar?',
  'demonstration':'Que diferença a direção da sua força faz no giro da porta?'},
 'RAD-6482f38530cdac5a79da':{'curiosity':'Como dois pistões podem trocar distância de movimento por força?',
  'contrast':'O macaco hidráulico ganha força, mas o que acontece com o deslocamento?',
  'demonstration':'Imagine dois pistões ideais: como comparar suas forças e seus movimentos?'},
}
SCENARIOS={'success','count_failure','count_excess','timeout','401','429','529','invalid_json','invalid_usage',
           'refusal','wrong_claim','invalid_hook','overrun','wrong_model','duplicate_receipt'}


class FixtureTransport:
    """Explicitly invented protocol responses; not inference or API token counts."""
    def __init__(self): self.count_calls=0;self.message_calls=0
    def count(self, wire, scenario):
        self.count_calls+=1
        req=http_request(wire);body=parse_json(req.data)
        check(req.full_url==API+'/v1/messages/count_tokens' and 'max_tokens' not in body and 'stream' not in body,'bad count endpoint')
        if scenario=='count_failure': raise TimeoutError('fixture count timeout')
        return canonical({'input_tokens':9000 if scenario=='count_excess' else 1200}).encode()
    def message(self, wire, job, draft, scenario):
        self.message_calls+=1
        req=http_request(wire);body=parse_json(req.data)
        check(req.full_url==API+'/v1/messages' and body['max_tokens']==MAX_OUTPUT and body['stream'] is False,'bad message endpoint')
        check(body['output_config']['format']=={'type':'json_schema','schema':WIRE_SCHEMA},'bad response format')
        if scenario=='timeout': raise TimeoutError('fixture ambiguous timeout')
        rid='req_fixture_'+job['job_id'][4:]
        if scenario=='duplicate_receipt': rid='req_fixture_repeated'
        if scenario in ('401','429','529'):
            return int(scenario),rid,b'{}'
        p={'draft_sha256':draft['draft_sha256'],'strategy_id':draft['script']['strategy_id'],
           'claim_ids':draft['script']['segments'][0]['claim_ids'],
           'hook':HOOKS[draft['script']['topic_id']][draft['script']['strategy_id']],
           'rationale':'Fixture autoral para exercitar o contrato, sem avaliacao real.'}
        if scenario=='wrong_claim':p['claim_ids']=['foreign','unknown']
        if scenario=='invalid_hook':p['hook']='Veja 999 milagres agora?'
        model=body['model']
        response={'type':'message','id':'msg_fixture_'+job['job_id'][4:],'role':'assistant',
                  'model':'unexpected-model' if scenario=='wrong_model' else model,
                  'stop_reason':'refusal' if scenario=='refusal' else 'end_turn',
                  'content':[{'type':'text','text':'{bad JSON' if scenario=='invalid_json' else canonical(p)}],
                  'usage':{'input_tokens':15000 if scenario=='overrun' else 1200,'output_tokens':160}}
        if scenario=='invalid_usage':response['usage']['input_tokens']=True
        return 200,rid,canonical(response).encode('utf-8')


# Separate synthetic journal. No connection to EI-01 operational or production money.
DDL=("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)",
     "CREATE TABLE attempts (job_id TEXT PRIMARY KEY, status TEXT NOT NULL, reserve_micro INTEGER NOT NULL CHECK(reserve_micro>=0), charged_micro INTEGER CHECK(charged_micro>=0), receipt TEXT UNIQUE, settlement_ref TEXT UNIQUE, detail TEXT NOT NULL)")
HELD={'SUBMITTING','RECONCILIATION_REQUIRED'}
TERMINAL={'REVIEW_REQUIRED','REJECTED_CHARGED','OVER_CAP','PRECHECK_REJECTED','RECONCILED_FIXTURE','RELEASED_FIXTURE'}


class Journal:
    def __init__(self,path,plan,scenario_map):
        self.path=Path(path).resolve(); self.plan_hash=plan['plan_sha256'];self.cap=plan['budget_micro_usd_simulated']
        self.scope=fingerprint({'plan':self.plan_hash,'scenarios':scenario_map,'origin':'simulation_only'})
        self.jobs={j['job_id']:j['reserve_micro_usd'] for j in plan['jobs']}
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with closing(self.connect()) as db:
            db.execute('BEGIN IMMEDIATE')
            tables=db.execute("SELECT name,sql FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
            if not tables:
                check(db.execute('PRAGMA user_version').fetchone()[0]==0,'unknown journal')
                for sql in DDL:db.execute(sql)
                db.executemany('INSERT INTO meta VALUES (?,?)',[('scope',self.scope),('kind',VERSION)])
                db.execute('PRAGMA user_version=1')
            self.guard(db);db.commit()
    def connect(self):
        db=sqlite3.connect(self.path,timeout=10,isolation_level=None);db.row_factory=sqlite3.Row
        db.execute('PRAGMA synchronous=FULL');return db
    def guard(self,db):
        got={r[0]:r[1] for r in db.execute("SELECT name,sql FROM sqlite_master WHERE type='table'")}
        expected={sql.split()[2]:sql for sql in DDL}
        check(got==expected and db.execute('PRAGMA user_version').fetchone()[0]==1,'foreign journal structure')
        check(dict(db.execute('SELECT key,value FROM meta').fetchall())=={'scope':self.scope,'kind':VERSION},'journal bound to different plan or fixture scenarios')
    @contextmanager
    def tx(self):
        with closing(self.connect()) as db:
            db.execute('BEGIN IMMEDIATE')
            try:self.guard(db);yield db;db.commit()
            except BaseException:db.rollback();raise
    @staticmethod
    def row(r):
        if r is None:return None
        out=dict(r);out['detail']=json.loads(out['detail']);return out
    def get(self,job):
        with self.tx() as db:return self.row(db.execute('SELECT * FROM attempts WHERE job_id=?',(job,)).fetchone())
    def rows(self):
        with self.tx() as db:return [self.row(r) for r in db.execute('SELECT * FROM attempts ORDER BY job_id')]
    def start(self,job,*,estimate):
        check(job in self.jobs and type(estimate) is int and 0<estimate and (estimate*125+99)//100+256<=MAX_INPUT,'unknown job or count')
        reserve=self.jobs[job]
        with self.tx() as db:
            r=db.execute('SELECT * FROM attempts WHERE job_id=?',(job,)).fetchone()
            if r:return False,self.row(r)
            if db.execute("SELECT 1 FROM attempts WHERE status IN ('SUBMITTING','RECONCILIATION_REQUIRED','OVER_CAP')").fetchone():
                return False,{'job_id':job,'status':'BLOCKED_UNCERTAINTY'}
            total=db.execute('SELECT coalesce(sum(coalesce(charged_micro,reserve_micro)),0) FROM attempts').fetchone()[0]
            if total+reserve>self.cap:return False,{'job_id':job,'status':'BLOCKED_BUDGET'}
            db.execute('INSERT INTO attempts VALUES (?,?,?,?,?,?,?)',(job,'SUBMITTING',reserve,None,None,None,canonical({'preflight_tokens_fixture':estimate})))
            return True,self.row(db.execute('SELECT * FROM attempts WHERE job_id=?',(job,)).fetchone())
    def precheck_reject(self,job):
        check(job in self.jobs,'unknown job')
        with self.tx() as db:
            db.execute('INSERT OR IGNORE INTO attempts VALUES (?,?,?,?,?,?,?)',(job,'PRECHECK_REJECTED',0,0,None,None,canonical({'reason':'count_failed_or_exceeds_margin'})))
            return self.row(db.execute('SELECT * FROM attempts WHERE job_id=?',(job,)).fetchone())
    def finish(self,job,status,charged,receipt,detail):
        check(status in {'REVIEW_REQUIRED','REJECTED_CHARGED','OVER_CAP','RECONCILIATION_REQUIRED'},'invalid result state')
        check((status=='RECONCILIATION_REQUIRED' and charged is None) or (status!='RECONCILIATION_REQUIRED' and type(charged) is int and charged>=0),'invalid settlement amount')
        check(receipt is None or (isinstance(receipt,str) and re.fullmatch(r'req_fixture_[A-Za-z0-9_]{1,100}',receipt)),'invalid receipt')
        check(status=='RECONCILIATION_REQUIRED' or receipt is not None,'settled message requires receipt')
        with self.tx() as db:
            r=db.execute('SELECT * FROM attempts WHERE job_id=?',(job,)).fetchone()
            check(r and r['status']=='SUBMITTING','not in flight; no resubmission')
            if receipt and db.execute('SELECT 1 FROM attempts WHERE receipt=?',(receipt,)).fetchone():
                status,charged,receipt,detail='RECONCILIATION_REQUIRED',None,None,{'reason':'duplicate_receipt','conflicting_receipt':receipt,'prior_detail':detail}
            db.execute('UPDATE attempts SET status=?,charged_micro=?,receipt=?,detail=? WHERE job_id=?',(status,charged,receipt,canonical(detail),job))
            return self.row(db.execute('SELECT * FROM attempts WHERE job_id=?',(job,)).fetchone())
    def reconcile_fixture(self,job,*,settlement_ref,charged_micro,process_stopped):
        """Manual synthetic reconciliation, not evidence of real provider billing."""
        check(process_stopped is True and re.fullmatch(r'FIX-SETTLE-[a-zA-Z0-9_-]{1,64}',settlement_ref or '') is not None,'explicit fixture reconciliation required')
        check(type(charged_micro) is int and 0<=charged_micro<=100000000,'invalid fixture settlement')
        with self.tx() as db:
            r=db.execute('SELECT * FROM attempts WHERE job_id=?',(job,)).fetchone();check(r is not None,'unknown attempt')
            state='OVER_CAP' if charged_micro>r['reserve_micro'] else ('RECONCILED_FIXTURE' if charged_micro else 'RELEASED_FIXTURE')
            if r['status']==state and r['charged_micro']==charged_micro and r['settlement_ref']==settlement_ref:return self.row(r)
            check(r['status'] in HELD,'not a held attempt')
            check(not db.execute('SELECT 1 FROM attempts WHERE settlement_ref=? AND job_id!=?',(settlement_ref,job)).fetchone(),'duplicate settlement reference')
            detail={'previous_status':r['status'],'previous_detail':json.loads(r['detail']),'fixture_settlement_ref':settlement_ref,'no_retry':True}
            db.execute('UPDATE attempts SET status=?,charged_micro=?,settlement_ref=?,detail=? WHERE job_id=?',(state,charged_micro,settlement_ref,canonical(detail),job))
            return self.row(db.execute('SELECT * FROM attempts WHERE job_id=?',(job,)).fetchone())


def simulate_job(journal, job, draft, model, scenario, transport):
    check(type(transport) is FixtureTransport and scenario in SCENARIOS,'only fixture transport allowed')
    existing=journal.get(job['job_id'])
    if existing:return existing
    try:estimate=validate_count(transport.count(job['count_request'],scenario))
    except (TimeoutError,ContractError):return journal.precheck_reject(job['job_id'])
    owner,row=journal.start(job['job_id'],estimate=estimate)
    if not owner:return row
    # Persist SUBMITTING before invoking the transport. Never retry, even after
    # process termination, HTTP error, timeout or ambiguous/malformed usage.
    try:code,receipt,raw=transport.message(job['request'],job,draft,scenario)
    except Exception:
        return journal.finish(job['job_id'],'RECONCILIATION_REQUIRED',None,None,{'reason':'transport_uncertain'})
    if not isinstance(receipt,str) or not re.fullmatch(r'req_fixture_[A-Za-z0-9_]{1,100}',receipt):
        return journal.finish(job['job_id'],'RECONCILIATION_REQUIRED',None,None,{'reason':'missing_receipt'})
    if code!=200:
        return journal.finish(job['job_id'],'RECONCILIATION_REQUIRED',None,receipt,{'reason':'http_uncertain','http_status':code})
    try:r=parse_json(raw);inp,out,charge=usage_of(r,model)
    except ContractError:
        return journal.finish(job['job_id'],'RECONCILIATION_REQUIRED',None,receipt,{'reason':'usage_or_envelope_unverified'})
    detail={'input_tokens_fixture':inp,'output_tokens_fixture':out,'response_sha256':hashlib.sha256(raw).hexdigest()}
    if inp>MAX_INPUT or out>MAX_OUTPUT or charge>job['reserve_micro_usd']:
        return journal.finish(job['job_id'],'OVER_CAP',charge,receipt,dict(detail,reason='token_or_cost_overrun'))
    try:p=proposal_from(r,draft)
    except (ContractError,UnicodeError):
        return journal.finish(job['job_id'],'REJECTED_CHARGED',charge,receipt,dict(detail,reason='proposal_contract_rejected'))
    return journal.finish(job['job_id'],'REVIEW_REQUIRED',charge,receipt,dict(detail,proposal=p))


def run(as_of,db_path,*,model='claude-haiku-5-5',budget_micro=SIM_BUDGET,scenarios=None,transport=None):
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation')
    plan,baseline=make_plan(as_of,model,budget_micro)
    scenarios={} if scenarios is None else dict(scenarios)
    check(set(scenarios)<={j['job_id'] for j in plan['jobs']} and all(v in SCENARIOS for v in scenarios.values()),'unknown fixture scenario')
    transport=FixtureTransport() if transport is None else transport
    check(type(transport) is FixtureTransport,'only fixture transport allowed')
    journal=Journal(db_path,plan,scenarios);drafts={d['draft_sha256']:d for d in baseline['artifact']['drafts']}
    results=[simulate_job(journal,j,drafts[j['baseline_sha256']],model,scenarios.get(j['job_id'],'success'),transport) for j in plan['jobs']]
    rows=journal.rows()
    check({r['job_id'] for r in rows}<=set(journal.jobs) and all(r['status'] in TERMINAL|HELD for r in rows),'unrecognized persisted attempt')
    check(all((r['reserve_micro']==0 if r['status']=='PRECHECK_REJECTED' else r['reserve_micro']==journal.jobs[r['job_id']]) and ((r['charged_micro'] is None)==(r['status'] in HELD)) for r in rows),'persisted amount/state inconsistent')
    charged=sum(r['charged_micro'] or 0 for r in rows)
    held=sum(r['reserve_micro'] for r in rows if r['status'] in HELD)
    # Revalidate successful persisted fixture results, not just a status flag.
    for row in results:
        if row['status']=='REVIEW_REQUIRED':
            j=next(j for j in plan['jobs'] if j['job_id']==row['job_id']);d=drafts[j['baseline_sha256']]
            verify_success(row,j,d,model,scenarios.get(j['job_id'],'success'))
    props=[r['detail']['proposal'] for r in results if r['status']=='REVIEW_REQUIRED']
    a={'plan':plan,'fixture_scenarios':scenarios,'results':results,'summary':{'planned':len(plan['jobs']),'review_required':len(props),
       'durable_attempts':len(rows),'uncertain':sum(r['status'] in HELD for r in rows),
       'simulated_charged_micro_usd':charged,'simulated_held_micro_usd':held,
       'simulated_budget_micro_usd':budget_micro,'actual_spend_micro_usd':0,'external_calls':0,
       'real_provider_responses':0,'independent_reviews':0,'approved_scripts':0},
       'qg02':'blocked','qg03':'blocked','production_authorized':False,'publication_authorized':False}
    sha=fingerprint(a);complete=len(props)==len(plan['jobs']) and not held and charged<=budget_micro
    flags={'frozen_baseline':True,'structured_responses':complete,'locked_core':complete,
           'simulated_budget':not held and charged<=budget_micro and not any(r['status']=='OVER_CAP' for r in rows),
           'no_live_effect':True,'no_approval':True}
    qa={'schema_version':1,'gate_id':GATE,'artifact_sha256':sha,'review_kind':'automated_self_check',
        'criteria':[{'id':k,'result':'pass' if v else 'fail','evidence':'isolated fixture protocol self-check'} for k,v in flags.items()],
        'status':'pass' if all(flags.values()) else 'blocked','release_authorized':False}
    return {'artifact':a,'artifact_sha256':sha,'qa':validate_report(qa,expected_sha256=sha)}


def verify_success(row,job,draft,model,scenario='success'):
    check(scenario in ('success','duplicate_receipt'),'unexpected successful scenario')
    _,rid,raw=FixtureTransport().message(job['request'],job,draft,scenario)
    r=parse_json(raw);inp,out,charge=usage_of(r,model)
    detail={'input_tokens_fixture':inp,'output_tokens_fixture':out,
            'response_sha256':hashlib.sha256(raw).hexdigest(),'proposal':proposal_from(r,draft)}
    check(row['receipt']==rid and row['settlement_ref'] is None and row['charged_micro']==charge and row['reserve_micro']==job['reserve_micro_usd'] and row['detail']==detail,'persisted fixture result changed')
    return detail['proposal']


def comparison_packet(report,as_of):
    """Only builds a demo blind packet from a deterministic fresh success replay.

    Rebuild the baseline and validate each persisted proposal's derived content;
    no assertion of independent QA, no ratings or winner selection.
    """
    a=report['artifact'];p=a['plan'];expected,base=make_plan(as_of,p['model'],p['budget_micro_usd_simulated'])
    check(p==expected and report['artifact_sha256']==fingerprint(a) and report['qa']['status']=='pass','incomplete/changed simulation')
    validate_report(report['qa'],expected_sha256=report['artifact_sha256'])
    check(report['qa']['gate_id']==GATE and a['fixture_scenarios']=={} and a['summary']['external_calls']==a['summary']['real_provider_responses']==a['summary']['actual_spend_micro_usd']==0,'not a clean simulation')
    check(a['qg02']==a['qg03']=='blocked' and a['production_authorized'] is False and a['publication_authorized'] is False,'release must stay blocked')
    drafts={d['draft_sha256']:d for d in base['artifact']['drafts']}; jobs={j['job_id']:j for j in p['jobs']}
    rng=random.Random(20261208);groups=[];mapping={};seen=set()
    for row in a['results']:
        check(row['job_id'] in jobs and row['job_id'] not in seen and row['status']=='REVIEW_REQUIRED','invalid/duplicate result');seen.add(row['job_id'])
        j=jobs[row['job_id']];d=drafts[j['baseline_sha256']];prop=row['detail']['proposal']
        # Reconstruct the exact successful fixture response instead of trusting a
        # recomputed hash or proposed free text from a tampered report.
        verify_success(row,j,d,p['model'])
        pair=[('local',d['narration']),('fixture_challenger',prop['review_narration'])];rng.shuffle(pair)
        gid=f'P{len(groups)+1:02}';cards=[]
        for i,(arm,narration) in enumerate(pair,1):
            bid=f'{gid}-{i}';cards.append({'blind_id':bid,'narration':narration});mapping[bid]={'arm':arm,'baseline_sha256':d['draft_sha256']}
        groups.append({'pair_id':gid,'cards':cards})
    check(seen==set(jobs),'comparison coverage incomplete')
    check(a['summary']=={'planned':len(jobs),'review_required':len(jobs),'durable_attempts':len(jobs),'uncertain':0,
       'simulated_charged_micro_usd':sum(row['charged_micro'] for row in a['results']),'simulated_held_micro_usd':0,
       'simulated_budget_micro_usd':p['budget_micro_usd_simulated'],'actual_spend_micro_usd':0,'external_calls':0,
       'real_provider_responses':0,'independent_reviews':0,'approved_scripts':0},'simulation summary altered')
    rng.shuffle(groups)
    x={'protocol':'EI-HOOK-COMPARISON-1','purpose':'synthetic demonstration only; neither arm is an AI inference result',
       'source_artifact_sha256':report['artifact_sha256'],'groups':groups,'rubric':list(RUBRIC),
       'ratings_received':0,'winner':None,'production_authorized':False}
    packet=dict(x,packet_sha256=fingerprint(x));return packet,{'packet_sha256':packet['packet_sha256'],'mapping':mapping}


def record_comparison_review(report,as_of,submission):
    """Validate declared ratings of fixture cards; never infer improvement or approve."""
    packet,key=comparison_packet(report,as_of)
    fields(submission,{'schema_version','packet_sha256','reviewer_ref','conflict_declaration','ratings'})
    check(type(submission['schema_version']) is int and submission['schema_version']==1 and submission['packet_sha256']==packet['packet_sha256'],'review packet changed')
    check(text(submission['reviewer_ref']) and len(submission['reviewer_ref'])<=128,'invalid reviewer reference')
    check(submission['conflict_declaration'] in ('none_declared','conflict_declared','unknown'),'conflict declaration required')
    check(isinstance(submission['ratings'],list),'ratings required');seen={}
    for row in submission['ratings']:
        fields(row,{'blind_id','scores','factual_safety','reason'})
        bid=row['blind_id'];check(text(bid) and bid in key['mapping'] and bid not in seen,'unknown or duplicate card')
        fields(row['scores'],RUBRIC);check(all(type(v) is int and 1<=v<=5 for v in row['scores'].values()),'invalid ordinal score')
        check(row['factual_safety'] in ('pass','fail','uncertain') and text(row['reason']) and len(row['reason'])<=2000,'safety judgment and evidence required')
        seen[bid]=row
    check(set(seen)==set(key['mapping']),'comparison coverage incomplete')
    # Descriptive paired preferences, no interval-scale or independence assumption.
    counts={'fixture_higher':0,'local_higher':0,'tie':0,'safety_hold':0}
    for group in packet['groups']:
        pair={key['mapping'][c['blind_id']]['arm']:seen[c['blind_id']] for c in group['cards']}
        x,y=pair['fixture_challenger'],pair['local']
        if x['factual_safety']!='pass' or y['factual_safety']!='pass':counts['safety_hold']+=1
        elif x['scores']['hook_interest']>y['scores']['hook_interest']:counts['fixture_higher']+=1
        elif x['scores']['hook_interest']<y['scores']['hook_interest']:counts['local_higher']+=1
        else:counts['tie']+=1
    return {'packet_sha256':packet['packet_sha256'],'submission_sha256':fingerprint(submission),
            'origin':'declared_fixture_comparison_only','declared_ratings':len(seen),'paired_descriptive_counts':counts,
            'review_authentication':'unverified','independence_verified':False,'ai_improvement_demonstrated':False,
            'winner':None,'qg02':'blocked','qg03':'blocked','production_authorized':False,'publication_authorized':False}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--as-of',required=True);p.add_argument('--db',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    p.add_argument('--model',choices=RATES,default='claude-haiku-5-5');p.add_argument('--budget-micro',type=int,default=SIM_BUDGET)
    p.add_argument('--blind-packet',type=Path);p.add_argument('--review-key',type=Path)
    args=p.parse_args();r=run(args.as_of,args.db,model=args.model,budget_micro=args.budget_micro);write_new(args.report,r)
    if args.blind_packet or args.review_key:
        packet,key=comparison_packet(r,args.as_of)
        if args.blind_packet:write_new(args.blind_packet,packet)
        if args.review_key:write_new(args.review_key,key)
    print(json.dumps(r['artifact']['summary'],indent=2));print(r['qa']['status'])
    return 0 if r['qa']['status']=='pass' else 1

if __name__=='__main__':raise SystemExit(main())
