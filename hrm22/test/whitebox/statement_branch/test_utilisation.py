import unittest

from metrics.financial_metrics import calculate_overall_utilisation


def acc(acc_type, balance, limit, status="open"):
    return {"id": "A1", "type": acc_type, "balance": balance,
            "limit": limit, "status": status}


class TestOverallUtilisationStatementBranch(unittest.TestCase):
    """Minimal test set giving 100% statement and branch coverage of
    calculate_overall_utilisation (US-M2-02)."""

    # Branch: empty list returns early
    def test_empty(self):
        self.assertEqual(calculate_overall_utilisation([]),
                         {"utilisation": None, "over_limit_accounts": 0})

    # Branches: closed, non-revolving, invalid limit, negative balance,
    # over limit and the cap all taken in one run
    def test_every_loop_branch(self):
        accounts = [acc("credit_card", 100, 1000, "closed"),
                    acc("loan", 5000, 10000),
                    acc("credit_card", 50, 0),
                    acc("store_card", -20, 500),
                    acc("credit_card", 3000, 1000)]
        self.assertEqual(calculate_overall_utilisation(accounts),
                         {"utilisation": 100.0, "over_limit_accounts": 1})

    # Branch: under-limit card and no cap
    def test_normal_card(self):
        self.assertEqual(
            calculate_overall_utilisation([acc("overdraft", 200, 1000)]),
            {"utilisation": 20.0, "over_limit_accounts": 0})

    # Branch: every revolving account invalid
    def test_all_invalid(self):
        with self.assertRaises(ValueError):
            calculate_overall_utilisation([acc("credit_card", 10, 0)])

    # Branch: nothing countable
    def test_nothing_countable(self):
        result = calculate_overall_utilisation([acc("mortgage", 1, 2)])
        self.assertIsNone(result["utilisation"])


if __name__ == "__main__":
    unittest.main()
