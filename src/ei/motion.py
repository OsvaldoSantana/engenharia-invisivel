"""EI-06.1b: bounded, deterministic animation operations over EI-06.1a assets.

SI, right-handed Z-up. Comparison of model states, not time-resolved dynamics.
Public reports are rebuilt; low-level helpers consume trusted generated assemblies.
No executable expressions, external asset paths, publication or inference.
"""
import argparse
import copy
import hashlib
import math
from pathlib import Path
from . import assets
from .contracts import ROOT, check, load, repository_text_bytes
from .panel import fingerprint, write_new
from .render_benchmark import make_plan as benchmark_plan, FRAMES, FPS
from .qa import validate_report

GATE = 'QG-PROCEDURAL-MOTION-TRACE'
DATA = ROOT/'research/assets/motion01.json'


def ease(u):
    u = assets.number(u, 0, 1)
    return u*u*(3-2*u)


def interpolate(a,b,u):
    a,b = assets.number(a,-180,180),assets.number(b,-180,180)
    return a+(b-a)*ease(u)


def rotate_z(point,pivot,angle_deg):
    x,y,z=assets.vector(point);px,py,pz=assets.vector(pivot)
    a=math.radians(assets.number(angle_deg,-180,180));c,s=math.cos(a),math.sin(a)
    return [px+c*(x-px)-s*(y-py),py+s*(x-px)+c*(y-py),z]


def rotated(part,pivot,angle):
    p=copy.deepcopy(part)
    p['origin_m']=rotate_z(p['origin_m'],pivot,angle)
    p['anchors_m']={k:rotate_z(v,pivot,angle) for k,v in p['anchors_m'].items()}
    for g in p['primitives']:
        g['center_m']=rotate_z(g['center_m'],pivot,angle)
        g['orientation_z_deg']=angle
    return p


def tracks(path=DATA):
    raw=load(path);assets.fields(raw,{'version','scenes','production_authorized','publication_authorized'})
    check(raw['version']=='EI-MOTION-1' and raw['production_authorized'] is False and raw['publication_authorized'] is False,'draft motion contract only')
    expected={'pressure':('tank',None),'lever':('door','force_point'),'pistons':('foot1',None)}
    check(isinstance(raw['scenes'],list) and len(raw['scenes'])==3,'motion coverage')
    seen=set()
    for s in raw['scenes']:
        assets.fields(s,{'scene_id','rotate','highlight','measurement','force'})
        sid=s['scene_id'];check(isinstance(sid,str) and sid in expected and sid not in seen,'unknown/duplicate motion scene');seen.add(sid)
        rot=s['rotate']
        if sid=='lever':
            assets.fields(rot,{'operation','targets','pivot','start_deg','end_deg'})
            check(rot['operation']=='rotate_z' and rot['targets']==['door','force_point'] and rot['pivot']==['hinge','bottom'],'invalid rotation scope/pivot')
            for k in ('start_deg','end_deg'):assets.number(rot[k],-30,30)
        else:check(rot is None,'rotation not allowed for this model')
        h=s['highlight'];assets.fields(h,{'operation','target','start_opacity','end_opacity'})
        check(h['operation']=='opacity' and h['target']==expected[sid][0],'unsupported style target')
        for k in ('start_opacity','end_opacity'):assets.number(h[k],.35,1)
        check(s['measurement']=={'pressure':'depth_m','lever':'lever_arm_m','pistons':'area_ratio'}[sid],'measurement mismatch')
        check(s['force']=={'pressure':None,'lever':'perpendicular_20n','pistons':'vertical_ideal_pair'}[sid],'force visualization mismatch')
    check(seen==set(expected),'missing motion scene')
    return raw


def make_plan():
    a=assets.build();b=benchmark_plan();t=tracks()
    p={'version':'EI-MOTION-PLAN-1','asset_report_sha256':a['artifact_sha256'],'benchmark_plan_sha256':b['plan_sha256'],
       'catalog':a['artifact']['catalog'],'scenes':b['scenes'],'tracks':t,'frames':FRAMES,'fps':FPS,
       'code_sha256':{k:hashlib.sha256(repository_text_bytes(ROOT/k)).hexdigest() for k in ('src/ei/motion.py','src/ei/motion_worker.py')},
       'interpretation':'separate ideal model states; orientation is illustrative; no dynamics, actual flow or piston stroke animation',
       'production_authorized':False,'publication_authorized':False}
    return dict(p,plan_sha256=fingerprint(p))


