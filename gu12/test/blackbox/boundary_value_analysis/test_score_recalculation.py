"""#18 boundary tests use raw scores either side of 599 and valid metric limits."""

import unittest

from gu12.test.recalculation_cases import applicant
from scoring.credit_scoring import recalculate_score


class RecalculationBoundaries(unittest.TestCase):
    def test_rounded_scores_598_599_and_600(self):
        for balance, raw, final, count in ((670, 598, 598, 0), (665, 599, 599, 0), (660, 600, 599, 1)):
            with self.subTest(balance=balance):
                result = recalculate_score(applicant(balance, "DEFAULT"), "Conservative")
                self.assertEqual((result["raw_score"], result["score"], len(result["cap_flags"])),
                                 (raw, final, count))

    def test_minimum_and_maximum_scores(self):
        for debt, balance, payment, expected in ((0, 0, "ON_TIME", 850), (3000, 1000, "LATE_90", 300)):
            person = applicant(balance)
            person.housing_payment, person.loan_payments, person.card_min_payment = debt, 0, 0
            person.payment_records = [payment]
            with self.subTest(score=expected):
                self.assertEqual(recalculate_score(person, "High Risk")["score"], expected)

    def test_one_usable_payment_and_one_open_card(self):
        person = applicant()
        person.payment_records = ["ON_TIME"]
        self.assertEqual(recalculate_score(person)["score"], 652)
        person.accounts[0]["status"] = "closed"
        with self.assertRaises(ValueError):
            recalculate_score(person)
        person.accounts[0]["status"] = "open"
        person.payment_records.clear()
        with self.assertRaises(ValueError):
            recalculate_score(person)

    def test_invalid_edges_of_request(self):
        for person, choice in ((None, "Standard"), (applicant(), "")):
            with self.subTest(profile=choice), self.assertRaises(ValueError):
                recalculate_score(person, choice)
        for field, value in (("monthly_income", 0), ("accounts", [None]), ("accounts", [])):
            person = applicant()
            setattr(person, field, value)
            with self.subTest(field=field), self.assertRaises(ValueError):
                recalculate_score(person)
