"""EI-07.1: compile exact local narrative drafts into bounded visual timelines.

Draft-only; no NLP inference, arbitrary programs, new scientific claims or release.
Production target is 30 fps; sampled preview is 10 fps, half resolution.
"""
import argparse
import hashlib
from pathlib import Path
from .contracts import ROOT, check, load, validate, repository_text_bytes
from .panel import fingerprint, write_new
from .narrative import build as narratives, words
from .motion import make_plan as motion_plan, build as motion_trace, frame as motion_frame
from .qa import validate_report

DATE='2026-12-07'
VERSION='EI-SCENE-COMPILER-1'
GATE='QG-SCENE-COMPILER-DRAFT'
FPS=30
PREVIEW_FPS=10
STRIDE=FPS//PREVIEW_FPS
PREVIEW_SIZE=(540,960)
# Explicit coverage: no guess based on prose; second claim of pressure and torque
# is not fully represented by the existing models. Preserve text instead.
ROUTES={
 'pressure':{'first':'CLM-HYD-01','second':'CLM-HYD-02','focus':['water','datum'],'second_focus':[],
             'title':'Pressão hidrostática','scope':'Água em repouso · reservatório aberto',
             'unsupported':'O modelo não calcula escoamento ou vazão.'},
 'lever':{'first':'CLM-TOR-01','second':'CLM-TOR-02','focus':['hinge','force_point'],'second_focus':[],
          'title':'Braço de alavanca','scope':'Porta ideal · força perpendicular',
          'unsupported':'A comparação radial e a força real não são simuladas.'},
 'pistons':{'first':'CLM-JAC-01','second':'CLM-JAC-02','focus':['piston1','piston2'],'second_focus':['rod1','rod2'],
            'title':'Pistões hidráulicos','scope':'Áreas comparadas · modelo sem perdas',
            'unsupported':None},
}
CRITERIA=('narrative_binding','asset_operation_binding','case_binding','complete_timeline','caption_coverage','no_release')


def context():
    n=narratives(DATE); p=motion_plan(); t=motion_trace(p)
    check(t['artifact']['plan_sha256']==p['plan_sha256'],'motion lineage mismatch')
    return n,p,t


def partition(total,weights):
    """Positive integer bins using cumulative nearest rounding (ties up)."""
    check(type(total) is int and isinstance(weights,list) and weights and all(type(w) is int and w>0 for w in weights),'invalid timeline weights')
    denom=sum(weights); cursor=acc=0; out=[]
    for w in weights:
        acc+=w; end=(2*total*acc+denom)//(2*denom)
        check(end>cursor,'empty timeline bin');out.append(end-cursor);cursor=end
    check(cursor==total,'timeline allocation mismatch');return out


def caption_chunks(text):
    # Preserve words and punctuation exactly, normalize inter-word whitespace only.
    tokens=text.split();check(1<=len(tokens)<=100,'caption input outside pilot bounds')
    count=(len(tokens)+11)//12; sizes=partition(len(tokens),[1]*count);pos=0;chunks=[]
    for size in sizes:
        chunks.append(' '.join(tokens[pos:pos+size]));pos+=size
    check(' '.join(chunks)==' '.join(tokens) and all(0<words(x)<=14 and len(x)<=180 for x in chunks),'caption coverage/bounds')
    return chunks


