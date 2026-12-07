"""EI-01: persistent local fixture pipeline; no provider or publication adapter."""
import hashlib
import json
import os
import sqlite3
import tempfile
import time
import uuid
from contextlib import closing, contextmanager
from datetime import datetime, timezone, timedelta
from pathlib import Path
from .contracts import ROOT, check, load, validate, validate_slice, stamp
from .policy import EPISODE, episode_transition, authorize_effect

STAGES = dict(zip(EPISODE[1:], ('discover', 'research', 'research', 'script',
                                 'plan', 'plan', 'render', 'qa')))
DDL = (
    'CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)',
    "CREATE TABLE episodes (id TEXT PRIMARY KEY, state TEXT NOT NULL, origin TEXT NOT NULL CHECK(origin='fixture'), updated INTEGER NOT NULL)",
    "CREATE TABLE jobs (id TEXT PRIMARY KEY, episode TEXT NOT NULL REFERENCES episodes(id), idem TEXT NOT NULL UNIQUE, request TEXT NOT NULL, target TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('PENDING','RUNNING','RETRY_WAIT','SUCCEEDED','FAILED')), attempt INTEGER NOT NULL DEFAULT 0, due INTEGER NOT NULL, lease INTEGER, token TEXT, result TEXT, UNIQUE(episode,target), CHECK((status='RUNNING' AND lease IS NOT NULL AND token IS NOT NULL) OR (status!='RUNNING' AND lease IS NULL AND token IS NULL)))",
    "CREATE TABLE costs (id TEXT PRIMARY KEY, episode TEXT NOT NULL REFERENCES episodes(id), operation TEXT NOT NULL UNIQUE, request TEXT NOT NULL, month TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('reserved','unknown','charged','reconciled','released')), amount INTEGER NOT NULL CHECK(amount>=0), provider TEXT NOT NULL, receipt TEXT, UNIQUE(provider,receipt))",
    'CREATE TABLE audit (seq INTEGER PRIMARY KEY, at INTEGER NOT NULL, kind TEXT NOT NULL, entity TEXT NOT NULL, detail TEXT NOT NULL)',
    'CREATE INDEX jobs_due ON jobs(status,due)',
    'CREATE INDEX costs_month ON costs(month,status)',
)

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode('utf-8')).hexdigest()

