"""#12 seeded input generation with a separate exact-score oracle."""

import unittest
from fractions import Fraction
from random import Random

from gu12.test.simulation_cases import applicant, card
from scoring.credit_scoring import simulate_card_payoff


class PayoffRandom(unittest.TestCase):
    def test_random_balances_against_independent_formula(self):
        rng = Random(1201)
        for _ in range(100):
            balance = rng.randint(30, 1200)
            # DTI stays at 60 before payoff. Utilisation saturates at 100%.
            expected = round(Fraction(1425, 2) - Fraction(11, 80) * min(balance, 1000))
            person = applicant(card("C", balance, 1000))
            with self.subTest(balance=balance):
                self.assertEqual(simulate_card_payoff(person, "C"),
                                 {"current_score": expected, "simulated_score": 714,
                                  "change": 714 - expected})

    def test_random_order_and_unusable_selections(self):
        rng = Random(1202)
        for _ in range(20):
            cards = [card("A", 400, 600), card("B", 200, 400), card("Z", 0, 100)]
            rng.shuffle(cards)
            person = applicant(*cards)
            with self.subTest(order=[c["id"] for c in cards]):
                self.assertEqual(simulate_card_payoff(person, "Z")["change"], 0)
                self.assertGreater(simulate_card_payoff(person, "A")["change"],
                                   simulate_card_payoff(person, "B")["change"])
            with self.assertRaises(ValueError):
                simulate_card_payoff(person, rng.choice(["", " ", None, "X", "Y"]))
            target = rng.choice(cards)
            key, value = rng.choice([("limit", 0), ("balance", -1), ("id", None),
                                     ("type", "loan"), ("status", "closed")])
            identifier = target["id"]
            target[key] = value
            with self.subTest(field=key, value=value), self.assertRaises(ValueError):
                simulate_card_payoff(person, identifier)