def select_recipe(seg,block_ids,sid,scene):
    r=ROUTES[sid];role=seg['role']; claims=seg['claim_ids']; first=r['first'];second=r['second']
    check(set(claims)<=set(scene['claim_ids']) and claims,'unsupported claim')
    # Requested narrative actions remain visible but the effective renderer is
    # honest about actual capabilities; no literal cutaway or CFD is invented.
    if role=='hook' and block_ids==['question',first,second]:
        return 'model_intro','reveal_cutaway',['Estado inicial do modelo; não é um novo corte de malha.'],[],[0,0]
    if role=='context' and block_ids==[first] and claims==[first]:
        return 'compare_states','highlight_component',['Comparar estados ideais.','Destacar componentes selecionados.'],r['focus'],[0,89]
    if role=='discovery' and block_ids==[second] and claims==[second]:
        if not r['second_focus']:
            return 'text_limit','highlight_component',[r['unsupported']],[],None
        return 'compare_states','highlight_component',['Comparar áreas e curso calculado; sem animação do curso físico.','Destacar componentes selecionados.'],r['second_focus'],[0,89]
    if role=='demonstration' and block_ids==[scene['end_case']['case_id']]:
        return 'case_hold','show_measurement',['Manter o caso exato e mostrar os resultados calculados.'],r['focus'],[89,89]
    if role=='resolution' and block_ids==['limits',first,second]:
        return 'text_limit','highlight_component',['Resultados ideais não substituem medições ou especificações reais.'],[],None
    raise ValueError('unmapped narrative role/blocks')


def compile_draft(script,ctx):
    """Only exact frozen draft scripts accepted, even if a caller rehashes edits."""
    n,p,t=ctx
    validate('script',script)
    hits=[d for d in n['artifact']['drafts'] if d['script']['script_id']==script['script_id']]
    check(len(hits)==1 and fingerprint(hits[0]['script'])==fingerprint(script),'unrecognized or changed source script')
    d=hits[0];check(script['status']=='draft' and not any(d[k] for k in ('scientific_approval','narrative_approval','production_authorized','publication_authorized')),'draft only')
    scene=next((s for s in p['scenes'] if s['candidate_id']==script['topic_id']),None);check(scene is not None,'topic has no science-bound model')
    sid=scene['scene_id'];check(sid in ROUTES,'unsupported visual route');r=ROUTES[sid]
    trace=next(x for x in t['artifact']['traces'] if x['scene_id']==sid)
    sample=motion_frame(p,sid,89); check(sample['frame_sha256']==trace['frame_sha256'][89],'source frame changed')
    cases=[b for b in d['scientific_blocks'] if b['kind']=='illustrative_case'];check(len(cases)==1,'expected one bound case');case=cases[0]
    check(case['id']==scene['end_case']['case_id'] and case['model_id']==scene['model_id'] and case['inputs']==sample['state']['inputs'] and case['outputs']==sample['state']['outputs'] and set(case['claim_ids'])<=set(sample['claim_ids']),'case/model mismatch')
    check(scene['pack_sha256']==sample['pack_sha256'] and set(scene['claim_ids'])=={b['id'] for b in d['scientific_blocks'] if b['kind']=='claim'},'claim/model binding mismatch')
    check(all(b['claim_status']=='pending' for b in d['scientific_blocks'] if b['kind']=='claim'),'expected unapproved claim scope')
    asset_ids=sorted({a['asset_id'] for a in sample['instances']});instances=sorted(a['instance_id'] for a in sample['instances'])
    total=script['target_duration_seconds']*PREVIEW_FPS;segments=script['segments'];traces=d['trace'];check(len(segments)==len(traces)==5,'pilot segment coverage')
    lengths=partition(total,[words(s['text']) for s in segments]);cursor=0;shots=[]
    for i,(seg,tr,length) in enumerate(zip(segments,traces,lengths),1):
        check(seg['segment_id']==tr['segment_id'],'segment trace mismatch')
        kind,requested,notes,focus,source=select_recipe(seg,tr['block_ids'],sid,scene);check(requested==seg['visual_action'] and set(focus)<=set(instances),'operation binding mismatch')
        start=cursor;end=start+length;check(length>=20,'segment too short');chunks=caption_chunks(seg['text']);durations=partition(length,[words(c) for c in chunks]);cc=start;cues=[]
        for c,ln in zip(chunks,durations):
            check(ln>=15,'caption too short');cues.append({'start_frame':cc*STRIDE,'end_frame':(cc+ln)*STRIDE,'text':c});cc+=ln
        check(cc==end and ' '.join(c['text'] for c in cues)==' '.join(seg['text'].split()),'caption mismatch')
        use_model=source is not None
        shots.append({'shot_id':script['script_id']+f'-SH{i:02}','segment_id':seg['segment_id'],'role':seg['role'],'start_frame':start*STRIDE,'end_frame':end*STRIDE,
                      'claim_ids':list(seg['claim_ids']),'block_ids':list(tr['block_ids']),'narration_text':seg['text'],'requested_action':requested,'operation':kind,'operation_notes':notes,
                      'model_scene_id':sid if use_model else None,'asset_ids':asset_ids if use_model else [],'instance_ids':instances if use_model else [],'focus_instances':list(focus),
                      'camera':sample['camera'] if use_model else None,'source_motion_frames':source,'source_trace_sha256':trace['trace_sha256'] if use_model else None,
                      'case_id':case['id'] if kind=='case_hold' else None,'captions':cues})
        cursor=end
    check(cursor==total,'manifest duration changed')
    manifest={'version':VERSION,'script_id':script['script_id'],'topic_id':script['topic_id'],'strategy_id':script['strategy_id'],'draft_sha256':d['draft_sha256'],'handoff_sha256':d['handoff_sha256'],
              'narrative_artifact_sha256':n['artifact_sha256'],'motion_plan_sha256':p['plan_sha256'],'motion_trace_sha256':t['artifact_sha256'],'asset_catalog_sha256':p['asset_report_sha256'],
              'model_scene_id':sid,'title':r['title'],'scope_label':r['scope'],'fps':FPS,'width':1080,'height':1920,'frame_count':cursor*STRIDE,
              'preview_fps':PREVIEW_FPS,'preview_width':PREVIEW_SIZE[0],'preview_height':PREVIEW_SIZE[1],'preview_frame_count':cursor,'timing_basis':'estimated_word_weights_no_measured_speech',
              'audio_status':'unavailable','scientific_approval':False,'narrative_approval':False,'production_authorized':False,'publication_authorized':False,
              'asset_ids':sorted({a for sh in shots for a in sh['asset_ids']}),'shots':shots,'limits':d['scientific_blocks'][-1]['mandatory_limits'],'case':case}
    manifest=validate('scene_preview_plan',manifest)
    validate_coverage(manifest)
    return dict(manifest,manifest_sha256=fingerprint(manifest))


