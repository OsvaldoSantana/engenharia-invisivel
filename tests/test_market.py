import copy
import unittest
from datetime import date
from ei.contracts import ContractError, load
from ei.market import DATA, build_report, combine_batches, ingest_evidence
from ei.radar import build_batch, source_entry


class MarketTests(unittest.TestCase):
    def setUp(self):
        self.report = build_report(as_of='2026-12-07')
        self.rows = load(DATA/'evidence01.json')
        self.ids = {r['candidate_id'] for r in self.report['candidates']}

    def ingest(self, rows):
        return ingest_evidence(rows, self.ids, date(2026, 12, 7))

    def test_corpus(self):
        s = self.report['summary']
        self.assertEqual((s['candidates'], s['review_leads'], s['topics_with_current_review_leads']), (38, 7, 4))
        self.assertEqual((s['approved'], s['demand_measured']), (0, 0))
        self.assertEqual(self.report['duplicates'], [])
        self.assertEqual(len(self.report['research_queue']), 38)

    def test_reproducible(self):
        self.assertEqual(self.report, build_report(as_of='2026-12-07'))

    def test_no_scores_or_training(self):
        for x in self.report['research_queue']:
            self.assertIsNone(x['editorial_score'])
            self.assertIsNone(x['demand_score'])
            self.assertFalse(x['approved'])
        for e in self.report['evidence']:
            self.assertFalse(e['ranking_allowed'])
            self.assertFalse(e['training_allowed'])
            self.assertEqual(e['permitted_use'], 'manual_review_only')

    def test_stale(self):
        r = build_report(as_of='2027-01-06')
        self.assertEqual(r['summary']['stale_leads'], 7)
        self.assertEqual(r['summary']['topics_with_current_review_leads'], 0)
        self.assertTrue(all(not x['review_evidence_ids'] for x in r['research_queue']))

    def test_duplicate_rejected(self):
        with self.assertRaises(ContractError): self.ingest(self.rows + [self.rows[0]])

    def test_cross_batch_duplicate(self):
        b = build_batch(DATA/'seed.tsv', DATA/'sources.json')
        c, d, _ = combine_batches([b, b])
        self.assertEqual((len(c), len(d)), (30, 30))

    def test_unknown_candidate(self):
        x = copy.deepcopy(self.rows); x[0]['candidate_id'] = 'missing'
        with self.assertRaises(ContractError): self.ingest(x)

    def test_negative_boolean_count(self):
        for v in (-1, True, 1.5, None):
            x = copy.deepcopy(self.rows); x[0]['reported_views'] = v
            with self.assertRaises(ContractError): self.ingest(x)

    def test_coverage_not_measurement(self):
        x = copy.deepcopy(self.rows); x[2]['reported_views'] = 50
        with self.assertRaises(ContractError): self.ingest(x)

    def test_time_not_invented(self):
        self.assertIsNone(self.report['evidence'][0]['snapshot_on'])
        for field, value in [('retrieved_on', '2026-12-08'), ('snapshot_on', '2020-01-01'), ('published_on', '2026-02-30')]:
            x = copy.deepcopy(self.rows); x[0][field] = value
            with self.assertRaises(ContractError): self.ingest(x)

    def test_url_and_scope_fail_closed(self):
        for url in ('https://www.youtube.com.evil.test/watch?v=Y-2wfVv6Pn8', 'https://www.youtube.com/watch?v=Y-2wfVv6Pn8&other=1'):
            x = copy.deepcopy(self.rows); x[0]['url'] = url
            with self.assertRaises(ContractError): self.ingest(x)
        x = copy.deepcopy(self.rows); x[0]['training_allowed'] = True
        with self.assertRaises(ContractError): self.ingest(x)

    def test_curated_source_validation(self):
        e = load(DATA/'sources02.json')['drag']
        self.assertEqual(source_entry('drag', e)[1], {'Drag'})
        for url in ('https://www1.grc.nasa.gov.evil.test/drag/', 'https://www1.grc.nasa.gov/drag/?x=1'):
            with self.assertRaises(ContractError): source_entry('drag', dict(e, url=url))
