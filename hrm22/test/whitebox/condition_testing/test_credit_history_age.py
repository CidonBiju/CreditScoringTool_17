import unittest

from metrics.financial_metrics import calculate_credit_history_age


TODAY = "2026-11-01"


def acc(opened, closed=None):
    return {"id": "A1", "opened": opened, "closed": closed}


class TestCreditHistoryAgeConditions(unittest.TestCase):
    """Condition tests for calculate_credit_history_age (US-M2-04)."""

    # Condition not accounts: True
    def test_no_accounts_true(self):
        self.assertTrue(calculate_credit_history_age([], TODAY)["thin_file"])

    # Condition not accounts: False
    def test_no_accounts_false(self):
        result = calculate_credit_history_age([acc("2025-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 12)

    # Condition opened is None: True
    def test_opened_none_true(self):
        result = calculate_credit_history_age([acc(None)], TODAY)
        self.assertEqual(result["oldest_months"], 0)

    # Condition opened is None: False
    def test_opened_none_false(self):
        result = calculate_credit_history_age([acc("2026-10-01")], TODAY)
        self.assertEqual(result["oldest_months"], 1)

    # Condition opened > today: True
    def test_future_true(self):
        with self.assertRaises(ValueError):
            calculate_credit_history_age([acc("2026-12-01")], TODAY)

    # Condition opened > today: False
    def test_future_false(self):
        result = calculate_credit_history_age([acc("2026-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 0)

    # Condition closed is not None: True
    def test_closed_true(self):
        result = calculate_credit_history_age(
            [acc("2020-11-01", "2025-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 72)

    # Condition closed is not None: False
    def test_closed_false(self):
        result = calculate_credit_history_age([acc("2020-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 72)

    # Condition closed < opened: True
    def test_closed_before_true(self):
        with self.assertRaises(ValueError):
            calculate_credit_history_age([acc("2020-11-01", "2020-10-31")],
                                         TODAY)

    # Condition closed < opened: False
    def test_closed_before_false(self):
        result = calculate_credit_history_age(
            [acc("2020-11-01", "2020-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 72)

    # Condition months since closed > 72: True
    def test_old_closed_true(self):
        result = calculate_credit_history_age(
            [acc("2015-01-01", "2019-01-01")], TODAY)
        self.assertEqual(result["oldest_months"], 0)

    # Condition months since closed > 72: False
    def test_old_closed_false(self):
        result = calculate_credit_history_age(
            [acc("2015-01-01", "2021-01-01")], TODAY)
        self.assertEqual(result["oldest_months"], 142)

    # Condition not ages: True
    def test_no_ages_true(self):
        self.assertEqual(calculate_credit_history_age([acc(None)], TODAY),
                         {"oldest_months": 0, "average_months": 0.0,
                          "thin_file": True})

    # Condition not ages: False
    def test_no_ages_false(self):
        result = calculate_credit_history_age([acc("2026-08-01")], TODAY)
        self.assertEqual(result["average_months"], 3.0)

    # Compound len(ages) < 3 or oldest < 6: (T, F)
    def test_thin_tf(self):
        result = calculate_credit_history_age([acc("2020-11-01")], TODAY)
        self.assertTrue(result["thin_file"])

    # Compound len(ages) < 3 or oldest < 6: (F, T)
    def test_thin_ft(self):
        accounts = [acc("2026-08-01"), acc("2026-09-01"), acc("2026-10-01")]
        self.assertTrue(calculate_credit_history_age(accounts,
                                                     TODAY)["thin_file"])

    # Compound len(ages) < 3 or oldest < 6: (F, F)
    def test_thin_ff(self):
        accounts = [acc("2020-11-01"), acc("2021-11-01"), acc("2022-11-01")]
        self.assertFalse(calculate_credit_history_age(accounts,
                                                      TODAY)["thin_file"])

    # Compound len(ages) < 3 or oldest < 6: (T, T)
    def test_thin_tt(self):
        result = calculate_credit_history_age([acc("2026-10-01")], TODAY)
        self.assertTrue(result["thin_file"])


if __name__ == "__main__":
    unittest.main()