def verify_plan(p):
    check(fingerprint(p)==fingerprint(make_plan()),'motion plan changed')
    return p


def frame(plan,sid,n):
    """Use only a plan from make_plan/verify_plan. Recompute base geometry."""
    check(type(n) is int and 0<=n<FRAMES,'invalid motion frame')
    check(sid in ('pressure','lever','pistons'),'unknown scene')
    scene=next(s for s in plan['scenes'] if s['scene_id']==sid);track=next(s for s in plan['tracks']['scenes'] if s['scene_id']==sid)
    a=assets.assembly(plan['catalog'],scene,n);u=n/(FRAMES-1)
    parts=copy.deepcopy(a['instances']);by={p['instance_id']:p for p in parts}
    for p in parts:
        for g in p['primitives']:g['orientation_z_deg']=0.0
    angle=0.0
    if track['rotate'] is not None:
        r=track['rotate'];pivot=by[r['pivot'][0]]['anchors_m'][r['pivot'][1]]
        angle=interpolate(r['start_deg'],r['end_deg'],u)
        parts=[rotated(p,pivot,angle) if p['instance_id'] in r['targets'] else p for p in parts]
    by={p['instance_id']:p for p in parts}
    h=track['highlight'];opacity=interpolate(h['start_opacity'],h['end_opacity'],u)
    for p in parts:
        p['display_opacity']=plan['catalog']['materials'][p['material']]['opacity']*(opacity if p['instance_id']==h['target'] else 1)
        assets.number(p['display_opacity'],.05,1)
    for j in a['connections']:
        check(assets.connection(parts,j['left'],j['right'])==j,'transformed connection changed')
    m=copy.deepcopy(a['measurements']);i=a['state']['inputs'];o=a['state']['outputs'];arrows=[];measures=[]
    def close(x,y):check(math.isclose(x,y,rel_tol=1e-9,abs_tol=1e-9),'motion geometry/model mismatch')
    if sid=='pressure':
        s=by['water']['anchors_m']['surface'];d=by['datum']['anchors_m']['point'];close(s[2]-d[2],m['depth_m']);close(m['pressure_pa'],i['rho_kg_m3']*i['g_m_s2']*m['depth_m'])
        # Dimension line is offset for readability, parallel to the actual depth axis.
        measures.append({'kind':'depth','from_m':[-1.15,-.62,d[2]],'to_m':[-1.15,-.62,s[2]],'value':m['depth_m'],'unit':'m'})
    elif sid=='lever':
        p=by['force_point']['anchors_m']['point'];b=by['hinge']['anchors_m']['bottom'];axis=[b[0],b[1],p[2]]
        r=[p[k]-axis[k] for k in range(3)];length=math.hypot(r[0],r[1]);close(length,m['lever_arm_m']);close(m['angle_deg'],90)
        direction=[-r[1]/length,r[0]/length,0.0];f=[v*m['force_n'] for v in direction]
        close(sum(r[k]*f[k] for k in range(3)),0);close(r[0]*f[1]-r[1]*f[0],m['torque_nm'])
        # Arrow drawn toward the application point; length is schematic, not N scale.
        arrows.append({'kind':'force','from_m':[p[k]-.30*direction[k] for k in range(3)],'to_m':p,'value_n':m['force_n'],'direction':direction,'length_is_schematic':True})
        measures.append({'kind':'lever_arm','from_m':axis,'to_m':p,'value':length,'unit':'m'})
    else:
        for k in (1,2):
            p=by[f'piston{k}'];r=p['params_m']['radius_m'];close(math.pi*r*r,m[f'area{k}_m2']);close(r,by[f'fluid{k}']['params_m']['radius_m'])
            top=by[f'rod{k}']['anchors_m']['top'];sign=-1 if k==1 else 1
            start=[top[0],top[1],top[2]+(.045 if k==1 else .005)];end=[start[0],start[1],start[2]+sign*.04]
            arrows.append({'kind':'force','from_m':start,'to_m':end,'value_n':i['force1_n'] if k==1 else m['force2_n'],'direction':[0,0,sign],'length_is_schematic':True})
        m['area_ratio']=m['area2_m2']/m['area1_m2'];close(m['force2_n'],i['force1_n']*m['area_ratio']);close(m['work1_j'],m['work2_j']);close(m['travel2_m']*m['area_ratio'],i['travel1_m'])
    for p in parts:
        assets.vector(p['origin_m']);check(len(p['primitives'])<=4,'primitive cap')
        for g in p['primitives']:assets.vector(g['center_m']);assets.number(g['orientation_z_deg'],-30,30)
    out={'scene_id':sid,'frame':n,'time_seconds':n/FPS,'plan_sha256':plan['plan_sha256'],'base_assembly_sha256':a['assembly_sha256'],
         'instances':parts,'connections':a['connections'],'measurements':m,'force_arrows':arrows,'dimension_lines':measures,
         'rotation_deg':angle,'camera':a['camera'],'state':a['state'],'claim_ids':a['claim_ids'],'pack_sha256':a['pack_sha256'],'limitations':a['limitations'],
         'interpretation':plan['interpretation'],'production_authorized':False,'publication_authorized':False}
    return dict(out,frame_sha256=fingerprint(out))


