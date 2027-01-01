import unittest

from decision.risk_decision import assess_loan_request_suitability as assess


class TestSuitabilityConstraints(unittest.TestCase):
    def test_solve_for_minimum_limit(self):
        # For R > 0 and affordable, L >= R is required. With L = 8*I
        # (Near Prime, low DTI, below cap), solve I >= ceil(R/8) in pence.
        from decision.risk_decision import calculate_max_loan_amount
        for request in (800000, 800001, 999999, 2400000):
            first = (request + 7) // 8
            for income in (first - 1, first):
                with self.subTest(request=request, income=income):
                    limit = calculate_max_loan_amount("Near Prime", income / 100, 10)
                    result = assess(request / 100, limit, {"affordable": True})
                    self.assertIs(result["suitable"], income == first)
                    self.assertEqual(result["suggested_amount"],
                                     None if income == first else 8 * income / 100)
