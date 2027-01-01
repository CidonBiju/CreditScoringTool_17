"""#18 equivalence partitions for profiles, updates, caps and invalid files."""

import unittest
from copy import deepcopy

from gu12.test.recalculation_cases import applicant
from scoring.credit_scoring import recalculate_score


class RecalculationPartitions(unittest.TestCase):
    def test_profile_selection_and_signed_factors(self):
        for choice, name, score, points in (
            ("Standard", "Conservative", 630, (88, -19.25, -13.75)),
            ("Conservative", "Conservative", 630, (88, -19.25, -13.75)),
            ("High Risk", "High Risk", 685, (132, -13.75, -8.25)),
        ):
            with self.subTest(profile=choice):
                result = recalculate_score(applicant(), choice)
                self.assertEqual(result["profile"], name)
                self.assertEqual((result["raw_score"], result["score"], result["cap_flags"]),
                                 (score, score, []))
                self.assertEqual(result["score_breakdown"], {
                    "payment_history": points[0], "dti": points[1], "utilisation": points[2],
                })

    def test_repeated_requests_use_current_file_and_preserve_history(self):
        person = applicant()
        first = recalculate_score(person)
        person.card_balance = person.accounts[0]["balance"] = 400
        before = deepcopy(vars(person))
        second = recalculate_score(person)
        self.assertEqual((first["score"], second["score"]), (630, 658))
        self.assertEqual(second["score_breakdown"]["utilisation"], 13.75)
        self.assertEqual(recalculate_score(person), second)
        self.assertEqual(vars(person), before)

    def test_capped_score_keeps_raw_result_and_reason(self):
        result = recalculate_score(applicant(last_payment="MISSED"))
        self.assertEqual((result["raw_score"], result["score"]), (608, 599))
        self.assertEqual(result["cap_flags"], ["Score capped at 599 due to a missed or defaulted payment."])

    def test_invalid_request(self):
        for person, name in ((None, "Standard"), ({}, "Standard"), (applicant(), "Unknown"),
                             (applicant(), []), (applicant(), None)):
            with self.subTest(profile=name, person=person), self.assertRaises(ValueError):
                recalculate_score(person, name)

    def test_unusable_financial_data(self):
        for field, value in (("monthly_income", 0), ("payment_records", []),
                             ("payment_records", ["NO_PAYMENT_DUE"]), ("accounts", []),
                             ("accounts", [None]), ("public_records", [{"type": "IVA"}])):
            person = applicant()
            setattr(person, field, value)
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                recalculate_score(person)
