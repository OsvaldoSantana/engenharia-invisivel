import copy
import json
import tempfile
import unittest
from pathlib import Path
from ei.contracts import ContractError, load
from ei.knowledge import DATA, GATE, build, evaluate, verify
from ei.panel import fingerprint
from ei.qa import validate_report

DATE='2026-12-07'


class KnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=load(DATA)
        cls.report=build(DATE)

    def changed(self, mutation):
        data=copy.deepcopy(self.raw);mutation(data)
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'bad.json';f.write_text(json.dumps(data),encoding='utf-8')
            with self.assertRaises(ContractError): build(DATE,data=f)

    def test_pilot_scope(self):
        a=self.report['artifact'];self.assertEqual(a['summary'],{'packs':3,'claims':6,'cases':9,'sources':5,'independently_verified_claims':0,'scientifically_approved':0})
        self.assertFalse(a['production_authorized']);self.assertFalse(a['publication_authorized']);self.assertEqual(self.report['qa']['gate_id'],GATE)
        self.assertEqual(self.report['qa']['status'],'pass');self.assertFalse(self.report['qa']['release_authorized'])

    def test_hydrostatic_depth(self):
        a=lambda h:evaluate('hydrostatic',{'rho_kg_m3':1000,'g_m_s2':9.81,'h_m':h})['p_pa']
        self.assertEqual(a(0),0);self.assertAlmostEqual(a(3)/a(.5),6)

    def test_torque_direction(self):
        a=lambda angle:evaluate('torque',{'r_m':.8,'force_n':20,'angle_deg':angle})['torque_nm']
        self.assertEqual(a(0),0);self.assertEqual(a(180),0);self.assertAlmostEqual(a(90),16)
        self.assertAlmostEqual(a(30),8)

    def test_hydraulic_energy(self):
        a=evaluate('hydraulic',{'area1_m2':.0001,'area2_m2':.01,'force1_n':100,'travel1_m':.1})
        self.assertAlmostEqual(a['force2_n'],10000);self.assertAlmostEqual(a['travel2_m'],.001)
        self.assertAlmostEqual(a['work1_j'],a['work2_j'])

    def test_bad_units_and_values(self):
        for inputs in ({'rho_kg_m3':1000,'g_m_s2':9.81,'h_cm':50},{'rho_kg_m3':1000,'g_m_s2':9.81,'h_m':-1},{'rho_kg_m3':True,'g_m_s2':9.81,'h_m':1},{'rho_kg_m3':1000,'g_m_s2':9.81,'h_m':float('inf')}):
            with self.subTest(inputs=inputs),self.assertRaises(ContractError):evaluate('hydrostatic',inputs)
        with self.assertRaises(ContractError):evaluate('hydraulic',{'area1_m2':0,'area2_m2':1,'force1_n':1,'travel1_m':1})
        with self.assertRaises(ContractError):evaluate('torque',{'r_m':1,'force_n':1,'angle_deg':181})

    def test_no_arbitrary_model(self):
        with self.assertRaises(ContractError):evaluate('__import__',{})
        self.changed(lambda d:d['packs'][0]['claims'][0]['claim'].update(formula='eval(user_input)'))

    def test_selection_binding(self):
        self.changed(lambda d:d['packs'][0].update(candidate_sha256='0'*64))
        self.changed(lambda d:d['packs'][0].update(selection_decision_id='fake'))

    def test_source_binding(self):
        self.changed(lambda d:d['packs'][0]['claims'][0]['claim'].update(source_ids=['unknown']))
        self.changed(lambda d:d['sources'][0].update(url='https://example.org/source'))

    def test_numeric_mismatch(self):
        self.changed(lambda d:d['packs'][0]['cases'][0]['expected'].update(p_pa=49050))
        self.changed(lambda d:d['packs'][2]['cases'][0]['expected'].update(work2_j=1000))

    def test_no_fake_approval(self):
        self.changed(lambda d:d['packs'][0].update(scientific_approval=True))
        self.changed(lambda d:d['packs'][0]['claims'][0]['claim'].update(verification_status='verified'))
        with self.assertRaises(ContractError):validate_report(dict(self.report['qa'],gate_id='QG-02'),expected_sha256=self.report['artifact_sha256'])

    def test_missing_limits_or_cases(self):
        self.changed(lambda d:d['packs'][0].update(limitations=[]))
        self.changed(lambda d:d['packs'][0]['cases'].pop())

    def test_duplicate_claim(self):
        self.changed(lambda d:d['packs'][1]['claims'][0]['claim'].update(claim_id=d['packs'][0]['claims'][0]['claim']['claim_id']))

    def test_reproducible_report(self):
        self.assertEqual(verify(self.report,DATE),self.report)
        r=copy.deepcopy(self.report);r['artifact']['dossiers'][0]['pack']['claims'][0]['claim']['statement']='A pressao aumenta com distancia horizontal.'
        r['artifact_sha256']=fingerprint(r['artifact']);r['qa']['artifact_sha256']=r['artifact_sha256']
        with self.assertRaises(ContractError):verify(r,DATE)
