import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from ei import audiovisual as av, audiovisual_worker as aw
from ei.contracts import ContractError
from ei.panel import fingerprint
from ei.qa import validate_report


class FakeMarked:
    """Unit-test fixture only; deliberately not actual synthesized voice."""
    version='1.48.15'
    def synth(self,texts,voice_id):
        batches=[];pieces=[]
        for a,b in av.groups(texts):
            raw=(b'\x10\x00'*(3*av.RATE))*(b-a);pieces.append(raw)
            ssml,_=av.marked_text(texts[a:b]);batches.append({'start_cue':a,'end_cue':b,'samples':len(raw)//2,'marks_ms':[3000*i for i in range(b-a)],'ssml_sha256':av.text_sha(ssml),'pcm_sha256':hashlib.sha256(raw).hexdigest()})
        _,marks,rows,sha=av.batch_marks(texts,batches);return b''.join(pieces),marks,rows,sha,batches


class TestAudiovisual(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c,cls.r=aw.contexts();cls.p,cls.m=aw.selection(cls.c,cls.r,'lever')
        cls.tmp=tempfile.TemporaryDirectory();cls.d=Path(cls.tmp.name);cls.a=av.prepare_voice(cls.m,cls.p,cls.d,FakeMarked(),'ESPEAK-BR-A')
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_lexicon_exact(self):
        text='20 newtons, 16 newton-metros, dez joules, newtoniano, 29,43 kPa.';s,h=av.speech_text(text)
        self.assertEqual(s,'20 niútons, 16 niúton-metros, dez jáulis, newtoniano, 29,43 kPa.');self.assertEqual(len(h),3);self.assertEqual([text[x['start']:x['end']] for x in h],[x['original'] for x in h])
    def test_escapes_arbitrary_markup(self):
        s,r=av.marked_text(['a <audio src="bad"/> & b']);self.assertIn('&lt;audio',s);self.assertNotIn('<audio',s);self.assertEqual(s.count('<mark name='),1);self.assertEqual(r[0]['text'],'a <audio src="bad"/> & b')
    def test_groups_preserve_sentences(self):
        self.assertEqual(av.groups(['a b','c.','d e','f?','g']),[(0,2),(2,4),(4,5)])
    def test_invalid_marks_rejected(self):
        for events in [[('c00',0)],[('c00',0),('c00',1000)],[('c01',0),('c00',1000)],[('c00',10),('c01',1000)],[('c00',0),('c01',0)],[('c00',0),('c01',3000)]]:
            with self.subTest(events=events),self.assertRaises(ContractError):av.check_marks(events,2,av.RATE*3)
    def test_measured_offsets(self):
        raw,marks,rows,sha,batches=FakeMarked().synth(['a b.','c d','e f.'],'ESPEAK-BR-A');n,m,r,s=av.batch_marks(['a b.','c d','e f.'],batches)
        self.assertEqual(m,[0,3*av.RATE,6*av.RATE]);self.assertEqual(n*2,len(raw));self.assertEqual((m,r,s),(marks,rows,sha))
    def test_changed_batch_rejected(self):
        b=copy.deepcopy(self.a['segments']);b[1]['batches'][0]['ssml_sha256']='0'*64
        with self.assertRaises(ContractError):av.timing(self.m,self.p,b)
    def test_unavailable_voice_rejected_before_library(self):
        # Calls unbound method with no C library; the availability gate is first.
        for voice in ['PIPER-FABER','unknown']:
            with self.assertRaises(ContractError):av.EspeakMarked._synth_block(None,['text'],voice)
    def test_complete_timing(self):
        t=self.a['timeline'];self.assertEqual(t['frames'],1350);self.assertEqual(t['samples'],45*av.RATE);self.assertEqual(len(t['cues']),15)
        self.assertTrue(all(x['end_frame']==y['start_frame'] for x,y in zip(t['cues'],t['cues'][1:])));self.assertEqual(t['cues'][-1]['end_frame'],t['frames'])
    def test_narrative_binding(self):
        b=copy.deepcopy(self.a['segments']);b[0]['text_sha256']='0'*64
        with self.assertRaises(ContractError):av.timing(self.m,self.p,b)
    def test_caption_claim_binding(self):
        t=self.a['timeline'];self.assertEqual([(q['text'],q['claim_ids']) for q in t['cues']],[(q['caption']['text'],q['claim_ids']) for q in self.p['shots']])
    def test_rehashed_marks_rejected(self):
        b=copy.deepcopy(self.a['segments']);b[1]['marks_samples'][0]=100
        with self.assertRaises(ContractError):av.timing(self.m,self.p,b)
    def test_mapping_preserves_endpoints(self):
        t=self.a['timeline'];rows=av.grid_mapping(t);self.assertEqual(len(rows)*3,t['frames'])
        for q in t['cues']:
            self.assertEqual(av.sample_index(q,q['start_frame']//3),q['nominal_start_frame']//3);self.assertEqual(av.sample_index(q,q['end_frame']//3-1),q['nominal_end_frame']//3-1)
            with self.assertRaises(ContractError):av.sample_index(q,q['end_frame']//3)
    def test_real_director_trace_retained(self):
        trace,c=aw.trace_mapping(self.p,self.m,self.c,self.a['timeline']);self.assertEqual(len(trace),450);self.assertEqual(trace[-1]['frame_end'],1350);self.assertLessEqual(c['max_camera_step_deg'],1.5)
    def test_subtitles_and_voice_bytes(self):
        r=av.verify_voice(self.m,self.p,self.d);self.assertEqual(r,self.a);s=av.srt(r['timeline']);self.assertIn('00:00:00,000 --> 00:00:03,000',s);self.assertTrue(s.endswith('\n\n'))
    def test_voice_file_tamper(self):
        path=self.d/'voice.wav';data=path.read_bytes();bad=bytearray(data);bad[-2]^=1
        try:
            path.write_bytes(bad)
            with self.assertRaises(ContractError):av.verify_voice(self.m,self.p,self.d)
        finally:path.write_bytes(data)
    def test_rehashed_approval_rejected(self):
        path=self.d/'audio_plan.json';raw=path.read_bytes();a=copy.deepcopy(self.a);a['natural_voice_approved']=True;a['audio_sha256']=fingerprint({k:v for k,v in a.items() if k!='audio_sha256'})
        try:
            path.write_text(json.dumps(a),encoding='utf-8')
            with self.assertRaises(ContractError):av.verify_voice(self.m,self.p,self.d)
        finally:path.write_bytes(raw)
    def test_native_coordinate_scaling(self):self.assertEqual(aw.scaled_coords([(1,2),(3,4)]),((2,4),(6,8)))
    def test_media_gate_rejects_dimensions_or_rate(self):
        t=self.a['timeline'];path=self.d/'fake.mp4';path.write_bytes(b'fixture');d={'streams':[{'codec_type':'video','codec_name':'h264','width':1080,'height':1920,'pix_fmt':'yuv420p','r_frame_rate':'30/1','avg_frame_rate':'30/1','nb_read_frames':'1350','duration':'45','start_time':'0'},{'codec_type':'audio','codec_name':'aac','channels':1,'sample_rate':'22050','duration':'45','start_time':'0'}],'format':{'duration':'45'}}
        for field,val in [('width',540),('avg_frame_rate','10/1'),('nb_read_frames','1349')]:
            x=copy.deepcopy(d);x['streams'][0][field]=val
            with patch.object(aw.subprocess,'check_output',return_value=json.dumps(x).encode()),self.assertRaises(ContractError):aw.inspect(path,t,decode=False)
    def test_gate_cannot_release(self):
        h='0'*64;r={'schema_version':1,'gate_id':av.GATE,'artifact_sha256':h,'review_kind':'automated_self_check','criteria':[{'id':x,'result':'pass','evidence':'fixture'} for x in av.CRITERIA],'status':'pass','release_authorized':False};validate_report(r,expected_sha256=h);r['release_authorized']=True
        with self.assertRaises(ContractError):validate_report(r,expected_sha256=h)

    @unittest.skipUnless(importlib.util.find_spec('numpy'),'optional numpy unavailable')
    def test_decoded_audio_alignment_and_drift(self):
        import numpy as np
        # Synthetic fixture with a broadband waveform; no real TTS evidence.
        n=av.RATE*2;raw=np.random.default_rng(19).integers(-5000,5001,n,dtype=np.int16).astype('<i2').tobytes()
        path=self.d/'align.wav';av.write_pcm(path,raw);t={'samples':n,'cues':[{'shot_id':'fixture','start_sample':0}]}
        with patch.object(aw.subprocess,'check_output',return_value=raw):
            r=aw.decoded_audio_alignment(self.d/'fake.mp4',path,t);self.assertEqual(r['max_absolute_lag_samples'],0);self.assertGreaterEqual(r['min_correlation'],.99)
        shift=round(av.RATE*.025);drift=b'\0\0'*shift+raw[:-2*shift]
        with patch.object(aw.subprocess,'check_output',return_value=drift),self.assertRaises(ContractError):aw.decoded_audio_alignment(self.d/'fake.mp4',path,t)
    @unittest.skipUnless(importlib.util.find_spec('numpy'),'optional numpy unavailable')
    def test_effects_are_bounded_and_deterministic(self):
        import numpy as np
        t={'samples':av.RATE*2,'segments':[{'start_sample':0},{'start_sample':av.RATE}]};voice=np.full(t['samples'],.2)
        y,rows=av.sound_track(t,voice);z,r=av.sound_track(t,voice)
        self.assertTrue(np.array_equal(y,z));self.assertEqual(rows,r);self.assertEqual(len(rows),2);self.assertLessEqual(float(np.max(np.abs(y))),av.SOUND['maximum_effect_peak']);self.assertFalse(np.any(y[round(.3*av.RATE):av.RATE]))
