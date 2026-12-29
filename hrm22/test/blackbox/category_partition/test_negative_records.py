import unittest

from metrics.financial_metrics import assess_negative_records

TODAY = "2026-11-01"
NONE = {"active_count": 0, "max_severity": 0,
        "most_severe_label": None, "months_since_most_recent": None}


def rec(kind, when, satisfied=False, discharged=False):
    return {"type": kind, "date": when, "satisfied": satisfied,
            "discharged": discharged}


class TestNegativeRecordsCategoryPartition(unittest.TestCase):
    """Category partition tests for assess_negative_records (US-M2-07).

    Test frames come from negative_records.tsl in this folder.
    """

    # Equivalence partition: empty list
    def test_empty_list(self):
        self.assertEqual(assess_negative_records([], TODAY), NONE)

    # Acceptance criterion 1: satisfied CCJ counted, old default ignored
    def test_criterion_one(self):
        records = [rec("CCJ", "2022-03-01", satisfied=True),
                   rec("DEFAULT", "2018-01-01")]
        self.assertEqual(assess_negative_records(records, TODAY),
                         {"active_count": 1, "max_severity": 1,
                          "most_severe_label": "CCJ (satisfied)",
                          "months_since_most_recent": 56})

    # Acceptance criterion 2: IVA and undischarged bankruptcy
    def test_criterion_two(self):
        records = [rec("IVA", "2023-05-01"),
                   rec("BANKRUPTCY", "2025-02-01")]
        result = assess_negative_records(records, TODAY)
        self.assertEqual(result["active_count"], 2)
        self.assertEqual(result["max_severity"], 4)
        self.assertEqual(result["months_since_most_recent"], 21)

    # Acceptance criterion 3: exactly 72 months old is ignored
    def test_criterion_three(self):
        self.assertEqual(assess_negative_records(
            [rec("DEFAULT", "2020-11-01")], TODAY), NONE)

    # Acceptance criterion 4: future date raises
    def test_future_date(self):
        with self.assertRaises(ValueError):
            assess_negative_records([rec("CCJ", "2027-01-01")], TODAY)

    # Acceptance criterion 4: unknown type raises
    def test_unknown_type(self):
        with self.assertRaises(ValueError):
            assess_negative_records([rec("ARREARS", "2024-01-01")], TODAY)

    # Category: CCJ, satisfied False
    def test_ccj_unsatisfied(self):
        result = assess_negative_records([rec("CCJ", "2024-11-01")], TODAY)
        self.assertEqual((result["max_severity"],
                          result["most_severe_label"]),
                         (2, "CCJ (unsatisfied)"))

    # Category: DEFAULT
    def test_default(self):
        result = assess_negative_records([rec("DEFAULT", "2024-11-01")],
                                         TODAY)
        self.assertEqual((result["max_severity"],
                          result["most_severe_label"]), (2, "Default"))

    # Category: IVA
    def test_iva(self):
        result = assess_negative_records([rec("IVA", "2024-11-01")], TODAY)
        self.assertEqual((result["max_severity"],
                          result["most_severe_label"]), (3, "IVA"))

    # Category: BANKRUPTCY, discharged True
    def test_bankruptcy_discharged(self):
        result = assess_negative_records(
            [rec("BANKRUPTCY", "2024-11-01", discharged=True)], TODAY)
        self.assertEqual((result["max_severity"],
                          result["most_severe_label"]),
                         (3, "Bankruptcy (discharged)"))

    # Category: BANKRUPTCY, discharged False
    def test_bankruptcy_undischarged(self):
        result = assess_negative_records([rec("BANKRUPTCY", "2024-11-01")],
                                         TODAY)
        self.assertEqual((result["max_severity"],
                          result["most_severe_label"]),
                         (4, "Bankruptcy (undischarged)"))

    # Boundary value: 71 months is still active
    def test_71_months_active(self):
        result = assess_negative_records([rec("DEFAULT", "2020-12-01")],
                                         TODAY)
        self.assertEqual(result["active_count"], 1)
        self.assertEqual(result["months_since_most_recent"], 71)

    # Boundary value: recorded today is active with age 0
    def test_recorded_today(self):
        result = assess_negative_records([rec("IVA", TODAY)], TODAY)
        self.assertEqual(result["months_since_most_recent"], 0)

    # Category: tie keeps the first record's label
    def test_tie_keeps_first(self):
        records = [rec("DEFAULT", "2023-01-01"), rec("CCJ", "2024-01-01")]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["most_severe_label"], "Default")

    # Category: every record too old
    def test_all_old(self):
        records = [rec("IVA", "2015-01-01"), rec("CCJ", "2019-05-01")]
        self.assertEqual(assess_negative_records(records, TODAY), NONE)

    # Category: date objects accepted
    def test_date_objects(self):
        from datetime import date
        result = assess_negative_records(
            [{"type": "IVA", "date": date(2025, 11, 1)}], date(2026, 11, 1))
        self.assertEqual(result["months_since_most_recent"], 12)


if __name__ == "__main__":
    unittest.main()
