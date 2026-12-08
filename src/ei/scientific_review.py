"""EI-03.2: corroboration records, review intake and constrained narrative handoff.

An automated self-check cannot establish truth or authenticate reviewers. The
only executable handoff is a draft outline made from frozen local blocks.
"""
import argparse
from math import isclose
from pathlib import Path
from .contracts import ROOT, check, load
from .knowledge import build as build_knowledge, evaluate, fields, text
from .panel import fingerprint, write_new
from .qa import validate_report

DATA = ROOT/'research/knowledge/review01.json'
GATE = 'QG-KNOWLEDGE-HANDOFF-CHECK'
PUBLISHERS = {
    'UA-PHY-01': ('University of Alabama','https://pages.physics.ua.edu/staff/fabi/ph101/classnotes/10Fluid101.pdf'),
    'DOE-HEAD-01': ('U.S. Department of Energy','https://engineeringlibrary.org/reference/head-loss-fluid-flow-doe-handbook'),
    'NASA-TOR-01': ('NASA Glenn Research Center','https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/torque-moment/'),
    'STATICS-01': ('Engineering Statics','https://engineeringstatics.org/moment-of-force.html'),
    'NAVY-FLUID-01': ('U.S. Navy','https://engineeringlibrary.org/reference/hydraulics-forces-in-liquids-navy'),
}
# Fixed pilot scope; an editorial revision must update these links explicitly.
EXPECTED_LINKS = {
    'CLM-HYD-01': {'UA-PHY-01'}, 'CLM-HYD-02': {'DOE-HEAD-01'},
    'CLM-TOR-01': {'NASA-TOR-01','STATICS-01'}, 'CLM-TOR-02': {'NASA-TOR-01','STATICS-01'},
    'CLM-JAC-01': {'NAVY-FLUID-01'}, 'CLM-JAC-02': {'NAVY-FLUID-01'},
}
CRITERIA = ('source_support','conditions_and_scope','units_and_examples','safety_and_no_overclaim')


def adversarial_checks():
    """Independent algebraic controls, not real measurements or prose validation."""
    hydro=lambda h: evaluate('hydrostatic',{'rho_kg_m3':1000,'g_m_s2':9.81,'h_m':h})['p_pa']
    torque=lambda r,a: evaluate('torque',{'r_m':r,'force_n':20,'angle_deg':a})['torque_nm']
    jack=lambda a,b: evaluate('hydraulic',{'area1_m2':a,'area2_m2':b,'force1_n':100,'travel1_m':.1})
    # Darcy-Weisbach comparison at fixed velocity and friction factor. This is
    # not a solver for discharge or an additional allowed narrative model.
    loss=lambda length: .02*(length/.02)*1**2/(2*9.81)
    j=jack(.0001,.01); eq=jack(.01,.01); rev=jack(.01,.0001)
    rows=[
        ('HYD-ABSOLUTE','hydrostatic','zero gauge does not mean zero absolute pressure',101325+hydro(0),101325),
        ('HYD-VERTICAL','hydrostatic','one metre of head difference',hydro(3)-hydro(2),9810),
        ('HYD-FLOW-LOSS','hydrostatic','same head does not fix flow; fixed-velocity pipe loss doubles with length',loss(20)/loss(10),2),
        ('TOR-RADIAL-OPPOSITE','torque','opposite radial direction still has zero torque',torque(.8,180),0),
        ('TOR-DIRECTION','torque','short perpendicular arm can exceed long radial arm',torque(.1,90)-torque(.8,0),2),
        ('TOR-ANGLE','torque','thirty-degree angle halves perpendicular moment',torque(.8,30),8),
        ('JAC-VOLUME','hydraulic','volume balance at unequal areas',.0001*.1-.01*j['travel2_m'],0),
        ('JAC-ENERGY','hydraulic','force gain is not energy gain in simplified model',j['work2_j']/j['work1_j'],1),
        ('JAC-EQUAL','hydraulic','equal areas do not amplify force',eq['force2_n'],100),
        ('JAC-REVERSE','hydraulic','smaller output area reduces force',rev['force2_n'],1),
        ('JAC-HEIGHT','hydraulic','absolute pressures at different heights are not equal in static water',hydro(1),9810),
    ]
    results=[]
    for key,model,description,actual,expected in rows:
        check(isclose(actual,expected,rel_tol=1e-9,abs_tol=1e-10),'adversarial control failed: '+key)
        results.append({'id':key,'model_id':model,'description':description,'actual':actual,'expected':expected,'status':'pass','origin':'analytical_control'})
    return results


