"""EI-06.2a: additive SI hydraulic and external-gear teaching components.
Neutral parametric geometry, port topology and ideal pitch-circle kinematics.
No CFD, load calculation, involute validation, CAD manufacturing or release.
"""
import argparse
import math
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path
from .contracts import ROOT, check, load, repository_text_bytes
from .assets import fields, number, vector, load_catalog as legacy_catalog, instantiate as legacy_instance
from .panel import fingerprint, write_new
from .render_benchmark import FRAMES, FPS
from .qa import validate_report

DATA = ROOT/'research/assets/hydromech02.json'
GATE = 'QG-HYDROMECH-EXTENSION'
SCENES = ('hydraulic_branch','gear_pair','gear_idler')
VERSION = 'EI-HYDROMECH-2'
TOL = 1e-8
# Lengths and modules in metres. Teeth are integer counts, not metres.
PIPE = {'inner_radius_m':(.01,.15),'wall_m':(.003,.04),'length_m':(.10,2.)}
BORE = {'inner_radius_m':(.01,.15),'wall_m':(.003,.04)}
BOUNDS = {
    'straight_pipe': PIPE,
    'elbow_90': dict(BORE,bend_radius_m=(.12,1.)),
    'coupling': PIPE,
    'tee': dict(BORE,half_run_m=(.10,.70),branch_length_m=(.10,.70)),
    'gate_valve': PIPE,
    'spur_gear': {'teeth':(16,72),'module_m':(.005,.04),'face_width_m':(.015,.12)},
}
CLAIMS = [
    {'id':'HM-VALVE-01','claim_pt':'Uma válvula gaveta idealizada pode liberar ou interromper a passagem. Posição parcial não determina vazão.','source':'https://engineeringlibrary.org/reference/valves-doe-handbook','source_detail':'US DOE, Mechanical Science, DOE-HDBK-1018/1-93, Gate Valves (reproduced by Engineering Library)','status':'preliminary_source_checked_specialist_pending'},
    {'id':'HM-GEAR-01','claim_pt':'Em engrenagens cilíndricas externas ideais, a velocidade angular é inversamente proporcional ao número de dentes; o sentido se inverte a cada contato externo.','source':'https://www.cs.cmu.edu/~rapidproto/mechanisms/chpt7.html','source_detail':'Carnegie Mellon University, Introduction to Mechanisms, chapter 7, ordinary gear trains §7.6.1','status':'preliminary_source_checked_specialist_pending'},
    {'id':'HM-GEAR-02','claim_pt':'Uma intermediária simples cancela na razão de módulos das velocidades, mas altera o sentido de saída; não é uma transmissão composta.','source':'https://www.cs.cmu.edu/~rapidproto/mechanisms/chpt7.html','source_detail':'Carnegie Mellon University, Introduction to Mechanisms, chapter 7, §7.6.1','status':'preliminary_source_checked_specialist_pending'},
    {'id':'HM-GEAR-03','claim_pt':'No modelo nominal sem deslocamento de perfil, d = m z e círculos primitivos externos são tangentes.','source':'https://khkgears.net/new/gear_knowledge/the-first-step-of-mechanism-design-using-gears/','source_detail':'KHK, mechanism design using gears, parameters determining gear shape; nominal model','status':'preliminary_source_checked_specialist_pending'},
]
COLORS={'pipe':[.30,.67,.80,.26],'coupling':[.57,.68,.78,.65],'gate':[.97,.62,.16,1.], 'bronze':[.86,.51,.17,1.], 'gear_blue':[.23,.65,.82,1.], 'gear_gray':[.52,.62,.72,1.], 'shaft':[.38,.49,.60,1.]}


def catalog_spec():
    return {'version':VERSION,'units':'m','coordinates':'right_handed_z_up','parent_catalog_id':'EI-ASSETS-01','materials':COLORS,
            'assets':[{'id':i,'version':1,'parameter_bounds':{k:list(v) for k,v in b.items()},'origin':'project_procedural','license_status':'internal_use_distribution_review_pending'} for i,b in BOUNDS.items()],
            'claims':CLAIMS,'sources_accessed':'2026-12-09','production_authorized':False,'publication_authorized':False}


def catalog(path=DATA):
    c=load(path);check(fingerprint(c)==fingerprint(catalog_spec()),'extension catalog changed; explicit new version required');return c


