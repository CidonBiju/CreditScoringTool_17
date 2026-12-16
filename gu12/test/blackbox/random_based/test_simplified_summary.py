import random
import unittest
from copy import deepcopy

from scoring.credit_scoring import generate_score_summary


class TestRandomSummaries(unittest.TestCase):
    def test_seeded_rankings_match_independent_phrases(self):
        # Random-based: select precomputed phrases so the oracle does no rounding.
        rng = random.Random(1901)
        cases = [(0.002, "less than 0.01 points"), (1.0, "1 point"), (2, "2 points"),
                 (3.456, "3.46 points"), (8.25, "8.25 points"), (16.0, "16 points")]
        for trial in range(100):
            score = rng.randint(300, 850)
            expected = [f"Your credit score is {score}."]
            factors = {"top_positive": [], "top_negative": []}
            for group, sign, verb in (("top_positive", 1, "raised"), ("top_negative", -1, "lowered")):
                selected = sorted(rng.sample(cases, rng.randint(0, 3)), reverse=True)
                for i, (amount, phrase) in enumerate(selected):
                    factors[group].append((f"factor_{sign * (i + 1)}", sign * amount))
                    expected.append(f"Your factor {sign * (i + 1)} {verb} your score by {phrase}.")
            if len(expected) == 1:
                expected.append("No factors raised or lowered your score.")
            with self.subTest(trial=trial):
                before = deepcopy(factors)
                self.assertEqual(generate_score_summary(score, factors), " ".join(expected))
                self.assertEqual(factors, before)

    def test_seeded_invalid_rankings(self):
        # Random-based fault injection: change one field of a valid request at a time.
        rng = random.Random(1902)
        for trial in range(60):
            score = rng.randint(300, 850)
            sample = rng.choice([None, {}, {"top_positive": [("x", 1)], "top_negative": []}])
            if sample:
                bad = rng.choice([("x", 0), ("x", -1), ("x", False), (None, 1), ("x",)])
                sample["top_positive"] = [bad]
            with self.subTest(trial=trial), self.assertRaises(ValueError):
                generate_score_summary(score, sample)
