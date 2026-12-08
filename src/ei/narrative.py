"""EI-04.1: deterministic competitive narrative drafts; not release or AI inference.

Three authored hook treatments per pilot topic, identical source-bound claim text,
case and conclusion. No free-text provider response is accepted by the compiler.
"""
import argparse
from decimal import Decimal
from pathlib import Path
import random
import re
from .contracts import ROOT, check, load, validate
from .knowledge import fields, text
from .panel import fingerprint, write_new
from .qa import validate_report
from .scientific_review import build as science_build, compile_outline

DATA = ROOT/'research/narrative/baseline01.json'
GATE = 'QG-NARRATIVE-DRAFT-CHECK'
VERSION = 'EI-NARRATIVE-BASELINE-1'
STRATEGIES = {
    'curiosity': ('claim1','claim2','case'),
    'contrast': ('claim2','claim1','case'),
    'demonstration': ('case','claim1','claim2'),
}
ANGLES = {'curiosity':'selected', 'contrast':'selected', 'demonstration':'selected',
          'consequence':'reserved', 'comparison':'reserved', 'utility':'reserved'}
ROLES = {'claim1':'context','claim2':'discovery','case':'demonstration'}
PILOT_CASES = {'RAD-dd5f62a8e8c78e54986b':'HYD-HIGH', 'RAD-ba3c34d10c4ecf284e57':'TOR-FAR',
               'RAD-6482f38530cdac5a79da':'JAC-GAIN'}
RUBRIC = ('hook_interest','promise_payoff','clarity','progression','visual_potential')

# Exact Portuguese readings for the deliberately small frozen pilot case domain.
# Unknown numbers fail closed rather than silently rounding or guessing a phrase.
SPOKEN = {Decimal('0.5'):'meio', Decimal('1'):'um', Decimal('3'):'três',
          Decimal('9.81'):'nove vírgula oitenta e um', Decimal('10'):'dez',
          Decimal('16'):'dezesseis', Decimal('20'):'vinte', Decimal('29.43'):'vinte e nove vírgula quarenta e três',
          Decimal('80'):'oitenta', Decimal('100'):'cem', Decimal('1000'):'mil',
          Decimal('10000'):'dez mil'}


def speak(value):
    # Callers obtain values from rebuilt scientific cases, not user inputs.
    v=Decimal(str(value)); check(v in SPOKEN,'unimplemented spoken number')
    return SPOKEN[v]


def case_text(case):
    """Verbalization of exact SI case fields, with explicit scope before result."""
    i,o=case['inputs'],case['outputs']; model=case['model_id']
    dec=lambda key: Decimal(str(i[key]))
    if model=='hydrostatic':
        return (f"No exemplo de água parada ligada a uma caixa aberta, com densidade de {speak(i['rho_kg_m3'])} quilogramas por metro cúbico "
                f"e gravidade de {speak(i['g_m_s2'])} metros por segundo ao quadrado, "
                f"{speak(i['h_m'])} metros de desnível correspondem a {speak(Decimal(str(o['p_pa']))/1000)} quilopascais acima da pressão atmosférica.")
    if model=='torque':
        check(i['angle_deg']==90,'only perpendicular pilot case is verbalized')
        return (f"Na porta idealizada, uma força perpendicular de {speak(i['force_n'])} newtons aplicada a "
                f"{speak(dec('r_m')*100)} centímetros do eixo produz um torque calculado de {speak(o['torque_nm'])} newton-metros.")
    check(model=='hydraulic','unknown case model')
    return (f"Em pistões ideais à mesma altura, fluido incompressível, forças constantes, sem perdas, vazamentos ou variação relevante de altura ou energia armazenada, "
            f"a área de entrada é de {speak(dec('area1_m2')*10000)} centímetro quadrado e a de saída de {speak(dec('area2_m2')*10000)}. "
            f"Com {speak(i['force1_n'])} newtons e {speak(dec('travel1_m')*100)} centímetros de avanço na entrada, "
            f"a saída exerce {speak(o['force2_n'])} newtons e avança {speak(Decimal(str(o['travel2_m']))*1000)} milímetro. "
            f"O trabalho ideal calculado é de {speak(o['work1_j'])} joules na entrada e {speak(o['work2_j'])} na saída.")


