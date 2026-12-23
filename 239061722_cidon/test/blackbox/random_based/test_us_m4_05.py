import unittest

from decision.risk_decision import recommend_interest_rate as rate


class TestRandomRates(unittest.TestCase):
    def test_seeded_rate_table(self):
        import random
        from bisect import bisect_right

        # Rows are amount bands, columns are term bands.
        extras = ((0, 0.75, 1.5), (0.5, 1.25, 2), (1, 1.75, 2.5))
        tiers = (("Prime", 5), ("Near Prime", 8), ("Subprime", 13), ("High Risk", 20))
        rng = random.Random(405)
        for i in range(250):
            tier, base = rng.choice(tiers)
            pence = rng.randint(1, 5000000)
            months = rng.randint(1, 96)
            row = bisect_right((1000000, 2500000), pence)
            col = bisect_right((37, 61), months)
            with self.subTest(i=i, tier=tier, pence=pence, months=months):
                actual = rate(tier, pence / 100, months)
                self.assertEqual(actual, base + extras[row][col])
                self.assertGreaterEqual(rate(tier, pence / 100, months + 1), actual)
                self.assertGreaterEqual(rate(tier, (pence + 1) / 100, months), actual)
