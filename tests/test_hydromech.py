"""Additive catalog, SI topology, pitch kinematics and media-evidence controls."""
import copy
import json
import math
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from ei import hydromech as h
from ei import hydromech_evidence as e
from ei.hydromech_worker import sweep_mesh, gear_mesh
from ei.assets import build as old_assets
from ei.motion import build as old_motion
from ei.contracts import ContractError, ROOT, load
from ei.panel import fingerprint
from ei.qa import validate_report


def verify_closed(test,points,faces):
    edges=Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1]));test.assertTrue(all(len(set(f))==len(f) and all(0<=x<len(points) for x in f) for f in faces));test.assertTrue(all(v==2 for v in edges.values()))
    # Nonzero polygon area and finite vertices. Manifold edge count isn't CAD/contact approval.
    for f in faces:
        a=points[f[0]];b=points[f[1]];c=points[f[2]];u=h.sub(b,a);v=h.sub(c,a);cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];test.assertGreater(sum(x*x for x in cross),1e-24)
    test.assertTrue(all(math.isfinite(x) for p in points for x in p))


class HydromechTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p=h.make_plan();cls.r=h.build(cls.p)
    def test_catalog_scope_and_frozen_metadata(self):
        self.assertEqual(h.catalog(),h.catalog_spec());self.assertEqual(len(h.catalog()['assets']),6);self.assertEqual(len(h.CLAIMS),4);self.assertTrue(all('pending' in x['status'] for x in h.CLAIMS));self.assertFalse(self.r['artifact']['production_authorized'])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'catalog.json';c=h.catalog();c['assets'][0]['parameter_bounds']['length_m']=[0,100];p.write_text(json.dumps(c),encoding='utf-8')
            with self.assertRaises(ContractError):h.catalog(p)
    def test_component_limits(self):
        b=dict(inner_radius_m=.06,wall_m=.012,length_m=.4)
        for a,p in [('unknown',b),('straight_pipe',dict(b,length_m=.01)),('straight_pipe',dict(b,wall_m=.15)),('straight_pipe',dict(b,inner_radius_m=True)),('straight_pipe',dict(b,wall_m=float('nan'))),('straight_pipe',dict(b,cmd='exec')),('elbow_90',{'inner_radius_m':.10,'wall_m':.02,'bend_radius_m':.12}),('spur_gear',{'teeth':18.,'module_m':.02,'face_width_m':.055}),('spur_gear',{'teeth':73,'module_m':.02,'face_width_m':.055})]:
            with self.subTest(a=a,p=p),self.assertRaises(ContractError):h.construct(a,'part',p)
    def test_pipe_sweeps_are_closed_and_annular(self):
        n=self.p['scenes']['hydraulic_branch'];self.assertEqual(len(n['parts']),7)
        for part in n['parts']:
            for g in part['geometry']:
                points,faces=sweep_mesh(g);verify_closed(self,points,faces);s=g['sides'];k=len(g['path_m']);self.assertEqual(len(points),2*k*s)
                for layer,r in enumerate((g['outer_radius_m'],g['inner_radius_m'])):
                    for i,p in enumerate(g['path_m']):
                        self.assertTrue(all(abs(math.dist(p,v)-r)<1e-9 for v in points[(layer*k+i)*s:(layer*k+i+1)*s]))
    def test_elbow_endpoint_planes_and_arc(self):
        p=next(x for x in self.p['scenes']['hydraulic_branch']['parts'] if x['asset_id']=='elbow_90');g=p['geometry'][0];r=p['params']['bend_radius_m'];pts,_=sweep_mesh(g);n=g['sides'];k=len(g['path_m']);self.assertAlmostEqual(p['meta']['centerline_length_m'],math.pi*r/2)
        self.assertTrue(all(abs(v[0])<1e-9 for v in pts[:n]));self.assertTrue(all(abs(v[1]-r)<1e-9 for v in pts[(k-1)*n:k*n]));self.assertTrue(all(abs(math.hypot(x,y-r)-r)<1e-9 for x,y,z in g['path_m']))
    def test_port_gap_direction_bore_duplicate(self):
        a=self.p['scenes']['hydraulic_branch'];j=a['connections'][0];h.connection(a['parts'],j['left'],j['right'])
        for edit in (lambda b:b.update(position_m=[0,0,0]),lambda b:b.update(outward=[1.,0.,0.]),lambda b:b.update(inner_radius_m=.09)):
            ps=copy.deepcopy(a['parts']);edit(ps[1]['ports']['in'])
            with self.assertRaises(ContractError):h.connection(ps,j['left'],j['right'])
        with self.assertRaises(ContractError):h.connection(a['parts']+[a['parts'][0]],j['left'],j['right'])
    def test_isolation_and_unknown_midstroke(self):
        p=self.p;last=1.;open_count=closed_count=trans_count=0
        for n in range(90):
            f=h.frame(p,'hydraulic_branch',n)['state'];self.assertLessEqual(f['opening_fraction'],last);last=f['opening_fraction'];self.assertEqual(f['outlet_paths']['main_out'],'path_available');self.assertIsNone(f['flow_rate_m3_s']);self.assertIsNone(f['pressure_drop_pa'])
            if last==1:open_count+=1;self.assertEqual(f['outlet_paths']['branch_out'],'path_available')
            elif last==0:closed_count+=1;self.assertEqual(f['outlet_paths']['branch_out'],'isolated_ideal')
            else:trans_count+=1;self.assertEqual(f['outlet_paths']['branch_out'],'indeterminate_transition')
        self.assertEqual((open_count,trans_count,closed_count),(21,48,21))
    def test_gate_clearance_from_geometry(self):
        v=next(x for x in self.p['scenes']['hydraulic_branch']['parts'] if x['asset_id']=='gate_valve');r=v['params']['inner_radius_m'];m=v['meta'];self.assertGreaterEqual(m['stroke_m']-m['gate_size_m'][2]/2,r);self.assertGreaterEqual(min(m['gate_size_m'][1:])/2,r)
    def test_gear_teeth_and_extrusion(self):
        for n in (16,18,27,36,60):
            p=h.construct('spur_gear','wheel',dict(teeth=n,module_m=.02,face_width_m=.055));g=p['geometry'][0];self.assertAlmostEqual(p['meta']['pitch_radius_m'],n*.01);self.assertEqual(len(g['outline_xy_m']),5*n);self.assertEqual(sum(abs(math.hypot(*v)-p['meta']['tip_radius_m'])<1e-9 for v in g['outline_xy_m']),2*n);verify_closed(self,*gear_mesh(g));self.assertIn('not_involute',p['meta']['profile'])
    def test_mesh_rejects_incompatible_geometry(self):
        a,b=self.p['scenes']['gear_pair']['parts'];h.mesh(a,b)
        for edit in (lambda p:p['meta'].update(module_m=.03),lambda p:p.update(origin_m=[0,.55,0]),lambda p:p.update(origin_m=[0,.54,.01])):
            bad=copy.deepcopy(b);edit(bad)
            with self.assertRaises(ContractError):h.mesh(a,bad)
    def test_pair_signed_ratio_every_frame(self):
        for n in range(90):
            f=h.frame(self.p,'gear_pair',n)['state'];self.assertEqual(f['rpm'],[20,-10]);self.assertEqual(f['output_to_input_signed'],-.5);self.assertEqual(f['reduction_magnitude'],2.)
    def test_idler_cancels_magnitude_not_direction(self):
        for z in (16,27,48):
            a=h.train([18,z,36]);s=h.gear_state(a,48);self.assertAlmostEqual(s['rpm'][-1],10);self.assertAlmostEqual(s['rpm'][1],-20*18/z);self.assertAlmostEqual(s['output_to_input_signed'],.5)
        a=self.p['scenes']['gear_idler'];self.assertEqual(len(a['legacy_shafts']),3);self.assertTrue(all(p['asset_id']=='round_member' for p in a['legacy_shafts']))
    def test_trace_coverage_and_old_evidence(self):
        a=self.r['artifact'];self.assertEqual(a['total_frames'],270);self.assertEqual(a['port_checks_all_frames'],540);self.assertEqual(a['mesh_checks_all_frames'],270);self.assertTrue(all(len(x['frame_hashes'])==90 and x['trace_sha256']==fingerprint(x['frame_hashes']) for x in a['traces']))
        self.assertEqual(old_assets()['artifact_sha256'],'9135c9e15540a60651dfc6ed65b34adb2cc1dcc5c6ad1bc6549eebb33af7860a');self.assertEqual(old_motion()['artifact_sha256'],'64da516a79736a2985d964e2526c672500a70bf50a0cfa680f60006c5d8fe459')
    def test_mutated_plan_and_report_rejected(self):
        p=copy.deepcopy(self.p);p['scenes']['gear_pair']['meshes'][0]['ratio_signed']=.5;p['plan_sha256']=fingerprint({k:v for k,v in p.items() if k!='plan_sha256'})
        with self.assertRaises(ContractError):h.verify_plan(p)
        r=copy.deepcopy(self.r);r['artifact']['independent_review']=True;r['artifact_sha256']=fingerprint(r['artifact']);r['qa']['artifact_sha256']=r['artifact_sha256']
        with self.assertRaises(ContractError):h.verify(r)
        for n in (True,-1,90,2.0):
            with self.assertRaises(ContractError):h.frame(self.p,'gear_pair',n)
    def test_media_trace_and_release_gates(self):
        source=load(ROOT/'research/assets/hydromech_media02.json');clips=source['clips']
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for row in clips:(p/f'{row["scene_id"]}.json').write_text(json.dumps(row),encoding='utf-8')
            by={r['scene_id']:r['media'] for r in clips}
            with patch.object(e,'probe_media',side_effect=lambda p:by[Path(p).stem]):self.assertEqual(e.summarize(p),source)
            row=copy.deepcopy(clips[0]);row['trace_sha256']='0'*64;row['evidence_sha256']=fingerprint({k:v for k,v in row.items() if k!='evidence_sha256'});(p/f'{row["scene_id"]}.json').write_text(json.dumps(row),encoding='utf-8')
            with patch.object(e,'probe_media',side_effect=lambda p:by[Path(p).stem]),self.assertRaises(ContractError):e.summarize(p)
        r=copy.deepcopy(self.r['qa']);r['release_authorized']=True
        with self.assertRaises(ContractError):validate_report(r,expected_sha256=self.r['artifact_sha256'])