def validate_coverage(m):
    cursor=0;ids=set();segments=set();assets=set()
    for sh in m['shots']:
        check(sh['shot_id'] not in ids and sh['segment_id'] not in segments,'duplicate shot or segment');ids.add(sh['shot_id']);segments.add(sh['segment_id'])
        check(sh['start_frame']==cursor and sh['end_frame']>cursor and cursor%STRIDE==0 and sh['end_frame']%STRIDE==0,'shot gap/overlap/grid mismatch')
        cc=cursor
        for cue in sh['captions']:
            check(cue['start_frame']==cc and cue['end_frame']>cc and cc%STRIDE==0 and cue['end_frame']%STRIDE==0,'caption gap/overlap/grid mismatch');cc=cue['end_frame']
        check(cc==sh['end_frame'] and ' '.join(c['text'] for c in sh['captions'])==' '.join(sh['narration_text'].split()),'caption coverage mismatch')
        if sh['operation']=='text_limit':
            check(not sh['asset_ids'] and not sh['instance_ids'] and not sh['focus_instances'] and all(sh[k] is None for k in ('camera','model_scene_id','source_motion_frames','source_trace_sha256','case_id')),'text-only shot contains model')
        else:
            check(sh['model_scene_id']==m['model_scene_id'] and sh['camera'] is not None and sh['source_motion_frames']=={'model_intro':[0,0],'compare_states':[0,89],'case_hold':[89,89]}[sh['operation']] and set(sh['focus_instances'])<=set(sh['instance_ids']),'invalid model route')
            check((sh['case_id']==m['case']['id']) if sh['operation']=='case_hold' else sh['case_id'] is None,'case scope mismatch')
        assets.update(sh['asset_ids']);cursor=sh['end_frame']
    check(cursor==m['frame_count']==STRIDE*m['preview_frame_count'] and sorted(assets)==m['asset_ids'],'timeline/asset coverage mismatch')
    return m