def words(s):
    return len(re.findall(r"[^\W\d_]+(?:[-'’][^\W\d_]+)*|\d+(?:[.,]\d+)?",s,flags=re.UNICODE))


def duration(s):
    n=words(s)
    return {'word_count':n,'assumed_wpm':145,'nominal_seconds':round(60*n/145,2),
            'range_seconds_at_170_to_130_wpm':[round(60*n/170,2),round(60*n/130,2)],
            'actual_audio_seconds':None,'status':'estimate_only_no_tts',
            'within_window_at_all_assumed_rates':45<=60*n/170 and 60*n/130<=90}


def _catalog(science,as_of,data):
    raw=load(data); fields(raw,{'schema_version','as_of','scope','topics'})
    check(type(raw['schema_version']) is int and raw['schema_version']==1 and raw['as_of']==as_of and raw['scope']=='implementer_authored_pilot_draft_only','invalid authored catalog')
    packs={p['candidate_id']:p for p in science['artifact']['handoffs']}
    check(isinstance(raw['topics'],list),'topics must be a list'); out={}
    for t in raw['topics']:
        fields(t,{'candidate_id','handoff_sha256','case_id','hooks','resolution'})
        cid=t['candidate_id']; check(text(cid) and cid in packs and cid not in out,'unknown or duplicate authored topic')
        check(t['handoff_sha256']==packs[cid]['handoff_sha256'],'authored wording bound to stale handoff')
        check(PILOT_CASES.get(cid)==t['case_id'],'case outside frozen pilot comparison')
        fields(t['hooks'],STRATEGIES)
        check(all(text(h) and 6<=words(h)<=20 and '?' in h for h in t['hooks'].values()) and len(set(t['hooks'].values()))==len(STRATEGIES),'invalid or repeated hook')
        check(text(t['resolution']) and 15<=words(t['resolution'])<=90,'invalid resolution')
        # Reuse the upstream compiler's strict coverage and ID checks, not an independently assembled free-text outline.
        ids=['question']+[b['id'] for b in packs[cid]['blocks'] if b['kind']=='claim']+[t['case_id'],'limits']
        outline=compile_outline(science,as_of,{'candidate_id':cid,'handoff_sha256':t['handoff_sha256'],'block_ids':ids})
        out[cid]=(t,outline,packs[cid])
    check(set(out)==set(packs),'authored topic coverage incomplete')
    return raw,out


