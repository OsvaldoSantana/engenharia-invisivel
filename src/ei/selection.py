"""EI-02.5a: deterministic research triage; never authorizes production."""
import argparse
from collections import Counter
from copy import deepcopy
from pathlib import Path
from .contracts import ROOT, check, load, repository_text_bytes
from .market import build_report
from .dedup import benchmark, load_pairs, screen
from .panel import fingerprint, write_new
from .radar import WEIGHTS, digest
from .qa import validate_report

ASSESSMENTS = ROOT/'research/radar/assessments01.json'
PAIRS = ROOT/'research/radar/dedup_pairs.tsv'
GATE = 'QG-RADAR-RESEARCH-TRIAGE'
RUBRIC = {
    'version': 'EI-RESEARCH-1', 'weights': dict(WEIGHTS),
    'origin': 'implementer_hypothesis', 'review_independent': False,
    'ratings': {
        'relevance': {'1':'niche object', '2':'specialized but recognizable', '3':'familiar object or experience', '4':'common personal experience'},
        'visual': {'1':'no feasible concept yet', '2':'abstract or complex simulation', '3':'multi-step diagram or cutaway', '4':'simple visible comparison or motion'},
        'surprise': {'1':'straightforward answer', '2':'useful mechanism', '3':'unexpected explanation', '4':'counterintuitive everyday observation'},
    },
    'source_lead_score': 1, 'cost_proxy': 'visual_complexity_only_not_currency',
    'unknown_dimensions': ['demand','reuse'], 'purpose': 'research_queue_only',
    'tie_break': ['higher_known_weighted_points','lower_visual_complexity','candidate_id'],
    'production_authorized': False,
}
RATING_FIELDS = frozenset(RUBRIC['ratings'])
RISK = {'low':0,'medium':1,'high':2}


def validate_assessments(raw, candidates):
    check(isinstance(raw,dict) and set(raw)=={'rubric_version','origin','records'},'invalid assessment file')
    check(raw['rubric_version']==RUBRIC['version'] and raw['origin']==RUBRIC['origin'],'unsupported assessment provenance')
    check(isinstance(raw['records'],list),'records must be list')
    by_id={c['candidate_id']:c for c in candidates}
    check(len(by_id)==len(candidates),'duplicate candidate ids')
    out={}
    for a in raw['records']:
        check(isinstance(a,dict) and set(a)=={'candidate_id','candidate_sha256','ratings','rationales','visual_complexity','visual_note'},'invalid assessment fields')
        cid=a['candidate_id']
        check(isinstance(cid,str) and cid in by_id and cid not in out,'unknown or duplicate assessment')
        check(a['candidate_sha256']==fingerprint(by_id[cid]),'stale assessment')
        check(isinstance(a['ratings'],dict) and set(a['ratings'])==RATING_FIELDS and all(type(v) is int and 1<=v<=4 for v in a['ratings'].values()),'invalid hypothesis ratings')
        check(isinstance(a['rationales'],dict) and set(a['rationales'])==RATING_FIELDS and all(isinstance(v,str) and 8<=len(v.strip())<=300 for v in a['rationales'].values()),'missing rationale')
        check(isinstance(a['visual_complexity'],str) and a['visual_complexity'] in RISK and isinstance(a['visual_note'],str) and 8<=len(a['visual_note'].strip())<=300,'invalid visual complexity note')
        out[cid]=a
    check(set(out)==set(by_id),'assessment coverage incomplete')
    return out


def order_key(record):
    return (-record['known_weighted_quarters'],RISK[record['visual_complexity']],record['candidate_id'])