def preview_sample(m,index):
    """Map a sampled frame to one shot, one caption, and a bounded source state."""
    check(type(index) is int and 0<=index<m['preview_frame_count'],'preview frame outside timeline')
    f=index*STRIDE;sh=next(x for x in m['shots'] if x['start_frame']<=f<x['end_frame']);cue=next(x for x in sh['captions'] if x['start_frame']<=f<x['end_frame'])
    src=sh['source_motion_frames'];n=None
    if src is not None:
        # Map over the sampled interval including both endpoints (no loop/reset).
        span=sh['end_frame']-sh['start_frame']-STRIDE;check(span>0,'empty sampled interval')
        n=src[0]+((f-sh['start_frame'])*(src[1]-src[0])+span//2)//span
    return sh,cue,n


def build(ctx=None):
    ctx=context() if ctx is None else ctx;n,p,t=ctx;plans=[compile_draft(d['script'],ctx) for d in n['artifact']['drafts']]
    check(len(plans)==9 and len({m['manifest_sha256'] for m in plans})==9,'pilot coverage')
    # Exhaustive mapping at preview cadence, including shot/caption boundaries.
    for m in plans:
        for i in range(m['preview_frame_count']):preview_sample(m,i)
    a={'version':VERSION,'as_of':DATE,'source_narrative_sha256':n['artifact_sha256'],'source_motion_sha256':t['artifact_sha256'],'plans':plans,
       'code_sha256':{k:hashlib.sha256(repository_text_bytes(ROOT/k)).hexdigest() for k in ('src/ei/scene_compiler.py','src/ei/scene_preview_worker.py','schemas/scene_preview_plan.json')},
       'summary':{'scripts':len(plans),'shots':sum(len(m['shots']) for m in plans),'caption_cues':sum(len(s['captions']) for m in plans for s in m['shots']),
                  'target_frames':sum(m['frame_count'] for m in plans),'preview_samples':sum(m['preview_frame_count'] for m in plans),'text_only_shots':sum(s['operation']=='text_limit' for m in plans for s in m['shots'])},
       'limits':['Exact frozen local drafts only; no semantic parsing of arbitrary prose.','Six EI-06.2a asset types remain outside this compiler until a scientific handoff exists.','Fixed source cameras; cuts, no cinematic path optimization.','Text-only fallback for unsupported model claims.','Estimated caption timing; not word-aligned speech.'],
       'scientific_approval':False,'production_authorized':False,'publication_authorized':False}
    h=fingerprint(a);q={'schema_version':1,'gate_id':GATE,'artifact_sha256':h,'review_kind':'automated_self_check','criteria':[{'id':k,'result':'pass','evidence':'reconstructed frozen drafts, model binding and complete frame/caption mapping'} for k in CRITERIA],'status':'pass','release_authorized':False}
    return {'artifact':a,'artifact_sha256':h,'qa':validate_report(q,expected_sha256=h)}


def verify(report):
    check(fingerprint(report)==fingerprint(build()),'compiler report differs from rebuilt sources');return report


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--report',type=Path,required=True);parser.add_argument('--script',type=Path);a=parser.parse_args()
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation')
    ctx=context();r=compile_draft(load(a.script),ctx) if a.script else build(ctx);write_new(a.report,r)
    print(r.get('artifact_sha256',r.get('manifest_sha256')))

if __name__=='__main__':main()