class Store:
    def __init__(self, path, *, policy=None, simulation=False, clock=time.time):
        check(type(simulation) is bool,'simulation flag must be boolean')
        self.path = Path(path).resolve()
        self.clock = clock
        self.simulation = simulation
        self.policy = json.loads(canonical(policy if policy is not None else load(ROOT/'config/policy.json')))
        validate('policy', self.policy)
        check(self.policy['mode']=='foundation' or simulation is True, 'pilot only in isolated simulation')
        check(not self.policy['publication_enabled'] and not self.policy['external_collection_enabled'], 'external adapters unavailable')
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.fingerprint = digest({'policy':self.policy,'simulation':simulation})
        with closing(self.connect()) as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('BEGIN IMMEDIATE')
            version = db.execute('PRAGMA user_version').fetchone()[0]
            if version == 0:
                check(not db.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchone(), 'unrecognized database')
                for stmt in DDL: db.execute(stmt)
                db.execute('INSERT INTO metadata VALUES (?,?)', ('policy',self.fingerprint))
                db.execute('INSERT INTO metadata VALUES (?,?)', ('budget_hold','0'))
                db.execute('PRAGMA user_version=1')
            else:
                check(version==1,'unsupported migration version')
                self._guard(db)
            db.commit()

    def connect(self):
        db=sqlite3.connect(self.path, timeout=10, isolation_level=None)
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA synchronous=FULL')
        return db

    def _guard(self, db):
        row=db.execute("SELECT value FROM metadata WHERE key='policy'").fetchone()
        check(row and row[0]==self.fingerprint and self.fingerprint==digest({'policy':self.policy,'simulation':self.simulation}), 'policy changed; explicit migration required')

    @contextmanager
    def tx(self):
        with closing(self.connect()) as db:
            db.execute('BEGIN IMMEDIATE')
            try:
                self._guard(db)
                yield db
                db.commit()
            except BaseException:
                db.rollback()
                raise

    def now(self): return int(self.clock())

    def event(self, db, kind, entity, detail):
        db.execute('INSERT INTO audit(at,kind,entity,detail) VALUES (?,?,?,?)',(self.now(),kind,entity,canonical(detail)))

    def register(self, episode):
        check(isinstance(episode,str) and episode.startswith('FIX-') and len(episode)<=128,'fixture episode required')
        with self.tx() as db:
            if db.execute('INSERT OR IGNORE INTO episodes VALUES (?,?,?,?)',(episode,'DISCOVERED','fixture',self.now())).rowcount:
                self.event(db,'episode.created',episode,{'origin':'fixture'})

    def state(self, episode):
        with self.tx() as db:
            row=db.execute('SELECT state FROM episodes WHERE id=?',(episode,)).fetchone()
            check(row,'unknown episode'); return row[0]

    def enqueue(self, job, target, payload):
        validate('job',job)
        check(job['status']=='PENDING' and job['attempt']==0 and job['estimated_cost_centavos']==0,'only new zero-cost jobs')
        check(job['max_attempts']<=self.policy['max_retries'],'attempts exceed policy')
        check(STAGES.get(target)==job['stage'],'unsupported local stage/target')
        check(job['input_sha256']==digest(payload),'input hash mismatch')
        request=canonical({'job':job,'target':target,'payload':payload})
        with self.tx() as db:
            old=db.execute('SELECT * FROM jobs WHERE id=? OR idem=?',(job['job_id'],job['idempotency_key'])).fetchall()
            if old:
                check(len(old)==1 and old[0]['request']==request,'idempotency conflict'); return dict(old[0])
            row=db.execute('SELECT state FROM episodes WHERE id=?',(job['episode_id'],)).fetchone()
            check(row,'unknown episode'); episode_transition(row[0],target)
            due=int(stamp(job['not_before']).timestamp()) if job['not_before'] else self.now()
            db.execute('INSERT INTO jobs(id,episode,idem,request,target,status,due) VALUES (?,?,?,?,?,?,?)',
                       (job['job_id'],job['episode_id'],job['idempotency_key'],request,target,'PENDING',due))
            self.event(db,'job.enqueued',job['job_id'],{'target':target})
            return dict(db.execute('SELECT * FROM jobs WHERE id=?',(job['job_id'],)).fetchone())

    def _fail(self, db, row, reason):
        maximum=json.loads(row['request'])['job']['max_attempts']
        status='FAILED' if row['attempt']>=maximum else 'RETRY_WAIT'
        due=self.now()+min(300,2**row['attempt'])
        db.execute('UPDATE jobs SET status=?,due=?,lease=NULL,token=NULL WHERE id=?',(status,due,row['id']))
        self.event(db,'job.'+status.lower(),row['id'],{'reason':reason,'attempt':row['attempt']})

    def claim(self, lease_seconds=120, *, job_id=None):
        check(type(lease_seconds) is int and 1<=lease_seconds<=3600,'invalid lease')
        check(job_id is None or isinstance(job_id,str),'invalid job filter')
        with self.tx() as db:
            now=self.now()
            for row in db.execute("SELECT * FROM jobs WHERE status='RUNNING' AND lease<=?",(now,)).fetchall():
                self._fail(db,row,'lease expired')
            row=db.execute("SELECT * FROM jobs WHERE status IN ('PENDING','RETRY_WAIT') AND due<=? AND (? IS NULL OR id=?) ORDER BY due,id LIMIT 1",(now,job_id,job_id)).fetchone()
            if row is None: return None
            token=uuid.uuid4().hex
            db.execute("UPDATE jobs SET status='RUNNING',attempt=attempt+1,lease=?,token=? WHERE id=?",(now+lease_seconds,token,row['id']))
            self.event(db,'job.claimed',row['id'],{'attempt':row['attempt']+1})
            return dict(db.execute('SELECT * FROM jobs WHERE id=?',(row['id'],)).fetchone())

    def _owned(self, db, job_id, token):
        row=db.execute('SELECT * FROM jobs WHERE id=?',(job_id,)).fetchone()
        check(row and row['status']=='RUNNING' and row['token']==token and row['lease']>self.now(),'stale or expired lease')
        return row

    def fail(self, job_id, token, reason):
        with self.tx() as db: self._fail(db,self._owned(db,job_id,token),reason)

    def renew(self, job_id, token, lease_seconds=120):
        """Extend an owned, unexpired lease; a stale worker cannot revive it."""
        check(type(lease_seconds) is int and 1<=lease_seconds<=3600,'invalid lease')
        with self.tx() as db:
            row=self._owned(db,job_id,token)
            deadline=max(row['lease'],self.now()+lease_seconds)
            db.execute('UPDATE jobs SET lease=? WHERE id=?',(deadline,job_id))
            self.event(db,'job.renewed',job_id,{'lease':deadline})
            return deadline

    def complete_fixture(self, job_id, token):
        # Validate actual checked-in contracts, not a caller-supplied success flag.
        records=validate_slice(ROOT/'fixtures')
        with self.tx() as db:
            row=self._owned(db,job_id,token)
            req=json.loads(row['request'])
            check(req['payload']==records and req['job']['input_sha256']==digest(records),'fixture changed or invalid')
            state=db.execute('SELECT state FROM episodes WHERE id=?',(row['episode'],)).fetchone()[0]
            episode_transition(state,row['target'])
            output={'origin':'fixture','target':row['target'],'validated_contracts':len(records),'sha256':digest(records)}
            db.execute("UPDATE jobs SET status='SUCCEEDED',lease=NULL,token=NULL,result=? WHERE id=?",(canonical(output),job_id))
            db.execute('UPDATE episodes SET state=?,updated=? WHERE id=?',(row['target'],self.now(),row['episode']))
            self.event(db,'job.succeeded',job_id,output)
            self.event(db,'episode.transition',row['episode'],{'from':state,'to':row['target'],'job':job_id})
            return output

    def reserve(self, cost):
        validate('cost_event',cost)
        check(cost['status']=='estimated' and cost['external_receipt'] is None,'new estimate required')
        check(self.simulation is True or (cost['provider']=='local' and cost['amount_centavos']==0),'paid effects unavailable')
        request=canonical(cost)
        with self.tx() as db:
            old=db.execute('SELECT * FROM costs WHERE id=? OR operation=?',(cost['cost_id'],cost['operation_key'])).fetchall()
            if old:
                check(len(old)==1 and old[0]['request']==request,'cost idempotency conflict'); return dict(old[0])
            check(db.execute("SELECT value FROM metadata WHERE key='budget_hold'").fetchone()[0]=='0','budget on hold')
            # Fixed UTC-03 business calendar, explicitly versioned in EI-01.
            month=datetime.fromtimestamp(self.now(),timezone(timedelta(hours=-3))).strftime('%Y-%m')
            monthly=db.execute("SELECT COALESCE(SUM(amount),0) FROM costs WHERE status!='released' AND (month=? OR status IN ('reserved','unknown'))",(month,)).fetchone()[0]
            episode=db.execute("SELECT COALESCE(SUM(amount),0) FROM costs WHERE status!='released' AND episode=?",(cost['episode_id'],)).fetchone()[0]
            effect='local_validation' if cost['provider']=='local' else 'paid_provider'
            authorize_effect(self.policy,effect,cost['amount_centavos'],monthly,episode)
            db.execute('INSERT INTO costs VALUES (?,?,?,?,?,?,?,?,NULL)',(cost['cost_id'],cost['episode_id'],cost['operation_key'],request,month,'reserved',cost['amount_centavos'],cost['provider']))
            self.event(db,'cost.reserved',cost['cost_id'],{'amount':cost['amount_centavos'],'simulation':self.simulation,'budget_month':month})
            return dict(db.execute('SELECT * FROM costs WHERE id=?',(cost['cost_id'],)).fetchone())

    def settle(self, cost_id, status, *, amount=None, evidence=None):
        with self.tx() as db:
            row=db.execute('SELECT * FROM costs WHERE id=?',(cost_id,)).fetchone()
            check(row,'unknown cost')
            check(isinstance(evidence,str) and bool(evidence.strip()),'reconciliation evidence required')
            if status==row['status'] and status in {'unknown','charged','reconciled','released'}:
                # Retry of exactly the same settlement after a lost response.
                last=db.execute('SELECT detail FROM audit WHERE entity=? AND kind=? ORDER BY seq DESC LIMIT 1',(cost_id,'cost.'+status)).fetchone()
                check(last and json.loads(last[0])['evidence']==evidence and (type(amount) is int and amount==row['amount'] if status=='charged' else amount is None),'settlement replay conflict')
                return
            allowed={'reserved':{'unknown','charged','released'},'unknown':{'charged','released'},'charged':{'reconciled'}}
            check(status in allowed.get(row['status'],set()),'invalid cost transition')
            check(self.simulation is True or row['provider']=='local','external settlement unavailable')
            month=row['month']
            if status=='charged':
                check(type(amount) is int and amount>=0,'actual charge required')
                check(self.simulation is True or amount==0,'nonzero charge outside simulation')
                receipt=evidence
                # Pending reservations carry forward; recognizing a charge in
                # the current budget month must not make that commitment vanish.
                month=datetime.fromtimestamp(self.now(),timezone(timedelta(hours=-3))).strftime('%Y-%m')
                if amount>row['amount']: db.execute("UPDATE metadata SET value='1' WHERE key='budget_hold'")
            else:
                check(amount is None,'amount may change only on charge')
                amount=row['amount']; receipt=row['receipt']
            db.execute('UPDATE costs SET status=?,amount=?,receipt=?,month=? WHERE id=?',(status,amount,receipt,month,cost_id))
            self.event(db,'cost.'+status,cost_id,{'amount':amount,'evidence':evidence,'previous_budget_month':row['month'],'budget_month':month})

    def backup(self, destination):
        with closing(self.connect()) as source:
            self._guard(source)
            copy_database(source,destination)

