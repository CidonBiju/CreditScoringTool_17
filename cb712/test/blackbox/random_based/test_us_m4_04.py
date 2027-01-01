import unittest

from decision.risk_decision import calculate_max_loan_amount as limit


class TestLoanRandom(unittest.TestCase):
    def test_seeded_limits_in_pence(self):
        import random
        rng = random.Random(404)
        for i in range(250):
            tier, months, ceiling = rng.choice((
                ("Prime", 12, 5000000), ("Near Prime", 8, 3000000),
                ("Subprime", 4, 1000000), ("High Risk", 0, 0)))
            pennies = rng.randint(1, 900000)
            dti = rng.randint(0, 100)
            divisor = 1 if dti < 40 else 2
            amount = min(ceiling, pennies * months // divisor)
            expected = amount / 100 if dti < 60 and amount >= 50000 else 0
            with self.subTest(i=i, tier=tier, pennies=pennies, dti=dti):
                self.assertEqual(limit(tier, pennies / 100, dti), expected)
