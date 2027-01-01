import unittest

from decision.risk_decision import validate_application
from ...validation_cases import AMOUNT, PURPOSE, REQUEST, SCORE, TERM, loan


class TestValidationControlFlow(unittest.TestCase):
    def test_basis(self):
        cases = (
            (750, loan(), []),
            (None, loan(), [SCORE]),
            (299, loan(), [SCORE]),
            (750, None, [REQUEST]),
            (750, loan(amount=True), [AMOUNT]),
            (750, loan(amount=0), [AMOUNT]),
            (750, loan(amount=float("inf")), [AMOUNT]),
            (750, loan(term_months=True), [TERM]),
            (750, loan(term_months=0), [TERM]),
            (750, loan(purpose=None), [PURPOSE]),
            (750, loan(purpose=" "), [PURPOSE]),
        )
        for basis_path, (score, request, errors) in enumerate(cases, 1):
            with self.subTest(basis_path=basis_path):
                self.assertEqual(validate_application(score, request), errors)