def add(a,b):return [x+y for x,y in zip(a,b)]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def rz(v,a):
    c,s=math.cos(a),math.sin(a);return [c*v[0]-s*v[1],s*v[0]+c*v[1],v[2]]
def near(a,b):return math.dist(a,b)<=TOL
def port(xyz,n,r):return {'position_m':xyz,'outward':n,'inner_radius_m':r}


def tube(path,r,w):
    """Planar centerline with annular end faces, not pressure-rated piping."""
    return {'shape':'hollow_sweep','path_m':path,'inner_radius_m':r,'outer_radius_m':r+w,'sides':48}


def construct(asset,instance,params,origin=(0.,0.,0.),yaw_deg=0):
    check(isinstance(asset,str) and asset in BOUNDS,'unknown extension generator')
    check(isinstance(instance,str) and re.fullmatch(r'[a-z][a-z0-9_]{0,39}',instance),'invalid instance ID')
    fields(params,BOUNDS[asset]);p={}
    for k,b in BOUNDS[asset].items():
        v=params[k];check(k!='teeth' or type(v) is int,'teeth must be integer');p[k]=int(number(v,*b)) if k=='teeth' else number(v,*b)
    xyz=vector(list(origin));yaw=math.radians(number(yaw_deg,-360,360));prim=[];ports={};meta={}
    if asset=='spur_gear':
        n,m,w=(p[k] for k in ('teeth','module_m','face_width_m'));r=m*n/2
        check(r<=1.2 and w<=r,'gear outside envelope');root=r-1.25*m;tip=r+m
        # Trapezoidal teaching teeth, deliberately not an involute or contact-certified profile.
        polygon=[]
        for j in range(n):
            for off,rr in ((-.5,root),(-.27,root),(-.16,tip),(.16,tip),(.27,root)):
                a=2*math.pi*(j+off)/n;polygon.append([rr*math.cos(a),rr*math.sin(a)])
        prim=[{'shape':'gear_extrusion','outline_xy_m':polygon,'face_width_m':w}]
        meta={'pitch_radius_m':r,'root_radius_m':root,'tip_radius_m':tip,'teeth':n,'module_m':m,'profile':'schematic_trapezoid_not_involute'}
    else:
        r,w=p['inner_radius_m'],p['wall_m'];ro=r+w
        check(w<r,'wall consumes bore envelope')
        if asset=='elbow_90':
            b=p['bend_radius_m'];check(b>2*ro,'bend radius too small for swept envelope')
            path=[[b*math.sin(math.pi*i/64),b*(1-math.cos(math.pi*i/64)),0.] for i in range(33)]
            prim=[dict(tube(path,r,w),end_tangents_xy=[[1.,0.],[0.,1.]])];ports={'in':port([0.,0.,0.],[-1.,0.,0.],r),'out':port([b,b,0.],[0.,1.,0.],r)}
            meta={'centerline_length_m':math.pi*b/2,'bend_radius_m':b,'bend_angle_deg':90}
        elif asset=='tee':
            h,l=p['half_run_m'],p['branch_length_m'];check(min(h,l)>ro,'tee outlets too short')
            prim=[tube([[-h,0.,0.],[h,0.,0.]],r,w),tube([[0.,0.,0.],[0.,l,0.]],r,w)]
            ports={'in':port([-h,0.,0.],[-1.,0.,0.],r),'out':port([h,0.,0.],[1.,0.,0.],r),'branch':port([0.,l,0.],[0.,1.,0.],r)}
            meta={'branch_angle_deg':90,'joint':'intersecting_shells_schematic_not_boolean_union'}
        else:
            l=p['length_m'];check(l>2*ro,'straight component too short');prim=[tube([[0.,0.,0.],[l,0.,0.]],r,w)]
            ports={'in':port([0.,0.,0.],[-1.,0.,0.],r),'out':port([l,0.,0.],[1.,0.,0.],r)}
            meta={'centerline_length_m':l}
            if asset=='coupling':
                prim.append(tube([[0.,0.,0.],[l,0.,0.]],ro,w*.5));meta['joint']='schematic_sleeve_no_thread_or_seal'
            if asset=='gate_valve':
                meta.update({'gate_center_x_m':l/2,'gate_size_m':[min(l/4,.025),2.2*r,2.2*r],'stroke_m':2.25*r,'state_model':'ideal_isolation_only'})
    return {'instance_id':instance,'asset_id':asset,'version':1,'params':p,'origin_m':xyz,'yaw_deg':float(yaw_deg),'geometry':prim,
            'ports':{k:port(add(xyz,rz(v['position_m'],yaw)),rz(v['outward'],yaw),v['inner_radius_m']) for k,v in ports.items()},'meta':meta}


