import unittest

from metrics.financial_metrics import calculate_credit_history_age


TODAY = "2026-11-01"


def acc(opened, closed=None):
    return {"id": "A1", "opened": opened, "closed": closed}


class TestCreditHistoryAgeCategoryPartition(unittest.TestCase):
    """Category partition tests for calculate_credit_history_age (US-M2-04).

    Test frames come from credit_history_age.tsl in this folder.
    """

    # Equivalence partition: empty list (acceptance criterion 4)
    def test_empty_list(self):
        self.assertEqual(calculate_credit_history_age([], TODAY),
                         {"oldest_months": 0, "average_months": 0.0,
                          "thin_file": True})

    # Equivalence partition: two open accounts (acceptance criterion 1)
    def test_two_open_accounts(self):
        result = calculate_credit_history_age(
            [acc("2020-11-01"), acc("2024-11-01")], TODAY)
        self.assertEqual(result, {"oldest_months": 72,
                                  "average_months": 48.0,
                                  "thin_file": True})

    # Equivalence partition: old closed account ignored (criterion 2)
    def test_old_closed_account_ignored(self):
        result = calculate_credit_history_age(
            [acc("2015-01-01", "2019-10-01"), acc("2024-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 24)

    # Equivalence partition: future open date (acceptance criterion 3)
    def test_future_open_date_raises(self):
        with self.assertRaises(ValueError):
            calculate_credit_history_age([acc("2027-01-01")], TODAY)

    # Equivalence partition: closed before opened
    def test_closed_before_opened_raises(self):
        with self.assertRaises(ValueError):
            calculate_credit_history_age([acc("2020-11-01", "2019-01-01")],
                                         TODAY)

    # Equivalence partition: missing open date is skipped
    def test_missing_open_date_skipped(self):
        result = calculate_credit_history_age(
            [acc(None), acc("2024-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 24)

    # Equivalence partition: only missing open dates
    def test_only_missing_open_dates(self):
        self.assertEqual(calculate_credit_history_age([acc(None)], TODAY),
                         {"oldest_months": 0, "average_months": 0.0,
                          "thin_file": True})

    # Boundary value: opened today gives age 0
    def test_opened_today(self):
        result = calculate_credit_history_age([acc(TODAY)], TODAY)
        self.assertEqual(result["oldest_months"], 0)

    # Boundary value: opened one day after today
    def test_opened_tomorrow_raises(self):
        with self.assertRaises(ValueError):
            calculate_credit_history_age([acc("2026-11-02")], TODAY)

    # Boundary value: closed exactly 72 months ago is kept
    def test_closed_72_months_ago_kept(self):
        result = calculate_credit_history_age(
            [acc("2010-11-01", "2020-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 192)

    # Boundary value: closed 73 months ago is dropped
    def test_closed_73_months_ago_dropped(self):
        result = calculate_credit_history_age(
            [acc("2010-11-01", "2020-10-01")], TODAY)
        self.assertEqual(result["oldest_months"], 0)

    # Boundary value: closed on the day it opened is allowed
    def test_closed_same_day_as_opened(self):
        result = calculate_credit_history_age(
            [acc("2024-11-01", "2024-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 24)

    # Boundary value: 3 accounts, oldest 6 months, is not a thin file
    def test_three_accounts_six_months(self):
        accounts = [acc("2026-05-01"), acc("2026-06-01"), acc("2026-07-01")]
        result = calculate_credit_history_age(accounts, TODAY)
        self.assertFalse(result["thin_file"])

    # Boundary value: 3 accounts, oldest 5 months, is a thin file
    def test_three_accounts_five_months(self):
        accounts = [acc("2026-06-01"), acc("2026-07-01"), acc("2026-08-01")]
        result = calculate_credit_history_age(accounts, TODAY)
        self.assertTrue(result["thin_file"])

    # Equivalence partition: average rounded to 2 decimal places
    def test_average_rounded(self):
        accounts = [acc("2020-11-01"), acc("2024-11-01"), acc("2025-11-01")]
        result = calculate_credit_history_age(accounts, TODAY)
        self.assertEqual(result["average_months"], 36.0)

    # Equivalence partition: date objects work as well as strings
    def test_date_objects(self):
        from datetime import date
        result = calculate_credit_history_age(
            [acc(date(2024, 11, 1))], date(2026, 11, 1))
        self.assertEqual(result["oldest_months"], 24)


if __name__ == "__main__":
    unittest.main()
