import unittest

from metrics.financial_metrics import calculate_overall_utilisation


def acc(acc_type, balance, limit, status="open"):
    return {"id": "A1", "type": acc_type, "balance": balance,
            "limit": limit, "status": status, "opened": "2020-01",
            "closed": None}


class TestOverallUtilisationCategoryPartition(unittest.TestCase):
    """Category partition tests for calculate_overall_utilisation (US-M2-02).

    Test frames come from utilisation.tsl in this folder.
    """

    # Equivalence partition: empty list
    def test_empty_list(self):
        self.assertEqual(calculate_overall_utilisation([]),
                         {"utilisation": None, "over_limit_accounts": 0})

    # Equivalence partition: mixed accounts (acceptance criterion 1)
    def test_mixed_accounts(self):
        accounts = [acc("credit_card", 500, 2000),
                    acc("credit_card", 1500, 3000),
                    acc("loan", 5000, 10000),
                    acc("credit_card", 900, 1000, "closed")]
        self.assertEqual(calculate_overall_utilisation(accounts),
                         {"utilisation": 40.0, "over_limit_accounts": 0})

    # Equivalence partition: one card over limit (acceptance criterion 2)
    def test_one_over_limit(self):
        accounts = [acc("credit_card", 2200, 2000),
                    acc("credit_card", 0, 3000)]
        self.assertEqual(calculate_overall_utilisation(accounts),
                         {"utilisation": 44.0, "over_limit_accounts": 1})

    # Equivalence partition: only a mortgage (acceptance criterion 3)
    def test_only_mortgage(self):
        result = calculate_overall_utilisation([acc("mortgage", 1000, 9000)])
        self.assertIsNone(result["utilisation"])

    # Equivalence partition: only closed revolving accounts
    def test_only_closed(self):
        result = calculate_overall_utilisation(
            [acc("credit_card", 100, 1000, "closed")])
        self.assertIsNone(result["utilisation"])

    # Equivalence partition: each revolving type counts
    def test_store_card(self):
        result = calculate_overall_utilisation([acc("store_card", 250, 1000)])
        self.assertEqual(result["utilisation"], 25.0)

    def test_overdraft(self):
        result = calculate_overall_utilisation([acc("overdraft", 100, 500)])
        self.assertEqual(result["utilisation"], 20.0)

    # Boundary value: limit 0 on the only card (acceptance criterion 4)
    def test_limit_zero_raises(self):
        with self.assertRaises(ValueError):
            calculate_overall_utilisation([acc("credit_card", 10, 0)])

    def test_limit_negative_raises(self):
        with self.assertRaises(ValueError):
            calculate_overall_utilisation([acc("credit_card", 10, -1)])

    # Boundary value: smallest positive limit is valid
    def test_limit_just_above_zero(self):
        result = calculate_overall_utilisation([acc("credit_card", 0, 0.01)])
        self.assertEqual(result["utilisation"], 0.0)

    # Equivalence partition: one invalid card among valid ones is skipped
    def test_invalid_card_skipped(self):
        accounts = [acc("credit_card", 10, 0), acc("credit_card", 300, 1000)]
        self.assertEqual(calculate_overall_utilisation(accounts)
                         ["utilisation"], 30.0)

    # Equivalence partition: balance in credit treated as 0
    def test_negative_balance(self):
        result = calculate_overall_utilisation([acc("credit_card", -50, 1000)])
        self.assertEqual(result["utilisation"], 0.0)

    # Boundary value: balance exactly at the limit is not over limit
    def test_balance_equals_limit(self):
        self.assertEqual(
            calculate_overall_utilisation([acc("credit_card", 1000, 1000)]),
            {"utilisation": 100.0, "over_limit_accounts": 0})

    # Boundary value: balance just above the limit
    def test_balance_just_above_limit(self):
        self.assertEqual(
            calculate_overall_utilisation([acc("credit_card", 1000.01, 1000)]),
            {"utilisation": 100.0, "over_limit_accounts": 1})

    # Boundary value: utilisation just below 100
    def test_just_below_100(self):
        result = calculate_overall_utilisation([acc("credit_card", 999, 1000)])
        self.assertEqual(result["utilisation"], 99.9)

    # Equivalence partition: above 100 is capped
    def test_capped_at_100(self):
        accounts = [acc("credit_card", 5000, 1000)]
        result = calculate_overall_utilisation(accounts)
        self.assertEqual(result["utilisation"], 100.0)


if __name__ == "__main__":
    unittest.main()
