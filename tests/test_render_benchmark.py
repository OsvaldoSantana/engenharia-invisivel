"""Offline tests of EI-05.1 evidence contract. Media probes mocked only in unit tests."""
from copy import deepcopy
from pathlib import Path
from unittest import TestCase, mock
import tempfile
from ei.contracts import ContractError
from ei.panel import fingerprint
from ei import render_benchmark as b


class RenderBenchmarkTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=b.make_plan()
        cls.media={'width':1080,'height':1920,'fps':30,'frames':90,'duration_seconds':3.0,
                   'codec':'h264','pix_fmt':'yuv420p','audio':False,'bytes':1234,'sha256':'a'*64}
        cls.environment={'python':'fixture','platform':'fixture','vtk':'fixture','pillow':'fixture','numpy':'fixture',
            'ffmpeg':'fixture','renderer':'fixture','render_window':'fixture','font_sha256':['b'*64,'c'*64],
            'worker_sha256':cls.plan['implementation_sha256']['src/ei/vtk_bench_worker.py'],
            'available_cpus':4,'cgroup_cpu_max':None,'cgroup_memory_max':None}
        cls.timing={'setup_seconds':1.0,'warmup_seconds':1.0,'render_encode_seconds':7.0,'end_to_end_seconds':9.0,
                    'frame_pipeline_p95_ms':90.0,'render_readback_median_ms':50.0,'compose_median_ms':10.0}
        cls.runs=[]
        for j in cls.plan['jobs']:
            s=next(s for s in cls.plan['scenes'] if s['scene_id']==j['scene_id'])
            cls.runs.append(dict(j,plan_sha256=cls.plan['plan_sha256'],backend='vtk_offscreen',environment=deepcopy(cls.environment),
                timing=deepcopy(cls.timing),peak_sampled_rss_bytes=500000000,media=deepcopy(cls.media),
                state_trace_sha256=fingerprint([b.state(s,f) for f in range(b.FRAMES)])))

    def summarize(self, runs=None):
        with mock.patch.object(b,'probe_media',return_value=self.media) as probe:
            r=b.summarize(self.plan,self.runs if runs is None else runs,Path('fixture-only'))
            self.assertEqual(probe.call_count,9)
            return r

    def reject(self,runs):
        with mock.patch.object(b,'probe_media',return_value=self.media):
            with self.assertRaises(ContractError):b.summarize(self.plan,runs,Path('fixture-only'))

    def test_frozen_balanced_jobs(self):
        self.assertEqual(b.verify_plan(self.plan),self.plan)
        self.assertEqual(len(self.plan['jobs']),9)
        for r in range(1,4):
            self.assertEqual({j['scene_id'] for j in self.plan['jobs'] if j['repetition']==r},{'pressure','lever','pistons'})
        self.assertFalse(self.plan['production_authorized'])
        self.assertFalse(self.plan['publication_authorized'])

    def test_science_endpoints_exact(self):
        for s in self.plan['scenes']:
            self.assertEqual(b.state(s,0)['inputs'],s['start_case']['inputs'])
            self.assertEqual(b.state(s,89)['inputs'],s['end_case']['inputs'])
            for frame,case in ((0,'start_case'),(89,'end_case')):
                for k,v in s[case]['expected'].items(): self.assertAlmostEqual(b.state(s,frame)['outputs'][k],v)

    def test_trace_physical_invariants(self):
        for s in self.plan['scenes']:
            previous=None
            for f in range(90):
                st=b.state(s,f);i,o=st['inputs'],st['outputs']
                key={'pressure':'p_pa','lever':'torque_nm','pistons':'force2_n'}[s['scene_id']]
                if previous is not None:self.assertGreaterEqual(o[key],previous)
                previous=o[key]
                if s['scene_id']=='pistons':
                    self.assertAlmostEqual(o['work1_j'],o['work2_j'])
                    self.assertAlmostEqual(i['area1_m2']*i['travel1_m'],i['area2_m2']*o['travel2_m'])

    def test_frame_bounds(self):
        for f in (-1,90,False,1.0):
            with self.assertRaises(ContractError):b.state(self.plan['scenes'][0],f)

    def test_rehashed_plan_tampering(self):
        p=deepcopy(self.plan);p['frames']=91;p['plan_sha256']=fingerprint({k:v for k,v in p.items() if k!='plan_sha256'})
        with self.assertRaises(ContractError):b.verify_plan(p)

    def test_missing_duplicate_order(self):
        self.reject(self.runs[:-1]);self.reject([self.runs[0]]+self.runs[:-1]);self.reject(list(reversed(self.runs)))

    def test_environment_and_backend(self):
        for field,value in [('backend','blender_eevee'),('environment',{}),('peak_sampled_rss_bytes',False)]:
            r=deepcopy(self.runs);r[0][field]=value;self.reject(r)
        r=deepcopy(self.runs);r[0]['environment']['worker_sha256']='f'*64;self.reject(r)

    def test_state_trace_and_timing(self):
        r=deepcopy(self.runs);r[0]['state_trace_sha256']='e'*64;self.reject(r)
        r=deepcopy(self.runs);r[0]['timing']['end_to_end_seconds']=1.0;self.reject(r)
        r=deepcopy(self.runs);r[0]['timing']['frame_pipeline_p95_ms']=float('nan');self.reject(r)

    def test_media_reinspection_detects_replacement(self):
        r=deepcopy(self.runs);r[0]['media']['sha256']='d'*64;self.reject(r)
        r=deepcopy(self.runs);r[0]['media']['audio']=True;self.reject(r)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ContractError):b.probe_media(Path(d)/'missing.mp4')

    def test_summary_is_not_release(self):
        r=self.summarize();a=r['artifact'];self.assertEqual(len(a['aggregate']),3)
        self.assertTrue(a['media_reinspected']);self.assertFalse(a['backend_comparison_complete'])
        self.assertFalse(a['target_hardware_verified']);self.assertFalse(a['production_authorized']);self.assertFalse(r['qa']['release_authorized'])
        self.assertEqual(r['qa']['status'],'pass')
        self.assertTrue(all(x['repetitions']==3 for x in a['aggregate']))

    def test_rehashed_report_tamper(self):
        r=self.summarize();r['artifact']['production_authorized']=True;r['artifact_sha256']=fingerprint(r['artifact']);r['qa']['artifact_sha256']=r['artifact_sha256']
        with mock.patch.object(b,'probe_media',return_value=self.media):
            with self.assertRaises(ContractError):b.verify_report(r,Path('fixture-only'))
