"""#12 boundaries for balances, available credit and minimum payments."""

import unittest

from gu12.test.simulation_cases import applicant, card
from scoring.credit_scoring import simulate_card_payoff


class PayoffBoundaries(unittest.TestCase):
    def test_zero_and_small_balances_can_round_to_no_change(self):
        for amount in (0, 0.01, 1):
            person = applicant(card("C", amount, 1000), minimum=0)
            with self.subTest(amount=amount):
                self.assertEqual(simulate_card_payoff(person, "C"),
                                 {"current_score": 714, "simulated_score": 714, "change": 0})

    def test_just_below_at_and_above_limit(self):
        for amount in (999.99, 1000, 1000.01, 1200):
            person = applicant(card("C", amount, 1000))
            with self.subTest(amount=amount):
                self.assertEqual(simulate_card_payoff(person, "C"),
                                 {"current_score": 575, "simulated_score": 714, "change": 139})

    def test_invalid_side_of_numeric_boundaries(self):
        for key, amount in (("limit", -0.01), ("limit", 0), ("balance", -0.01)):
            person = applicant()
            person.accounts[0][key] = amount
            with self.subTest(field=key, amount=amount), self.assertRaises(ValueError):
                simulate_card_payoff(person, "C1")
        person = applicant()
        person.card_balance = 599.99
        with self.assertRaises(ValueError):
            simulate_card_payoff(person, "C1")

    def test_zero_minimum_uses_existing_three_percent_rule(self):
        self.assertEqual(simulate_card_payoff(applicant(minimum=0), "C1"),
                         {"current_score": 631, "simulated_score": 714, "change": 83})

    def test_zero_one_and_two_matching_ids(self):
        person = applicant(card("X", 0, 1000), minimum=0)
        with self.assertRaises(ValueError):
            simulate_card_payoff(person, "")
        with self.assertRaises(ValueError):
            simulate_card_payoff(person, "Y")
        self.assertEqual(simulate_card_payoff(person, "X")["change"], 0)
        person.accounts.append(card(" x ", 0, 500))
        with self.assertRaises(ValueError):
            simulate_card_payoff(person, "X")