def validate_snapshot(db):
    """Validate EI-01 schema identity as well as SQLite integrity; not a signature."""
    check(db.execute('PRAGMA integrity_check').fetchone()[0]=='ok','snapshot integrity failure')
    check(not db.execute('PRAGMA foreign_key_check').fetchone(),'snapshot FK failure')
    check(db.execute('PRAGMA user_version').fetchone()[0]==1,'snapshot schema version mismatch')
    query="SELECT type,name,sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY type,name"
    with closing(sqlite3.connect(':memory:')) as expected:
        for stmt in DDL: expected.execute(stmt)
        schema=[tuple(row) for row in expected.execute(query)]
    check([tuple(row) for row in db.execute(query)]==schema,'snapshot schema identity mismatch')
    meta=dict(db.execute('SELECT key,value FROM metadata'))
    fingerprint=meta.get('policy','')
    check(set(meta)=={'policy','budget_hold'} and len(fingerprint)==64
          and all(c in '0123456789abcdef' for c in fingerprint)
          and meta['budget_hold'] in {'0','1'},'snapshot metadata invalid')

def copy_database(source, destination):
    dest=Path(destination).absolute()
    dest.parent.mkdir(parents=True,exist_ok=True)
    for occupied in (dest, *(Path(str(dest)+suffix) for suffix in ('-wal','-shm','-journal'))):
        if occupied.exists() or occupied.is_symlink(): raise FileExistsError(str(occupied))
    fd,name=tempfile.mkstemp(prefix='.'+dest.name+'.',suffix='.partial',dir=dest.parent)
    os.close(fd)
    partial=Path(name)
    try:
        with closing(sqlite3.connect(partial)) as target:
            source.backup(target)
            validate_snapshot(target)
        with partial.open('r+b') as handle: os.fsync(handle.fileno())
        # Same-directory hard link publishes atomically without overwriting a
        # competing backup. Unsupported filesystems fail closed.
        os.link(partial,dest)
    finally:
        partial.unlink(missing_ok=True)

def restore(backup, destination):
    with closing(sqlite3.connect(Path(backup).resolve().as_uri()+'?mode=ro',uri=True)) as source:
        validate_snapshot(source)
        copy_database(source,destination)

def fixture_job(episode,target):
    records=validate_slice(ROOT/'fixtures')
    job=load(ROOT/'fixtures/job.json')
    job.update(job_id=episode+':'+target,episode_id=episode,stage=STAGES[target],
               idempotency_key=episode+':'+target,input_sha256=digest(records))
    return job,records
