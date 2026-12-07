"""Regression tests for the offline radar intake."""
import tempfile
import unittest
from pathlib import Path
from ei.contracts import ROOT, ContractError
from ei.radar import build_batch, FAMILIES, WEIGHTS

SEED = ROOT/'research/radar/seed.tsv'
SOURCES = ROOT/'research/radar/sources.json'


class RadarTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.seed = Path(self.tmp.name)/'seed.tsv'
        self.rows = SEED.read_text(encoding='utf-8').splitlines()

    def batch(self, rows):
        self.seed.write_text('\n'.join(rows)+'\n', encoding='utf-8')
        return build_batch(self.seed, SOURCES)

    def test_seed(self):
        r = build_batch(SEED, SOURCES)
        self.assertEqual(len(r['candidates']), 30)
        self.assertEqual(r['duplicates'], [])
        self.assertEqual(r['approved_count'], 0)
        self.assertEqual(r['demand_measured_count'], 0)
        self.assertEqual(len(FAMILIES), 15)
        self.assertEqual(sum(WEIGHTS.values()), 100)

    def test_deterministic(self):
        self.assertEqual(build_batch(SEED, SOURCES), build_batch(SEED, SOURCES))

    def test_exact_duplicate_retained(self):
        r = self.batch(self.rows + [self.rows[1]])
        self.assertEqual(len(r['candidates']), 30)
        self.assertEqual(len(r['duplicates']), 1)
        self.assertEqual(r['duplicates'][0]['duplicate_of'], r['candidates'][0]['candidate_id'])

    def test_same_lesson_flags_review(self):
        row = self.rows[1].split('\t'); row[1] = 'other_tank'; row[4] = 'Como muda a pressao em outro tanque?'
        r = self.batch(self.rows + ['\t'.join(row)])
        self.assertEqual(len(r['review_pairs']), 1)
        self.assertEqual(len(r['candidates']), 31)

    def test_missing_demand_stays_unknown(self):
        for c in build_batch(SEED, SOURCES)['candidates']:
            self.assertIsNone(c['scores']['demand'])
            self.assertIsNone(c['editorial_score'])
            self.assertEqual(c['status'], 'candidate')
            self.assertTrue(c['research_required'])
            self.assertEqual(c['claim_ids'], [])

    def test_unknown_family(self):
        with self.assertRaises(ContractError):
            self.batch([self.rows[0], self.rows[1].replace('hydraulics\t', 'unknown\t', 1)])

    def test_unknown_source(self):
        with self.assertRaises(ContractError):
            self.batch([self.rows[0], self.rows[1].replace('\tfluid\t', '\tfake\t')])

    def test_extra_column(self):
        with self.assertRaises(ContractError):
            self.batch([self.rows[0], self.rows[1]+'\tapproved'])

    def test_stable_identity_after_question_edit(self):
        row = self.rows[1].split('\t'); row[4] = 'Qual a relacao entre altura e pressao?'
        a = self.batch(self.rows[:2])['candidates'][0]['candidate_id']
        b = self.batch([self.rows[0], '\t'.join(row)])['candidates'][0]['candidate_id']
        self.assertEqual(a, b)
