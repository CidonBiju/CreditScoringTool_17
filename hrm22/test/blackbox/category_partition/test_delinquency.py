import unittest

from metrics.financial_metrics import detect_delinquency_patterns

NONE = {"longest_late_streak": 0, "months_since_last_late": None,
        "recovered": False, "repeat_serious": False}


class TestDelinquencyCategoryPartition(unittest.TestCase):
    """Category partition tests for detect_delinquency_patterns (US-M2-06).

    Test frames come from delinquency.tsl in this folder.
    """

    # Equivalence partition: empty list
    def test_empty_list(self):
        self.assertEqual(detect_delinquency_patterns([]), NONE)

    # Equivalence partition: recovered after a short streak (criterion 1)
    def test_recovered(self):
        records = ["ON_TIME"] * 7 + ["LATE_30", "LATE_60"] + ["ON_TIME"] * 3
        self.assertEqual(detect_delinquency_patterns(records),
                         {"longest_late_streak": 2,
                          "months_since_last_late": 7,
                          "recovered": True, "repeat_serious": False})

    # Equivalence partition: recent serious records (criterion 2)
    def test_recent_serious(self):
        records = ["LATE_90", "NO_PAYMENT_DUE", "DEFAULT", "ON_TIME"]
        self.assertEqual(detect_delinquency_patterns(records),
                         {"longest_late_streak": 2,
                          "months_since_last_late": 0,
                          "recovered": False, "repeat_serious": True})

    # Equivalence partition: never late (criterion 3)
    def test_never_late(self):
        self.assertEqual(detect_delinquency_patterns(["ON_TIME"] * 12),
                         NONE)

    # Equivalence partition: unknown code (criterion 4)
    def test_unknown_code_raises(self):
        with self.assertRaises(ValueError):
            detect_delinquency_patterns(["PAID"])

    # Equivalence partition: only NO_PAYMENT_DUE
    def test_only_no_payment_due(self):
        self.assertEqual(detect_delinquency_patterns(["NO_PAYMENT_DUE"] * 3),
                         NONE)

    # Equivalence partition: ON_TIME breaks a streak
    def test_on_time_breaks_streak(self):
        records = ["LATE_30", "ON_TIME", "LATE_30", "LATE_30"]
        self.assertEqual(detect_delinquency_patterns(records)
                         ["longest_late_streak"], 2)

    # Equivalence partition: MISSED counts as late but not serious
    def test_missed_not_serious(self):
        result = detect_delinquency_patterns(["MISSED", "MISSED"])
        self.assertEqual((result["longest_late_streak"],
                          result["repeat_serious"]), (2, False))

    # Boundary value: one serious record is not repeat serious
    def test_one_serious(self):
        self.assertFalse(detect_delinquency_patterns(["DEFAULT"])
                         ["repeat_serious"])

    # Boundary value: two serious records apart are repeat serious
    def test_two_serious_apart(self):
        records = ["LATE_90", "ON_TIME", "ON_TIME", "DEFAULT"]
        self.assertTrue(detect_delinquency_patterns(records)
                        ["repeat_serious"])

    # Boundary value: last late 5 months ago is not recovered
    def test_last_late_5_months(self):
        records = ["ON_TIME"] * 5 + ["LATE_30"]
        self.assertFalse(detect_delinquency_patterns(records)["recovered"])

    # Boundary value: last late exactly 6 months ago is recovered
    def test_last_late_6_months(self):
        records = ["ON_TIME"] * 6 + ["LATE_30"]
        result = detect_delinquency_patterns(records)
        self.assertEqual((result["months_since_last_late"],
                          result["recovered"]), (6, True))

    # Equivalence partition: NO_PAYMENT_DUE counts as a month for timing
    def test_no_payment_due_counts_as_month(self):
        records = ["NO_PAYMENT_DUE"] * 6 + ["LATE_60"]
        self.assertEqual(detect_delinquency_patterns(records)
                         ["months_since_last_late"], 6)

    # Equivalence partition: unknown code after valid records still raises
    def test_unknown_code_later(self):
        with self.assertRaises(ValueError):
            detect_delinquency_patterns(["ON_TIME", "LATE_30", "LATE_120"])


if __name__ == "__main__":
    unittest.main()
