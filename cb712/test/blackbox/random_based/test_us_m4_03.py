from random import Random
import unittest

from decision.risk_decision import requires_manual_review
from ... import manual_review_cases as cases
from ...validation_cases import loan


class TestSeededManualReview(unittest.TestCase):
    def test_independent_synthetic_partitions(self):
        rng = Random(403)
        for number in range(250):
            score, category, risk_reasons = rng.choice((
                (rng.randint(701, 850), "Prime", []),
                (rng.randint(651, 699), "Subprime", []),
                (700, "Prime", [cases.CUTOFF]),
                (rng.randint(300, 599), "High Risk", [cases.HIGH]),
            ))
            amount, validation = rng.choice(((rng.randint(1, 5000), []), (0, [cases.AMOUNT])))
            metrics, metric_reasons = rng.choice((
                (cases.profile(rng.randint(0, 100)), []),
                (cases.profile(utilisation=None), [cases.UNKNOWN_UTIL]),
                (cases.profile(utilisation=rng.randint(101, 600)), [cases.INVALID_UTIL]),
                (cases.profile(over_limit=rng.randint(1, 6)), [cases.OVER_LIMIT]),
                (cases.profile(thin_file=True), [cases.THIN]),
                (cases.profile(data_issues=["missing record"]), [cases.ISSUES]),
                (None, [cases.PROFILE]),
            ))
            expected = validation + risk_reasons + metric_reasons
            with self.subTest(number=number):
                self.assertEqual(
                    requires_manual_review(score, category, metrics, loan(amount=amount)),
                    (bool(expected), expected),
                )
