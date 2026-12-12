import copy
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from ei import visual_director as vd, director_worker as dw, scene_compiler as sc
from ei.contracts import ContractError, ROOT, load
from ei.panel import fingerprint
from ei.qa import validate_report


class DirectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=vd.source_context();cls.r=vd.build(cls.c);cls.parents=cls.c['base']['artifact']['plans'];cls.plans=cls.r['artifact']['plans']

    def test_preserved_parent_hash_and_duration(self):
        self.assertEqual(self.r['artifact']['parent_compiler_sha256'],load(ROOT/'research/scenes/compiler01.json')['compiler_sha256'])
        self.assertEqual(len(self.plans),9)
        for p,m in zip(self.plans,self.parents):
            self.assertEqual(p['parent_manifest_sha256'],m['manifest_sha256']);self.assertEqual(p['frame_count'],m['frame_count']);self.assertEqual(p['preview_frame_count'],m['preview_frame_count'])

    def test_exact_captions_and_claims(self):
        for p,m in zip(self.plans,self.parents):
            self.assertEqual([s['caption'] for s in p['shots']],[q for s in m['shots'] for q in s['captions']])
            for s in p['shots']:
                sh=next(q for q in m['shots'] if q['shot_id']==s['parent_shot_id']);self.assertEqual(s['claim_ids'],sh['claim_ids']);self.assertEqual(s['block_ids'],sh['block_ids'])
        self.assertEqual(self.r['artifact']['summary']['shots'],148)

    def test_timeline_minimum_and_multiple_shots(self):
        for p in self.plans:
            cursor=0
            for s in p['shots']:
                self.assertEqual(s['start_frame'],cursor);self.assertGreaterEqual(s['end_frame']-cursor,45);cursor=s['end_frame']
            self.assertEqual(cursor,p['frame_count']);self.assertGreater(len(p['shots']),5)

    def test_envelope_and_continuity(self):
        for q in self.r['artifact']['checks']:
            self.assertGreaterEqual(q['min_model_margin_px'],vd.MARGIN);self.assertLessEqual(q['max_camera_step_deg'],1);self.assertLessEqual(q['max_source_state_step'],3);self.assertGreater(q['continuous_boundaries'],0)
        self.assertGreater(self.r['artifact']['summary']['max_camera_step_deg'],0)

    def test_camera_motion_endpoints_and_bounds(self):
        b=self.c['frames']['lever'][0]['camera'];a=vd.camera_at(b,'compare',0,101,2);z=vd.camera_at(b,'compare',100,101,2)
        self.assertEqual([a['azimuth_offset_deg'],z['azimuth_offset_deg']],[-8,8]);self.assertEqual(a['target_m'],z['target_m']);self.assertAlmostEqual(math.dist(a['position_m'],b['target_m']),math.dist(z['position_m'],b['target_m']))
        for mode,i,n in [('shell',0,100),('compare',-1,100),('compare',True,100),('detail',1,1)]:
            with self.assertRaises(ContractError):vd.camera_at(b,mode,i,n,2)

    def test_frozen_case_and_no_reset_at_child_boundaries(self):
        for p,m in zip(self.plans,self.parents):
            for s in m['shots']:
                if s['operation'] not in ('compare_states','case_hold','model_intro'):continue
                source=s['source_motion_frames'];a=vd.sample(p,m,self.c,s['start_frame']//3)[1];b=vd.sample(p,m,self.c,s['end_frame']//3-1)[1]
                self.assertEqual([a['frame'],b['frame']],source)
                if s['operation']=='case_hold':self.assertEqual(a['state']['outputs'],m['case']['outputs'])

    def test_radial_and_equal_torque_are_calculated(self):
        for p in self.plans:
            q=p['radial_comparator']
            if p['model_scene_id']=='lever':
                self.assertEqual(q['claim_ids'],['CLM-TOR-02']);self.assertEqual(q['perpendicular']['outputs']['torque_nm'],16);self.assertEqual(q['radial']['outputs']['torque_nm'],0);self.assertEqual(q['same_torque_short_arm']['outputs']['torque_nm'],16);self.assertEqual(q['same_torque_short_arm']['inputs']['force_n'],40)
            else:self.assertIsNone(q)

    def test_auxiliary_routes_keep_preliminary_claims_isolated(self):
        routes=self.r['artifact']['auxiliary_routes'];self.assertEqual(len(routes),3);self.assertEqual(set().union(*(set(a['asset_ids']) for a in routes))-{'round_member'},set(vd.hm.BOUNDS))
        for a in routes:self.assertFalse(a['narrative_authorized']);self.assertTrue(all(x.startswith('HM-') for x in a['claim_ids']))
        for p in self.plans:
            for s in p['shots']:
                self.assertTrue(all(x.startswith('CLM-') for x in s['claim_ids']))
                if s['kind']=='hydraulic_context':
                    self.assertIn(p['model_scene_id'],('pressure','pistons'));self.assertEqual(s['aux_frame'],0);self.assertEqual(s['aux_usage'],'geometry_context_only_no_auxiliary_claim_asserted');self.assertNotIn('spur_gear',s['asset_ids'])
                else:self.assertIsNone(s['aux_route_id'])

    def test_auxiliary_frame_no_flow_or_pressure(self):
        p=next(p for p in self.plans if p['model_scene_id']=='pressure');m=next(m for m in self.parents if m['script_id']==p['script_id']);s=next(s for s in p['shots'] if s['kind']=='hydraulic_context');_,state,cam,h=vd.sample(p,m,self.c,s['start_frame']//3);self.assertIsNone(state);self.assertIsNone(cam);self.assertIsNone(h['state']['flow_rate_m3_s']);self.assertIsNone(h['state']['pressure_drop_pa'])

    def test_rehashed_alterations_rejected(self):
        m=self.parents[0];p=self.plans[0]
        for mutate in (lambda q:q['shots'][0].update(start_frame=3),lambda q:q['shots'][0].update(camera_scale_m=.01),lambda q:q['shots'][0].update(claim_ids=['HM-GEAR-01']),lambda q:q['shots'][0].update(aux_route_id='AUX-gear_pair'),lambda q:q.update(publication_authorized=True),lambda q:q['shots'][0]['caption'].update(text='inventado')):
            q=copy.deepcopy(p);mutate(q);q['plan_sha256']=fingerprint({k:v for k,v in q.items() if k!='plan_sha256'})
            with self.assertRaises(ContractError):vd.validate_plan(q,m,self.c)

    def test_sample_bounds_and_transition(self):
        p=self.plans[0];m=self.parents[0]
        for i in (True,-1,p['preview_frame_count']):
            with self.assertRaises(ContractError):vd.sample(p,m,self.c,i)
        self.assertEqual(p['shots'][0]['transition_in'],'start');self.assertTrue(all(s['transition_in'] in ('cut','continuous') for s in p['shots'][1:]))

    def test_report_no_release(self):
        with patch.object(vd,'build',return_value=self.r):
            vd.verify(self.r);q=copy.deepcopy(self.r);q['artifact']['plans'][0]['production_authorized']=True
            with self.assertRaises(ContractError):vd.verify(q)
        q=copy.deepcopy(self.r['qa']);q['gate_id']='QG-04'
        with self.assertRaises(ContractError):validate_report(q,expected_sha256=self.r['artifact_sha256'])
        self.assertFalse(self.r['qa']['release_authorized'])

    def test_metrics_from_state_no_invented_values(self):
        p=next(p for p in self.plans if p['model_scene_id']=='pistons');m=next(m for m in self.parents if m['script_id']==p['script_id']);sh=next(s for s in p['shots'] if s['role']=='demonstration');_,state,_,_=vd.sample(p,m,self.c,sh['start_frame']//3);v,_=dw.metrics(state,sh);self.assertEqual(v[0][1],'10.000 N');self.assertEqual(v[1][1],'100,0 cm²')

    def test_layout_all_cue_endpoints_optional_renderer(self):
        # Optional rendering dependencies are isolated; core contract tests run offline.
        try:import vtk, PIL, psutil, numpy
        except ImportError:self.skipTest('optional render dependencies not installed')
        self.assertEqual(dw.check_layouts(self.c,self.r),296)

    def test_media_sample_binding_rejects_tampering(self):
        p,m=self.plans[0],self.parents[0];tr=[dw.record(p,m,self.c,i)[0] for i in range(p['preview_frame_count'])]
        e={'script_id':p['script_id'],'director_sha256':self.r['artifact_sha256'],'plan_sha256':p['plan_sha256'],'sample_trace':tr,'sample_trace_sha256':fingerprint(tr),'independent_review':False,'scientific_approval':False,'production_authorized':False,'publication_authorized':False}
        e['sample_trace'][0]['camera']['parallel_scale_m']=.001;e['sample_trace_sha256']=fingerprint(tr);e['evidence_sha256']=fingerprint(e)
        with tempfile.TemporaryDirectory() as td:
            Path(td,'preview.json').write_text(json.dumps(e),encoding='utf-8')
            with self.assertRaises(ContractError):dw.verify_media(td,self.c,self.r)
