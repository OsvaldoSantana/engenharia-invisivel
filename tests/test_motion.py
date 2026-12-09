"""EI-06.1b contract, per-frame geometry and evidence regressions; no VTK needed."""
import copy
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from ei import motion as m
from ei import motion_evidence as e
from ei.contracts import ContractError
from ei.panel import fingerprint
from ei.qa import validate_report


class MotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=m.make_plan();cls.report=m.build(cls.plan)

    def test_easing_and_limits(self):
        self.assertEqual([m.ease(x) for x in (0,.5,1)],[0,.5,1]);self.assertEqual(m.interpolate(0,28,.5),14)
        for x in (True,-.1,1.1,float('nan')):
            with self.assertRaises(ContractError):m.ease(x)

    def test_rotation_is_rigid_about_supplied_pivot(self):
        p=[3.,4.,5.];pivot=[2.,4.,2.];r=m.rotate_z(p,pivot,90)
        self.assertAlmostEqual(r[0],2);self.assertAlmostEqual(r[1],5);self.assertEqual(r[2],5)
        self.assertAlmostEqual(math.dist(r,pivot),math.dist(p,pivot));self.assertEqual(m.rotate_z(pivot,pivot,25),pivot)

    def test_catalog_binding_and_coverage(self):
        a=self.report['artifact'];self.assertEqual(a['total_frames'],270);self.assertEqual(a['total_connections'],990);self.assertEqual(a['total_instance_states'],1620)
        self.assertEqual(a['asset_report_sha256'],self.plan['asset_report_sha256']);self.assertEqual(a['plan_sha256'],self.plan['plan_sha256'])
        for t in a['traces']:self.assertEqual(len(set(t['frame_sha256'])),90);self.assertEqual(t['trace_sha256'],fingerprint(t['frame_sha256']))

    def test_invalid_motion_tracks(self):
        for change in (lambda x:x['scenes'][1]['rotate'].update(operation='exec'),lambda x:x['scenes'][1]['rotate'].update(pivot=['door','free_edge']),lambda x:x['scenes'][1]['rotate'].update(end_deg=90),lambda x:x['scenes'][0]['highlight'].update(target='unknown'),lambda x:x['scenes'][0]['highlight'].update(start_opacity=0),lambda x:x.update(production_authorized=True),lambda x:x['scenes'][2].update(command='shell')):
            raw=copy.deepcopy(self.plan['tracks']);change(raw)
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/'motion.json';p.write_text(json.dumps(raw),encoding='utf-8')
                with self.assertRaises(ContractError):m.tracks(p)

    def test_frame_bounds_and_plan_tampering(self):
        for n in (False,-1,90,1.0):
            with self.assertRaises(ContractError):m.frame(self.plan,'pressure',n)
        with self.assertRaises(ContractError):m.frame(self.plan,'unknown',0)
        p=copy.deepcopy(self.plan);p['tracks']['scenes'][1]['rotate']['end_deg']=29;p['plan_sha256']=fingerprint({k:v for k,v in p.items() if k!='plan_sha256'})
        with self.assertRaises(ContractError):m.verify_plan(p)

    def test_pressure_all_frames(self):
        prev=0
        for n in range(90):
            f=m.frame(self.plan,'pressure',n);a=f['measurements'];line=f['dimension_lines'][0]
            self.assertAlmostEqual(math.dist(line['from_m'],line['to_m']),a['depth_m']);self.assertAlmostEqual(a['pressure_pa'],9810*a['depth_m']);self.assertGreaterEqual(a['depth_m'],prev);prev=a['depth_m']
        self.assertAlmostEqual(prev,3)

    def test_lever_all_frames_pivot_force_and_measurement(self):
        for n in range(90):
            f=m.frame(self.plan,'lever',n);p={x['instance_id']:x for x in f['instances']};a=f['force_arrows'][0];d=f['dimension_lines'][0];r=[y-x for x,y in zip(d['from_m'],d['to_m'])];force=[v*a['value_n'] for v in a['direction']]
            self.assertEqual(p['door']['anchors_m']['pivot'],p['hinge']['anchors_m']['bottom']);self.assertEqual(d['to_m'],p['force_point']['anchors_m']['point']);self.assertEqual(a['to_m'],d['to_m']);self.assertAlmostEqual(sum(x*y for x,y in zip(r,force)),0);self.assertAlmostEqual(r[0]*force[1]-r[1]*force[0],f['measurements']['torque_nm']);self.assertAlmostEqual(math.dist(a['from_m'],a['to_m']),.30)
        self.assertEqual(f['rotation_deg'],28);self.assertAlmostEqual(f['measurements']['torque_nm'],16)

    def test_pistons_all_frames_force_area_and_work(self):
        for n in range(90):
            f=m.frame(self.plan,'pistons',n);a=f['measurements'];p={x['instance_id']:x for x in f['instances']};ar=f['force_arrows']
            self.assertAlmostEqual(math.pi*p['piston1']['params_m']['radius_m']**2,a['area1_m2']);self.assertAlmostEqual(math.pi*p['piston2']['params_m']['radius_m']**2,a['area2_m2']);self.assertAlmostEqual(ar[1]['value_n']/ar[0]['value_n'],a['area_ratio']);self.assertAlmostEqual(a['work1_j'],a['work2_j']);self.assertAlmostEqual(a['travel2_m']*a['area_ratio'],.1);self.assertTrue(all(x['length_is_schematic'] for x in ar))
        self.assertAlmostEqual(a['force2_n'],10000)

    def test_opacity_does_not_change_physics(self):
        f=m.frame(self.plan,'pressure',89);a=next(x for x in f['instances'] if x['instance_id']=='tank');self.assertAlmostEqual(a['display_opacity'],.55);self.assertEqual(f['measurements']['depth_m'],3);self.assertEqual(self.plan['catalog']['materials']['steel']['opacity'],1)

    def test_continuity_rejects_jump_or_topology(self):
        a=m.frame(self.plan,'lever',44);b=m.frame(self.plan,'lever',45);self.assertLess(m.step(a,b)[2],1)
        for change in (lambda x:x.update(frame=46),lambda x:x['instances'][0]['origin_m'].__setitem__(0,3),lambda x:x['connections'].clear(),lambda x:x['camera'].update(parallel_scale_m=4),lambda x:x['instances'][0].update(display_opacity=.1)):
            z=copy.deepcopy(b);change(z)
            with self.assertRaises(ContractError):m.step(a,z)

    def test_report_rebuild_and_no_promotion(self):
        m.verify(self.report);r=copy.deepcopy(self.report);r['artifact']['total_frames']=271;r['artifact_sha256']=fingerprint(r['artifact']);r['qa']['artifact_sha256']=r['artifact_sha256']
        with self.assertRaises(ContractError):m.verify(r)
        q=copy.deepcopy(self.report['qa']);q['gate_id']='QG-04'
        with self.assertRaises(ContractError):validate_report(q,expected_sha256=self.report['artifact_sha256'])
        self.assertFalse(self.report['qa']['release_authorized'])

    def test_media_reinspection_and_tampered_evidence(self):
        # Synthetic records exercise the aggregator only; real videos are inspected separately.
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);med={}
            for n,t in enumerate(self.report['artifact']['traces']):
                sid=t['scene_id'];media={'sha256':str(n+1)*64,'frames':90,'duration_seconds':3};med[sid]=media
                x={'origin':'local_vtk_motion','scene_id':sid,'plan_sha256':self.plan['plan_sha256'],'motion_report_sha256':self.report['artifact_sha256'],'trace_sha256':t['trace_sha256'],'media':media,'render_encode_seconds':8.,'sampled_process_rss_bytes':1000,'vtk':'test','python':'test','renderer':'test','font_sha256':['a'*64,'b'*64],'independent_visual_review':False,'production_authorized':False,'publication_authorized':False};x['evidence_sha256']=fingerprint(x);(p/f'{sid}.json').write_text(json.dumps(x),encoding='utf-8')
            with patch.object(e,'build',return_value=self.report),patch.object(e,'probe_media',side_effect=lambda path:med[path.stem]):
                self.assertEqual(e.summarize(p)['total_frames'],270)
                q=p/'lever.json';r=json.loads(q.read_text());r['trace_sha256']='0'*64;r['evidence_sha256']=fingerprint({k:v for k,v in r.items() if k!='evidence_sha256'});q.write_text(json.dumps(r))
                with self.assertRaises(ContractError):e.summarize(p)

    def test_media_reinspection_rejects_different_video(self):
        # Recomputed hash alone is not enough to claim a different clip is valid.
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);t=self.report['artifact']['traces'][0];x={'origin':'local_vtk_motion','scene_id':t['scene_id'],'plan_sha256':self.plan['plan_sha256'],'motion_report_sha256':self.report['artifact_sha256'],'trace_sha256':t['trace_sha256'],'media':{'sha256':'a'*64},'render_encode_seconds':8,'sampled_process_rss_bytes':10,'vtk':'test','python':'test','renderer':'test','font_sha256':['a'*64,'b'*64],'independent_visual_review':False,'production_authorized':False,'publication_authorized':False};x['evidence_sha256']=fingerprint(x);(p/f'{t["scene_id"]}.json').write_text(json.dumps(x))
            with patch.object(e,'build',return_value=self.report),patch.object(e,'probe_media',return_value={'sha256':'b'*64}):
                with self.assertRaises(ContractError):e.summarize(p)
