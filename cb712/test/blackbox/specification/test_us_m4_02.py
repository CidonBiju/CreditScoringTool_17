import unittest

from decision.risk_decision import validate_application
from ...validation_cases import AMOUNT, PURPOSE, REQUEST, SCORE, TERM, loan


class TestLendingInputSpecification(unittest.TestCase):
    def test_equivalence_classes(self):
        cases = (
            (750, loan(), []),
            (750, loan(amount=1000, purpose="  Home repairs  ", extra=True), []),
            (None, loan(), [SCORE]),
            (True, loan(), [SCORE]),
            ("750", loan(), [SCORE]),
            (750.0, loan(), [SCORE]),
            (750, None, [REQUEST]),
            (750, [], [REQUEST]),
            (None, None, [SCORE, REQUEST]),
            (750, {}, [AMOUNT, TERM, PURPOSE]),
            (750, {"amount": 100}, [TERM, PURPOSE]),
            (750, {"term_months": 12, "purpose": "Car"}, [AMOUNT]),
            (750, loan(amount=None), [AMOUNT]),
            (750, loan(amount=True), [AMOUNT]),
            (750, loan(amount="150"), [AMOUNT]),
            (750, loan(amount=float("nan")), [AMOUNT]),
            (750, loan(amount=float("inf")), [AMOUNT]),
            (750, loan(amount=-float("inf")), [AMOUNT]),
            (750, loan(term_months=True), [TERM]),
            (750, loan(term_months=1.0), [TERM]),
            (750, loan(term_months=float("inf")), [TERM]),
            (750, loan(term_months=float("nan")), [TERM]),
            (750, loan(purpose=None), [PURPOSE]),
            (750, loan(purpose=[]), [PURPOSE]),
            (750, loan(purpose=""), [PURPOSE]),
            (750, loan(purpose=" \t\n"), [PURPOSE]),
            (None, loan(amount=-5, term_months=0, purpose=""),
             [SCORE, AMOUNT, TERM, PURPOSE]),
        )
        for number, (score, request, expected) in enumerate(cases, 1):
            with self.subTest(case=number):
                original = repr(request)
                self.assertEqual(validate_application(score, request), expected)
                self.assertEqual(repr(request), original)
