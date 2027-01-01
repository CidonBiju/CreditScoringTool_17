import unittest

from decision.risk_decision import assess_loan_request_suitability as assess
from random import Random


class TestRandomSuitability(unittest.TestCase):
    def test_seeded_requests_in_pence(self):
        rng = Random(407)
        for _ in range(250):
            amount = rng.randint(1, 6000000)
            limit = rng.randint(50000, 5000000)
            flag = rng.choice([True, False])
            with self.subTest(amount=amount, limit=limit, flag=flag):
                result = assess(amount / 100, limit / 100, {"affordable": flag})
                self.assertIs(result["suitable"], flag and amount <= limit)
                expected = limit / 100 if flag and amount > limit else None
                self.assertEqual(result["suggested_amount"], expected)
