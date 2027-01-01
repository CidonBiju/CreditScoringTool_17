import unittest

from decision.risk_decision import assess_repayment_affordability as assess


from ...affordability_trace import capture


class TestAffordabilityConcolic(unittest.TestCase):
    def test_negate_seed_constraints(self):
        # P=100 and I=1000. For C=100 all four rejection guards are false.
        seed, _, paths = capture(lambda: assess(100, 1000, 100))
        self.assertTrue(seed["affordable"])
        before = paths[0]
        for predicate, current, phrase in (
                (11, 1000, "Existing commitments"), (12, 900, "no income"),
                (13, 500, "at least 60%"), (14, 300, "at least 40%")):
            with self.subTest(predicate=predicate):
                index = [number for number, _ in before].index(predicate)
                result, _, traces = capture(lambda: assess(100, 1000, current))
                after = traces[0]
                self.assertEqual(after[:index], before[:index])
                self.assertEqual(after[index][0], predicate)
                self.assertNotEqual(after[index][1], before[index][1])
                self.assertFalse(result["affordable"])
                self.assertIn(phrase, result["reason"])