def connection(parts,left,right):
    check(isinstance(left,list) and isinstance(right,list) and len(left)==len(right)==2 and all(isinstance(x,str) for x in left+right) and left[0]!=right[0],'invalid port reference')
    by={p['instance_id']:p for p in parts};check(len(by)==len(parts),'duplicate component identity')
    for i,k in (left,right):check(i in by and k in by[i]['ports'],'unknown port')
    a,b=(by[i]['ports'][k] for i,k in (left,right))
    check(near(a['position_m'],b['position_m']),'port gap')
    check(near(a['outward'],[-v for v in b['outward']]),'port directions not opposed')
    check(abs(a['inner_radius_m']-b['inner_radius_m'])<=TOL,'bore mismatch; reducer required')
    return {'left':left,'right':right,'kind':'coincident_opposed_equal_bore','tolerance_m':TOL}


def hydraulic():
    b={'inner_radius_m':.06,'wall_m':.012};parts=[]
    def part(asset,i,xy,yaw=0,**p):parts.append(construct(asset,i,dict(b,**p),[*xy,0.],yaw))
    part('straight_pipe','feed',[-1.45,0],length_m=.68)
    part('coupling','sleeve',[-.77,0],length_m=.17)
    part('tee','tee',[-.38,0],half_run_m=.22,branch_length_m=.22)
    part('elbow_90','elbow',[-.16,0],bend_radius_m=.50)
    part('straight_pipe','main_out',[.34,.50],90,length_m=.62)
    part('gate_valve','valve',[-.38,.22],90,length_m=.40)
    part('straight_pipe','branch_out',[-.38,.62],90,length_m=.50)
    pairs=[('feed','out','sleeve','in'),('sleeve','out','tee','in'),('tee','out','elbow','in'),('elbow','out','main_out','in'),('tee','branch','valve','in'),('valve','out','branch_out','in')]
    joins=[connection(parts,list(x[:2]),list(x[2:])) for x in pairs]
    used=[tuple(j[k]) for j in joins for k in ('left','right')];check(len(set(used))==len(used),'port multiply connected')
    free={(p['instance_id'],k) for p in parts for k in p['ports']}-set(used)
    check(free=={('feed','in'),('main_out','out'),('branch_out','out')},'unexpected dangling port')
    return {'parts':parts,'connections':joins,'source':['feed','in'],'outlets':[['main_out','out'],['branch_out','out']]}


def reachable(network,opening):
    v=number(opening,0,1);graph=defaultdict(set)
    def edge(a,b):graph[a].add(b);graph[b].add(a)
    for j in network['connections']:edge(tuple(j['left']),tuple(j['right']))
    # At intermediate position deliberately do not infer available bore/flow on this branch.
    for p in network['parts']:
        if p['asset_id']=='gate_valve' and v!=1:continue
        ks=[(p['instance_id'],k) for k in p['ports']]
        for k in ks[1:]:edge(ks[0],k)
    seen=set();todo=[tuple(network['source'])]
    while todo:
        a=todo.pop()
        if a in seen:continue
        seen.add(a);todo.extend(graph[a]-seen)
    return {o[0]:('indeterminate_transition' if o[0]=='branch_out' and 0<v<1 else 'path_available' if tuple(o) in seen else 'isolated_ideal') for o in network['outlets']}


def train(teeth):
    check(isinstance(teeth,(tuple,list)) and 2<=len(teeth)<=5,'train length');parts=[];meshes=[];y=0.;previous=None
    for n in teeth:
        p=construct('spur_gear',f'g{len(parts)+1}',{'teeth':n,'module_m':.02,'face_width_m':.055},[0.,0.,0.])
        r=p['meta']['pitch_radius_m']
        if previous:y+=previous['meta']['pitch_radius_m']+r
        p['origin_m']=[0.,y,0.];parts.append(p)
        if previous:meshes.append(mesh(previous,p))
        previous=p
    # Adjacent external pitch circles tangent; nonadjacent envelope does not touch.
    for i,a in enumerate(parts):
        for b in parts[i+2:]:check(math.dist(a['origin_m'],b['origin_m'])>a['meta']['tip_radius_m']+b['meta']['tip_radius_m'],'nonadjacent gears overlap')
    # Existing v1 round-member is reused as a shaft, not copied or modified.
    c=legacy_catalog();shafts=[legacy_instance(c,'round_member',f'shaft{i+1}',{'radius_m':.022,'length_m':.14},'steel',add(p['origin_m'],[0.,0.,-.07])) for i,p in enumerate(parts)]
    return {'parts':parts,'meshes':meshes,'legacy_shafts':shafts}


