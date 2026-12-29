import unittest

from metrics.financial_metrics import assess_negative_records

TODAY = "2026-11-01"
NONE = {"active_count": 0, "max_severity": 0,
        "most_severe_label": None, "months_since_most_recent": None}


def rec(kind, when, satisfied=False, discharged=False):
    return {"type": kind, "date": when, "satisfied": satisfied,
            "discharged": discharged}


class TestNegativeRecordsLoop(unittest.TestCase):
    """Simple loop tests for the records loop in
    assess_negative_records (US-M2-07)."""

    # Loop testing: skip the loop (0 iterations)
    def test_zero_iterations(self):
        self.assertEqual(assess_negative_records([], TODAY), NONE)

    # Loop testing: 1 iteration
    def test_one_iteration(self):
        self.assertEqual(assess_negative_records(
            [rec("IVA", "2025-11-01")], TODAY)["active_count"], 1)

    # Loop testing: 2 iterations
    def test_two_iterations(self):
        records = [rec("IVA", "2025-11-01"), rec("CCJ", "2024-11-01")]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["active_count"], 2)

    # Loop testing: typical number (m = 5)
    def test_typical_iterations(self):
        records = [rec("CCJ", "2025-%02d-01" % m) for m in range(1, 6)]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["active_count"], 5)

    # Loop testing: n - 1, n and n + 1 iterations (n = 20)
    def test_large_iterations(self):
        for n in (19, 20, 21):
            records = [rec("DEFAULT", "2024-11-01")] * n
            with self.subTest(n=n):
                self.assertEqual(assess_negative_records(records, TODAY)
                                 ["active_count"], n)

    # Loop testing: continue skips old records mid-loop
    def test_continue_inside_loop(self):
        records = [rec("IVA", "2015-11-01"), rec("CCJ", "2025-11-01"),
                   rec("IVA", "2016-11-01")]
        self.assertEqual(assess_negative_records(records, TODAY)
                         ["active_count"], 1)

    # Loop testing: raise stops the loop on the last record
    def test_raise_on_last_iteration(self):
        records = [rec("IVA", "2025-11-01"), rec("CCJ", "2027-11-01")]
        with self.assertRaises(ValueError):
            assess_negative_records(records, TODAY)


if __name__ == "__main__":
    unittest.main()
