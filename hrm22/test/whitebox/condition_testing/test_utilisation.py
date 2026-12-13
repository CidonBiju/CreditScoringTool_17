import unittest

from metrics.financial_metrics import calculate_overall_utilisation


def acc(acc_type, balance, limit, status="open"):
    return {"id": "A1", "type": acc_type, "balance": balance,
            "limit": limit, "status": status}


class TestOverallUtilisationConditions(unittest.TestCase):
    """Condition tests for calculate_overall_utilisation (US-M2-02)."""

    # Condition not accounts: True
    def test_no_accounts_true(self):
        self.assertIsNone(calculate_overall_utilisation([])["utilisation"])

    # Condition not accounts: False
    def test_no_accounts_false(self):
        result = calculate_overall_utilisation([acc("credit_card", 1, 10)])
        self.assertEqual(result["utilisation"], 10.0)

    # Condition status == "closed": True
    def test_closed_true(self):
        result = calculate_overall_utilisation(
            [acc("credit_card", 1, 10, "closed")])
        self.assertIsNone(result["utilisation"])

    # Condition status == "closed": False
    def test_closed_false(self):
        result = calculate_overall_utilisation([acc("credit_card", 5, 10)])
        self.assertEqual(result["utilisation"], 50.0)

    # Condition type not in REVOLVING_TYPES: True
    def test_not_revolving_true(self):
        result = calculate_overall_utilisation([acc("loan", 5, 10)])
        self.assertIsNone(result["utilisation"])

    # Condition type not in REVOLVING_TYPES: False
    def test_not_revolving_false(self):
        result = calculate_overall_utilisation([acc("overdraft", 5, 10)])
        self.assertEqual(result["utilisation"], 50.0)

    # Condition limit <= 0: True
    def test_limit_invalid_true(self):
        with self.assertRaises(ValueError):
            calculate_overall_utilisation([acc("credit_card", 5, 0)])

    # Condition limit <= 0: False
    def test_limit_invalid_false(self):
        result = calculate_overall_utilisation([acc("credit_card", 0, 1)])
        self.assertEqual(result["utilisation"], 0.0)

    # Condition balance < 0: True
    def test_negative_balance_true(self):
        result = calculate_overall_utilisation([acc("credit_card", -5, 10)])
        self.assertEqual(result["utilisation"], 0.0)

    # Condition balance < 0: False
    def test_negative_balance_false(self):
        result = calculate_overall_utilisation([acc("credit_card", 0, 10)])
        self.assertEqual(result["utilisation"], 0.0)

    # Condition balance > limit: True
    def test_over_limit_true(self):
        result = calculate_overall_utilisation([acc("credit_card", 11, 10)])
        self.assertEqual(result["over_limit_accounts"], 1)

    # Condition balance > limit: False
    def test_over_limit_false(self):
        result = calculate_overall_utilisation([acc("credit_card", 10, 10)])
        self.assertEqual(result["over_limit_accounts"], 0)

    # Compound revolving > 0 and invalid == revolving: (T, T)
    def test_all_invalid_tt(self):
        with self.assertRaises(ValueError):
            calculate_overall_utilisation([acc("credit_card", 5, -1)])

    # Compound revolving > 0 and invalid == revolving: (T, F)
    def test_all_invalid_tf(self):
        accounts = [acc("credit_card", 5, 0), acc("credit_card", 5, 10)]
        self.assertEqual(calculate_overall_utilisation(accounts)
                         ["utilisation"], 50.0)

    # Compound revolving > 0 and invalid == revolving: (F, T)
    def test_all_invalid_ft(self):
        result = calculate_overall_utilisation([acc("mortgage", 5, 10)])
        self.assertIsNone(result["utilisation"])

    # Condition total_limit == 0: True
    def test_total_limit_zero_true(self):
        result = calculate_overall_utilisation([acc("loan", 5, 10)])
        self.assertEqual(result, {"utilisation": None,
                                  "over_limit_accounts": 0})

    # Condition total_limit == 0: False
    def test_total_limit_zero_false(self):
        result = calculate_overall_utilisation([acc("store_card", 3, 10)])
        self.assertEqual(result["utilisation"], 30.0)

    # Condition utilisation > 100: True
    def test_cap_true(self):
        result = calculate_overall_utilisation([acc("credit_card", 30, 10)])
        self.assertEqual(result["utilisation"], 100.0)

    # Condition utilisation > 100: False
    def test_cap_false(self):
        result = calculate_overall_utilisation([acc("credit_card", 10, 10)])
        self.assertEqual(result["utilisation"], 100.0)


if __name__ == "__main__":
    unittest.main()
