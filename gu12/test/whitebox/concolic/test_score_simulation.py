"""#12 manual concolic testing with a fresh seed for each guard negation."""

import unittest

from gu12.test.simulation_cases import applicant, card
from scoring.credit_scoring import simulate_card_payoff


class PayoffConcolic(unittest.TestCase):
    def test_flip_selection_and_validation_guards(self):
        self.assertEqual(simulate_card_payoff(applicant(), "C1")["change"], 84)
        for key, reason in (("", "non-blank"), ("C2", "exactly one")):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, reason):
                simulate_card_payoff(applicant(), key)
        for field, value, reason in (
            ("id", None, "text ID"), ("type", "loan", "open credit card"),
            ("status", "closed", "open credit card"), ("limit", 0, "credit limit"),
            ("balance", -1, "non-negative"), ("balance", 600.01, "total card balance"),
        ):
            person = applicant()
            person.accounts[0][field] = value
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, reason):
                simulate_card_payoff(person, "C1")
        person = applicant()
        person.accounts = None
        with self.assertRaisesRegex(ValueError, "list"):
            simulate_card_payoff(person, "C1")

    def test_negate_positive_balance_and_restore_seed(self):
        person = applicant(card("C1", 400, 600), card("B", 200, 400))
        self.assertEqual(simulate_card_payoff(person, "C1")["change"], 56)
        # First violate the total, then restore consistency to reach the zero path.
        person.accounts[0]["balance"] = 0
        with self.assertRaisesRegex(ValueError, "total card balance"):
            simulate_card_payoff(person, "C1")
        person.card_balance = 200
        self.assertEqual(simulate_card_payoff(person, "C1")["change"], 0)
        person.card_balance = 600
        person.accounts[0]["balance"] = 400
        self.assertEqual(simulate_card_payoff(person, "C1")["change"], 56)