def _compile(t,outline,pack,strategy):
    check(strategy in STRATEGIES,'unknown or reserved strategy')
    blocks=outline['blocks']; claims=blocks[1:-2]; case=blocks[-2]; limits=blocks[-1]
    check(len(claims)==2,'pilot requires exactly two claims')
    ids=[b['id'] for b in claims]; components={}
    for j,b in enumerate(claims,1):
        components['claim'+str(j)]={'text':b['text'],'claim_ids':[b['id']], 'block_ids':[b['id']], 'visual_action':'highlight_component'}
    components['case']={'text':case_text(case),'claim_ids':list(case['claim_ids']),'block_ids':[case['id']], 'visual_action':'show_measurement'}
    payload=[{'text':t['hooks'][strategy],'claim_ids':ids,'block_ids':['question',*ids],'visual_action':'reveal_cutaway'}]
    payload.extend(components[k] for k in STRATEGIES[strategy])
    payload.append({'text':t['resolution'],'claim_ids':ids,'block_ids':['limits',*ids],'visual_action':'highlight_component'})
    script_id='NAR-'+fingerprint({'version':VERSION,'candidate':t,'strategy':strategy,'outline':outline})[:24]
    segments=[{'segment_id':script_id+'-'+str(i),'role':role,**{k:v for k,v in s.items() if k!='block_ids'}} for i,(role,s) in enumerate(zip(('hook',*(ROLES[k] for k in STRATEGIES[strategy]),'resolution'),payload),1)]
    trace=[{'segment_id':s['segment_id'],'block_ids':p['block_ids']} for s,p in zip(segments,payload)]
    narration='\n\n'.join(s['text'] for s in segments); timing=duration(narration)
    target=round(60*timing['word_count']/145)
    check(45<=timing['nominal_seconds']<=90 and 45<=target<=90,'nominal duration outside pilot window')
    script=validate('script',{'schema_version':1,'script_id':script_id,'topic_id':t['candidate_id'],'version':1,
                   'strategy_id':strategy,'target_duration_seconds':target,'status':'draft','segments':segments})
    # Segment actions are permitted in the contract; not evidence of an implemented renderer/scene.
    check(set(x for s in segments for x in s['claim_ids'])==set(ids),'claim coverage lost')
    a={'script':script,'trace':trace,'handoff_sha256':pack['handoff_sha256'],'scientific_blocks':blocks,
       'common_payload_sha256':fingerprint({'claims':claims,'case':case,'resolution':t['resolution'],'limits':limits}),
       'narration':narration,'timing':timing,'visual_hypothesis':pack['visual_hypothesis'],
       'visual_feasibility':'unmeasured_hypothesis','wording_review':'implementer_authored_pending_independent',
       'scientific_approval':False,'narrative_approval':False,'production_authorized':False,'publication_authorized':False}
    return dict(a,draft_sha256=fingerprint(a))


def build(as_of,*,data=DATA):
    science=science_build(as_of)
    raw,catalog=_catalog(science,as_of,data)
    drafts=[]
    for t,outline,pack in catalog.values():
        group=[_compile(t,outline,pack,s) for s in STRATEGIES]
        check(len({d['common_payload_sha256'] for d in group})==1,'treatments changed factual payload')
        check(len({d['narration'] for d in group})==len(group),'identical treatment')
        check(len({tuple(x['block_ids'][0] for x in d['trace'][1:4]) for d in group})==len(group),'identical middle ordering')
        drafts.extend(group)
    check(len({d['script']['script_id'] for d in drafts})==len(drafts),'duplicate script id')
    a={'schema_version':1,'as_of':as_of,'strategy_version':VERSION,'angles':ANGLES,
       'science_artifact_sha256':science['artifact_sha256'],'authored_catalog_sha256':fingerprint(raw),
       'drafts':drafts,'summary':{'topics':len(catalog),'drafts':len(drafts),'treatments_per_topic':len(STRATEGIES),
          'nominal_duration_in_range':sum(45<=d['timing']['nominal_seconds']<=90 for d in drafts),
          'duration_in_range_all_assumed_rates':sum(d['timing']['within_window_at_all_assumed_rates'] for d in drafts),
          'measured_audio':0,'blind_reviews_received':0,'independently_verified_claims':0,'approved_scripts':0},
       'qg02':'blocked','qg03':'blocked','production_authorized':False,'publication_authorized':False,
       'limitations':['Fixed authored wording; not arbitrary generative prose or semantic proof.',
                      'Treatment changes hook and ordering together; no causal isolation of either component.',
                      'Identical claim payload, numeric case and conclusion within topic; no retention or audience evidence.',
                      'Duration is assumed word rate, not TTS/real audio. Visual action labels are not rendered scenes.']}
    sha=fingerprint(a)
    criteria=('upstream_binding','factual_payload_constant','treatment_distinctness','script_contract','nominal_duration','no_approval')
    qa={'schema_version':1,'gate_id':GATE,'artifact_sha256':sha,'review_kind':'automated_self_check',
        'criteria':[{'id':k,'result':'pass','evidence':'validated by local deterministic compiler'} for k in criteria],
        'status':'pass','release_authorized':False}
    return {'artifact':a,'artifact_sha256':sha,'qa':validate_report(qa,expected_sha256=sha)}


def verify(report,as_of,**kwargs):
    check(fingerprint(report)==fingerprint(build(as_of,**kwargs)),'narrative report differs from rebuilt inputs')
    return report


