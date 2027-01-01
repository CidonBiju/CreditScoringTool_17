"""#17 seeded random testing with a decision table as the oracle."""

import unittest
from random import Random

from gu12.test.score_cap_cases import PAYMENT, RECORD, profile
from scoring.credit_scoring import flag_score_caps


class RandomCaps(unittest.TestCase):
    def test_random_valid_profiles(self):
        rng = Random(1701)
        for trial in range(400):
            score = rng.randint(300, 850)
            events = rng.choice([0, rng.randint(1, 72)])
            level = rng.randrange(5)
            reasons = {(False, False): [], (True, False): [PAYMENT],
                       (False, True): [RECORD.format(level)],
                       (True, True): [PAYMENT, RECORD.format(level)]}
            expected = reasons[events != 0, level in (3, 4)] if score >= 600 else []
            with self.subTest(trial=trial, score=score, events=events, level=level):
                self.assertEqual(flag_score_caps(profile(events, level), score), expected)

    def test_one_invalid_field_per_trial(self):
        rng = Random(1702)
        for trial in range(120):
            score = rng.randint(300, 850)
            bad = rng.choice([None, False, "1", -rng.randint(1, 50), 1.5])
            for metrics, value in ((profile(), bad), (profile(bad), score), (profile(0, bad), score),
                                   (bad, score), ({"payment_history": bad}, score),
                                   ({"payment_history": {"severe_events": 0}, "negative_records": bad}, score)):
                with self.subTest(trial=trial, metrics=metrics, value=value), self.assertRaises(ValueError):
                    flag_score_caps(metrics, value)
