import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from ei.contracts import ROOT, ContractError, load
from ei.operational import Store, copy_database, fixture_job, restore
from ei.policy import EPISODE

class Operational(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'state.db'; self.t=1800000000
        self.clock=lambda:self.t
        self.store=Store(self.path,clock=self.clock); self.ep='FIX-EP-001'
        self.store.register(self.ep)
    def queue(self,target='SCREENED'):
        job,payload=fixture_job(self.ep,target)
        return self.store.enqueue(job,target,payload)
    def finish(self):
        lease=self.store.claim(); return self.store.complete_fixture(lease['id'],lease['token'])
    def ledger(self):
        policy=load(ROOT/'config/policy.json')
        policy.update(mode='pilot',monthly_budget_centavos=100,episode_budget_centavos=70,budget_approval_id='SYNTHETIC-TEST')
        s=Store(Path(self.tmp.name)/'ledger.db',policy=policy,simulation=True,clock=self.clock)
        s.register(self.ep); s.register('FIX-EP-002'); return s
    def cost(self,key='one',amount=60,episode=None,provider='fake'):
        d=load(ROOT/'fixtures/cost_event.json')
        d.update(cost_id=key,operation_key='op:'+key,episode_id=episode or self.ep,amount_centavos=amount,provider=provider)
        return d
    def test_slice_resume(self):
        for target in EPISODE[1:]:
            self.queue(target); self.finish()
            self.store=Store(self.path,clock=self.clock)
            self.assertEqual(self.store.state(self.ep),target)
        self.assertIsNone(self.store.claim())
    def test_enqueue_idempotent_after_success(self):
        a=self.queue(); self.assertEqual(a,self.queue()); self.finish()
        self.assertEqual(self.queue()['status'],'SUCCEEDED')
    def test_conflicting_key(self):
        self.queue(); job,payload=fixture_job(self.ep,'SCREENED'); job['max_attempts']=2
        with self.assertRaises(ContractError): self.store.enqueue(job,'SCREENED',payload)
    def test_reject_skipped_stage(self):
        with self.assertRaises(ContractError): self.queue('QA_APPROVED')
    def test_reject_publish_stage(self):
        job,payload=fixture_job(self.ep,'SCREENED'); job['stage']='publish'
        with self.assertRaises(ContractError): self.store.enqueue(job,'SCREENED',payload)
    def test_reject_input_mismatch(self):
        job,payload=fixture_job(self.ep,'SCREENED'); payload={}
        with self.assertRaises(ContractError): self.store.enqueue(job,'SCREENED',payload)
    def test_concurrent_claim(self):
        self.queue()
        with ThreadPoolExecutor(2) as pool:
            rows=list(pool.map(lambda _:self.store.claim(),range(2)))
        self.assertEqual(sum(r is not None for r in rows),1)
    def test_crash_fence_retry(self):
        self.queue(); old=self.store.claim(10); self.t+=10
        self.store=Store(self.path,clock=self.clock)
        self.assertIsNone(self.store.claim()); self.t+=2
        new=self.store.claim(); self.assertEqual(new['attempt'],2)
        with self.assertRaises(ContractError): self.store.complete_fixture(old['id'],old['token'])
        self.assertEqual(self.store.state(self.ep),'DISCOVERED')
        self.store.complete_fixture(new['id'],new['token']); self.assertEqual(self.store.state(self.ep),'SCREENED')
    def test_retry_limit(self):
        self.queue()
        for _ in range(3):
            row=self.store.claim(); self.store.fail(row['id'],row['token'],'fixture failure'); self.t+=300
        self.assertIsNone(self.store.claim()); self.assertEqual(self.queue()['status'],'FAILED')
        self.assertEqual(self.store.state(self.ep),'DISCOVERED')
    def test_duplicate_complete(self):
        self.queue(); row=self.store.claim(); self.store.complete_fixture(row['id'],row['token'])
        with self.assertRaises(ContractError): self.store.complete_fixture(row['id'],row['token'])
    def test_default_budget(self):
        with self.assertRaises(ContractError): self.store.reserve(self.cost())
        self.assertEqual(self.store.reserve(self.cost(amount=0,provider='local'))['amount'],0)
    def test_reservation_concurrency(self):
        s=self.ledger()
        def reserve(i):
            try: s.reserve(self.cost(str(i),episode=self.ep if i==0 else 'FIX-EP-002')); return True
            except ContractError: return False
        with ThreadPoolExecutor(2) as pool: self.assertEqual(sum(pool.map(reserve,range(2))),1)
    def test_episode_limit(self):
        s=self.ledger(); s.reserve(self.cost())
        with self.assertRaises(ContractError): s.reserve(self.cost('two',11))
    def test_unknown_keeps_reservation(self):
        s=self.ledger(); c=self.cost(); s.reserve(c); s.settle('one','unknown',evidence='fixture timeout')
        self.assertEqual(s.reserve(c)['status'],'unknown')
        with self.assertRaises(ContractError): s.reserve(self.cost('two',41,'FIX-EP-002'))
        with self.assertRaises(ContractError): s.settle('one','released')
        s.settle('one','released',evidence='fixture confirmed absence'); s.reserve(self.cost('two',70,'FIX-EP-002'))
    def test_reconciled_not_double_counted(self):
        s=self.ledger(); s.reserve(self.cost()); s.settle('one','charged',amount=40,evidence='receipt-1')
        s.settle('one','reconciled',evidence='fixture statement'); s.reserve(self.cost('two',60,'FIX-EP-002'))
        with self.assertRaises(ContractError): s.reserve(self.cost('three',1,'FIX-EP-002'))
    def test_overrun_records_and_holds(self):
        s=self.ledger(); s.reserve(self.cost()); s.settle('one','charged',amount=80,evidence='receipt-1')
        self.assertEqual(s.reserve(self.cost())['amount'],80)
        with self.assertRaises(ContractError): s.reserve(self.cost('two',1,'FIX-EP-002'))
    def test_backup_restore(self):
        self.queue(); self.finish(); backup=Path(self.tmp.name)/'snapshot.db'; self.store.backup(backup)
        restored=Path(self.tmp.name)/'restored.db'; restore(backup,restored)
        copy=Store(restored,clock=self.clock); self.assertEqual(copy.state(self.ep),'SCREENED')
        with self.assertRaises(FileExistsError): self.store.backup(backup)
        with self.assertRaises(FileExistsError): restore(backup,restored)
        with closing(sqlite3.connect(restored)) as db: self.assertEqual(db.execute('SELECT COUNT(*) FROM audit').fetchone()[0],5)
    def test_policy_drift(self):
        policy=load(ROOT/'config/policy.json'); policy['policy_version']='different'
        with self.assertRaises(ContractError): Store(self.path,policy=policy,clock=self.clock)
    def test_new_database_rejects_foreign_schema(self):
        p=Path(self.tmp.name)/'foreign.db'
        with closing(sqlite3.connect(p)) as db:
            with db: db.execute('CREATE TABLE other(id INTEGER)')
        with self.assertRaises(ContractError): Store(p)
        # NTFS denies unlink while any connection retains the file handle.
        p.unlink()
        self.assertFalse(p.exists())
    def test_crash_real_process(self):
        import os, subprocess, sys
        self.queue()
        code="import os,sys; from ei.operational import Store; s=Store(sys.argv[1],clock=lambda:1800000000); assert s.claim(10); os._exit(23)"
        env={**os.environ,'PYTHONPATH':str(ROOT/'src')}
        result=subprocess.run([sys.executable,'-c',code,str(self.path)],env=env,check=False)
        self.assertEqual(result.returncode,23)
        self.t+=10; self.assertIsNone(self.store.claim()); self.t+=2
        self.finish(); self.assertEqual(self.store.state(self.ep),'SCREENED')
    def test_receipt_unique_transaction_rollback(self):
        s=self.ledger(); s.reserve(self.cost('a',30)); s.reserve(self.cost('b',30))
        s.settle('a','charged',amount=20,evidence='same-receipt')
        with self.assertRaises(sqlite3.IntegrityError): s.settle('b','charged',amount=90,evidence='same-receipt')
        self.assertEqual(s.reserve(self.cost('b',30))['status'],'reserved')
        s.reserve(self.cost('c',10,'FIX-EP-002'))
    def test_uncertain_cross_month(self):
        s=self.ledger(); s.reserve(self.cost()); s.settle('one','unknown',evidence='fixture timeout')
        self.t+=40*86400
        with self.assertRaises(ContractError): s.reserve(self.cost('two',41,'FIX-EP-002'))
    def test_pilot_without_simulation_rejected(self):
        policy=load(ROOT/'config/policy.json'); policy.update(mode='pilot',monthly_budget_centavos=100,episode_budget_centavos=70,budget_approval_id='SYNTHETIC-TEST')
        with self.assertRaises(ContractError): Store(Path(self.tmp.name)/'live.db',policy=policy)

    def test_cross_month_charge_remains_committed(self):
        s=self.ledger(); s.register('FIX-EP-003'); s.reserve(self.cost()); self.t+=40*86400
        s.reserve(self.cost('two',40,'FIX-EP-002'))
        s.settle('one','charged',amount=60,evidence='receipt-1')
        s.settle('one','reconciled',evidence='fixture statement')
        with self.assertRaises(ContractError): s.reserve(self.cost('three',1,'FIX-EP-003'))

    def test_exact_settlement_replay(self):
        s=self.ledger(); s.reserve(self.cost())
        for status,kwargs in [('unknown',{'evidence':'timeout'}),('charged',{'amount':40,'evidence':'receipt-1'}),('reconciled',{'evidence':'statement'})]:
            s.settle('one',status,**kwargs); s.settle('one',status,**kwargs)
            with self.assertRaises(ContractError): s.settle('one',status,**{**kwargs,'evidence':'different'})
        with closing(s.connect()) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM audit WHERE entity='one'").fetchone()[0],4)

    def test_claim_filter_preserves_other_jobs(self):
        self.queue(); other='FIX-EP-002'; self.store.register(other)
        job,payload=fixture_job(other,'SCREENED'); self.store.enqueue(job,'SCREENED',payload)
        row=self.store.claim(job_id=job['job_id']); self.assertEqual(row['episode'],other)
        self.assertEqual(self.store.claim()['episode'],self.ep)

    def test_renew_and_expired_fencing(self):
        self.queue(); row=self.store.claim(10); self.t+=8
        deadline=self.store.renew(row['id'],row['token'],10)
        self.assertEqual(deadline,self.t+10); self.t+=3
        self.assertIsNone(self.store.claim())
        self.t+=7
        with self.assertRaises(ContractError): self.store.renew(row['id'],row['token'],10)
        self.assertIsNone(self.store.claim()); self.t+=2
        new=self.store.claim(); self.assertNotEqual(row['token'],new['token'])
        with self.assertRaises(ContractError): self.store.renew(row['id'],row['token'],10)
        self.store.complete_fixture(new['id'],new['token'])

    def test_invalid_backup_not_published(self):
        destination=Path(self.tmp.name)/'invalid.db'
        with closing(sqlite3.connect(':memory:')) as src:
            with self.assertRaises(ContractError): copy_database(src,destination)
        self.assertFalse(destination.exists()); self.assertFalse(list(destination.parent.glob('*.partial')))

    def test_backup_publish_failure_leaves_no_final_file(self):
        destination=Path(self.tmp.name)/'snapshot.db'
        with patch('ei.operational.os.link',side_effect=OSError('publish failed')):
            with self.assertRaises(OSError): self.store.backup(destination)
        self.assertFalse(destination.exists()); self.assertFalse(list(destination.parent.glob('*.partial')))

    def test_backup_abrupt_exit_before_publish(self):
        import os, subprocess, sys
        destination=Path(self.tmp.name)/'snapshot.db'
        code="import os,sys; from ei.operational import Store; import ei.operational as op; s=Store(sys.argv[1]); op.os.link=lambda *args:os._exit(24); s.backup(sys.argv[2])"
        env={**os.environ,'PYTHONPATH':str(ROOT/'src')}
        result=subprocess.run([sys.executable,'-c',code,str(self.path),str(destination)],env=env,check=False)
        self.assertEqual(result.returncode,24); self.assertFalse(destination.exists())
        self.store.backup(destination); self.assertTrue(destination.is_file())

    def test_simulation_flag_strict(self):
        with self.assertRaises(ContractError): Store(Path(self.tmp.name)/'invalid.db',simulation=1)

    def test_restore_rejects_foreign_version_one(self):
        source=Path(self.tmp.name)/'foreign-v1.db'; dest=Path(self.tmp.name)/'restored.db'
        with closing(sqlite3.connect(source)) as db:
            db.execute('CREATE TABLE unrelated (id INTEGER)'); db.execute('PRAGMA user_version=1'); db.commit()
        with self.assertRaises(ContractError): restore(source,dest)
        self.assertFalse(dest.exists())

    def test_snapshot_invalid_metadata_rejected(self):
        dest=Path(self.tmp.name)/'invalid-meta.db'
        with closing(self.store.connect()) as db:
            db.execute("UPDATE metadata SET value='bad' WHERE key='budget_hold'")
        with self.assertRaises(ContractError): self.store.backup(dest)
        self.assertFalse(dest.exists())

    def test_backup_restore_reject_orphan_sidecars(self):
        backup=Path(self.tmp.name)/'valid.db'; self.store.backup(backup)
        for suffix in ('-wal','-shm','-journal'):
            dest=Path(self.tmp.name)/('target'+suffix[1:]+'.db')
            sidecar=Path(str(dest)+suffix); sidecar.write_bytes(b'orphan')
            with self.assertRaises(FileExistsError): self.store.backup(dest)
            with self.assertRaises(FileExistsError): restore(backup,dest)
            self.assertFalse(dest.exists()); self.assertEqual(sidecar.read_bytes(),b'orphan')
