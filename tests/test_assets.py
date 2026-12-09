"""Neutral geometry, physical dimensions and provenance checks; no renderer required."""
import copy
import json
import math
from pathlib import Path
import tempfile
from unittest import TestCase
from ei import assets as a
from ei.contracts import ContractError
from ei.panel import fingerprint


class AssetTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=a.build();cls.catalog=cls.report['artifact']['catalog'];cls.assemblies=cls.report['artifact']['assemblies']

    def test_catalog_coverage_and_reuse(self):
        r=self.report['artifact'];self.assertEqual(r['unique_assets'],8);self.assertEqual(len(r['assemblies']),9)
        self.assertTrue(all(n>1 for n in r['asset_instance_counts'].values()))
        self.assertEqual(sum(r['asset_instance_counts'].values()),r['instance_count'])
        self.assertEqual({s['frame'] for s in self.assemblies},{0,45,89})

    def test_catalog_material_origin_license_and_units(self):
        self.assertEqual(self.catalog['units'],'m')
        for x in self.catalog['assets']:
            self.assertEqual(x['origin'],'project_procedural');self.assertEqual(x['license_status'],'internal_use_distribution_review_pending')
        self.assertFalse(self.catalog['production_authorized'])

    def invalid_catalog(self, mutate):
        c=copy.deepcopy(self.catalog);mutate(c)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'catalog.json';p.write_text(json.dumps(c),encoding='utf-8')
            with self.assertRaises(ContractError):a.load_catalog(p)

    def test_reject_catalog_unknown_generator_and_file_paths(self):
        self.invalid_catalog(lambda c:c['assets'][0].update(generator='exec'))
        self.invalid_catalog(lambda c:c['assets'][0].update(path='external.glb'))
        self.invalid_catalog(lambda c:c.update(units='cm'))
        self.invalid_catalog(lambda c:c['assets'][0].update(license_status='approved'))
        self.invalid_catalog(lambda c:c.update(publication_authorized=True))

    def test_reject_duplicate_invalid_bounds_material(self):
        self.invalid_catalog(lambda c:c['assets'].__setitem__(1,c['assets'][0]))
        self.invalid_catalog(lambda c:c['assets'][0]['parameter_bounds_m'].update(width_m=[2,1]))
        self.invalid_catalog(lambda c:c['materials']['water'].update(rgb=[1,2,0]))

    def test_bounded_instance_input_and_no_extra_fields(self):
        c=self.catalog;p={'width_m':1,'depth_m':1,'thickness_m':.05}
        for key,val in [('width_m',False),('width_m',float('inf')),('width_m',0),('width_m',11),('command','eval')]:
            with self.assertRaises(ContractError):a.instantiate(c,'plate','base',dict(p,**{key:val}),'steel',[0,0,0])
        for asset,material,origin in [('not_known','steel',[0,0,0]),('plate','water',[0,0,0]),('plate','steel',[21,0,0]),('plate','steel',[0,False,0])]:
            with self.assertRaises(ContractError):a.instantiate(c,asset,'base',p,material,origin)

    def test_geometric_bounds_tank_wall_and_link(self):
        for asset,p,mat in [('open_tank',dict(width_m=.1,depth_m=.1,height_m=.2,wall_m=.1),'steel'),('fluid_link',dict(radius_m=.1,length_m=.1),'water')]:
            with self.assertRaises(ContractError):a.instantiate(self.catalog,asset,'invalid',p,mat,[0,0,0])

    def test_hydrostatic_depth_and_pressure(self):
        for s in [x for x in self.assemblies if x['scene_id']=='pressure']:
            p={x['instance_id']:x for x in s['instances']};h=p['water']['anchors_m']['surface'][2]-p['datum']['anchors_m']['point'][2]
            self.assertAlmostEqual(h,s['measurements']['depth_m']);self.assertAlmostEqual(s['measurements']['pressure_pa'],1000*9.81*h)
            self.assertEqual(p['water']['params_m']['width_m'],p['tank']['params_m']['width_m']);self.assertEqual(p['water']['params_m']['depth_m'],p['tank']['params_m']['depth_m'])
            self.assertLessEqual(h,p['tank']['params_m']['height_m'])

    def test_torque_distance_from_axis_not_camera_scale(self):
        for s in [x for x in self.assemblies if x['scene_id']=='lever']:
            p={x['instance_id']:x for x in s['instances']};r=math.dist(p['force_point']['anchors_m']['point'][:2],p['hinge']['anchors_m']['bottom'][:2])
            self.assertAlmostEqual(r,s['measurements']['lever_arm_m']);self.assertAlmostEqual(20*r,s['measurements']['torque_nm'])

    def test_hydraulic_area_and_energy(self):
        for s in [x for x in self.assemblies if x['scene_id']=='pistons']:
            p={x['instance_id']:x for x in s['instances']};m=s['measurements']
            for i in (1,2):
                r=p[f'piston{i}']['params_m']['radius_m'];self.assertAlmostEqual(math.pi*r*r,m[f'area{i}_m2']);self.assertEqual(r,p[f'fluid{i}']['params_m']['radius_m'])
            self.assertAlmostEqual(m['force2_n'],100*m['area2_m2']/m['area1_m2']);self.assertAlmostEqual(m['travel2_m'],.1*m['area1_m2']/m['area2_m2']);self.assertAlmostEqual(m['work1_j'],m['work2_j'])

    def test_connections_and_reject_shifted_or_unknown(self):
        for s in self.assemblies:
            for j in s['connections']:self.assertEqual(a.connection(s['instances'],j['left'],j['right']),j)
        s=copy.deepcopy(self.assemblies[-1]);j=s['connections'][0];p=next(x for x in s['instances'] if x['instance_id']==j['left'][0]);p['anchors_m'][j['left'][1]][0]+=.01
        with self.assertRaises(ContractError):a.connection(s['instances'],j['left'],j['right'])
        with self.assertRaises(ContractError):a.connection(s['instances'],['missing','foo'],j['right'])
        with self.assertRaises(ContractError):a.connection(s['instances']+[s['instances'][0]],j['left'],j['right'])

    def test_hash_binding_recomputed_not_self_declared(self):
        a.verify(self.report);r=copy.deepcopy(self.report);r['artifact']['assemblies'][0]['instances'][0]['origin_m'][0]=1
        s=r['artifact']['assemblies'][0];s['assembly_sha256']=fingerprint({k:v for k,v in s.items() if k!='assembly_sha256'});r['artifact_sha256']=fingerprint(r['artifact']);r['qa']['artifact_sha256']=r['artifact_sha256']
        with self.assertRaises(ContractError):a.verify(r)

    def test_no_release_and_full_gate_unapproved(self):
        r=self.report;self.assertEqual(r['qa']['status'],'pass');self.assertFalse(r['qa']['release_authorized']);self.assertFalse(r['artifact']['independent_visual_review']);self.assertFalse(r['artifact']['production_authorized']);self.assertFalse(r['artifact']['engine_comparison_complete'])
        q=copy.deepcopy(r['qa']);q['gate_id']='QG-04'
        with self.assertRaises(ContractError):a.validate_report(q,expected_sha256=r['artifact_sha256'])
