import random
import unittest

from scoring.credit_scoring import rank_score_factors


class TestRandomRanking(unittest.TestCase):
    def test_seeded_breakdowns_against_pairwise_rank(self):
        # Random-based: an independent oracle counts rivals ahead of each factor.
        rng = random.Random(11)
        for case in range(100):
            entries = [(f"factor_{i}", rng.randint(-6, 6) / 2)
                       for i in range(rng.randrange(16))]
            rng.shuffle(entries)
            expected = {"top_positive": [], "top_negative": []}
            for bucket, sign in (("top_positive", 1), ("top_negative", -1)):
                candidates = [(name, points) for name, points in entries if sign * points > 0]
                by_rank = {}
                for index, entry in enumerate(candidates):
                    strength = abs(entry[1])
                    ahead = sum(abs(other[1]) > strength or
                                (abs(other[1]) == strength and j < index)
                                for j, other in enumerate(candidates))
                    by_rank[ahead] = entry
                expected[bucket] = [by_rank[k] for k in range(min(3, len(candidates)))]
            with self.subTest(case=case, breakdown=entries):
                self.assertEqual(rank_score_factors(dict(entries)), expected)