def mesh(a,b):
    x,y=a['meta'],b['meta'];check(a['asset_id']==b['asset_id']=='spur_gear' and a['instance_id']!=b['instance_id'],'invalid gear pair')
    check(abs(x['module_m']-y['module_m'])<=TOL and abs(a['origin_m'][2]-b['origin_m'][2])<=TOL,'module/plane mismatch')
    d=math.dist(a['origin_m'],b['origin_m']);check(abs(d-x['pitch_radius_m']-y['pitch_radius_m'])<=TOL,'pitch circles not tangent')
    return {'driver':a['instance_id'],'driven':b['instance_id'],'center_distance_m':d,'ratio_signed':-x['teeth']/y['teeth'],'kind':'external_nominal_pitch_contact_not_tooth_contact'}


def gear_state(assembly,n,rpm=20.):
    t=n/FPS;parts=assembly['parts'];angles=[];speeds=[];phase=0.;speed=number(rpm,-30,30)
    for i,g in enumerate(parts):
        z=g['meta']['teeth']
        if i:
            old=parts[i-1];oz=old['meta']['teeth'];bearing=math.atan2(g['origin_m'][1]-old['origin_m'][1],g['origin_m'][0]-old['origin_m'][0])
            # At pitch line, one tooth phase faces the other's gap. Kinematic
            # phase relation is exact; stylized tooth surfaces are not certified.
            phase=bearing+math.pi-(math.pi-oz*(bearing-phase))/z
            speed*= -oz/z
        theta=phase+speed*2*math.pi*t/60
        angles.append(theta);speeds.append(speed)
    for i,j in enumerate(assembly['meshes']):
        a,b=parts[i:i+2];check(mesh(a,b)==j,'mesh changed');z1,z2=a['meta']['teeth'],b['meta']['teeth'];bearing=math.atan2(b['origin_m'][1]-a['origin_m'][1],b['origin_m'][0]-a['origin_m'][0]);check(abs(z1*speeds[i]+z2*speeds[i+1])<TOL,'pitch velocity mismatch')
        err=math.remainder(z1*(bearing-angles[i])+z2*(bearing+math.pi-angles[i+1])-math.pi,2*math.pi);check(abs(err)<TOL,'tooth phase mismatch')
    return {'time_s':t,'angles_rad':angles,'rpm':speeds,'teeth':[p['meta']['teeth'] for p in parts],'output_to_input_signed':math.prod(j['ratio_signed'] for j in assembly['meshes']),'reduction_magnitude':parts[-1]['meta']['teeth']/parts[0]['meta']['teeth']}


def make_plan():
    c=catalog();prior={p:hashlib.sha256(repository_text_bytes(ROOT/p)).hexdigest() for p in ('research/assets/catalog01.json','research/assets/preview01.json','research/assets/motion_trace01.json','research/assets/motion_media01.json','research/render/benchmark01.json')}
    a={'version':VERSION,'catalog_sha256':fingerprint(c),'previous_evidence_file_sha256':prior,'implementation_sha256':{p:hashlib.sha256(repository_text_bytes(ROOT/p)).hexdigest() for p in ('src/ei/hydromech.py','src/ei/hydromech_worker.py')},'fps':FPS,'frames_per_scene':FRAMES,'scenes':{'hydraulic_branch':hydraulic(),'gear_pair':train([18,36]),'gear_idler':train([18,27,36])},'claim_ids':{'hydraulic_branch':['HM-VALVE-01'],'gear_pair':['HM-GEAR-01','HM-GEAR-03'],'gear_idler':['HM-GEAR-01','HM-GEAR-02','HM-GEAR-03']},'production_authorized':False,'publication_authorized':False}
    return dict(a,plan_sha256=fingerprint(a))


def verify_plan(p):
    check(fingerprint(p)==fingerprint(make_plan()),'plan changed');return p


