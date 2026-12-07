import copy
import unittest
from ei.contracts import ContractError
from ei.qa import panel_design_report, validate_report


class QATests(unittest.TestCase):
    def setUp(self):
        self.sha = 'a'*64
        self.report = panel_design_report({'plan_sha256': self.sha}, frozen=True, balanced=True, unique=True, blind=True)

    def test_pass_is_not_release(self):
        self.assertEqual(self.report['status'], 'pass')
        self.assertFalse(self.report['release_authorized'])
        self.assertEqual(self.report['review_kind'], 'automated_self_check')

    def test_stale_hash(self):
        with self.assertRaises(ContractError): validate_report(self.report, expected_sha256='b'*64)

    def test_unresolved_check(self):
        r = copy.deepcopy(self.report); r['criteria'][0]['result'] = 'pending'
        with self.assertRaises(ContractError): validate_report(r, expected_sha256=self.sha)

    def test_missing_or_duplicate_check(self):
        for criteria in (self.report['criteria'][1:], self.report['criteria']+[self.report['criteria'][0]]):
            r = dict(self.report, criteria=criteria)
            with self.assertRaises(ContractError): validate_report(r, expected_sha256=self.sha)

    def test_unimplemented_gate_cannot_pass(self):
        with self.assertRaises(ContractError): validate_report(dict(self.report, gate_id='QG-07'), expected_sha256=self.sha)

    def test_independent_review_not_forged(self):
        with self.assertRaises(ContractError): validate_report(dict(self.report, review_kind='independent_review'), expected_sha256=self.sha)

    def test_no_release_flag(self):
        with self.assertRaises(ContractError): validate_report(dict(self.report, release_authorized=True), expected_sha256=self.sha)

    def test_failure_blocked(self):
        r = panel_design_report({'plan_sha256': self.sha}, frozen=True, balanced=False, unique=True, blind=True)
        self.assertEqual(r['status'], 'blocked')
