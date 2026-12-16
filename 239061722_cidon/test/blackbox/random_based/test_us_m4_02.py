import random
import unittest

from decision.risk_decision import validate_application
from ...validation_cases import AMOUNT, PURPOSE, SCORE, TERM, loan


class TestRandomLendingInputs(unittest.TestCase):
    def test_constructed_partitions(self):
        rng = random.Random(402)
        for case in range(250):
            score = rng.randint(300, 850)
            request = loan(
                amount=rng.randint(1, 100_000) / 100,
                term_months=rng.randint(1, 200),
                purpose=f"Purchase {rng.randint(1, 10000)}",
            )
            expected = []
            # Each generator is known to produce an invalid value by construction.
            if rng.randrange(2):
                score = rng.choice((None, 299 - rng.randrange(300), 851 + rng.randrange(300)))
                expected.append(SCORE)
            if rng.randrange(2):
                request["amount"] = -rng.randint(1, 100_000) / 100
                expected.append(AMOUNT)
            if rng.randrange(2):
                request["term_months"] = -rng.randrange(200)
                expected.append(TERM)
            if rng.randrange(2):
                request["purpose"] = " " * rng.randrange(6)
                expected.append(PURPOSE)
            with self.subTest(case=case):
                self.assertEqual(validate_application(score, request), expected)
