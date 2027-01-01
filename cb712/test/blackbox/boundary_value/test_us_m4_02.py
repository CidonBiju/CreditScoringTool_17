import math
import sys
import unittest

from decision.risk_decision import validate_application
from ...validation_cases import AMOUNT, SCORE, TERM, loan


class TestLendingBoundaries(unittest.TestCase):
    def test_score_endpoints(self):
        for score, errors in (
            (299, [SCORE]), (300, []), (301, []),
            (849, []), (850, []), (851, [SCORE]),
        ):
            with self.subTest(score=score):
                self.assertEqual(validate_application(score, loan()), errors)

    def test_amount_limits(self):
        smallest = math.nextafter(0.0, 1.0)
        for amount, errors in (
            (-smallest, [AMOUNT]), (0, [AMOUNT]), (smallest, []),
            (sys.float_info.max, []), (float("inf"), [AMOUNT]), (10**400, []),
        ):
            with self.subTest(amount=amount):
                self.assertEqual(validate_application(750, loan(amount=amount)), errors)

    def test_term_minimum(self):
        for duration, errors in ((0, [TERM]), (1, []), (2, []), (10**6, [])):
            with self.subTest(duration=duration):
                self.assertEqual(
                    validate_application(750, loan(term_months=duration)), errors
                )
