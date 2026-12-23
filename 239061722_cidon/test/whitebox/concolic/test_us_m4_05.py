import unittest

from decision.risk_decision import recommend_interest_rate as rate


from ...interest_rate_trace import capture


class TestRateConcolic(unittest.TestCase):
    def test_negated_predicates(self):
        def run(args):
            value, _, paths = capture(lambda: rate(*args))
            return value, paths[0]

        # Negate one observed condition while keeping its prefix feasible.
        # Subsequent seeds reach the nested tier checks skipped by Prime.
        cases = (
            (("Prime", 5000, 24), 8, ("Near Prime", 5000, 24), 8),
            (("Near Prime", 5000, 24), 9, ("Subprime", 5000, 24), 13),
            (("Subprime", 5000, 24), 10, ("High Risk", 5000, 24), 20),
            (("Prime", 5000, 24), 11, ("Prime", 25000, 24), 6),
            (("Prime", 5000, 24), 12, ("Prime", 10000, 24), 5.5),
            (("Prime", 5000, 24), 13, ("Prime", 5000, 61), 6.5),
            (("Prime", 5000, 24), 14, ("Prime", 5000, 37), 5.75))
        for seed, predicate, candidate, expected in cases:
            with self.subTest(predicate=predicate):
                _, before = run(seed)
                index = [number for number, _ in before].index(predicate)
                result, after = run(candidate)
                self.assertEqual(after[:index], before[:index])
                self.assertEqual(after[index][0], predicate)
                self.assertNotEqual(after[index][1], before[index][1])
                self.assertEqual(result, expected)
