import unittest

from metrics.financial_metrics import assess_negative_records

TODAY = "2026-11-01"
NONE = {"active_count": 0, "max_severity": 0,
        "most_severe_label": None, "months_since_most_recent": None}


def rec(kind, when, satisfied=False, discharged=False):
    return {"type": kind, "date": when, "satisfied": satisfied,
            "discharged": discharged}


class TestNegativeRecordsMutation(unittest.TestCase):
    """Tests written to kill mutants of assess_negative_records
    (US-M2-07)."""

    # Kills COR mutant: not public_records -> public_records
    def test_empty(self):
        self.assertEqual(assess_negative_records([], TODAY), NONE)

    # Kills ROR mutant: recorded > today -> recorded >= today
    def test_recorded_today_allowed(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", TODAY)], TODAY)["active_count"], 1)

    # Kills ROR mutant: recorded > today -> recorded < today
    def test_future_raises(self):
        with self.assertRaises(ValueError):
            assess_negative_records([rec("IVA", "2026-11-02")], TODAY)

    # Kills COR mutant: satisfied -> not satisfied
    def test_satisfied_severity(self):
        self.assertEqual(assess_negative_records(
            [rec("CCJ", "2025-11-01", satisfied=True)], TODAY)
            ["max_severity"], 1)

    # Kills CRP mutant: CCJ unsatisfied severity 2 -> 1 or 3
    def test_unsatisfied_severity(self):
        self.assertEqual(assess_negative_records(
            [rec("CCJ", "2025-11-01")], TODAY)["max_severity"], 2)

    # Kills CRP mutant: DEFAULT severity 2 -> 1 or 3
    def test_default_severity(self):
        self.assertEqual(assess_negative_records(
            [rec("DEFAULT", "2025-11-01")], TODAY)["max_severity"], 2)

    # Kills CRP mutant: IVA severity 3 -> 2 or 4
    def test_iva_severity(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", "2025-11-01")], TODAY)["max_severity"], 3)

    # Kills COR mutant: discharged -> not discharged
    def test_discharged_severity(self):
        self.assertEqual(assess_negative_records(
            [rec("BANKRUPTCY", "2025-11-01", discharged=True)], TODAY)
            ["max_severity"], 3)

    # Kills CRP mutant: undischarged severity 4 -> 3
    def test_undischarged_severity(self):
        self.assertEqual(assess_negative_records(
            [rec("BANKRUPTCY", "2025-11-01")], TODAY)["max_severity"], 4)

    # Kills SVR mutant: raise for unknown type removed
    def test_unknown_raises(self):
        with self.assertRaises(ValueError):
            assess_negative_records([rec("ARREARS", "2025-11-01")], TODAY)

    # Kills ROR mutant: age >= 72 -> age > 72
    def test_72_months_ignored(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", "2020-11-01")], TODAY), NONE)

    # Kills CRP mutant: 72 -> 71
    def test_71_months_counted(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", "2020-12-01")], TODAY)["active_count"], 1)

    # Kills ROR mutant: severity > max -> severity >= max (tie label)
    def test_tie_keeps_first_label(self):
        records = [rec("DEFAULT", "2025-11-01"), rec("CCJ", "2025-11-01")]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["most_severe_label"], "Default")

    # Kills ROR mutant: severity > max -> severity < max
    def test_higher_severity_wins(self):
        records = [rec("CCJ", "2025-11-01", satisfied=True),
                   rec("IVA", "2025-11-01")]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["max_severity"], 3)

    # Kills ROR mutant: age < most_recent -> age > most_recent
    def test_newest_age_kept(self):
        records = [rec("IVA", "2023-11-01"), rec("IVA", "2025-11-01"),
                   rec("IVA", "2024-11-01")]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["months_since_most_recent"], 12)

    # Kills AOR mutant: active_count += 1 -> active_count = 1
    def test_count_accumulates(self):
        records = [rec("IVA", "2025-11-01")] * 3
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["active_count"], 3)


if __name__ == "__main__":
    unittest.main()
