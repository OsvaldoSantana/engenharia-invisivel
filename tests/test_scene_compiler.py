"""Offline compiler and preview-contract regressions; no renderer required."""
import copy
import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
from ei import scene_compiler as sc
from ei import scene_preview_worker as sw
from ei.contracts import ContractError, validate
from ei.motion import frame
from ei.panel import fingerprint
from ei.qa import validate_report


class CompilerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx=sc.context();cls.report=sc.build(cls.ctx);cls.plans=cls.report['artifact']['plans']

    def test_complete_pilot_and_frozen_upstream(self):
        a=self.report['artifact'];self.assertEqual(a['summary'],{'scripts':9,'shots':45,'caption_cues':148,'target_frames':18900,'preview_samples':6300,'text_only_shots':15})
        self.assertEqual(self.ctx[0]['artifact_sha256'],'bbe7dfeaa1fbb22406eda18005c54327ee0f809cfdb61721873531d5117e579e')
        self.assertEqual(self.ctx[1]['asset_report_sha256'],'9135c9e15540a60651dfc6ed65b34adb2cc1dcc5c6ad1bc6549eebb33af7860a')
        self.assertEqual(self.ctx[2]['artifact_sha256'],'64da516a79736a2985d964e2526c672500a70bf50a0cfa680f60006c5d8fe459')

    def test_exact_structured_script_input(self):
        for m,d in zip(self.plans,self.ctx[0]['artifact']['drafts']):self.assertEqual(sc.compile_draft(d['script'],self.ctx),m)

    def test_changed_or_foreign_script_rejected(self):
        for mutate in (lambda s:s.update(script_id='foreign'),lambda s:s.update(status='approved'),lambda s:s['segments'][0].update(text='Nova pergunta?'),lambda s:s['segments'][1].update(claim_ids=['CLM-HM-01']),lambda s:s['segments'].reverse(),lambda s:s['segments'][0].update(visual_action='highlight_component')):
            s=copy.deepcopy(self.ctx[0]['artifact']['drafts'][0]['script']);mutate(s)
            with self.assertRaises(ContractError):sc.compile_draft(s,self.ctx)

    def test_schema_and_no_executable_paths(self):
        base={k:v for k,v in self.plans[0].items() if k!='manifest_sha256'};validate('scene_preview_plan',base)
        for mutate in (lambda m:m['shots'][0].update(command='exec'),lambda m:m['shots'][0].update(operation='shell'),lambda m:m['shots'][0].update(asset_ids=['../../private']),lambda m:m.update(production_authorized=True),lambda m:m.update(audio_status='aligned'),lambda m:m.update(frame_count=2703)):
            m=copy.deepcopy(base);mutate(m)
            with self.assertRaises(ContractError):validate('scene_preview_plan',m)

    def test_integer_partition_and_caption_chunks(self):
        self.assertEqual(sc.partition(10,[1,1,1]),[3,4,3]);self.assertEqual(sum(sc.partition(670,[11,29,29,49,43])),670)
        for w in ([],[0],[True],[1.0]):
            with self.assertRaises(ContractError):sc.partition(10,w)
        with self.assertRaises(ContractError):sc.partition(1,[1,1])
        text='Um  teste de preservação, com pontuação. '
        self.assertEqual(' '.join(sc.caption_chunks(text)),' '.join(text.split()))

    def test_timeline_all_samples_and_exact_caption_text(self):
        for m,d in zip(self.plans,self.ctx[0]['artifact']['drafts']):
            sc.validate_coverage(m);self.assertEqual(m['frame_count'],d['script']['target_duration_seconds']*30)
            self.assertEqual([s['narration_text'] for s in m['shots']],[s['text'] for s in d['script']['segments']])
            self.assertEqual([s['claim_ids'] for s in m['shots']],[s['claim_ids'] for s in d['script']['segments']])
            for i in range(m['preview_frame_count']):
                s,c,n=sc.preview_sample(m,i);f=i*3;self.assertTrue(s['start_frame']<=f<s['end_frame']);self.assertTrue(c['start_frame']<=f<c['end_frame']);self.assertTrue(n is None or 0<=n<=89)
            for s in m['shots']:
                self.assertEqual(' '.join(c['text'] for c in s['captions']),' '.join(s['narration_text'].split()))

    def test_timeline_gaps_overlaps_and_wrong_caption_rejected(self):
        for mutate in (lambda m:m['shots'][0].update(start_frame=3),lambda m:m['shots'][1].update(start_frame=0),lambda m:m['shots'][0]['captions'][0].update(end_frame=3),lambda m:m['shots'][0]['captions'][0].update(text='outro texto'),lambda m:m.update(frame_count=m['frame_count']+3),lambda m:m['shots'][1].update(shot_id=m['shots'][0]['shot_id'])):
            m=copy.deepcopy(self.plans[0]);mutate(m)
            with self.assertRaises(ContractError):sc.validate_coverage(m)

    def test_model_mapping_and_unsupported_claims(self):
        for m in self.plans:
            d=next(s for s in m['shots'] if s['role']=='discovery');self.assertEqual(d['operation'],'compare_states' if m['model_scene_id']=='pistons' else 'text_limit')
            for s in m['shots']:
                if s['operation']=='text_limit':self.assertIsNone(s['source_motion_frames']);self.assertEqual(s['asset_ids'],[]);self.assertIsNone(s['camera'])
                else:self.assertTrue(set(s['focus_instances'])<=set(s['instance_ids']));self.assertEqual(s['model_scene_id'],m['model_scene_id'])
        m=copy.deepcopy(self.plans[0]);next(s for s in m['shots'] if s['role']=='discovery')['asset_ids']=['plate']
        with self.assertRaises(ContractError):sc.validate_coverage(m)

    def test_exact_numeric_case_and_motion_endpoints(self):
        for m in self.plans:
            shot=next(s for s in m['shots'] if s['role']=='demonstration');self.assertEqual(shot['case_id'],m['case']['id']);self.assertEqual(shot['source_motion_frames'],[89,89])
            f=frame(self.ctx[1],m['model_scene_id'],89);self.assertEqual(f['state']['inputs'],m['case']['inputs']);self.assertEqual(f['state']['outputs'],m['case']['outputs'])
            for s in m['shots']:
                a=sc.preview_sample(m,s['start_frame']//3)[2];b=sc.preview_sample(m,s['end_frame']//3-1)[2]
                if s['source_motion_frames'] is not None:self.assertEqual([a,b],s['source_motion_frames'])
                else:self.assertIsNone(a);self.assertIsNone(b)

    def test_order_follows_treatment_not_fixed_role_order(self):
        for m,d in zip(self.plans,self.ctx[0]['artifact']['drafts']):self.assertEqual([s['role'] for s in m['shots']],[s['role'] for s in d['script']['segments']])
        self.assertEqual(len({tuple(s['role'] for s in m['shots']) for m in self.plans}),3)

    def test_preview_sample_bounds(self):
        m=self.plans[0]
        for v in (True,-1,m['preview_frame_count'],1.0):
            with self.assertRaises(ContractError):sc.preview_sample(m,v)

    def test_report_rebuild_and_no_release(self):
        with patch.object(sc,'context',return_value=self.ctx):
            sc.verify(self.report);r=copy.deepcopy(self.report);r['artifact']['plans'][0]['shots'][0]['camera']['parallel_scale_m']=9;r['artifact_sha256']=fingerprint(r['artifact']);r['qa']['artifact_sha256']=r['artifact_sha256']
            with self.assertRaises(ContractError):sc.verify(r)
        q=copy.deepcopy(self.report['qa']);q['gate_id']='QG-04'
        with self.assertRaises(ContractError):validate_report(q,expected_sha256=self.report['artifact_sha256'])
        self.assertFalse(self.report['qa']['release_authorized'])

    def test_pcm_rejects_wrong_sample_format(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'voice.wav'
            for rate in (sw.RATE,16000):
                with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(b'\x01\x00'*100)
                if rate==sw.RATE:self.assertEqual(len(sw.read_pcm(p)),200)
                else:
                    with self.assertRaises(ContractError):sw.read_pcm(p)

    def test_media_probe_contract(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'preview.mp4';p.write_bytes(b'fixture');video={'codec_type':'video','codec_name':'h264','width':540,'height':960,'pix_fmt':'yuv420p','r_frame_rate':'10/1','nb_read_frames':'670','duration':'67.0'};audio={'codec_type':'audio','codec_name':'aac','channels':1,'sample_rate':'22050','duration':'67.0'};probe={'streams':[video,audio],'format':{'duration':'67.0'}}
            with patch.object(sw.subprocess,'check_output',return_value=json.dumps(probe).encode()):self.assertTrue(sw.inspect_video(p,670,True)['audio'])
            video['nb_read_frames']='669'
            with patch.object(sw.subprocess,'check_output',return_value=json.dumps(probe).encode()):
                with self.assertRaises(ContractError):sw.inspect_video(p,670,True)

    def test_rehashed_preview_trace_tampering_rejected(self):
        m=self.plans[0];t=next(t for t in self.ctx[2]['artifact']['traces'] if t['scene_id']==m['model_scene_id']);records=[];last=None;rendered=0
        for i in range(m['preview_frame_count']):
            s,c,n=sc.preview_sample(m,i);records.append({'sample':i,'target_frame':i*3,'shot_id':s['shot_id'],'cue_start_frame':c['start_frame'],'source_frame':n,'source_frame_sha256':None if n is None else t['frame_sha256'][n]});k=(s['shot_id'],n)
            if n is not None and k!=last:rendered+=1;last=k
        r={'script_id':m['script_id'],'compiler_sha256':self.report['artifact_sha256'],'manifest_sha256':m['manifest_sha256'],'sample_trace':records,'sample_trace_sha256':fingerprint(records),'unique_render_state_transitions':rendered,'scratch_voice':None,'media':{'sha256':'a'*64},'sampled_process_rss_bytes':100,'elapsed_seconds':1,**{k:False for k in ('independent_review','scientific_approval','production_authorized','publication_authorized')}}
        with tempfile.TemporaryDirectory() as d,patch.object(sw,'context',return_value=self.ctx),patch.object(sw,'build',return_value=self.report),patch.object(sw,'inspect_video',return_value=r['media']):
            p=Path(d)/'preview.json'
            def save():r['evidence_sha256']=fingerprint({k:v for k,v in r.items() if k!='evidence_sha256'});p.write_text(json.dumps(r),encoding='utf-8')
            save();sw.verify_media(d);r['sample_trace'][0]['source_frame']=89;r['sample_trace_sha256']=fingerprint(r['sample_trace']);save()
            with self.assertRaises(ContractError):sw.verify_media(d)
