"""#16 seeded random testing using interval membership and an exact rational oracle."""

import unittest
from fractions import Fraction
from random import Random

from ingestion.credit_applicant import CreditApplicant
from scoring.credit_scoring import compare_with_age_bracket


class RandomPeerComparison(unittest.TestCase):
    def test_generated_populations(self):
        rng = Random(1601)
        bands = [(18, 24, "18-24"), (25, 34, "25-34"), (35, 44, "35-44"),
                 (45, 54, "45-54"), (55, 64, "55-64"), (65, 120, "65+")]
        for trial in range(250):
            low, high, label = rng.choice(bands)
            age, score = rng.randint(low, high), rng.randint(300, 850)
            sample, included = [], []
            for i in range(rng.randrange(40)):
                years = rng.randint(18, 120)
                values = [rng.randint(300, 850) for _ in range(rng.randrange(4))]
                history = [{"score": x} for x in values]
                sample.append(CreditApplicant(f"APP-{i:02}", "Example", years, score_history=history))
                if low <= years <= high and values:
                    included.append(values[0])
            with self.subTest(trial=trial, age=age):
                if included:
                    mean = round(Fraction(sum(included), len(included)), 2)
                    self.assertEqual(compare_with_age_bracket(score, age, sample),
                                     {"age_bracket": label, "bracket_average": float(mean),
                                      "difference": float(score - mean)})
                else:
                    with self.assertRaisesRegex(ValueError, "No scores"):
                        compare_with_age_bracket(score, age, sample)

    def test_generated_invalid_inputs(self):
        # Keep one valid observation so a missing-data error cannot mask invalid inputs.
        rng = Random(1602)
        for trial in range(80):
            age, score = rng.randint(18, 120), rng.randint(300, 850)
            bad_age = rng.choice([rng.randrange(18), rng.randint(121, 200), False])
            bad_score = rng.choice([rng.randrange(300), rng.randint(851, 1000), "600"])
            good = CreditApplicant("APP-01", "One", age, score_history=[{"score": score}])
            bad = CreditApplicant("APP-02", "Two", age)
            bad.score_history = rng.choice([{}, [None], [{"score": bad_score}]])
            cases = [(bad_score, age, [good]), (score, bad_age, [good]), (score, age, (good,)),
                     (score, age, [good, bad]), (score, age, [good, None]),
                     (score, age, [good, CreditApplicant("APP-03", "Three", bad_age)]),
                     (score, age, [good, CreditApplicant(rng.choice(["", None, "app-01"]), "Four",
                                                        age, score_history=[{"score": score}])])]
            for case in cases:
                with self.subTest(trial=trial, case=case), self.assertRaises(ValueError):
                    compare_with_age_bracket(*case)
