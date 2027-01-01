import unittest

from decision.risk_decision import assess_loan_request_suitability as assess
from ...suitability_trace import capture


class TestSuitabilityConcolic(unittest.TestCase):
    def test_negate_seed_constraints(self):
        def run(limit, flag):
            result, _, paths = capture(lambda: assess(600, limit, {"affordable": flag}))
            return result, paths[0]

        seed, before = run(600, True)
        self.assertTrue(seed["suitable"])
        for predicate, limit, flag, phrase in (
                (9, 0, True, "No borrowing"), (10, 600, False, "unaffordable"),
                (12, 599, True, "Recheck")):
            with self.subTest(predicate=predicate):
                result, after = run(limit, flag)
                index = [number for number, _ in before].index(predicate)
                self.assertEqual(after[:index], before[:index])
                self.assertEqual(after[index][0], predicate)
                self.assertNotEqual(after[index][1], before[index][1])
                self.assertFalse(result["suitable"])
                self.assertIn(phrase, result["reason"])
