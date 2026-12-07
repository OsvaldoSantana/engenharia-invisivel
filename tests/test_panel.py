import copy
from collections import Counter
import unittest
from ei.contracts import ContractError
from ei.market import build_report
from ei.panel import PROTOCOL, make_plan, analyze, cards_for_slot, wilson


class PanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.topics = build_report(as_of='2026-12-07')['candidates']
        cls.plan = make_plan(cls.topics)

    def data(self, origin='fixture'):
        return {'origin': origin, 'plan_sha256': self.plan['plan_sha256'],
                'participants': [{'slot': 'S001', 'participant_id': 'PID-'+'1'*32,
                                  'adult_confirmed': True, 'consented': True, 'consent_version': PROTOCOL['consent_version']}],
                'responses': [{'slot': 'S001', 'position': 1, 'answer': 'yes'}]}

    def approval(self):
        return {'approval_id': 'APR-test', 'plan_sha256': self.plan['plan_sha256'],
                'consent_version': PROTOCOL['consent_version'], 'purpose': 'exploratory_reporting',
                'recruitment': 'voluntary_adult_convenience'}

    def test_balance_and_reproducibility(self):
        self.assertEqual(self.plan, make_plan(list(reversed(self.topics))))
        a = self.plan['assignments']
        self.assertEqual(len(a), 76)
        self.assertTrue(all(len(set(s['cards'])) == 6 for s in a))
        self.assertEqual(set(Counter(cid for s in a for cid in s['cards']).values()), {12})

    def test_blinded_card(self):
        cards = cards_for_slot(self.plan, 'S001')
        self.assertTrue(all(set(c) == {'position', 'question'} for c in cards['cards']))
        self.assertNotIn('RAD-', str(cards))

    def test_empty_no_invention(self):
        r = analyze(self.plan)
        self.assertEqual((r['planned_slots'], r['planned_cards'], r['participants'], r['valid_responses']), (76,456,0,0))
        self.assertTrue(all(x['interest_fraction'] is None and x['wilson95'] is None for x in r['topics']))
        self.assertFalse(r['ranking_allowed'])

    def test_plan_tampering(self):
        p = copy.deepcopy(self.plan); p['assignments'][0]['cards'].reverse()
        with self.assertRaises(ContractError): analyze(p)

    def test_fixture_cannot_promote(self):
        r = analyze(self.plan, self.data())
        self.assertEqual(r['valid_responses'], 1)
        self.assertTrue(all(x['interest_fraction'] is None for x in r['topics']))
        self.assertFalse(r['promotion_allowed']); self.assertFalse(r['training_allowed'])

    def test_no_consent(self):
        for field, val in [('adult_confirmed', False), ('consented', False), ('consented', 1), ('consent_version','wrong')]:
            d = self.data(); d['participants'][0][field] = val
            with self.assertRaises(ContractError): analyze(self.plan, d)

    def test_duplicate_person_and_slot(self):
        for slot in ('S001','S002'):
            d = self.data(); d['participants'].append(dict(d['participants'][0], slot=slot))
            with self.assertRaises(ContractError): analyze(self.plan, d)

    def test_no_identifying_fields(self):
        d = self.data(); d['participants'][0]['email'] = 'not-used@example.invalid'
        with self.assertRaises(ContractError): analyze(self.plan, d)

    def test_duplicate_and_outside_assignment(self):
        d = self.data(); d['responses'].append(d['responses'][0])
        with self.assertRaises(ContractError): analyze(self.plan, d)
        for field, value in [('position', True), ('position',7), ('slot','S002'), ('answer','maybe')]:
            d = self.data(); d['responses'][0][field] = value
            with self.assertRaises(ContractError): analyze(self.plan, d)

    def test_missing_vs_skip(self):
        d = self.data(); d['responses'][0]['answer'] = 'skip'
        r = analyze(self.plan,d)
        self.assertEqual(sum(x['skipped'] for x in r['topics']), 1)
        self.assertEqual(sum(x['missing_enrolled'] for x in r['topics']), 5)
        self.assertEqual(r['valid_responses'], 0)

    def test_first_party_scope(self):
        d = self.data('first_party')
        with self.assertRaises(ContractError): analyze(self.plan,d)
        a = self.approval(); a['purpose'] = 'training'
        with self.assertRaises(ContractError): analyze(self.plan,d,a)
        self.assertTrue(all(x['interest_fraction'] is None for x in analyze(self.plan,d,self.approval())['topics']))

    def test_first_party_descriptive_math_using_test_only_data(self):
        d = self.data('first_party'); d['participants'] = []; d['responses'] = []
        for i,s in enumerate(self.plan['assignments']):
            d['participants'].append({'slot': s['slot'], 'participant_id': f'PID-{i:032x}', 'adult_confirmed': True, 'consented': True, 'consent_version': PROTOCOL['consent_version']})
            for pos in range(1,7): d['responses'].append({'slot': s['slot'], 'position': pos, 'answer': 'yes'})
        r = analyze(self.plan,d,self.approval())
        self.assertEqual(r['valid_responses'],456)
        self.assertTrue(all(x['interest_fraction']==1 and x['wilson95'][0] < 1 for x in r['topics']))
        self.assertFalse(r['ranking_allowed']); self.assertFalse(r['promotion_allowed'])
        self.assertAlmostEqual(wilson(6,12)[0],0.2537816,places=6)
