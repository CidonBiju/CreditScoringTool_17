"""#12 equivalence partitions for selection, scoring and input preservation."""

import unittest
from copy import deepcopy

from gu12.test.simulation_cases import applicant, card
from scoring.credit_scoring import simulate_card_payoff


class PayoffPartitions(unittest.TestCase):
    def test_single_card_uses_current_details_and_preserves_file(self):
        person = applicant()
        before = deepcopy(vars(person))
        result = simulate_card_payoff(person, " c1 ")
        self.assertEqual(result, {"current_score": 630, "simulated_score": 714, "change": 84})
        self.assertEqual(vars(person), before)
        self.assertEqual(simulate_card_payoff(person, "C1"), result)

    def test_only_the_selected_card_changes(self):
        person = applicant(card("A", 400, 600), card("B", 200, 400))
        before = deepcopy(vars(person))
        for identifier, expected in (("A", 686), ("B", 658)):
            with self.subTest(card=identifier):
                self.assertEqual(simulate_card_payoff(person, identifier),
                                 {"current_score": 630, "simulated_score": expected, "change": expected - 630})
                self.assertEqual(vars(person), before)

    def test_already_paid_and_capped_files(self):
        paid = applicant(card("A", 0, 1000), minimum=0)
        capped = applicant()
        capped.payment_records[-1] = "MISSED"
        for person, identifier, score in ((paid, "A", 714), (capped, "C1", 599)):
            with self.subTest(score=score):
                self.assertEqual(simulate_card_payoff(person, identifier),
                                 {"current_score": score, "simulated_score": score, "change": 0})

    def test_invalid_request_or_ambiguous_identifier(self):
        duplicate = applicant(card("C1", 400, 600), card(" c1 ", 200, 400))
        for person, identifier in ((None, "C1"), (applicant(), 1), (applicant(), "  "),
                                   (applicant(), "unknown"), (duplicate, "C1")):
            with self.subTest(card=identifier), self.assertRaises(ValueError):
                simulate_card_payoff(person, identifier)

    def test_ineligible_or_malformed_card(self):
        for key, value in (("type", "store_card"), ("type", "loan"), ("status", "closed"),
                           ("balance", True), ("balance", float("nan")), ("limit", "1000"),
                           ("limit", float("inf")), ("id", None)):
            person = applicant()
            person.accounts[0][key] = value
            with self.subTest(field=key, value=value), self.assertRaises(ValueError):
                simulate_card_payoff(person, "C1")

    def test_invalid_file_or_unavailable_score(self):
        for key, value in (("accounts", None), ("accounts", [None]), ("card_balance", 590),
                           ("card_min_payment", -1), ("payment_records", [])):
            person = applicant()
            setattr(person, key, value)
            before = deepcopy(vars(person))
            with self.subTest(field=key, value=value):
                with self.assertRaises(ValueError):
                    simulate_card_payoff(person, "C1")
                self.assertEqual(vars(person), before)

    def test_reject_inconsistent_totals_even_when_selected_card_fits(self):
        person = applicant(card("A", 400, 600), card("B", 200, 400))
        for total in (400, 599.99, 600.01, 800):
            person.card_balance = total
            before = deepcopy(vars(person))
            with self.subTest(total=total):
                with self.assertRaisesRegex(ValueError, "total card balance"):
                    simulate_card_payoff(person, "A")
                self.assertEqual(vars(person), before)

    def test_reconcile_only_open_credit_cards_to_the_penny(self):
        person = applicant(card("A", 0.10, 600), card("B", 0.20, 400), minimum=0)
        person.accounts.extend([dict(card("X", 500, 800), status="closed", closed="2024-01-01"),
                                dict(card("Y", 100, 200), type="loan")])
        # The sum 0.10 + 0.20 is not represented exactly in binary.
        expected = simulate_card_payoff(person, "A")
        person.card_balance = 0.30
        self.assertEqual(simulate_card_payoff(person, "A"), expected)
        for invalid in (-1, True, None, float("inf")):
            person.accounts[1]["balance"] = invalid
            with self.subTest(balance=invalid), self.assertRaisesRegex(ValueError, "non-negative"):
                simulate_card_payoff(person, "A")
