"""EI-07.2 additive direction over frozen EI-07.1 drafts.
Cue-bound shots, bounded orthographic camera paths, claim-scoped visual routes.
No free-text inference, physical simulation, independent approval or publication.
"""
import argparse
import hashlib
import math
from pathlib import Path
from itertools import product
from . import scene_compiler as sc, hydromech as hm
from .motion import frame, rotate_z
from .knowledge import evaluate
from .contracts import ROOT, check, load, repository_text_bytes
from .panel import fingerprint, write_new
from .qa import validate_report

VERSION='EI-VISUAL-DIRECTOR-1'
GATE='QG-VISUAL-DIRECTION-DRAFT'
CRITERIA=('parent_binding','shot_caption_coverage','camera_envelope','continuity','claim_isolation','no_release')
W,VH=540,440
MARGIN=28
# All angles relative to the inherited camera; no arbitrary camera inputs.
PATHS={'overview':(-5.,5.),'compare':(-8.,8.),'detail':(8.,-8.),'recap':(0.,0.)}
STYLE={'hook':'PERGUNTA','context':'PRINCÍPIO','discovery':'RELAÇÃO','demonstration':'EXEMPLO IDEAL','resolution':'SÍNTESE E LIMITES'}


def sub(a,b):return [x-y for x,y in zip(a,b)]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def unit(a):
    n=math.sqrt(dot(a,a));check(n>1e-9,'degenerate camera vector');return [x/n for x in a]


def geometry_points(f):
    """Conservative world-space box corners for all solids and overlay endpoints."""
    pts=[]
    for p in f['instances']:
        for g in p['primitives']:
            c=g['center_m'];shape=g['shape']
            if shape=='box':h=[v/2 for v in g['size_m']]
            elif shape=='sphere':h=[g['radius_m']]*3
            elif shape=='cylinder':
                h=[g['radius_m']]*3;h['xyz'.index(g['axis'])]=g['length_m']/2
            else:raise ValueError('unsupported solid')
            for sign in product((-1,1),repeat=3):
                v=[c[i]+sign[i]*h[i] for i in range(3)]
                pts.append(rotate_z(v,c,g['orientation_z_deg']))
    for g in f['dimension_lines']+f['force_arrows']:pts.extend([g['from_m'],g['to_m']])
    return pts


def camera_at(base,mode,index,length,scale):
    check(mode in PATHS and type(index) is int and type(length) is int and 0<=index<length and length>=2,'invalid camera sample')
    a,b=PATHS[mode];u=index/(length-1);u=u*u*(3-2*u);angle=a+(b-a)*u
    p=rotate_z(base['position_m'],base['target_m'],angle)
    return {'position_m':p,'target_m':base['target_m'],'parallel_scale_m':scale,'azimuth_offset_deg':angle}


def projected(cam,pts):
    right=unit(cross(unit(sub(cam['target_m'],cam['position_m'])),[0,0,1]));up=unit(cross(right,unit(sub(cam['target_m'],cam['position_m']))))
    return [(dot(sub(p,cam['target_m']),right),dot(sub(p,cam['target_m']),up)) for p in pts]


def required_scale(base,pts):
    # Conservative analytic bound for all azimuths, not just sampled endpoints:
    # the XY radius bounds right projection; up projection combines XY radius
    # with absolute vertical offset. Projection remains valid at every angle.
    v=unit(sub(base['target_m'],base['position_m']));vertical=abs(v[2]);horizontal=math.hypot(v[0],v[1]);target=base['target_m']
    r=max(math.hypot(p[0]-target[0],p[1]-target[1]) for p in pts)
    h=max(abs(p[2]-target[2]) for p in pts)
    return max(r*VH/(W-2*MARGIN),(vertical*r+horizontal*h)*VH/(VH-2*MARGIN))


