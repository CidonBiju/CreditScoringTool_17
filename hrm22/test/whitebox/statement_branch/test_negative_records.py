import unittest

from metrics.financial_metrics import assess_negative_records

TODAY = "2026-11-01"
NONE = {"active_count": 0, "max_severity": 0,
        "most_severe_label": None, "months_since_most_recent": None}


def rec(kind, when, satisfied=False, discharged=False):
    return {"type": kind, "date": when, "satisfied": satisfied,
            "discharged": discharged}


class TestNegativeRecordsStatementBranch(unittest.TestCase):
    """Minimal test set giving 100% statement and branch coverage of
    assess_negative_records (US-M2-07)."""

    # Branch: empty list returns early
    def test_empty(self):
        self.assertEqual(assess_negative_records([], TODAY), NONE)

    # Branches: every record type, old record skipped, new max severity,
    # lower severity and newer record in one run
    def test_every_loop_branch(self):
        records = [rec("CCJ", "2025-11-01", satisfied=True),
                   rec("CCJ", "2025-05-01"),
                   rec("DEFAULT", "2019-01-01"),
                   rec("IVA", "2024-11-01"),
                   rec("BANKRUPTCY", "2023-11-01", discharged=True),
                   rec("BANKRUPTCY", "2026-05-01")]
        self.assertEqual(assess_negative_records(records, TODAY),
                         {"active_count": 5, "max_severity": 4,
                          "most_severe_label": "Bankruptcy (undischarged)",
                          "months_since_most_recent": 6})

    # Branch: future date raises
    def test_future(self):
        with self.assertRaises(ValueError):
            assess_negative_records([rec("CCJ", "2027-01-01")], TODAY)

    # Branch: unknown type raises
    def test_unknown(self):
        with self.assertRaises(ValueError):
            assess_negative_records([rec("LATE", "2025-01-01")], TODAY)


if __name__ == "__main__":
    unittest.main()
