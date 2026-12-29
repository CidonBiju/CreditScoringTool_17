import unittest

from metrics.financial_metrics import assess_negative_records

TODAY = "2026-11-01"
NONE = {"active_count": 0, "max_severity": 0,
        "most_severe_label": None, "months_since_most_recent": None}


def rec(kind, when, satisfied=False, discharged=False):
    return {"type": kind, "date": when, "satisfied": satisfied,
            "discharged": discharged}


class TestNegativeRecordsConditions(unittest.TestCase):
    """Condition tests for assess_negative_records (US-M2-07)."""

    # Condition not public_records: True
    def test_empty_true(self):
        self.assertEqual(assess_negative_records([], TODAY), NONE)

    # Condition not public_records: False
    def test_empty_false(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", "2025-11-01")], TODAY)["active_count"], 1)

    # Condition recorded > today: True
    def test_future_true(self):
        with self.assertRaises(ValueError):
            assess_negative_records([rec("IVA", "2026-11-02")], TODAY)

    # Condition recorded > today: False (same day)
    def test_future_false(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", TODAY)], TODAY)["active_count"], 1)

    # Condition type == CCJ and satisfied: True / True
    def test_ccj_satisfied(self):
        self.assertEqual(assess_negative_records(
            [rec("CCJ", "2025-11-01", satisfied=True)], TODAY)
            ["max_severity"], 1)

    # Condition type == CCJ and satisfied: True / False
    def test_ccj_unsatisfied(self):
        self.assertEqual(assess_negative_records(
            [rec("CCJ", "2025-11-01")], TODAY)["max_severity"], 2)

    # Condition type == DEFAULT: True
    def test_default(self):
        self.assertEqual(assess_negative_records(
            [rec("DEFAULT", "2025-11-01")], TODAY)["most_severe_label"],
            "Default")

    # Condition type == IVA: True
    def test_iva(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", "2025-11-01")], TODAY)["max_severity"], 3)

    # Condition type == BANKRUPTCY and discharged: True / True
    def test_bankruptcy_discharged(self):
        self.assertEqual(assess_negative_records(
            [rec("BANKRUPTCY", "2025-11-01", discharged=True)], TODAY)
            ["max_severity"], 3)

    # Condition type == BANKRUPTCY and discharged: True / False
    def test_bankruptcy_undischarged(self):
        self.assertEqual(assess_negative_records(
            [rec("BANKRUPTCY", "2025-11-01")], TODAY)["max_severity"], 4)

    # Every type condition False: unknown type
    def test_unknown_type(self):
        with self.assertRaises(ValueError):
            assess_negative_records([rec("ARREARS", "2025-11-01")], TODAY)

    # Condition age >= 72: True
    def test_old_true(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", "2020-11-01")], TODAY), NONE)

    # Condition age >= 72: False
    def test_old_false(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", "2020-12-01")], TODAY)["active_count"], 1)

    # Condition severity > max_severity: True then False
    def test_severity_greater_true_false(self):
        records = [rec("IVA", "2025-11-01"), rec("DEFAULT", "2025-11-01")]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["most_severe_label"], "IVA")

    # Condition severity > max_severity: equal is False
    def test_severity_equal_false(self):
        records = [rec("IVA", "2025-11-01"),
                   rec("BANKRUPTCY", "2025-11-01", discharged=True)]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["most_severe_label"], "IVA")

    # Compound condition (most_recent is None) or (age < most_recent):
    # True/-, False/True, False/False
    def test_most_recent_compound(self):
        newer_second = [rec("IVA", "2024-11-01"), rec("IVA", "2025-11-01")]
        older_second = [rec("IVA", "2025-11-01"), rec("IVA", "2024-11-01")]
        self.assertEqual(assess_negative_records(newer_second, TODAY)
                         ["months_since_most_recent"], 12)
        self.assertEqual(assess_negative_records(older_second, TODAY)
                         ["months_since_most_recent"], 12)

    # Compound condition: age equal to most_recent is False
    def test_most_recent_equal(self):
        records = [rec("IVA", "2025-11-01"), rec("CCJ", "2025-11-01")]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["months_since_most_recent"], 12)


if __name__ == "__main__":
    unittest.main()
