import unittest

from decision.risk_decision import validate_application
from ...validation_cases import AMOUNT, PURPOSE, REQUEST, SCORE, TERM, loan


class TestSymbolicValidation(unittest.TestCase):
    def test_solved_path_constraints(self):
        # S=score, R=request, A=amount, T=term, P=purpose.
        # Unmentioned fields have the valid baseline constraints in analysis.txt.
        cases = (
            ("S is int and 300 <= S <= 850; all fields valid", 300, loan(), []),
            ("S is int and S < 300; R is not a dict", 299, None, [SCORE, REQUEST]),
            ("S is not int; R is dict; A is numeric and A <= 0",
             "300", loan(amount=-1), [SCORE, AMOUNT]),
            ("A is numeric and A > 0 and A >= infinity; T is int and T <= 0",
             750, loan(amount=float("inf"), term_months=0), [AMOUNT, TERM]),
            ("T is not int; P is str and strip(P) is empty",
             750, loan(term_months=1.0, purpose=" "), [TERM, PURPOSE]),
            ("P is not str", 750, loan(purpose=None), [PURPOSE]),
        )
        for constraints, score, request, errors in cases:
            with self.subTest(constraints=constraints):
                self.assertEqual(validate_application(score, request), errors)
