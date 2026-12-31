"""Reproducible #100 checks against independent integer and fractional arithmetic."""

import unittest
from fractions import Fraction
from itertools import product
from random import Random

from decision.risk_decision import assess_monthly_budget
from gu12.test.simulation_cases import card
from metrics.financial_metrics import (
    analyse_card_utilisation, calculate_dti, calculate_overall_utilisation, monthly_debt_payments,
)


class AssessmentBoundaries(unittest.TestCase):
    def test_payment_splits_at_strict_debt_limit(self):
        # Work in pence so the expected answer cannot inherit a float addition error.
        for housing, loans in product(range(25101, 25150), range(4801, 4850)):
            total = monthly_debt_payments(housing / 100, loans / 100, 100, 30)
            self.assertEqual(total, (housing + loans + 3000) / 100)
            for delta in (-1, 0, 1):
                payment = (120000 + delta - housing - loans - 3000) / 100
                result = assess_monthly_budget(payment, 3000, total, 450)
                self.assertEqual(result["affordable"], delta < 0, (housing, loans, delta))

    def test_income_adjustment_and_remaining_budget(self):
        rng = Random(101)
        for kind, percent in (("salaried", 100), ("self_employed", 85), ("contract", 90)):
            for i in range(10000):
                # Inputs in pence. An estimated minimum can include a fraction of a penny.
                income, housing, loans, balance, minimum = (
                    rng.randint(1, maximum) for maximum in (750000, 175000, 50000, 150000, 75000)
                )
                if i % 3 == 0:
                    minimum = 0
                debt = housing + loans + min(balance, minimum or Fraction(3 * balance, 100))
                expected = min(100, round(Fraction(10000 * debt, income * percent), 2))
                amounts = housing / 100, loans / 100, balance / 100, minimum / 100
                actual = calculate_dti(income / 100, kind, *amounts)
                self.assertEqual(actual, float(expected), (kind, i))

                payment, expenses = rng.randint(1, 160000), rng.randint(0, 250000)
                total = monthly_debt_payments(*amounts)
                result = assess_monthly_budget(payment / 100, income / 100, total, expenses / 100)
                affordable = 5 * (debt + payment) < 2 * income and debt + payment + expenses < income
                self.assertEqual(result["affordable"], affordable, (kind, i))

    def test_card_percentage_ties_and_over_limit_counts(self):
        for limit in range(200, 10200, 200):
            for rate in (1005, 29995, 30005, 49995, 59995, 74995, 75005, 89995, 90005, 99995, 100005):
                balance = Fraction(limit * rate, 100000)
                cards = [card("A", float(balance), limit)]
                overall = calculate_overall_utilisation(cards)
                single = analyse_card_utilisation(cards)
                expected = float(round(Fraction(rate, 1000), 2))
                self.assertEqual(overall["utilisation"], min(100, expected), (limit, rate))
                self.assertEqual(single["highest_pct"], expected, (limit, rate))
                self.assertEqual(single["over_limit"], int(balance > limit))
                self.assertEqual(overall["over_limit_accounts"], single["over_limit"])
