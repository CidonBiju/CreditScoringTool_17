import unittest

from decision.risk_decision import make_lending_decision as decide
from decision.risk_decision import assess_repayment_affordability, assess_loan_request_suitability


class TestLendingBoundaries(unittest.TestCase):
    def test_payment_and_amount_edges(self):
        for payment in (299.99, 300, 300.01):
            for amount in (999.99, 1000, 1000.01):
                with self.subTest(payment=payment, amount=amount):
                    capacity = assess_repayment_affordability(payment, 1000, 100)
                    fit = assess_loan_request_suitability(amount, 1000, capacity)
                    expected = "APPROVE" if payment < 300 and amount <= 1000 else "REJECT"
                    self.assertEqual(decide("Prime", capacity, fit, (False, [])), expected)

    def test_review_tuple_boundaries(self):
        for review in ((), (False,), (False, [], None), (False, ["issue"]), (True, [])):
            with self.subTest(review=review), self.assertRaises(ValueError):
                decide("Prime", {"affordable": True}, {"suitable": True}, review)
