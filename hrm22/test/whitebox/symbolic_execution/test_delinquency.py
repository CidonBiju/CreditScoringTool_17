import unittest

from metrics.financial_metrics import detect_delinquency_patterns

# Symbolic input: a list R of status codes, newest first. For each month
# i: S = current streak, L = longest streak, F = first late index,
# K = serious count. The loop is unrolled for one record, then for
# records where the streak, F and K change. Each row is one feasible
# path: (path id, path condition, concrete input, expected result).
NONE = {"longest_late_streak": 0, "months_since_last_late": None,
        "recovered": False, "repeat_serious": False}

ERROR_PATHS = [
    ("P1", "len = 1 and R[0] not a known code", ["PAID"]),
    ("P2", "len = 2 and R[0] late and R[1] not a known code",
     ["LATE_30", "PAID"]),
]

VALUE_PATHS = [
    ("P3", "len = 0", [], NONE),
    ("P4", "len = 1 and R[0] = NO_PAYMENT_DUE", ["NO_PAYMENT_DUE"], NONE),
    ("P5", "len = 1 and R[0] = ON_TIME", ["ON_TIME"], NONE),
    ("P6", "len = 1 and R[0] late, not serious -> L = 1, F = 0, K = 0",
     ["LATE_30"], dict(NONE, longest_late_streak=1,
                       months_since_last_late=0)),
    ("P7", "len = 2 and R[0], R[1] serious -> L = 2, F = 0, K = 2",
     ["LATE_90", "DEFAULT"], dict(NONE, longest_late_streak=2,
                                  months_since_last_late=0,
                                  repeat_serious=True)),
    ("P8", "R[0..5] = ON_TIME and R[6] late -> F = 6 >= 6, recovered",
     ["ON_TIME"] * 6 + ["LATE_60"],
     dict(NONE, longest_late_streak=1, months_since_last_late=6,
          recovered=True)),
    ("P9", "R = late, ON_TIME, late -> S resets, L = 1, F = 0",
     ["LATE_30", "ON_TIME", "LATE_30"],
     dict(NONE, longest_late_streak=1, months_since_last_late=0)),
]


class TestDelinquencySymbolic(unittest.TestCase):
    """Symbolic execution tests for detect_delinquency_patterns
    (US-M2-06)."""

    # Symbolic execution: every error path raises ValueError
    def test_error_paths(self):
        for path_id, condition, records in ERROR_PATHS:
            with self.subTest(path=path_id, condition=condition):
                with self.assertRaises(ValueError):
                    detect_delinquency_patterns(records)

    # Symbolic execution: every value path returns the expected result
    def test_value_paths(self):
        for path_id, condition, records, expected in VALUE_PATHS:
            with self.subTest(path=path_id, condition=condition):
                self.assertEqual(detect_delinquency_patterns(records),
                                 expected)


if __name__ == "__main__":
    unittest.main()
