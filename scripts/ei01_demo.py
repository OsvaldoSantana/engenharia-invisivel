"""Run/resume a synthetic vertical slice; no real production or external calls."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from ei.operational import Store, fixture_job
from ei.policy import EPISODE

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',required=True)
    parser.add_argument('--backup')
    args=parser.parse_args()
    store=Store(args.db)
    episode='FIX-EP-001'
    store.register(episode)
    for target in EPISODE[EPISODE.index(store.state(episode))+1:]:
        job,payload=fixture_job(episode,target)
        store.enqueue(job,target,payload)
        lease=store.claim(job_id=job['job_id'])
        if lease is None or lease['id']!=job['job_id']:
            raise SystemExit('No matching ready job; inspect lease/backoff or use a dedicated demo DB.')
        print(store.complete_fixture(lease['id'],lease['token']))
    print('Fixture state:',store.state(episode),'(NOT production QA)')
    if args.backup: store.backup(args.backup)
