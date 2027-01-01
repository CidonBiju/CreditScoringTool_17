import unittest

from decision.risk_decision import make_lending_decision as decide
from decision.risk_decision import (
    assess_loan_request_suitability, assess_repayment_affordability,
    calculate_max_loan_amount, classify_risk_category, requires_manual_review,
)


class TestLendingSpecification(unittest.TestCase):
    def test_upstream_results(self):
        profile = {"dti": 10, "overall_utilisation": {"utilisation": 20},
                   "payment_history": {"severe_events": 0}}
        for score, amount, payment, expected in (
                (750, 5000, 200, "APPROVE"), (680, 3000, 120, "APPROVE"),
                (750, 12001, 250, "REJECT"), (750, 5000, 300, "REJECT"),
                (700, 5000, 200, "REFER"), (590, 5000, 300, "REFER")):
            with self.subTest(score=score, amount=amount, payment=payment):
                request = {"amount": amount, "term_months": 60, "purpose": "Car"}
                risk = classify_risk_category(score, profile)
                review = requires_manual_review(score, risk, profile, request)
                limit = calculate_max_loan_amount(risk, 1000, 10)
                capacity = assess_repayment_affordability(payment, 1000, 100)
                fit = assess_loan_request_suitability(amount, limit, capacity)
                self.assertEqual(decide(risk, capacity, fit, review), expected)
