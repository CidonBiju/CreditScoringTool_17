import unittest

from metrics.financial_metrics import detect_delinquency_patterns

NONE = {"longest_late_streak": 0, "months_since_last_late": None,
        "recovered": False, "repeat_serious": False}


class TestDelinquencyMutation(unittest.TestCase):
    """Tests written to kill mutants of detect_delinquency_patterns
    (US-M2-06)."""

    # Kills COR mutant: not payment_records -> payment_records
    def test_empty(self):
        self.assertEqual(detect_delinquency_patterns([]), NONE)

    # Kills ROR mutant: == "NO_PAYMENT_DUE" -> != "NO_PAYMENT_DUE"
    def test_no_payment_due_neutral(self):
        self.assertEqual(detect_delinquency_patterns(
            ["LATE_30", "NO_PAYMENT_DUE", "LATE_30"])["longest_late_streak"],
            2)

    # Kills SVR mutant: streak = 0 removed on ON_TIME
    def test_on_time_resets(self):
        self.assertEqual(detect_delinquency_patterns(
            ["LATE_30", "ON_TIME", "LATE_30"])["longest_late_streak"], 1)

    # Kills ROR mutant: not in LATE_CODES -> in LATE_CODES
    def test_late_accepted(self):
        self.assertEqual(detect_delinquency_patterns(["LATE_60"])
                         ["longest_late_streak"], 1)

    # Kills SVR mutant: raise removed
    def test_unknown_raises(self):
        with self.assertRaises(ValueError):
            detect_delinquency_patterns(["LATE_120"])

    # Kills SVR mutant: MISSED removed from LATE_CODES
    def test_missed_is_late(self):
        self.assertEqual(detect_delinquency_patterns(["MISSED"])
                         ["months_since_last_late"], 0)

    # Kills ROR mutant: streak > longest -> streak < longest
    def test_longest_updates(self):
        self.assertEqual(detect_delinquency_patterns(
            ["LATE_30", "LATE_30", "LATE_30"])["longest_late_streak"], 3)

    # Kills SVR mutant: longest = streak -> longest = 1
    def test_longest_keeps_max(self):
        records = ["LATE_30", "LATE_30", "ON_TIME", "LATE_30"]
        self.assertEqual(detect_delinquency_patterns(records)
                         ["longest_late_streak"], 2)

    # Kills ROR mutant: is None -> is not None
    def test_first_late_recorded(self):
        self.assertEqual(detect_delinquency_patterns(
            ["ON_TIME", "ON_TIME", "LATE_30", "LATE_30"])
            ["months_since_last_late"], 2)

    # Kills SVR mutant: DEFAULT removed from SERIOUS_CODES
    def test_default_serious(self):
        self.assertTrue(detect_delinquency_patterns(["DEFAULT", "DEFAULT"])
                        ["repeat_serious"])

    # Kills SVR mutant: LATE_90 removed from SERIOUS_CODES
    def test_late_90_serious(self):
        self.assertTrue(detect_delinquency_patterns(["LATE_90", "LATE_90"])
                        ["repeat_serious"])

    # Kills ROR mutant: last_late >= 6 -> last_late > 6
    def test_recovered_at_6(self):
        self.assertTrue(detect_delinquency_patterns(
            ["ON_TIME"] * 6 + ["LATE_30"])["recovered"])

    # Kills ROR mutant: last_late >= 6 -> last_late >= 5
    def test_not_recovered_at_5(self):
        self.assertFalse(detect_delinquency_patterns(
            ["ON_TIME"] * 5 + ["LATE_30"])["recovered"])

    # Kills COR mutant: and -> or
    def test_never_late_not_recovered(self):
        self.assertFalse(detect_delinquency_patterns(["ON_TIME"] * 8)
                         ["recovered"])

    # Kills ROR mutant: serious >= 2 -> serious >= 1
    def test_one_serious_not_repeat(self):
        self.assertFalse(detect_delinquency_patterns(["LATE_90"])
                         ["repeat_serious"])

    # Kills ROR mutant: serious >= 2 -> serious > 2
    def test_two_serious_repeat(self):
        self.assertTrue(detect_delinquency_patterns(["LATE_90", "ON_TIME",
                                                     "DEFAULT"])
                        ["repeat_serious"])

    # Kills SVR mutant: longest_late_streak = longest -> = streak
    def test_final_streak_not_longest(self):
        records = ["LATE_30", "LATE_30", "ON_TIME"]
        self.assertEqual(detect_delinquency_patterns(records)
                         ["longest_late_streak"], 2)


if __name__ == "__main__":
    unittest.main()
