"""#12 concrete witnesses for the manual path conditions in the evidence."""

import unittest

from gu12.test.simulation_cases import applicant, card
from scoring.credit_scoring import simulate_card_payoff


class PayoffPaths(unittest.TestCase):
    def test_p1_to_p5_request_and_lookup(self):
        malformed = applicant()
        malformed.accounts = [{}]
        duplicate = applicant(card("A", 50, 100), card("a", 50, 100))
        closed = applicant()
        closed.accounts[0]["status"] = "closed"
        for path, person, key, reason in (
            ("P1", None, "C1", "applicant"), ("P2", applicant(), " ", "non-blank"),
            ("P3", malformed, "C1", "text ID"), ("P4a", applicant(), "X", "exactly one"),
            ("P4b", duplicate, "A", "exactly one"), ("P5", closed, "C1", "open credit card"),
        ):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, reason):
                simulate_card_payoff(person, key)

    def test_p6_to_p8_amounts_and_score_prerequisites(self):
        # P7a reaches the zero-limit exit before reconciliation (P7b).
        zero_limit = applicant(card("C1", 600, 0))
        with self.assertRaisesRegex(ValueError, "credit limit"):
            simulate_card_payoff(zero_limit, "C1")
        for path, field, value, reason in (
            ("P6", "card_min_payment", -0.01, "non-negative"),
            ("P7b", "card_balance", 599.99, "total card balance"),
            ("P8", "payment_records", [], "payment history"),
        ):
            person = applicant()
            setattr(person, field, value)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, reason):
                simulate_card_payoff(person, "C1")

    def test_p9_to_p11_zero_full_and_partial_payoff(self):
        for path, person, before, after in (
            ("P9", applicant(card("C1", 0, 1000), minimum=0), 714, 714),
            ("P10", applicant(), 630, 714),
            ("P11", applicant(card("B", 200, 400), card("C1", 400, 600)), 630, 686),
        ):
            with self.subTest(path=path):
                self.assertEqual(simulate_card_payoff(person, "C1"),
                                 {"current_score": before, "simulated_score": after, "change": after - before})
