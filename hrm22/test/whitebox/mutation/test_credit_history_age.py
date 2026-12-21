import unittest

from metrics.financial_metrics import calculate_credit_history_age


TODAY = "2026-11-01"


def acc(opened, closed=None):
    return {"id": "A1", "opened": opened, "closed": closed}


class TestCreditHistoryAgeMutation(unittest.TestCase):
    """Tests written to kill mutants of calculate_credit_history_age
    (US-M2-04)."""

    # Kills COR mutant: not accounts -> accounts
    def test_empty_list(self):
        self.assertEqual(calculate_credit_history_age([], TODAY),
                         {"oldest_months": 0, "average_months": 0.0,
                          "thin_file": True})

    # Kills ROR mutant: opened is None -> opened is not None
    def test_missing_open_skipped(self):
        result = calculate_credit_history_age([acc(None), acc("2024-11-01")],
                                              TODAY)
        self.assertEqual(result["oldest_months"], 24)

    # Kills ROR mutant: opened > today -> opened >= today
    def test_opened_today_allowed(self):
        self.assertEqual(calculate_credit_history_age([acc(TODAY)], TODAY)
                         ["oldest_months"], 0)

    # Kills ROR mutant: opened > today -> opened < today
    def test_future_raises(self):
        with self.assertRaises(ValueError):
            calculate_credit_history_age([acc("2026-11-02")], TODAY)

    # Kills ROR mutant: closed < opened -> closed <= opened
    def test_closed_same_day_allowed(self):
        self.assertEqual(calculate_credit_history_age(
            [acc("2024-11-01", "2024-11-01")], TODAY)["oldest_months"], 24)

    # Kills ROR mutant: closed < opened -> closed > opened
    def test_closed_before_raises(self):
        with self.assertRaises(ValueError):
            calculate_credit_history_age([acc("2024-11-01", "2024-10-31")],
                                         TODAY)

    # Kills ROR mutant: > 72 -> >= 72
    def test_closed_exactly_72_kept(self):
        self.assertEqual(calculate_credit_history_age(
            [acc("2010-11-01", "2020-11-01")], TODAY)["oldest_months"], 192)

    # Kills SVR mutant: 72 -> 73
    def test_closed_73_dropped(self):
        self.assertEqual(calculate_credit_history_age(
            [acc("2010-11-01", "2020-10-01")], TODAY)["oldest_months"], 0)

    # Kills ROR mutant: is not None -> is None for closed
    def test_recent_closed_counted(self):
        self.assertEqual(calculate_credit_history_age(
            [acc("2020-11-01", "2025-11-01")], TODAY)["oldest_months"], 72)

    # Kills SVR mutant: max -> min
    def test_oldest_is_max(self):
        result = calculate_credit_history_age(
            [acc("2025-11-01"), acc("2020-11-01")], TODAY)
        self.assertEqual(result["oldest_months"], 72)

    # Kills AOR mutant: sum / len -> sum * len
    def test_average(self):
        result = calculate_credit_history_age(
            [acc("2025-11-01"), acc("2023-11-01")], TODAY)
        self.assertEqual(result["average_months"], 24.0)

    # Kills SVR mutant: round(..., 2) -> round(..., 1)
    def test_average_two_decimals(self):
        accounts = [acc("2025-11-01"), acc("2025-10-01"), acc("2025-10-01")]
        self.assertEqual(calculate_credit_history_age(accounts, TODAY)
                         ["average_months"], 12.67)

    # Kills ROR mutant: len < 3 -> len <= 3
    def test_three_accounts_not_thin(self):
        accounts = [acc("2020-11-01")] * 3
        self.assertFalse(calculate_credit_history_age(accounts,
                                                      TODAY)["thin_file"])

    # Kills ROR mutant: oldest < 6 -> oldest <= 6
    def test_oldest_six_not_thin(self):
        accounts = [acc("2026-05-01")] * 3
        self.assertFalse(calculate_credit_history_age(accounts,
                                                      TODAY)["thin_file"])

    # Kills COR mutant: or -> and
    def test_few_accounts_thin(self):
        self.assertTrue(calculate_credit_history_age([acc("2020-11-01")],
                                                     TODAY)["thin_file"])

    # Kills ROR mutant: oldest < 6 -> oldest > 6
    def test_young_file_thin(self):
        accounts = [acc("2026-09-01")] * 3
        self.assertTrue(calculate_credit_history_age(accounts,
                                                     TODAY)["thin_file"])

    # Kills COR mutant: not ages -> ages
    def test_no_counted_ages(self):
        self.assertEqual(calculate_credit_history_age([acc(None)], TODAY)
                         ["average_months"], 0.0)


if __name__ == "__main__":
    unittest.main()
