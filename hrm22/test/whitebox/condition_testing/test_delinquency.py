import unittest

from metrics.financial_metrics import detect_delinquency_patterns


class TestDelinquencyConditions(unittest.TestCase):
    """Condition tests for detect_delinquency_patterns (US-M2-06)."""

    # Condition not payment_records: True
    def test_empty_true(self):
        self.assertIsNone(detect_delinquency_patterns([])
                          ["months_since_last_late"])

    # Condition not payment_records: False
    def test_empty_false(self):
        self.assertEqual(detect_delinquency_patterns(["LATE_30"])
                         ["months_since_last_late"], 0)

    # Condition status == NO_PAYMENT_DUE: True
    def test_no_payment_due_true(self):
        self.assertEqual(detect_delinquency_patterns(
            ["LATE_30", "NO_PAYMENT_DUE", "LATE_30"])["longest_late_streak"],
            2)

    # Condition status == NO_PAYMENT_DUE: False
    def test_no_payment_due_false(self):
        self.assertEqual(detect_delinquency_patterns(
            ["LATE_30", "LATE_30"])["longest_late_streak"], 2)

    # Condition status == ON_TIME: True
    def test_on_time_true(self):
        self.assertEqual(detect_delinquency_patterns(
            ["LATE_30", "ON_TIME", "LATE_30"])["longest_late_streak"], 1)

    # Condition status == ON_TIME: False
    def test_on_time_false(self):
        self.assertEqual(detect_delinquency_patterns(["LATE_60"])
                         ["longest_late_streak"], 1)

    # Condition status not in LATE_CODES: True
    def test_unknown_true(self):
        with self.assertRaises(ValueError):
            detect_delinquency_patterns(["PAID"])

    # Condition status not in LATE_CODES: False
    def test_unknown_false(self):
        self.assertEqual(detect_delinquency_patterns(["MISSED"])
                         ["longest_late_streak"], 1)

    # Condition streak > longest: True then False
    def test_streak_longer_and_shorter(self):
        records = ["LATE_30", "LATE_30", "ON_TIME", "LATE_30"]
        self.assertEqual(detect_delinquency_patterns(records)
                         ["longest_late_streak"], 2)

    # Condition months_since_last_late is None: True (first late)
    def test_first_late_true(self):
        self.assertEqual(detect_delinquency_patterns(["ON_TIME", "LATE_30"])
                         ["months_since_last_late"], 1)

    # Condition months_since_last_late is None: False (later late kept out)
    def test_first_late_false(self):
        self.assertEqual(detect_delinquency_patterns(
            ["ON_TIME", "LATE_30", "LATE_30"])["months_since_last_late"], 1)

    # Condition status in SERIOUS_CODES: True
    def test_serious_true(self):
        self.assertTrue(detect_delinquency_patterns(["LATE_90", "DEFAULT"])
                        ["repeat_serious"])

    # Condition status in SERIOUS_CODES: False
    def test_serious_false(self):
        self.assertFalse(detect_delinquency_patterns(["LATE_60", "MISSED"])
                         ["repeat_serious"])

    # Compound last_late is not None and last_late >= 6: (T, T)
    def test_recovered_tt(self):
        self.assertTrue(detect_delinquency_patterns(
            ["ON_TIME"] * 6 + ["LATE_30"])["recovered"])

    # Compound last_late is not None and last_late >= 6: (T, F)
    def test_recovered_tf(self):
        self.assertFalse(detect_delinquency_patterns(
            ["ON_TIME"] * 5 + ["LATE_30"])["recovered"])

    # Compound last_late is not None and last_late >= 6: (F, -)
    def test_recovered_f(self):
        self.assertFalse(detect_delinquency_patterns(["ON_TIME"] * 8)
                         ["recovered"])

    # Condition serious >= 2: True
    def test_repeat_true(self):
        self.assertTrue(detect_delinquency_patterns(["DEFAULT", "DEFAULT"])
                        ["repeat_serious"])

    # Condition serious >= 2: False
    def test_repeat_false(self):
        self.assertFalse(detect_delinquency_patterns(["DEFAULT"])
                         ["repeat_serious"])


if __name__ == "__main__":
    unittest.main()