def select(as_of, *, assessments=ASSESSMENTS, pairs=PAIRS, data=None):
    """Recompute upstream market/screen. Never accept an externally asserted score or approval."""
    market=build_report(as_of=as_of) if data is None else build_report(data,as_of=as_of)
    candidates=market['candidates']
    assessments,pairs=Path(assessments),Path(pairs)
    raw=load(assessments)
    annotations=validate_assessments(raw,candidates)
    pair_bytes=repository_text_bytes(pairs)
    dedup=screen(candidates,benchmark(load_pairs(pair_bytes,candidates)))
    dispositions=dedup['screen']['candidate_dispositions']
    check(dedup['qa']['status']=='pass' and set(dispositions)==set(annotations),'upstream screening blocked')
    inputs={'market_sha256':fingerprint(market),'screen_sha256':dedup['screen_sha256'],
            'assessment_sha256':digest(repository_text_bytes(assessments)),'pairs_sha256':digest(pair_bytes),'rubric_sha256':fingerprint(RUBRIC)}
    records=[]
    for c in candidates:
        cid=c['candidate_id']; a=annotations[cid]
        check(c['demand_status']=='not_measured' and c['source_status']=='lead_requires_claim_review' and c['claim_ids']==[],'unsupported evidence state')
        check(c['scores']=={k:(1 if k=='sources' else None) for k in WEIGHTS},'unexpected source scores')
        ratings={**a['ratings'],'sources':RUBRIC['source_lead_score'],'demand':None,'reuse':None}
        check(set(ratings)==set(WEIGHTS),'rubric weights mismatch')
        known=sum(WEIGHTS[k]*v for k,v in ratings.items() if v is not None)
        unknown=sum(WEIGHTS[k]*4 for k,v in ratings.items() if v is None)
        hold=dispositions[cid]=='review_required'
        check(hold or dispositions[cid]=='not_flagged_unreviewed','unknown originality disposition')
        reasons=['demand_not_measured','scientific_claims_unverified','asset_reuse_unverified','cost_unmeasured','independent_originality_pending']
        if hold: reasons.append('pair_review_required')
        record={'candidate_id':cid,'candidate_sha256':a['candidate_sha256'],'family':c['family'],'question':c['question'],
                'ratings':ratings,'rationales':{**a['rationales'],'sources':f"Lead only: {c['source_url']} section {c['section']}"},
                'known_weighted_quarters':known,'unknown_weight_quarters':unknown,
                'conditional_score_interval':[known/4,(known+unknown)/4],
                'editorial_score':None,'demand_score':None,'reuse_score':None,
                'visual_complexity':a['visual_complexity'],'visual_note':a['visual_note'],
                'estimated_cost_centavos':None,'cost_basis':'unmeasured',
                'originality_disposition':dispositions[cid],
                'queue':'originality_review' if hold else 'research',
                'blocking_reasons':reasons,'approved':False,'production_authorized':False}
        records.append(record)
    queues={k:sorted([r for r in records if r['queue']==k],key=order_key) for k in ('research','originality_review')}
    for queue, rows in queues.items():
        for i,r in enumerate(rows,1):
            r['queue_position']=i
            r['decision_id']='SEL-'+fingerprint({'input_hashes':inputs,'record':r})[:24]
    artifact={'schema_version':1,'as_of':as_of,'mode':'research_triage_only','rubric':deepcopy(RUBRIC),'inputs':inputs,'queues':queues,
              'summary':{'candidates':len(candidates),'research_queue':len(queues['research']),
                         'originality_review_queue':len(queues['originality_review']),'visual_complexity':dict(sorted(Counter(r['visual_complexity'] for r in records).items())),
                         'demand_measured':0,'cost_measured':0,'claims_verified':0,'approved':0},
              'publication_authorized':False,'production_authorized':False,'ranking_for_production_allowed':False,
              'limitations':['Manual hypothesis ratings by implementer, not calibrated demand or quality.', 'Conditional bounds hold known provisional ratings fixed; they are not confidence intervals or approval scores.', 'Visual complexity is a research effort proxy; no assets or actual prices validated.', 'Research positions are only within each queue; originality flags are not confirmed duplicates.']}
    sha=fingerprint(artifact)
    flags={'candidate_coverage':len(records)==len(candidates) and set(r['candidate_id'] for r in records)==set(annotations),
           'unknowns_preserved':all(r['editorial_score'] is None and r['demand_score'] is None and r['reuse_score'] is None and r['estimated_cost_centavos'] is None for r in records),
           'originality_holds':all(r['queue']==('originality_review' if dispositions[r['candidate_id']]=='review_required' else 'research') for r in records),
           'queue_order':all(rows==sorted(rows,key=order_key) and [r['queue_position'] for r in rows]==list(range(1,len(rows)+1)) for rows in queues.values()),
           'no_automatic_approval':not artifact['production_authorized'] and not artifact['publication_authorized'] and not artifact['ranking_for_production_allowed'] and all(not r['approved'] and not r['production_authorized'] for r in records)}
    qa={'schema_version':1,'gate_id':GATE,'artifact_sha256':sha,'review_kind':'automated_self_check',
        'criteria':[{'id':k,'result':'pass' if v else 'fail','evidence':'computed from recomputed offline research intake'} for k,v in flags.items()],
        'status':'pass' if all(flags.values()) else 'blocked','release_authorized':False}
    return {'artifact':artifact,'artifact_sha256':sha,'qa':validate_report(qa,expected_sha256=sha)}


def verify(report, as_of, **kwargs):
    check(fingerprint(report)==fingerprint(select(as_of,**kwargs)),'selection differs from reproducible inputs')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--as-of',required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();r=select(a.as_of);write_new(a.report,r)
    print(r['artifact']['summary']);print(r['artifact_sha256'])


if __name__=='__main__': main()
