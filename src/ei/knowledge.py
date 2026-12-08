"""EI-03.1: offline source-matched draft packs and deterministic physics checks."""
import argparse
from math import isfinite, isclose, radians, sin
from pathlib import Path
from urllib.parse import urlparse
from .contracts import ROOT, check, load, validate
from .panel import fingerprint, write_new
from .qa import validate_report
from .selection import select

DATA = ROOT/'research/knowledge/pilot01.json'
GATE = 'QG-KNOWLEDGE-PACK-CHECK'
# Names encode SI units; no eval, no model-supplied executable expression.
MODELS = {
    'hydrostatic': ({'rho_kg_m3','g_m_s2','h_m'}, {'p = rho*g*h'}),
    'torque': ({'r_m','force_n','angle_deg'}, {'tau = r*F*sin(theta)'}),
    'hydraulic': ({'area1_m2','area2_m2','force1_n','travel1_m'}, {'F2 = F1*A2/A1','A1*d1 = A2*d2; F1*d1 = F2*d2'}),
}


def fields(record, expected):
    check(isinstance(record,dict) and set(record)==set(expected),'unexpected knowledge fields')


def text(value):
    return isinstance(value,str) and bool(value.strip())


def numbers(record):
    check(isinstance(record,dict) and all(type(v) in (int,float) and isfinite(v) and v>=0 for v in record.values()),'invalid SI value')


def evaluate(model, inputs):
    check(isinstance(model,str) and model in MODELS,'model not allowlisted')
    fields(inputs,MODELS[model][0]); numbers(inputs)
    if model=='hydrostatic':
        check(inputs['rho_kg_m3']>0 and inputs['g_m_s2']>0,'nonpositive density or gravity')
        result={'p_pa':inputs['rho_kg_m3']*inputs['g_m_s2']*inputs['h_m']}
    elif model=='torque':
        a=inputs['angle_deg']; check(a<=180,'angle outside magnitude convention')
        result={'torque_nm':inputs['r_m']*inputs['force_n']*sin(radians(a)) if a not in (0,180) else 0.0}
    else:
        a,b,f,d=(inputs[k] for k in ('area1_m2','area2_m2','force1_n','travel1_m'))
        check(a>0 and b>0,'nonpositive piston area')
        out=f*b/a; travel=d*a/b
        result={'force2_n':out,'travel2_m':travel,'work1_j':f*d,'work2_j':out*travel}
        check(isclose(result['work1_j'],result['work2_j'],rel_tol=1e-9,abs_tol=1e-12),'energy invariant failed')
    numbers(result)
    return result