def source_context():
    ctx=sc.context();base=sc.build(ctx);hp=hm.make_plan();ht=hm.build(hp)
    # Verify exact historical report identities independently of new direction.
    check(base['artifact_sha256']==load(ROOT/'research/scenes/compiler01.json')['compiler_sha256'],'historical compiler changed')
    fs={sid:[frame(ctx[1],sid,i) for i in range(90)] for sid in sc.ROUTES}
    scale={sid:required_scale(v[0]['camera'],[p for f in v for p in geometry_points(f)]) for sid,v in fs.items()}
    return {'ctx':ctx,'base':base,'hm_plan':hp,'hm_trace':ht,'frames':fs,'scales':scale}


def auxiliary(c):
    p=c['hm_plan'];t=c['hm_trace'];out=[]
    for sid in hm.SCENES:
        tr=next(x for x in t['artifact']['traces'] if x['scene_id']==sid)
        out.append({'route_id':'AUX-'+sid,'source_scene_id':sid,'source_plan_sha256':p['plan_sha256'],'trace_sha256':tr['trace_sha256'],
                    'claim_ids':p['claim_ids'][sid],'asset_ids':sorted({x['asset_id'] for x in p['scenes'][sid]['parts']}|({'round_member'} if sid!='hydraulic_branch' else set())),
                    'scientific_status':'preliminary_source_checked_specialist_pending','narrative_authorized':False,'source_frames':[0,89],
                    'limitations':t['artifact']['limitations']})
    return out


def radial_case(m):
    # Exact source case at 90 degrees; independent calculated comparator at 0.
    check(m['model_scene_id']=='lever' and m['case']['model_id']=='torque','radial comparison requires torque model')
    i=m['case']['inputs'];j=dict(i,angle_deg=0)
    return {'model':'torque','claim_ids':['CLM-TOR-02'],'source_case_id':m['case']['id'],'perpendicular':{'inputs':i,'outputs':evaluate('torque',i)},'radial':{'inputs':j,'outputs':evaluate('torque',j)},'same_torque_short_arm':{'inputs':dict(i,r_m=i['r_m']/2,force_n=i['force_n']*2),'outputs':evaluate('torque',dict(i,r_m=i['r_m']/2,force_n=i['force_n']*2))},'scope':'Comparação ideal calculada; não é força real de abertura.'}


def choose(m,sh,cue,j,n):
    sid=m['model_scene_id'];role=sh['role'];text=cue['text'].casefold()
    if sid=='lever' and role=='discovery':
        return ('radial_diagram','comparação de linhas de ação',None) if j>=n//2 else ('force_relation','mesmo torque, braço e força',None)
    if sid=='pressure' and role=='discovery':
        return ('hydraulic_context','tubos e acessórios; sem vazão calculada','hydraulic_branch') if j<n-1 else ('limit','vazão não determinada',None)
    if sid=='pistons' and role=='resolution' and 'válvula' in text:
        return 'hydraulic_context','rede separada; não representa o macaco','hydraulic_branch'
    if role=='resolution':
        return ('limit','limites do modelo',None) if j==n-1 else ('recap','retomar o caso ideal',None)
    return 'motion',{'hook':'visão do conjunto','context':'relação entre grandezas','discovery':'conservação e deslocamento','demonstration':'caso numérico de referência'}[role],None


