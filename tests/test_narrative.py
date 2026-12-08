import copy
import json
import tempfile
import unittest
from pathlib import Path
from collections import Counter, defaultdict
from ei.contracts import ContractError, load, validate
from ei.narrative import (DATA,GATE,RUBRIC,STRATEGIES,build,verify,blind_packet,record_review,
                          _blind_design,duration,case_text,speak,words)
from ei.panel import fingerprint
from ei.qa import validate_report

DATE='2026-12-07'

class NarrativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=build(DATE);cls.raw=load(DATA);cls.packet=blind_packet(cls.report,DATE)
        cls.drafts=cls.report['artifact']['drafts']

    def altered(self,mutation):
        r=copy.deepcopy(self.raw);mutation(r)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'authored.json';p.write_text(json.dumps(r,ensure_ascii=False),encoding='utf-8')
            with self.assertRaises(ContractError):build(DATE,data=p)

    def submission(self):
        return {'schema_version':1,'packet_sha256':self.packet['packet_sha256'],'reviewer_ref':'fixture-not-real',
                'conflict_declaration':'none_declared','ratings':[{'blind_id':d['blind_id'],'scores':dict.fromkeys(RUBRIC,5),
                'reason':'Synthetic test only; not a real judgment.'} for g in self.packet['groups'] for d in g['drafts']]}

    def test_nine_and_no_release(self):
        a=self.report['artifact'];self.assertEqual(a['summary']['drafts'],9)
        self.assertEqual(Counter(d['script']['topic_id'] for d in self.drafts),dict.fromkeys([t['candidate_id'] for t in self.raw['topics']],3))
        self.assertEqual(a['summary']['approved_scripts'],0);self.assertEqual(a['summary']['measured_audio'],0)
        self.assertEqual(a['qg02'],'blocked');self.assertEqual(a['qg03'],'blocked')
        self.assertFalse(a['production_authorized']);self.assertFalse(a['publication_authorized'])
        self.assertEqual(self.report['qa']['gate_id'],GATE);self.assertEqual(self.report['qa']['status'],'pass')
        self.assertFalse(self.report['qa']['release_authorized'])

    def test_identical_payload_distinct_order_and_hook(self):
        groups=defaultdict(list)
        for d in self.drafts:groups[d['script']['topic_id']].append(d)
        for g in groups.values():
            self.assertEqual(len({d['common_payload_sha256'] for d in g}),1)
            self.assertEqual({d['script']['strategy_id'] for d in g},set(STRATEGIES))
            self.assertEqual(len({d['script']['segments'][0]['text'] for d in g}),3)
            self.assertEqual(len({tuple(x['block_ids'][0] for x in d['trace'][1:4]) for d in g}),3)
            self.assertEqual(len({d['script']['segments'][-1]['text'] for d in g}),1)

    def test_claims_cases_and_trace(self):
        for d in self.drafts:
            s=validate('script',d['script']);self.assertEqual(s['status'],'draft')
            self.assertEqual(len(s['segments']),5)
            self.assertEqual({x['role'] for x in s['segments']},{'hook','context','discovery','demonstration','resolution'})
            by={b['id']:b for b in d['scientific_blocks']}
            self.assertEqual(s['segments'][0]['role'],'hook');self.assertEqual(s['segments'][-1]['role'],'resolution')
            self.assertEqual(d['narration'],'\n\n'.join(x['text'] for x in s['segments']))
            self.assertEqual(len(d['trace']),len(s['segments']))
            for seg,ref in zip(s['segments'],d['trace']):
                self.assertEqual(seg['segment_id'],ref['segment_id']);self.assertTrue(set(ref['block_ids'])<=set(by))
                if seg['role'] in ('context','discovery'):
                    claim=by[ref['block_ids'][0]];self.assertEqual(seg['text'],claim['text']);self.assertEqual(claim['claim_status'],'pending')
                    self.assertTrue(claim['conditions'] and claim['mandatory_limit'] and claim['source_ids'])
                if seg['role']=='demonstration':self.assertEqual(seg['text'],case_text(by[ref['block_ids'][0]]))

    def test_numerical_readings(self):
        by={b['id']:b for d in self.drafts for b in d['scientific_blocks'] if b['kind']=='illustrative_case'}
        self.assertIn('vinte e nove vírgula quarenta e três quilopascais',case_text(by['HYD-HIGH']))
        self.assertIn('dezesseis newton-metros',case_text(by['TOR-FAR']))
        self.assertIn('dez mil newtons',case_text(by['JAC-GAIN']))
        self.assertIn('um milímetro',case_text(by['JAC-GAIN']))
        self.assertIn('dez joules na entrada e dez na saída',case_text(by['JAC-GAIN']))
        with self.assertRaises(ContractError):speak(999)

    def test_duration_nominal_and_no_measured_audio(self):
        for d in self.drafts:
            t=duration(d['narration']);self.assertEqual(t,d['timing'])
            self.assertGreaterEqual(t['nominal_seconds'],45);self.assertLessEqual(t['nominal_seconds'],90)
            self.assertTrue(t['within_window_at_all_assumed_rates']);self.assertIsNone(t['actual_audio_seconds'])
            self.assertLessEqual(words(d['script']['segments'][0]['text']),20)

    def test_duration_rejects_overlong_draft(self):
        self.altered(lambda r:r['topics'][2].update(resolution=' '.join(['palavra']*85)))

    def test_stale_handoff(self):
        self.altered(lambda r:r['topics'][0].update(handoff_sha256='0'*64))

    def test_wrong_case(self):
        self.altered(lambda r:r['topics'][0].update(case_id='TOR-FAR'))
        self.altered(lambda r:r['topics'][0].update(case_id='HYD-LOW'))

    def test_invalid_strategy_or_extra_fields(self):
        self.altered(lambda r:r['topics'][0]['hooks'].update(utility='Como funciona essa instalação?'))
        self.altered(lambda r:r['topics'][0].update(provider_text='invented'))

    def test_missing_or_identical_treatment(self):
        self.altered(lambda r:r['topics'][0]['hooks'].pop('contrast'))
        self.altered(lambda r:r['topics'][0]['hooks'].update(contrast=r['topics'][0]['hooks']['curiosity']))

    def test_missing_or_duplicate_topic(self):
        self.altered(lambda r:r['topics'].pop())
        self.altered(lambda r:r['topics'].append(r['topics'][0]))

    def test_mutated_and_rehashed_report(self):
        r=copy.deepcopy(self.report);d=r['artifact']['drafts'][0]
        d['script']['segments'][1]['text']='A cor do cano determina a pressão.'
        d['narration']='\n\n'.join(s['text'] for s in d['script']['segments'])
        d['draft_sha256']=fingerprint({k:v for k,v in d.items() if k!='draft_sha256'})
        r['artifact_sha256']=fingerprint(r['artifact']);r['qa']['artifact_sha256']=r['artifact_sha256']
        with self.assertRaises(ContractError):verify(r,DATE)

    def test_release_or_full_qa_cannot_pass(self):
        for gate in ('QG-02','QG-03','QG-07'):
            with self.assertRaises(ContractError):validate_report(dict(self.report['qa'],gate_id=gate),expected_sha256=self.report['artifact_sha256'])
        with self.assertRaises(ContractError):validate_report(dict(self.report['qa'],release_authorized=True),expected_sha256=self.report['artifact_sha256'])

    def test_blind_packet_separate_key(self):
        p,key=_blind_design(self.report,DATE);self.assertEqual(p,self.packet)
        self.assertEqual(len(p['groups']),3);self.assertNotIn('mapping',p);self.assertNotIn('seed',p)
        lookup={d['script']['script_id']:d for d in self.drafts}
        for g in p['groups']:
            self.assertEqual(len(g['drafts']),3)
            for d in g['drafts']:
                self.assertEqual(set(d),{'blind_id','narration'})
                self.assertEqual(d['narration'],lookup[key['mapping'][d['blind_id']]['script_id']]['narration'])
        self.assertEqual(len(key['mapping']),9)

    def test_review_never_promotes(self):
        r=record_review(self.report,DATE,self.submission());self.assertEqual(r['declared_ratings'],9)
        self.assertEqual(len(r['declared_scores_unblinded']),9);self.assertFalse(r['independence_verified'])
        self.assertFalse(r['ranking_authorized']);self.assertFalse(r['production_authorized']);self.assertEqual(r['qg03'],'blocked')

    def test_review_invalid_score(self):
        s=self.submission();s['ratings'][0]['scores'][RUBRIC[0]]=True
        with self.assertRaises(ContractError):record_review(self.report,DATE,s)

    def test_review_incomplete_or_duplicate(self):
        s=self.submission();s['ratings'].pop()
        with self.assertRaises(ContractError):record_review(self.report,DATE,s)
        s=self.submission();s['ratings'].append(s['ratings'][0])
        with self.assertRaises(ContractError):record_review(self.report,DATE,s)

    def test_stale_review_packet(self):
        s=self.submission();s['packet_sha256']='0'*64
        with self.assertRaises(ContractError):record_review(self.report,DATE,s)
