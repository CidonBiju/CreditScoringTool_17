import unittest

from decision.risk_decision import assess_repayment_affordability as assess


class TestRandomAffordability(unittest.TestCase):
    def test_seeded_pence_oracle(self):
        import random
        rng = random.Random(406)
        for i in range(250):
            income = rng.randint(10000, 1000000)
            current = rng.randint(0, income * 6 // 5)
            payment = rng.randint(1, income // 2)
            with self.subTest(i=i, income=income, current=current, payment=payment):
                result = assess(payment / 100, income / 100, current / 100)
                total = current + payment
                self.assertIs(result["affordable"], 5 * total < 2 * income)
                self.assertAlmostEqual(result["repayment_ratio"], 100 * total / income)
                higher = assess(payment / 100, income / 100, (current + 1) / 100)
                self.assertGreater(higher["repayment_ratio"], result["repayment_ratio"])
                if not result["affordable"]:
                    self.assertFalse(higher["affordable"])
