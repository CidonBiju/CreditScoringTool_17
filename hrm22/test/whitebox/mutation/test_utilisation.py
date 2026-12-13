import unittest

from metrics.financial_metrics import calculate_overall_utilisation


def acc(acc_type, balance, limit, status="open"):
    return {"id": "A1", "type": acc_type, "balance": balance,
            "limit": limit, "status": status}


class TestOverallUtilisationMutation(unittest.TestCase):
    """Tests written to kill mutants of calculate_overall_utilisation
    (US-M2-02)."""

    # Kills COR mutant: not accounts -> accounts
    def test_empty_list(self):
        self.assertEqual(calculate_overall_utilisation([]),
                         {"utilisation": None, "over_limit_accounts": 0})

    # Kills ROR mutant: == "closed" -> != "closed"
    def test_closed_skipped(self):
        accounts = [acc("credit_card", 900, 1000, "closed"),
                    acc("credit_card", 100, 1000)]
        self.assertEqual(calculate_overall_utilisation(accounts)
                         ["utilisation"], 10.0)

    # Kills ROR mutant: not in -> in
    def test_loan_skipped(self):
        accounts = [acc("loan", 900, 1000), acc("credit_card", 100, 1000)]
        self.assertEqual(calculate_overall_utilisation(accounts)
                         ["utilisation"], 10.0)

    # Kills ROR mutant: revolving > 0 -> revolving >= 0
    def test_only_loans(self):
        result = calculate_overall_utilisation([acc("loan", 100, 1000)])
        self.assertIsNone(result["utilisation"])

    # Kills ROR mutant: limit <= 0 -> limit < 0
    def test_limit_zero(self):
        with self.assertRaises(ValueError):
            calculate_overall_utilisation([acc("credit_card", 0, 0)])

    # Kills ROR mutant: limit <= 0 -> limit <= 1
    def test_limit_one(self):
        result = calculate_overall_utilisation([acc("credit_card", 0.5, 1)])
        self.assertEqual(result["utilisation"], 50.0)

    # Kills SVR mutant: balance = 0 -> balance = limit
    def test_negative_balance(self):
        accounts = [acc("credit_card", -100, 1000),
                    acc("credit_card", 200, 1000)]
        self.assertEqual(calculate_overall_utilisation(accounts)
                         ["utilisation"], 10.0)

    # Kills ROR mutant: balance > limit -> balance >= limit
    def test_balance_equal_limit(self):
        result = calculate_overall_utilisation([acc("credit_card", 50, 50)])
        self.assertEqual(result["over_limit_accounts"], 0)

    # Kills ROR mutant: balance > limit -> balance < limit
    def test_balance_over_limit(self):
        result = calculate_overall_utilisation([acc("credit_card", 60, 50)])
        self.assertEqual(result["over_limit_accounts"], 1)

    # Kills COR mutant: and -> or
    def test_one_invalid_one_valid(self):
        accounts = [acc("credit_card", 5, 0), acc("credit_card", 5, 10)]
        self.assertEqual(calculate_overall_utilisation(accounts)
                         ["utilisation"], 50.0)

    # Kills ROR mutant: invalid == revolving -> invalid != revolving
    def test_all_invalid(self):
        with self.assertRaises(ValueError):
            calculate_overall_utilisation([acc("store_card", 5, -10)])

    # Kills AOR mutant: total_balance / total_limit -> total_limit / ...
    def test_division_order(self):
        result = calculate_overall_utilisation([acc("credit_card", 250, 1000)])
        self.assertEqual(result["utilisation"], 25.0)

    # Kills AOR mutant: total_balance += balance -> -= balance
    def test_two_balances_added(self):
        accounts = [acc("credit_card", 100, 1000),
                    acc("credit_card", 300, 1000)]
        self.assertEqual(calculate_overall_utilisation(accounts)
                         ["utilisation"], 20.0)

    # Kills ROR mutant: utilisation > 100 -> utilisation < 100
    def test_cap(self):
        accounts = [acc("credit_card", 2000, 1000)]
        result = calculate_overall_utilisation(accounts)
        self.assertEqual(result["utilisation"], 100.0)

    # Kills UOI mutant: over_limit += 1 -> over_limit -= 1
    def test_over_limit_counted(self):
        accounts = [acc("credit_card", 20, 10), acc("credit_card", 30, 10)]
        self.assertEqual(calculate_overall_utilisation(accounts)
                         ["over_limit_accounts"], 2)

    # Kills SVR mutant: invalid += 1 removed
    def test_invalid_counted(self):
        with self.assertRaises(ValueError):
            calculate_overall_utilisation([acc("credit_card", 1, 0),
                                           acc("overdraft", 1, -5)])


if __name__ == "__main__":
    unittest.main()