def build(as_of, *, data=DATA):
    knowledge=build_knowledge(as_of)
    raw=load(data); fields(raw,{'schema_version','as_of','sources','assessments'})
    check(type(raw['schema_version']) is int and raw['schema_version']==1 and raw['as_of']==as_of,'corroboration version/date mismatch')
    check(isinstance(raw['sources'],list) and isinstance(raw['assessments'],list),'corroboration lists required')
    sources={}
    for s in raw['sources']:
        fields(s,{'source_id','publisher','title','url','locator','provenance_note','accessed_on'})
        check(all(text(x) for x in s.values()),'empty source field')
        sid=s['source_id']
        check(sid not in sources and PUBLISHERS.get(sid)==(s['publisher'],s['url']) and s['accessed_on']==as_of,'source not in curated catalog or duplicate')
        sources[sid]=s
    check(set(sources)==set(PUBLISHERS),'source catalog incomplete')
    claims={e['claim']['claim_id']:e for d in knowledge['artifact']['dossiers'] for e in d['pack']['claims']}
    assessments={}; used=set()
    for a in raw['assessments']:
        fields(a,{'claim_id','entry_sha256','additional_source_ids','assessment','rationale','draft_wording','mandatory_limit'})
        cid=a['claim_id']
        check(text(cid) and cid in claims and cid not in assessments,'unknown or duplicate claim')
        check(a['entry_sha256']==fingerprint(claims[cid]),'claim changed since corroboration')
        check(a['assessment']=='corroborated_with_limits_by_implementer','independent approval cannot be imported as corroboration')
        ids=a['additional_source_ids']
        check(isinstance(ids,list) and ids and all(text(x) for x in ids) and len(set(ids))==len(ids) and set(ids)<=set(sources) and set(ids)==EXPECTED_LINKS.get(cid),'missing, foreign or invalid additional sources')
        check(all(text(a[k]) for k in ('rationale','draft_wording','mandatory_limit')),'missing support/wording/limit')
        used.update(ids); assessments[cid]=a
    check(set(assessments)==set(claims) and used==set(sources),'incomplete claim or source coverage')
    # Source matching is an author assertion, not an automated entailment result.
    packs=[]
    for d in knowledge['artifact']['dossiers']:
        p=d['pack']; blocks=[{'id':'question','kind':'question','text':p['question']}]
        for e in p['claims']:
            c=e['claim']; a=assessments[c['claim_id']]
            blocks.append({'id':c['claim_id'],'kind':'claim','text':a['draft_wording'],
                           'claim_sha256':a['entry_sha256'],'claim_status':'pending',
                           'conditions':c['conditions'],'mandatory_limit':a['mandatory_limit'],
                           'source_ids':c['source_ids']+a['additional_source_ids']})
        computed={x['case_id']:x['computed'] for x in d['computed_cases']}
        for case in p['cases']:
            # Exact structured values only, no generated numerical assertion.
            blocks.append({'id':case['case_id'],'kind':'illustrative_case','model_id':case['model_id'],
                           'inputs':case['inputs'],'outputs':computed[case['case_id']],
                           'claim_ids':[e['claim']['claim_id'] for e in p['claims'] if e['model_id']==case['model_id']],
                           'label':'Exemplo matemático idealizado; não é uma medição nem especificação de equipamento.'})
        blocks.append({'id':'limits','kind':'limits','limits':p['limitations'],'misconceptions':p['misconceptions'],
                       'mandatory_limits':[assessments[e['claim']['claim_id']]['mandatory_limit'] for e in p['claims']]})
        handoff={'schema_version':1,'candidate_id':p['candidate_id'],'candidate_sha256':p['candidate_sha256'],
                 'knowledge_pack_sha256':d['pack_sha256'],'blocks':blocks,'visual_hypothesis':p['visual_hypothesis'],
                 'mode':'reference_only_draft_outline','scientific_approval':False,'production_authorized':False}
        packs.append(dict(handoff,handoff_sha256=fingerprint(handoff)))
    a={'schema_version':1,'as_of':as_of,'knowledge_sha256':knowledge['artifact_sha256'],
       'source_catalog':knowledge['artifact']['source_catalog']+raw['sources'],
       'assessments':[dict(a,original_entry=claims[a['claim_id']]) for a in raw['assessments']],'handoffs':packs,'adversarial_controls':adversarial_checks(),
       'summary':{'packs':len(packs),'claims_with_additional_support':len(claims),'additional_sources':len(sources),
                  'independently_verified_claims':0,'scientifically_approved':0},
       'qg02':'blocked','production_authorized':False,'publication_authorized':False}
    sha=fingerprint(a)
    qa={'schema_version':1,'gate_id':GATE,'artifact_sha256':sha,'review_kind':'automated_self_check',
        'criteria':[{'id':k,'result':'pass','evidence':'computed by offline corroboration and handoff validator'} for k in ('claim_binding','additional_source_coverage','analytical_controls','restricted_handoff','no_approval')],
        'status':'pass','release_authorized':False}
    return {'artifact':a,'artifact_sha256':sha,'qa':validate_report(qa,expected_sha256=sha)}


