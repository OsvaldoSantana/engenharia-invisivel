"""EI-06.1a: bounded procedural component catalog and science-bound assemblies.

Metres, right-handed Z-up, translation only. Not CAD, simulation or SceneManifest.
No external model paths, scripts, textures, inference or release authorization.
"""
import argparse
from collections import Counter
from math import isfinite, isclose, pi, sqrt
from pathlib import Path
import hashlib
import re
from .contracts import ROOT, check, load, repository_text_bytes
from .panel import fingerprint, write_new
from .render_benchmark import make_plan, state, FRAMES
from .qa import validate_report

DATA = ROOT/'research/assets/catalog01.json'
GATE = 'QG-PROCEDURAL-ASSET-CATALOG'
# Implementation, not a generator DSL: exact parameter names and hard safety caps.
PARAMS = {
    'plate': {'width_m','depth_m','thickness_m'},
    'open_tank': {'width_m','depth_m','height_m','wall_m'},
    'liquid_block': {'width_m','depth_m','height_m'},
    'round_member': {'radius_m','length_m'},
    'fluid_link': {'radius_m','length_m'},
    'door_leaf': {'width_m','height_m','thickness_m'},
    'hinge_pin': {'radius_m','length_m'},
    'marker': {'radius_m'},
}
MATERIALS = frozenset({'steel','support','water','brass','wood'})
FRAMES_SAMPLE = (0, FRAMES//2, FRAMES-1)


def fields(x, names):
    check(isinstance(x,dict) and set(x)==set(names),'unexpected asset fields')


def number(x, low, high):
    check(type(x) in (int,float) and isfinite(x) and low<=x<=high,'invalid bounded SI number')
    return float(x)


def vector(x, low=-20, high=20):
    check(isinstance(x,list) and len(x)==3,'expected XYZ list')
    return [number(v,low,high) for v in x]


def load_catalog(path=DATA):
    c=load(path)
    fields(c,{'schema_version','catalog_id','units','coordinate_system','materials','assets','production_authorized','publication_authorized'})
    check(type(c['schema_version']) is int and c['schema_version']==1 and c['catalog_id']=='EI-ASSETS-01' and c['units']=='m' and c['coordinate_system']=='right_handed_z_up','catalog version/units changed')
    check(c['production_authorized'] is False and c['publication_authorized'] is False,'draft catalog only')
    fields(c['materials'],MATERIALS)
    for m in c['materials'].values():
        fields(m,{'rgb','opacity'}); vector(m['rgb'],0,1); number(m['opacity'],.05,1)
    check(isinstance(c['assets'],list) and len(c['assets'])==len(PARAMS),'asset coverage mismatch')
    seen=set()
    for a in c['assets']:
        fields(a,{'asset_id','version','label_pt','generator','parameter_bounds_m','materials','origin','license_status'})
        i=a['asset_id'];check(isinstance(i,str) and i in PARAMS and i not in seen and a['generator']==i,'unknown/duplicate generator');seen.add(i)
        check(type(a['version']) is int and a['version']==1 and isinstance(a['label_pt'],str) and 0<len(a['label_pt'].strip())<=100,'invalid asset version/label')
        check(a['origin']=='project_procedural' and a['license_status']=='internal_use_distribution_review_pending','origin/license mismatch')
        fields(a['parameter_bounds_m'],PARAMS[i])
        for bounds in a['parameter_bounds_m'].values():
            check(isinstance(bounds,list) and len(bounds)==2,'invalid parameter bounds')
            lo,hi=[number(v,.001,10) for v in bounds];check(lo<=hi,'reversed parameter bounds')
        m=a['materials'];check(isinstance(m,list) and m and all(isinstance(v,str) and v in MATERIALS for v in m) and len(set(m))==len(m),'invalid material allowlist')
    check(seen==set(PARAMS),'incomplete catalog')
    return c


def _sum(a,b):return [x+y for x,y in zip(a,b)]


def _box(center,size):return {'shape':'box','center_m':center,'size_m':size}


def _cyl(center,r,l,axis='z'):return {'shape':'cylinder','center_m':center,'radius_m':r,'length_m':l,'axis':axis,'resolution':64}


def _sphere(center,r):return {'shape':'sphere','center_m':center,'radius_m':r,'resolution':32}


def _geometry(asset,p):
    """Return local primitives and explicit attachment/reference points."""
    if asset=='plate':
        w,d,t=(p[k] for k in ('width_m','depth_m','thickness_m'))
        return [_box([0,0,-t/2],[w,d,t])], {'top':[0,0,0]}
    if asset=='open_tank':
        w,d,h,t=(p[k] for k in ('width_m','depth_m','height_m','wall_m'))
        check(2*t<min(w,d) and t<h,'tank walls consume interior')
        # Open top/front and shortened right wall: didactic cutaway, not a watertight mesh.
        return [_box([0,0,-t/2],[w+2*t,d+2*t,t]),_box([0,d/2+t/2,h/2],[w+2*t,t,h]),
                _box([-w/2-t/2,0,h/2],[t,d,h]),_box([w/2+t/2,d/4,h/2],[t,d/2,h])],{'floor':[0,0,0],'datum':[0,-d/2,0]}
    if asset=='liquid_block':
        w,d,h=(p[k] for k in ('width_m','depth_m','height_m'))
        return [_box([0,0,h/2],[w,d,h])],{'bottom':[0,0,0],'surface':[0,0,h]}
    if asset in ('round_member','hinge_pin'):
        r,l=(p[k] for k in ('radius_m','length_m'))
        return [_cyl([0,0,l/2],r,l)],{'bottom':[0,0,0],'top':[0,0,l],'mid_axis':[0,0,l/2]}
    if asset=='fluid_link':
        r,l=(p[k] for k in ('radius_m','length_m'));check(2*r<l,'invalid short link')
        return [_cyl([l/2,0,0],r,l,'x')],{'inlet':[0,0,0],'outlet':[l,0,0]}
    if asset=='door_leaf':
        w,d,h=(p[k] for k in ('width_m','thickness_m','height_m'))
        return [_box([w/2,d/2,h/2],[w,d,h])],{'pivot':[0,0,0],'free_edge':[w,0,h/2]}
    if asset=='marker':return [_sphere([0,0,0],p['radius_m'])],{'point':[0,0,0]}
    raise ValueError('unsupported generator')


def instantiate(catalog, asset, instance, params, material, origin):
    check(isinstance(instance,str) and re.fullmatch(r'[a-z][a-z0-9_]{0,39}',instance),'invalid instance ID')
    check(isinstance(asset,str) and asset in PARAMS,'unknown asset')
    a=next(x for x in catalog['assets'] if x['asset_id']==asset)
    check(isinstance(material,str) and material in a['materials'],'material not allowed');fields(params,PARAMS[asset])
    p={k:number(params[k],*a['parameter_bounds_m'][k]) for k in sorted(params)};origin=vector(origin)
    primitives,anchors=_geometry(asset,p)
    for g in primitives:g['center_m']=_sum(origin,g['center_m'])
    return {'instance_id':instance,'asset_id':asset,'asset_version':a['version'],'params_m':p,'origin_m':origin,'material':material,
            'primitives':primitives,'anchors_m':{k:_sum(origin,v) for k,v in anchors.items()}}


def connection(instances, left, right):
    """Coincident datum check, not an engineering joint or collision certificate."""
    check(isinstance(left,list) and isinstance(right,list) and len(left)==len(right)==2 and all(isinstance(v,str) for v in left+right) and left[0]!=right[0],'invalid connection endpoints')
    by={x['instance_id']:x for x in instances};check(len(by)==len(instances),'duplicate instances')
    for i,a in (left,right):check(i in by and a in by[i]['anchors_m'],'unknown connection anchor')
    a,b=(by[i]['anchors_m'][k] for i,k in (left,right));check(all(isclose(x,y,rel_tol=0,abs_tol=1e-9) for x,y in zip(a,b)),'connection gap')
    return {'left':left,'right':right,'kind':'coincident_datum','tolerance_m':1e-9}


def assembly(catalog, scene, frame):
    st=state(scene,frame); i,o=st['inputs'],st['outputs']; sid=scene['scene_id'];parts=[];joins=[]
    def add(asset,instance,p,m,xyz):
        parts.append(instantiate(catalog,asset,instance,p,m,xyz))
    def join(a,k,b,l):joins.append(connection(parts,[a,k],[b,l]))
    if sid=='pressure':
        # The pressure datum is the interior floor, free surface at h, equal metre scale.
        add('plate','base',dict(width_m=2.5,depth_m=1.9,thickness_m=.12),'support',[0,0,-.08])
        add('open_tank','tank',dict(width_m=1.7,depth_m=1.2,height_m=3.4,wall_m=.08),'steel',[0,0,0])
        add('liquid_block','water',dict(width_m=1.7,depth_m=1.2,height_m=i['h_m']),'water',[0,0,0])
        add('marker','datum',dict(radius_m=.055),'brass',[0,-.6,0]);join('tank','floor','water','bottom');join('tank','datum','datum','point')
        check(i['h_m']<=3.4,'water exceeds tank')
        measures={'depth_m':i['h_m'],'pressure_pa':o['p_pa']}
        camera={'position_m':[4,-7,4.3],'target_m':[0,0,1.65],'parallel_scale_m':2.05}
        note='Static open reservoir; cutaway, not a watertight tank or actual flow.'
    elif sid=='lever':
        add('plate','base',dict(width_m=1.35,depth_m=.55,thickness_m=.07),'support',[.40,0,-.05])
        add('door_leaf','door',dict(width_m=.9,height_m=2,thickness_m=.045),'wood',[0,0,0])
        add('hinge_pin','hinge',dict(radius_m=.022,length_m=2),'steel',[0,0,0]);join('door','pivot','hinge','bottom')
        add('marker','force_point',dict(radius_m=.035),'brass',[i['r_m'],0,1]);check(i['r_m']<=.9,'point outside door')
        measures={'lever_arm_m':i['r_m'],'torque_nm':o['torque_nm'],'force_n':i['force_n'],'angle_deg':i['angle_deg']}
        camera={'position_m':[2,-5,3],'target_m':[.43,0,1],'parallel_scale_m':1.21}
        note='Fixed door, perpendicular force at comparison points; no hinge friction or door motion.'
    elif sid=='pistons':
        r1,r2=sqrt(i['area1_m2']/pi),sqrt(i['area2_m2']/pi);x1,x2=-.12,.12;h=.12;z=.02
        add('plate','base',dict(width_m=.40,depth_m=.21,thickness_m=.012),'support',[0,0,0])
        for n,x,r in ((1,x1,r1),(2,x2,r2)):
            add('round_member',f'foot{n}',dict(radius_m=r+.004,length_m=z),'steel',[x,0,0])
            add('round_member',f'fluid{n}',dict(radius_m=r,length_m=h),'water',[x,0,z]);join(f'foot{n}','top',f'fluid{n}','bottom')
            add('round_member',f'piston{n}',dict(radius_m=r,length_m=.008),'brass',[x,0,z+h]);join(f'fluid{n}','top',f'piston{n}','bottom')
            add('round_member',f'rod{n}',dict(radius_m=r*.35,length_m=.06),'steel',[x,0,z+h+.008]);join(f'piston{n}','top',f'rod{n}','bottom')
        # Link intersects the liquid columns intentionally to avoid an open seam.
        # The anchors are axial datums, not pressure-rated pipe flange faces.
        add('fluid_link','link',dict(radius_m=.003,length_m=x2-x1),'water',[x1,0,z+h/2]);join('fluid1','mid_axis','link','inlet');join('link','outlet','fluid2','mid_axis')
        measures={'area1_m2':i['area1_m2'],'area2_m2':i['area2_m2'],'force2_n':o['force2_n'],'travel2_m':o['travel2_m'],'work1_j':o['work1_j'],'work2_j':o['work2_j']}
        camera={'position_m':[.42,-.80,.45],'target_m':[0,0,.105],'parallel_scale_m':.235}
        note='Ideal equal-elevation comparison; relative piston areas exact, strokes not animated; intentional fluid overlap.'
    else:raise ValueError('unknown assembly')
    check(len(parts)<=16 and len({p['instance_id'] for p in parts})==len(parts),'assembly resource/identity limit')
    a={'scene_id':sid,'frame':frame,'candidate_id':scene['candidate_id'],'pack_sha256':scene['pack_sha256'],'claim_ids':scene['claim_ids'],
       'state':st,'instances':parts,'connections':joins,'measurements':measures,'camera':camera,'limitations':scene['limitations'],'geometry_note':note,
       'production_authorized':False,'publication_authorized':False}
    return dict(a,assembly_sha256=fingerprint(a))


def build():
    catalog=load_catalog();plan=make_plan();assemblies=[assembly(catalog,s,f) for s in plan['scenes'] for f in FRAMES_SAMPLE]
    counts=Counter(p['asset_id'] for a in assemblies for p in a['instances']);check(set(counts)==set(PARAMS),'unused catalog component')
    a={'version':'EI-ASSETS-1','catalog':catalog,'catalog_sha256':fingerprint(catalog),'benchmark_plan_sha256':plan['plan_sha256'],
       'implementation_sha256':hashlib.sha256(repository_text_bytes(Path(__file__))).hexdigest(),'assemblies':assemblies,
       'asset_instance_counts':dict(counts),'unique_assets':len(counts),'instance_count':sum(counts.values()),
       'primitive_count':sum(len(p['primitives']) for a in assemblies for p in a['instances']),
       'connection_count':sum(len(a['connections']) for a in assemblies),'independent_visual_review':False,'engine_comparison_complete':False,
       'production_authorized':False,'publication_authorized':False}
    h=fingerprint(a)
    criteria=['catalog_bounds','origin_materials','science_binding','geometry_connections','reusable_instances','no_release']
    q={'schema_version':1,'gate_id':GATE,'artifact_sha256':h,'review_kind':'automated_self_check',
       'criteria':[{'id':k,'result':'pass','evidence':'validated by deterministic catalog and assembly builder; not independent visual or scientific approval'} for k in criteria],
       'status':'pass','release_authorized':False}
    validate_report(q,expected_sha256=h)
    return {'artifact':a,'artifact_sha256':h,'qa':q}


def verify(report):
    check(isinstance(report,dict),'asset report required')
    check(fingerprint(report)==fingerprint(build()),'asset catalog/assembly report changed')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',required=True,type=Path);a=p.parse_args()
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation')
    report=build();write_new(a.report,report);print(report['artifact_sha256'])

if __name__=='__main__':main()