def frame(plan,sid,n):
    check(type(n) is int and 0<=n<FRAMES and sid in SCENES,'invalid frame/scene');a=plan['scenes'][sid]
    if sid=='hydraulic_branch':
        # Explicit stable end states and smooth illustrative transition.
        for j in a['connections']:check(connection(a['parts'],j['left'],j['right'])==j,'port changed')
        u=min(1.,max(0.,(n-20)/49));opening=1-u*u*(3-2*u)
        g=next(p for p in a['parts'] if p['asset_id']=='gate_valve');m=g['meta'];lift=opening*m['stroke_m'];r=g['params']['inner_radius_m']
        check(m['gate_size_m'][1]>=2*r and m['gate_size_m'][2]>=2*r,'closed gate does not cover bore')
        if opening==1:check(lift-m['gate_size_m'][2]/2>=r,'gate not clear of bore')
        s={'opening_fraction':opening,'gate_lift_m':lift,'gate_center_m':add(g['origin_m'],rz([m['gate_center_x_m'],0.,lift],math.radians(g['yaw_deg']))),'outlet_paths':reachable(a,opening),'flow_rate_m3_s':None,'pressure_drop_pa':None}
    else:s=gear_state(a,n)
    f={'scene_id':sid,'frame':n,'state':s,'production_authorized':False};return dict(f,frame_sha256=fingerprint(f))


def build(plan=None):
    p=verify_plan(plan) if plan is not None else make_plan();rows=[]
    for sid in SCENES:
        fs=[frame(p,sid,n) for n in range(FRAMES)];a=p['scenes'][sid];maximum=0.
        if sid=='hydraulic_branch':
            for x,y in zip(fs,fs[1:]):
                d=x['state']['gate_lift_m']-y['state']['gate_lift_m'];check(-TOL<=d<=.005,'gate discontinuity');maximum=max(maximum,d)
            check(fs[0]['state']['outlet_paths']=={'main_out':'path_available','branch_out':'path_available'} and fs[-1]['state']['outlet_paths']=={'main_out':'path_available','branch_out':'isolated_ideal'},'isolation semantics')
        else:
            for x,y in zip(fs,fs[1:]):
                for j,(v,w) in enumerate(zip(x['state']['angles_rad'],y['state']['angles_rad'])):
                    delta=w-v;expected=x['state']['rpm'][j]*2*math.pi/60/FPS;check(abs(delta-expected)<=TOL,'gear discontinuity');maximum=max(maximum,abs(delta))
        hashes=[f['frame_sha256'] for f in fs];rows.append({'scene_id':sid,'frame_hashes':hashes,'trace_sha256':fingerprint(hashes),'first':fs[0],'last':fs[-1],'max_step':maximum,'step_unit':'m' if sid=='hydraulic_branch' else 'rad','connection_checks_per_frame':len(a.get('connections',a.get('meshes',[])))})
    a={'version':VERSION,'plan':p,'traces':rows,'total_frames':FRAMES*len(rows),'total_port_pair_checks':len(p['scenes']['hydraulic_branch']['connections']),'total_mesh_pairs':sum(len(p['scenes'][s]['meshes']) for s in SCENES[1:]),'port_checks_all_frames':FRAMES*len(p['scenes']['hydraulic_branch']['connections']),'mesh_checks_all_frames':FRAMES*sum(len(p['scenes'][s]['meshes']) for s in SCENES[1:]),'new_component_types':len(BOUNDS),'legacy_asset_reused':'round_member','independent_review':False,'production_authorized':False,'publication_authorized':False,'limitations':['Ideal binary path availability, no flow or leakage prediction.','Nominal pitch kinematics; teeth are schematic, not involute/contact/load certified.','New claims are preliminary, not added to approved narrative packs.']}
    h=fingerprint(a);q={'schema_version':1,'gate_id':GATE,'artifact_sha256':h,'review_kind':'automated_self_check','criteria':[{'id':i,'result':'pass','evidence':'deterministic local geometry, topology and kinematics self-check; independent review pending'} for i in ('catalog_version','port_geometry','isolation_semantics','pitch_kinematics','frame_continuity','no_release')],'status':'pass','release_authorized':False};validate_report(q,expected_sha256=h);return {'artifact':a,'artifact_sha256':h,'qa':q}


def verify(report):
    check(fingerprint(report)==fingerprint(build()),'extension report changed');return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path,required=True);a=p.parse_args();from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation');write_new(a.report,build())

if __name__=='__main__':main()
