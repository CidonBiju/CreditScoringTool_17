import unittest

from metrics.financial_metrics import detect_delinquency_patterns

# Concolic testing: start from one concrete input, record its path
# condition, negate one condition, solve for a new input, and repeat
# until every branch has been explored.
# Each row: (iteration, condition negated, new concrete input, expected).
NONE = {"longest_late_streak": 0, "months_since_last_late": None,
        "recovered": False, "repeat_serious": False}

VALUE_ITERATIONS = [
    (1, "none (initial concrete input)", ["ON_TIME", "LATE_30"],
     dict(NONE, longest_late_streak=1, months_since_last_late=1)),
    (2, "R[0] = ON_TIME -> R[0] = LATE_30 (streak grows)",
     ["LATE_30", "LATE_30"],
     dict(NONE, longest_late_streak=2, months_since_last_late=0)),
    (3, "R[1] not serious -> R[0], R[1] serious",
     ["LATE_90", "DEFAULT"],
     dict(NONE, longest_late_streak=2, months_since_last_late=0,
          repeat_serious=True)),
    (4, "R[0] late -> R[0] = NO_PAYMENT_DUE",
     ["NO_PAYMENT_DUE", "LATE_30"],
     dict(NONE, longest_late_streak=1, months_since_last_late=1)),
    (5, "F < 6 -> F >= 6", ["ON_TIME"] * 6 + ["LATE_30"],
     dict(NONE, longest_late_streak=1, months_since_last_late=6,
          recovered=True)),
    (6, "some late record -> no late records", ["ON_TIME", "ON_TIME"],
     NONE),
    (7, "len > 0 -> len = 0", [], NONE),
]

ERROR_ITERATIONS = [
    (8, "R[1] known -> R[1] unknown", ["ON_TIME", "PAID"]),
]


class TestDelinquencyConcolic(unittest.TestCase):
    """Concolic tests for detect_delinquency_patterns (US-M2-06)."""

    # Concolic testing: each new input returns the expected result
    def test_value_iterations(self):
        for step, negated, records, expected in VALUE_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                self.assertEqual(detect_delinquency_patterns(records),
                                 expected)

    # Concolic testing: inputs that reach the error branch raise
    def test_error_iterations(self):
        for step, negated, records in ERROR_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                with self.assertRaises(ValueError):
                    detect_delinquency_patterns(records)


if __name__ == "__main__":
    unittest.main()