def verify(report, as_of, **kwargs):
    check(fingerprint(report)==fingerprint(build(as_of,**kwargs)),'scientific handoff differs from reproducible inputs')
    return report


def compile_outline(report, as_of, plan):
    """The planner chooses IDs only. No free-form narrative or external effects."""
    verify(report,as_of)
    fields(plan,{'candidate_id','handoff_sha256','block_ids'})
    matches=[p for p in report['artifact']['handoffs'] if p['candidate_id']==plan['candidate_id']]
    check(len(matches)==1,'unknown candidate')
    p=matches[0]; check(plan['handoff_sha256']==p['handoff_sha256'],'stale handoff')
    ids=plan['block_ids']; check(isinstance(ids,list) and all(text(x) for x in ids) and len(ids)==len(set(ids)),'invalid block references')
    by_id={b['id']:b for b in p['blocks']}; check(set(ids)<=set(by_id),'foreign or unknown block')
    claims={b['id'] for b in p['blocks'] if b['kind']=='claim'}
    check(len(ids)==len(claims)+3 and ids[0]=='question' and ids[-1]=='limits' and set(ids[1:-2])==claims and by_id[ids[-2]]['kind']=='illustrative_case','outline must preserve all claims, one local example and limits')
    return {'candidate_id':p['candidate_id'],'handoff_sha256':p['handoff_sha256'],'blocks':[by_id[i] for i in ids],
            'mode':'draft_outline_not_script','scientific_approval':False,'production_authorized':False,'publication_authorized':False}


def review_packet(report,as_of):
    verify(report,as_of)
    return {'schema_version':1,'artifact_sha256':report['artifact_sha256'],'purpose':'claim_by_claim_specialist_review',
            'claims':[{'claim_id':a['claim_id'],'entry_sha256':a['entry_sha256'],'required_criteria':list(CRITERIA),
                       'additional_source_ids':a['additional_source_ids'],'original_entry':a['original_entry'],
                       'rationale':a['rationale'],'draft_wording':a['draft_wording'],
                       'mandatory_limit':a['mandatory_limit'],'assessment':a['assessment']} for a in report['artifact']['assessments']],
            'source_catalog':report['artifact']['source_catalog'],
            'handoffs':report['artifact']['handoffs'],'review_authentication':'external_required'}


def record_review(report,as_of,submission):
    """Check a declared review for completeness; never self-certify independence."""
    packet=review_packet(report,as_of)
    fields(submission,{'schema_version','artifact_sha256','reviewer_ref','conflict_declaration','judgments'})
    check(type(submission['schema_version']) is int and submission['schema_version']==1 and submission['artifact_sha256']==packet['artifact_sha256'],'review version or artifact changed')
    check(text(submission['reviewer_ref']) and len(submission['reviewer_ref'])<=128,'reviewer reference required')
    check(submission['conflict_declaration'] in ('none_declared','conflict_declared','unknown'),'conflict declaration required')
    check(isinstance(submission['judgments'],list),'judgments list required')
    expected={r['claim_id']:r['entry_sha256'] for r in packet['claims']}; seen=set(); counts={'supported':0,'revise':0,'reject':0,'uncertain':0}
    for j in submission['judgments']:
        fields(j,{'claim_id','entry_sha256','verdict','criteria','evidence_note'})
        cid=j['claim_id']; check(text(cid) and cid in expected and cid not in seen and j['entry_sha256']==expected[cid],'unknown, duplicate or stale judgment')
        fields(j['criteria'],CRITERIA)
        check(all(v in ('pass','fail','uncertain') for v in j['criteria'].values()),'invalid review criterion')
        check(text(j['verdict']) and j['verdict'] in counts and text(j['evidence_note']),'review verdict and evidence required')
        check(j['verdict']!='supported' or all(v=='pass' for v in j['criteria'].values()),'supported requires all criteria pass')
        seen.add(cid); counts[j['verdict']]+=1
    check(seen==set(expected),'incomplete specialist review')
    return {'artifact_sha256':packet['artifact_sha256'],'submission_sha256':fingerprint(submission),
            'declared_counts':counts,'review_authentication':'unverified','independence_verified':False,
            'qg02':'blocked','production_authorized':False,'publication_authorized':False}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--as-of',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--review-packet',type=Path)
    a=p.parse_args();r=build(a.as_of);write_new(a.report,r)
    if a.review_packet:write_new(a.review_packet,review_packet(r,a.as_of))
    print(r['artifact']['summary']);print(r['artifact_sha256'])


if __name__=='__main__': main()
