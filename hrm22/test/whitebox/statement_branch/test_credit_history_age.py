import unittest

from metrics.financial_metrics import calculate_credit_history_age


TODAY = "2026-11-01"


def acc(opened, closed=None):
    return {"id": "A1", "opened": opened, "closed": closed}


class TestCreditHistoryAgeStatementBranch(unittest.TestCase):
    """Minimal test set giving 100% statement and branch coverage of
    calculate_credit_history_age (US-M2-04)."""

    # Branch: empty list returns early
    def test_empty(self):
        self.assertTrue(calculate_credit_history_age([], TODAY)["thin_file"])

    # Branches: missing open date, recent closed, old closed and open
    # accounts in one run, with 3 counted accounts (not thin)
    def test_every_loop_branch(self):
        accounts = [acc(None), acc("2015-01-01", "2019-01-01"),
                    acc("2020-11-01", "2025-11-01"), acc("2022-11-01"),
                    acc("2024-11-01")]
        self.assertEqual(calculate_credit_history_age(accounts, TODAY),
                         {"oldest_months": 72, "average_months": 48.0,
                          "thin_file": False})

    # Branch: future open date raises
    def test_future(self):
        with self.assertRaises(ValueError):
            calculate_credit_history_age([acc("2027-01-01")], TODAY)

    # Branch: closed before opened raises
    def test_closed_before_opened(self):
        with self.assertRaises(ValueError):
            calculate_credit_history_age([acc("2020-11-01", "2019-11-01")],
                                         TODAY)

    # Branch: nothing counted
    def test_nothing_counted(self):
        self.assertEqual(calculate_credit_history_age([acc(None)], TODAY)
                         ["oldest_months"], 0)


if __name__ == "__main__":
    unittest.main()