def _blind_design(report,as_of):
    verify(report,as_of)
    rng=random.Random(20261207)
    groups={}
    for d in report['artifact']['drafts']:
        groups.setdefault(d['script']['topic_id'],[]).append(d)
    topics=[]; key={}
    for i,group in enumerate(groups.values(),1):
        shuffled=list(group);rng.shuffle(shuffled)
        cards=[]
        for j,d in enumerate(shuffled,1):
            bid=f'G{i:02}-V{j:02}'
            cards.append({'blind_id':bid,'narration':d['narration']})
            key[bid]={'script_id':d['script']['script_id'],'topic_id':d['script']['topic_id'],'strategy_id':d['script']['strategy_id'],'draft_sha256':d['draft_sha256']}
        topics.append({'group_id':f'G{i:02}', 'drafts':cards})
    rng.shuffle(topics)
    p={'schema_version':1,'protocol':'EI-NARRATIVE-BLIND-1',
       'source_artifact_sha256':report['artifact_sha256'],'groups':topics,'rubric':list(RUBRIC),
       'scale':{'1':'muito fraco','2':'fraco','3':'adequado','4':'bom','5':'muito bom'},
       'instruction':'Leia os três textos de cada grupo sem consultar notas anteriores. Julgue cada dimensão e justifique. Não avalie como especialista científico sem fontes. Não confunda interesse declarado com retenção real.',
       'purpose':'exploratory_declared_editorial_review_not_market_validation'}
    packet=dict(p,packet_sha256=fingerprint(p))
    return packet,{'packet_sha256':packet['packet_sha256'],'seed':20261207,'mapping':key,'purpose':'keep_separate_from_reviewer_packet'}


def blind_packet(report,as_of):
    return _blind_design(report,as_of)[0]


def record_review(report,as_of,submission):
    p,key=_blind_design(report,as_of)
    fields(submission,{'schema_version','packet_sha256','reviewer_ref','conflict_declaration','ratings'})
    check(type(submission['schema_version']) is int and submission['schema_version']==1 and submission['packet_sha256']==p['packet_sha256'],'review packet changed')
    check(text(submission['reviewer_ref']) and len(submission['reviewer_ref'])<=128,'reviewer reference required')
    check(submission['conflict_declaration'] in ('none_declared','conflict_declared','unknown'),'conflict declaration required')
    expected={d['blind_id'] for g in p['groups'] for d in g['drafts']}; seen=set()
    check(isinstance(submission['ratings'],list),'ratings list required')
    for row in submission['ratings']:
        fields(row,{'blind_id','scores','reason'})
        bid=row['blind_id'];check(text(bid) and bid in expected and bid not in seen,'invalid or repeated blind id')
        fields(row['scores'],RUBRIC);check(all(type(v) is int and 1<=v<=5 for v in row['scores'].values()),'ratings must be integer 1-5')
        check(text(row['reason']) and len(row['reason'])<=2000,'reason required');seen.add(bid)
    check(seen==expected,'incomplete blind review')
    return {'packet_sha256':p['packet_sha256'],'submission_sha256':fingerprint(submission),'declared_ratings':len(seen),
            'declared_scores_unblinded':[dict(key['mapping'][r['blind_id']],scores=r['scores'],reason=r['reason']) for r in submission['ratings']],
            'independence_verified':False,'review_authentication':'unverified','qg03':'blocked',
            'ranking_authorized':False,'production_authorized':False,'publication_authorized':False}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--as-of',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--blind-packet',type=Path);p.add_argument('--review-key',type=Path)
    a=p.parse_args();r=build(a.as_of);write_new(a.report,r)
    if a.blind_packet or a.review_key:
        packet,key=_blind_design(r,a.as_of)
        if a.blind_packet:write_new(a.blind_packet,packet)
        if a.review_key:write_new(a.review_key,key)
    print(r['artifact']['summary']);print(r['artifact_sha256'])

if __name__=='__main__':main()
