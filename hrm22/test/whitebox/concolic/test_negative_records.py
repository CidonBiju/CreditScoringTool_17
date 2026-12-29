import unittest

from metrics.financial_metrics import assess_negative_records

# Concolic testing: start from one concrete input, record its path
# condition, negate one condition, solve for a new input, and repeat
# until every branch has been explored.
# Each row: (iteration, condition negated, new concrete input, expected).
TODAY = "2026-11-01"
NONE = {"active_count": 0, "max_severity": 0,
        "most_severe_label": None, "months_since_most_recent": None}


def rec(kind, when, satisfied=False, discharged=False):
    return {"type": kind, "date": when, "satisfied": satisfied,
            "discharged": discharged}


def one(severity, label, age):
    return {"active_count": 1, "max_severity": severity,
            "most_severe_label": label, "months_since_most_recent": age}


VALUE_ITERATIONS = [
    (1, "none (initial concrete input)",
     [rec("CCJ", "2025-11-01", satisfied=True)],
     one(1, "CCJ (satisfied)", 12)),
    (2, "S -> not S", [rec("CCJ", "2025-11-01")],
     one(2, "CCJ (unsatisfied)", 12)),
    (3, "K = CCJ -> K = DEFAULT", [rec("DEFAULT", "2025-11-01")],
     one(2, "Default", 12)),
    (4, "K = DEFAULT -> K = IVA", [rec("IVA", "2025-11-01")],
     one(3, "IVA", 12)),
    (5, "K = IVA -> K = BANKRUPTCY and B",
     [rec("BANKRUPTCY", "2025-11-01", discharged=True)],
     one(3, "Bankruptcy (discharged)", 12)),
    (6, "B -> not B", [rec("BANKRUPTCY", "2025-11-01")],
     one(4, "Bankruptcy (undischarged)", 12)),
    (7, "A < 72 -> A >= 72", [rec("IVA", "2020-11-01")], NONE),
    (8, "add R[1] with sev > X and A < N",
     [rec("CCJ", "2024-11-01", satisfied=True), rec("IVA", "2025-11-01")],
     {"active_count": 2, "max_severity": 3, "most_severe_label": "IVA",
      "months_since_most_recent": 12}),
    (9, "sev > X -> sev <= X and A < N -> A >= N",
     [rec("IVA", "2025-11-01"), rec("CCJ", "2024-11-01", satisfied=True)],
     {"active_count": 2, "max_severity": 3, "most_severe_label": "IVA",
      "months_since_most_recent": 12}),
    (10, "len > 0 -> len = 0", [], NONE),
]

ERROR_ITERATIONS = [
    (11, "D <= T -> D > T", [rec("IVA", "2027-01-01")]),
    (12, "K = BANKRUPTCY -> K unknown", [rec("ARREARS", "2025-11-01")]),
]


class TestNegativeRecordsConcolic(unittest.TestCase):
    """Concolic tests for assess_negative_records (US-M2-07)."""

    # Concolic testing: each new input returns the expected result
    def test_value_iterations(self):
        for step, negated, records, expected in VALUE_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                self.assertEqual(assess_negative_records(records, TODAY),
                                 expected)

    # Concolic testing: each error input raises ValueError
    def test_error_iterations(self):
        for step, negated, records in ERROR_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                with self.assertRaises(ValueError):
                    assess_negative_records(records, TODAY)


if __name__ == "__main__":
    unittest.main()