def step(previous,current):
    check(previous['scene_id']==current['scene_id'] and current['frame']==previous['frame']+1,'nonconsecutive motion')
    check(previous['camera']==current['camera'],'camera discontinuity')
    check(previous['connections']==current['connections'],'connection topology changed')
    check([p['instance_id'] for p in previous['instances']]==[p['instance_id'] for p in current['instances']],'instance topology changed')
    max_delta=0.0;max_size=0.0
    for a,b in zip(previous['instances'],current['instances']):
        check(a['asset_id']==b['asset_id'] and a['material']==b['material'] and set(a['anchors_m'])==set(b['anchors_m']) and len(a['primitives'])==len(b['primitives']),'asset topology changed')
        max_delta=max(max_delta,math.dist(a['origin_m'],b['origin_m']),*(math.dist(a['anchors_m'][k],b['anchors_m'][k]) for k in a['anchors_m']))
        for x,y in zip(a['primitives'],b['primitives']):
            check(x['shape']==y['shape'],'primitive topology changed')
            max_delta=max(max_delta,math.dist(x['center_m'],y['center_m']))
        max_size=max(max_size,*(abs(a['params_m'][k]-b['params_m'][k]) for k in a['params_m']))
        check(abs(a['display_opacity']-b['display_opacity'])<=.02,'opacity jump')
    deg=abs(current['rotation_deg']-previous['rotation_deg'])
    check(max_delta<=.10 and max_size<=.10 and deg<=1.1,'motion step exceeds bounds')
    return max_delta,max_size,deg


def build(plan=None):
    plan=make_plan() if plan is None else verify_plan(plan)
    traces=[]
    for s in plan['scenes']:
        sid=s['scene_id'];prev=None;hs=[];maxima=[0.,0.,0.];connections=instances=arrows=0
        for n in range(FRAMES):
            f=frame(plan,sid,n);hs.append(f['frame_sha256']);connections+=len(f['connections']);instances+=len(f['instances']);arrows+=len(f['force_arrows'])
            if prev is not None:maxima=[max(a,b) for a,b in zip(maxima,step(prev,f))]
            prev=f
        traces.append({'scene_id':sid,'frames':len(hs),'frame_sha256':hs,'trace_sha256':fingerprint(hs),'connection_checks':connections,'instance_states':instances,'force_arrow_states':arrows,
                       'max_anchor_or_center_step_m':maxima[0],'max_parameter_step_m':maxima[1],'max_rotation_step_deg':maxima[2]})
    a={'version':'EI-MOTION-TRACE-1','plan_sha256':plan['plan_sha256'],'asset_report_sha256':plan['asset_report_sha256'],'traces':traces,'total_frames':sum(t['frames'] for t in traces),
       'total_connections':sum(t['connection_checks'] for t in traces),'total_instance_states':sum(t['instance_states'] for t in traces),'independent_review':False,'production_authorized':False,'publication_authorized':False}
    h=fingerprint(a);q={'schema_version':1,'gate_id':GATE,'artifact_sha256':h,'review_kind':'automated_self_check','criteria':[{'id':k,'result':'pass','evidence':'all frames reconstructed from bounded catalog; automated structural check only'} for k in ('catalog_binding','bounded_operations','frame_geometry','continuity','force_measure_binding','no_release')],'status':'pass','release_authorized':False}
    validate_report(q,expected_sha256=h)
    return {'artifact':a,'artifact_sha256':h,'qa':q}


def verify(report):
    check(fingerprint(report)==fingerprint(build()),'motion report changed')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation');r=build();write_new(a.report,r);print(r['artifact_sha256'])

if __name__=='__main__':main()
