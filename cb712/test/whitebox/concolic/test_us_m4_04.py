import unittest

from decision.risk_decision import calculate_max_loan_amount as limit


from ...loan_limit_trace import capture


class TestLoanConcolic(unittest.TestCase):
    def test_negate_seed_constraints(self):
        # Prime seed reaches 0 <= D < 40 and 500 <= 12I < 50000.
        def run(income, dti):
            value, _, paths = capture(lambda: limit("Prime", income, dti))
            return value, paths[0]

        value, seed = run(1000, 20)
        self.assertEqual(value, 12000)
        for predicate, income, dti, expected in (
                (10, 1000, 60, 0), (13, 1000, 40, 6000),
                (14, 41, 20, 0), (15, 4167, 20, 50000)):
            with self.subTest(predicate=predicate):
                index = [number for number, _ in seed].index(predicate)
                result, path = run(income, dti)
                self.assertEqual(path[:index], seed[:index])
                self.assertEqual(path[index][0], predicate)
                self.assertNotEqual(path[index][1], seed[index][1])
                self.assertEqual(result, expected)
