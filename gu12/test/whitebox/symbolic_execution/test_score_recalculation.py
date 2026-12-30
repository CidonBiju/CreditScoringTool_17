"""#18 replay of manually derived path conditions P1 to P9."""

import unittest

from gu12.test.recalculation_cases import applicant
from scoring.credit_scoring import recalculate_score


class SymbolicRecalculation(unittest.TestCase):
    def test_p1_p2_invalid_request(self):
        with self.assertRaisesRegex(ValueError, "CreditApplicant"):
            recalculate_score({}, "High Risk")
        with self.assertRaisesRegex(ValueError, "profile"):
            recalculate_score(applicant(), "Balanced")

    def test_p3_to_p7_first_unusable_input(self):
        # Retain the valid request and all earlier financial inputs.
        for path, field, value, reason in (
            (3, "accounts", [None], "Malformed"),
            (4, "monthly_income", 0, "debt-to-income"),
            (5, "payment_records", ["NO_PAYMENT_DUE"], "payment history"),
            (6, "accounts", [], "utilisation"),
            (7, "public_records", [{"type": "IVA"}], "negative_records"),
        ):
            person = applicant()
            setattr(person, field, value)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, reason):
                recalculate_score(person)

    def test_p8_p9_solve_cap_condition(self):
        # With DEFAULT and a fixed DTI of 60, raw = round(690.5 - 0.1375 * balance).
        for balance, raw, flags in ((665, 599, 0), (660, 600, 1)):
            result = recalculate_score(applicant(balance, "DEFAULT"), "Conservative")
            self.assertEqual((result["raw_score"], result["score"], len(result["cap_flags"])),
                             (raw, 599, flags))
        self.assertEqual(recalculate_score(applicant())["score"], 630)
