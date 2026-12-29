import unittest

from metrics.financial_metrics import assess_negative_records

# Symbolic input: a list R of records, each with type K, date D,
# satisfied S and discharged B, and today T. A = M(D, T) is the age in
# months, X = max severity so far, N = most recent age so far. The loop
# is unrolled for one record, then two. Each row is one feasible path:
# (path id, path condition, concrete input, expected result).
TODAY = "2026-11-01"
NONE = {"active_count": 0, "max_severity": 0,
        "most_severe_label": None, "months_since_most_recent": None}


def rec(kind, when, satisfied=False, discharged=False):
    return {"type": kind, "date": when, "satisfied": satisfied,
            "discharged": discharged}


def one(severity, label, age):
    return {"active_count": 1, "max_severity": severity,
            "most_severe_label": label, "months_since_most_recent": age}


ERROR_PATHS = [
    ("P1", "len = 1 and D > T", [rec("IVA", "2027-01-01")]),
    ("P2", "len = 1 and D <= T and K not in {CCJ, DEFAULT, IVA, "
           "BANKRUPTCY}", [rec("ARREARS", "2025-11-01")]),
    ("P3", "len = 2 and R[0] valid and D1 > T",
     [rec("IVA", "2025-11-01"), rec("CCJ", "2027-01-01")]),
]

VALUE_PATHS = [
    ("P4", "len = 0", [], NONE),
    ("P5", "K = CCJ and S and A < 72",
     [rec("CCJ", "2025-11-01", satisfied=True)],
     one(1, "CCJ (satisfied)", 12)),
    ("P6", "K = CCJ and not S and A < 72", [rec("CCJ", "2025-11-01")],
     one(2, "CCJ (unsatisfied)", 12)),
    ("P7", "K = DEFAULT and A < 72", [rec("DEFAULT", "2025-11-01")],
     one(2, "Default", 12)),
    ("P8", "K = IVA and A < 72", [rec("IVA", "2025-11-01")],
     one(3, "IVA", 12)),
    ("P9", "K = BANKRUPTCY and B and A < 72",
     [rec("BANKRUPTCY", "2025-11-01", discharged=True)],
     one(3, "Bankruptcy (discharged)", 12)),
    ("P10", "K = BANKRUPTCY and not B and A < 72",
     [rec("BANKRUPTCY", "2025-11-01")],
     one(4, "Bankruptcy (undischarged)", 12)),
    ("P11", "len = 1 and A >= 72", [rec("IVA", "2020-11-01")], NONE),
    ("P12", "len = 2 and sev1 > X and A1 < N",
     [rec("CCJ", "2024-11-01", satisfied=True),
      rec("IVA", "2025-11-01")],
     {"active_count": 2, "max_severity": 3, "most_severe_label": "IVA",
      "months_since_most_recent": 12}),
    ("P13", "len = 2 and sev1 <= X and A1 >= N",
     [rec("IVA", "2025-11-01"), rec("DEFAULT", "2024-11-01")],
     {"active_count": 2, "max_severity": 3, "most_severe_label": "IVA",
      "months_since_most_recent": 12}),
]


class TestNegativeRecordsSymbolic(unittest.TestCase):
    """Symbolic execution tests for assess_negative_records (US-M2-07)."""

    # Symbolic execution: every error path raises ValueError
    def test_error_paths(self):
        for path_id, condition, records in ERROR_PATHS:
            with self.subTest(path=path_id, condition=condition):
                with self.assertRaises(ValueError):
                    assess_negative_records(records, TODAY)

    # Symbolic execution: every value path returns the expected result
    def test_value_paths(self):
        for path_id, condition, records, expected in VALUE_PATHS:
            with self.subTest(path=path_id, condition=condition):
                self.assertEqual(assess_negative_records(records, TODAY),
                                 expected)


if __name__ == "__main__":
    unittest.main()