def compile_plan(m,c):
    sid=m['model_scene_id'];fs=c['frames'][sid];shots=[];aux=auxiliary(c);hroute=aux[0]
    for sh in m['shots']:
        cues=sh['captions'];n=len(cues);length=(sh['end_frame']-sh['start_frame'])//3
        for j,cue in enumerate(cues):
            kind,focus,hm_sid=choose(m,sh,cue,j,n);use_model=kind in ('motion','recap')
            mode={'hook':'overview','context':'compare','discovery':'compare','demonstration':'detail','resolution':'recap'}[sh['role']] if use_model else None
            # Same orthographic scale for all comparisons, larger overview for
            # hook; no independent scale changes for each piston or part.
            scale=c['scales'][sid]*(1.12 if mode=='overview' else 1.0) if use_model else None
            transition='start' if not shots else 'continuous' if shots[-1]['parent_shot_id']==sh['shot_id'] and shots[-1]['kind']==kind else 'cut'
            # A cut is an explicit change of view or independent illustrative state,
            # never an interpolated physical event between unrelated claims.
            shot={'shot_id':m['script_id']+f'-D{len(shots)+1:02}','parent_shot_id':sh['shot_id'],'segment_id':sh['segment_id'],'role':sh['role'],
                  'start_frame':cue['start_frame'],'end_frame':cue['end_frame'],'caption':cue,'claim_ids':sh['claim_ids'],'block_ids':sh['block_ids'],'kind':kind,'focus_label':focus,
                  'emphasis_index':j%2,'camera_mode':mode,'camera_scale_m':scale,'camera_parent_start':sh['start_frame'] if use_model else None,'camera_parent_samples':length if use_model else None,
                  'focus_instances':sh['focus_instances'] if use_model else [],'model_scene_id':sid if use_model else None,'aux_route_id':hroute['route_id'] if hm_sid else None,
                  'aux_frame':0 if hm_sid else None,'aux_usage':'geometry_context_only_no_auxiliary_claim_asserted' if hm_sid else None,
                  'asset_ids':sorted({p['asset_id'] for p in fs[0]['instances']}) if use_model else hroute['asset_ids'] if hm_sid else [],'transition_in':transition,
                  'case_id':m['case']['id'] if kind in ('recap','radial_diagram','force_relation') or sh['role']=='demonstration' else None}
            shots.append(shot)
    p={'version':VERSION,'script_id':m['script_id'],'parent_manifest_sha256':m['manifest_sha256'],'model_scene_id':sid,'frame_count':m['frame_count'],'preview_frame_count':m['preview_frame_count'],
       'shots':shots,'auxiliary_routes_sha256':fingerprint(aux),'radial_comparator':radial_case(m) if sid=='lever' else None,'timing_basis':m['timing_basis'],
       'scientific_approval':False,'production_authorized':False,'publication_authorized':False}
    return dict(p,plan_sha256=fingerprint(p))


