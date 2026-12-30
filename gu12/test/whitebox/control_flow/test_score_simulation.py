"""#12 control flow, including the two calls to the real scoring pipeline."""

import unittest
from unittest.mock import patch

from gu12.test.simulation_cases import applicant, card
from scoring.credit_scoring import recalculate_score, simulate_card_payoff


class PayoffControlFlow(unittest.TestCase):
    def test_selection_exits_before_scoring(self):
        bad = applicant()
        bad.accounts = [None]
        closed = applicant()
        closed.accounts[0]["status"] = "closed"
        with patch("scoring.credit_scoring.recalculate_score") as score:
            for person, key in ((None, "A"), (bad, "A"), (applicant(), ""),
                                (applicant(), "X"), (closed, "C1")):
                with self.subTest(key=key), self.assertRaises(ValueError):
                    simulate_card_payoff(person, key)
            score.assert_not_called()

    def test_reject_invalid_amounts_before_division(self):
        for field, value in (("card_balance", 0), ("card_min_payment", False)):
            person = applicant()
            setattr(person, field, value)
            with self.subTest(field=field), self.assertRaises(ValueError):
                simulate_card_payoff(person, "C1")

    def test_loop_skips_first_card_and_scales_to_pennies(self):
        person = applicant(card("A", 200.01, 400), card("B", 399.99, 600), minimum=31)
        with patch("scoring.credit_scoring.recalculate_score", wraps=recalculate_score) as score:
            simulate_card_payoff(person, "B")
            self.assertEqual(score.call_count, 2)
            projected = score.call_args.args[0]
        self.assertIsNot(projected, person)
        self.assertEqual((projected.card_balance, projected.card_min_payment), (200.01, 10.33))
        self.assertEqual(projected.accounts, [card("A", 200.01, 400), card("B", 0, 600)])
        self.assertEqual(person.accounts[1]["balance"], 399.99)

    def test_zero_path_skips_projection_and_division(self):
        with patch("scoring.credit_scoring.recalculate_score", wraps=recalculate_score) as score:
            result = simulate_card_payoff(applicant(card("Z", 0, 1000), minimum=0), "Z")
            self.assertEqual(score.call_count, 1)
            self.assertEqual(result["change"], 0)