def build(as_of, *, data=DATA):
    raw=load(data); fields(raw,{'schema_version','as_of','sources','packs'})
    check(type(raw['schema_version']) is int and raw['schema_version']==1 and raw['as_of']==as_of,'dossier version/date mismatch')
    rows=select(as_of)['artifact']['queues']['research'][:3]
    check(len(rows)==3,'three research candidates required')
    selected={r['candidate_id']:r for r in rows}
    check(isinstance(raw['sources'],list) and isinstance(raw['packs'],list),'dossier lists required')
    sources={}
    for s in raw['sources']:
        fields(s,{'source_id','title','publisher','url','locator','accessed_on','use','review'})
        check(all(text(v) for v in s.values()),'empty source metadata')
        u=urlparse(s['url'])
        check(s['source_id'] not in sources and u.scheme=='https' and u.netloc=='openstax.org' and u.path.startswith('/books/'),'unknown or duplicate source')
        check(s['accessed_on']==as_of and s['use']=='reference_only' and s['review']=='consulted_by_implementer','source scope mismatch')
        sources[s['source_id']]=s
    check(len(sources)==5,'pilot source coverage')
    seen=set(); claims=set(); cases=set(); used=set(); outputs=[]
    for p in raw['packs']:
        fields(p,{'candidate_id','candidate_sha256','selection_decision_id','question','claims','cases','limitations','misconceptions','visual_hypothesis','scientific_approval','production_authorized'})
        cid=p['candidate_id']; check(cid in selected and cid not in seen,'unexpected or duplicate candidate'); seen.add(cid)
        r=selected[cid]
        check(all(p[k]==r[k] for k in ('candidate_sha256','question')) and p['selection_decision_id']==r['decision_id'],'stale selection')
        check(p['scientific_approval'] is False and p['production_authorized'] is False,'draft only')
        for k in ('limitations','misconceptions'):
            check(isinstance(p[k],list) and len(p[k])>=2 and all(text(x) for x in p[k]),'missing scientific limitations')
        check(text(p['visual_hypothesis']),'missing visual hypothesis')
        check(isinstance(p['claims'],list) and len(p['claims'])>=2,'claim coverage incomplete')
        models=set()
        for entry in p['claims']:
            fields(entry,{'claim','model_id','review_stage'})
            c=validate('claim',entry['claim']); mid=entry['model_id']
            check(c['claim_id'] not in claims and c['verification_status']=='pending' and entry['review_stage']=='source_matched_by_implementer','claim identity or review status invalid'); claims.add(c['claim_id'])
            check(set(c['source_ids'])<=set(sources),'unknown scientific source'); used.update(c['source_ids'])
            check(all(text(x) for x in c['conditions']),'empty physical assumption')
            if mid is None: check(c['formula'] is None and c['model_type']=='descriptive','descriptive claim has formula')
            else:
                check(isinstance(mid,str) and mid in MODELS and c['formula'] in MODELS[mid][1] and c['model_type']=='analytical','unsupported analytical formula'); models.add(mid)
        check(models and isinstance(p['cases'],list) and len(p['cases'])>=3,'missing analytical cases')
        covered=set(); results=[]
        for case in p['cases']:
            fields(case,{'case_id','model_id','inputs','expected'}); mid=case['model_id']
            check(text(case['case_id']) and case['case_id'] not in cases and isinstance(mid,str) and mid in models,'invalid model/case link'); cases.add(case['case_id']); covered.add(mid)
            result=evaluate(mid,case['inputs']); numbers(case['expected']); fields(case['expected'],result)
            check(all(isclose(result[k],v,rel_tol=1e-9,abs_tol=1e-10) for k,v in case['expected'].items()),'numerical example mismatch')
            results.append({'case_id':case['case_id'],'computed':result})
        check(covered==models,'uncovered analytical model')
        outputs.append({'pack':p,'computed_cases':results,'pack_sha256':fingerprint(p)})
    check(seen==set(selected) and used==set(sources),'incomplete dossier coverage')
    artifact={'schema_version':1,'mode':'research_draft_only','as_of':as_of,'source_catalog':raw['sources'],'dossiers':outputs,
              'summary':{'packs':len(seen),'claims':len(claims),'cases':len(cases),'sources':len(sources),'independently_verified_claims':0,'scientifically_approved':0},
              'independent_review_pending':True,'production_authorized':False,'publication_authorized':False,
              'limitations':['Source matching and counterexamples are implementer-authored, not independently verified.','Checks verify structure, model allowlist and numerical arithmetic, not truth of arbitrary natural language.','No real installation, vehicle lifting, flow or audience test.']}
    sha=fingerprint(artifact)
    qa={'schema_version':1,'gate_id':GATE,'artifact_sha256':sha,'review_kind':'automated_self_check','criteria':[{'id':k,'result':'pass','evidence':'computed by offline dossier validator'} for k in ('selection_binding','source_links','model_cases','limits_recorded','no_approval')],'status':'pass','release_authorized':False}
    return {'artifact':artifact,'artifact_sha256':sha,'qa':validate_report(qa,expected_sha256=sha)}


def verify(report, as_of, **kwargs):
    check(fingerprint(report)==fingerprint(build(as_of,**kwargs)),'knowledge report differs from reproducible inputs')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--as-of',required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();r=build(a.as_of);write_new(a.report,r);print(r['artifact']['summary']);print(r['artifact_sha256'])


if __name__=='__main__': main()