def sample(p,m,c,index):
    check(type(index) is int and 0<=index<p['preview_frame_count'],'director sample bounds');f=index*3
    sh=next(s for s in p['shots'] if s['start_frame']<=f<s['end_frame']);parent,cue,n=sc.preview_sample(m,index)
    check(sh['parent_shot_id']==parent['shot_id'] and sh['caption']==cue and sh['claim_ids']==parent['claim_ids'],'parent shot lineage mismatch')
    state=None;cam=None;hm_state=None
    if sh['kind'] in ('motion','recap'):
        n=89 if sh['kind']=='recap' else n;check(n is not None,'model state required');state=c['frames'][m['model_scene_id']][n]
        cam=camera_at(state['camera'],sh['camera_mode'],index-sh['camera_parent_start']//3,sh['camera_parent_samples'],sh['camera_scale_m'])
    elif sh['kind']=='hydraulic_context':
        check(sh['aux_route_id']=='AUX-hydraulic_branch' and sh['aux_frame']==0,'invalid auxiliary route');hm_state=hm.frame(c['hm_plan'],'hydraulic_branch',0)
    else:n=None
    return sh,state,cam,hm_state


def validate_plan(p,m,c,*,exhaustive=True):
    check(p==compile_plan(m,c),'director plan changed or unrecognized');cursor=0;prev=None;seen=set();max_camera_step=0.;max_state_step=0;min_margin=1000.;kinds=set();cuts=0
    for sh in p['shots']:
        check(sh['shot_id'] not in seen and sh['start_frame']==cursor and sh['end_frame']>cursor and sh['end_frame']%3==0 and sh['end_frame']-cursor>=45,'shot coverage/duration');seen.add(sh['shot_id']);cursor=sh['end_frame'];kinds.add(sh['kind']);cuts+=sh['transition_in']=='cut'
    check(cursor==m['frame_count'] and len(seen)>len(m['shots']),'director duration/diversity mismatch')
    if exhaustive:
        points={n:geometry_points(f) for n,f in enumerate(c['frames'][m['model_scene_id']])}
        for i in range(p['preview_frame_count']):
            sh,state,cam,h=sample(p,m,c,i)
            if state is not None:
                xy=projected(cam,points[state['frame']]);s=cam['parallel_scale_m'];mx=max(abs(x) for x,y in xy);my=max(abs(y) for x,y in xy)
                margin=min(W/2-mx*VH/(2*s),VH/2-my*VH/(2*s));check(margin>=MARGIN-1e-6,'geometry or measurement cropped');min_margin=min(min_margin,margin)
            if prev and state is not None and prev[1] is not None and sh['parent_shot_id']==prev[0]['parent_shot_id']:
                d=abs(cam['azimuth_offset_deg']-prev[2]['azimuth_offset_deg']);step=abs(state['frame']-prev[1]['frame']);check(d<=1.0 and step<=3 and cam['parallel_scale_m']==prev[2]['parallel_scale_m'],'same-segment camera/state discontinuity');max_camera_step=max(max_camera_step,d);max_state_step=max(max_state_step,step)
            prev=(sh,state,cam,h)
    return {'shots':len(seen),'kinds':sorted(kinds),'cuts':cuts,'continuous_boundaries':len(seen)-cuts-1,'min_model_margin_px':min_margin if exhaustive else None,'max_camera_step_deg':max_camera_step,'max_source_state_step':max_state_step}


def build(c=None):
    c=source_context() if c is None else c;rows=[];plans=[]
    for m in c['base']['artifact']['plans']:
        p=compile_plan(m,c);rows.append(validate_plan(p,m,c));plans.append(p)
    a={'version':VERSION,'parent_compiler_sha256':c['base']['artifact_sha256'],'hm_extension_sha256':c['hm_trace']['artifact_sha256'],'plans':plans,'auxiliary_routes':auxiliary(c),'checks':rows,
       'summary':{'scripts':len(plans),'shots':sum(x['shots'] for x in rows),'cuts':sum(x['cuts'] for x in rows),'continuous_boundaries':sum(x['continuous_boundaries'] for x in rows),'preview_frames':sum(x['preview_frame_count'] for x in plans),'context_shots':sum(s['kind']=='hydraulic_context' for p in plans for s in p['shots']),'static_limit_shots':sum(s['kind']=='limit' for p in plans for s in p['shots']),'min_model_margin_px':min(x['min_model_margin_px'] for x in rows),'max_camera_step_deg':max(x['max_camera_step_deg'] for x in rows)},
       'code_sha256':{k:hashlib.sha256(repository_text_bytes(ROOT/k)).hexdigest() for k in ('src/ei/visual_director.py','src/ei/director_worker.py')},'scientific_approval':False,'production_authorized':False,'publication_authorized':False}
    h=fingerprint(a);q={'schema_version':1,'gate_id':GATE,'artifact_sha256':h,'review_kind':'automated_self_check','criteria':[{'id':k,'result':'pass','evidence':'reconstructed parent, claim-scoped routes, bounded camera and frame mapping'} for k in CRITERIA],'status':'pass','release_authorized':False};return {'artifact':a,'artifact_sha256':h,'qa':validate_report(q,expected_sha256=h)}


def verify(report):
    check(report==build(),'director report changed');return report


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--report',required=True,type=Path);x=a.parse_args();from .policy import authorize_effect;authorize_effect(load(ROOT/'config/policy.json'),'local_validation');r=build();write_new(x.report,r);print(r['artifact_sha256'],r['artifact']['summary'])

if __name__=='__main__':main()
