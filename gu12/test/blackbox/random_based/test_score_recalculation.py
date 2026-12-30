"""#18 random-based testing using exact fractions and fixed seeds."""

import unittest
from fractions import Fraction
from random import Random

from gu12.test.recalculation_cases import applicant
from scoring.credit_scoring import recalculate_score


class RandomRecalculation(unittest.TestCase):
    def test_scores_against_an_independent_fraction_oracle(self):
        rng = Random(1801)
        for trial in range(400):
            # At least £30 outstanding keeps the £30 minimum and 60% DTI fixed.
            balance = rng.randint(30, 1000)
            code, consistency = rng.choice([("LATE_30", 90), ("ON_TIME", 100), ("DEFAULT", 80)])
            choice = rng.choice(["Standard", "Conservative", "High Risk"])
            p, d, u = (60, 25, 15) if choice == "High Risk" else (40, 35, 25)
            weighted = p * (consistency - 50) - 10 * d + u * (50 - Fraction(balance, 10))
            raw = round(575 + Fraction(11, 200) * weighted)
            final = min(raw, 599) if code == "DEFAULT" else raw
            with self.subTest(trial=trial, code=code, profile=choice, balance=balance):
                result = recalculate_score(applicant(balance, code), choice)
                self.assertEqual((result["raw_score"], result["score"]), (raw, final))
                self.assertEqual(bool(result["cap_flags"]), raw != final)

    def test_random_invalid_edits(self):
        rng = Random(1802)
        for trial in range(120):
            person = applicant(rng.randint(30, 1000))
            field, value = rng.choice([
                ("monthly_income", -rng.randint(1, 5000)), ("accounts", []),
                ("accounts", [None]), ("payment_records", []), ("payment_records", ["INVALID"]),
            ])
            setattr(person, field, value)
            with self.subTest(trial=trial, field=field), self.assertRaises(ValueError):
                recalculate_score(person)

    def test_invalid_request_types_and_profile_names(self):
        rng = Random(1803)
        for trial in range(60):
            person = applicant(rng.randint(30, 1000))
            wrong_type = rng.choice([vars(person), person.applicant_id, [person], None])
            wrong_profile = rng.choice(["", "High risk", "Standard ", str(trial), None, []])
            with self.subTest(trial=trial, field="applicant"), self.assertRaises(ValueError):
                recalculate_score(wrong_type)
            with self.subTest(trial=trial, field="profile"), self.assertRaises(ValueError):
                recalculate_score(person, wrong_profile)
