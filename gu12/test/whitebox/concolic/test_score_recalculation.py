"""#18 concolic replay of individual predicate flips from a valid file."""

import unittest

from gu12.test.recalculation_cases import applicant
from scoring.credit_scoring import recalculate_score


class ConcolicRecalculation(unittest.TestCase):
    def test_flip_alias_then_cap_and_recover(self):
        person = applicant()
        self.assertEqual(recalculate_score(person)["score"], 630)
        self.assertEqual(recalculate_score(person, "High Risk")["score"], 685)
        person.payment_records[-1] = "MISSED"
        capped = recalculate_score(person, "High Risk")
        self.assertEqual((capped["raw_score"], capped["score"]), (652, 599))
        person.payment_records[-1] = "LATE_30"
        self.assertEqual(recalculate_score(person, "High Risk")["cap_flags"], [])

    def test_negate_one_guard_per_restart(self):
        # Start with a fresh seed after each failed request so faults cannot mask one another.
        self.assertEqual(recalculate_score(applicant())["raw_score"], 630)
        for field, value, reason in (
            ("public_records", [{}], "negative_records"), ("accounts", [], "utilisation"),
            ("payment_records", [], "payment history"), ("monthly_income", 0, "debt-to-income"),
            ("accounts", [None], "Malformed"),
        ):
            person = applicant()
            setattr(person, field, value)
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                recalculate_score(person)
        with self.assertRaisesRegex(ValueError, "profile"):
            recalculate_score(applicant(), "")
        with self.assertRaisesRegex(ValueError, "CreditApplicant"):
            recalculate_score(None)
