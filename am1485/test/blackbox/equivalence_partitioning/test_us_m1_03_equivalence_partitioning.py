import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103EquivalencePartitioning(unittest.TestCase):
    """US-M1-03: Equivalence partitioning tests for valid financial inputs, retries, and accounts."""

    def test_valid_financial_partition_without_extra_accounts(self) -> None:
        # Standard positive numeric inputs with immediate 'done'
        inputs = ["3200.50", "1450.25", "4000", "10000", "1200.75", "DONE"]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(
            data,
            {
                "monthly_income": 3200.5,
                "monthly_expenses": 1450.25,
                "total_debt": 4000.0,
                "credit_limit": 10000.0,
                "current_balance": 1200.75,
                "accounts": [],
            },
        )

    def test_non_numeric_and_negative_partitions_reprompt_and_collect_accounts(self) -> None:
        inputs = [
            "three thousand",
            "-500",
            "3000",
            "1200",
            "2000",
            "8000",
            "1500",
            "Visa Card",
            "5000",
            "1500",
            "2020-11-01",
            "none",
            "done",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(data["monthly_income"], 3000.0)
        self.assertEqual(len(data["accounts"]), 1)
        self.assertEqual(
            data["accounts"][0],
            {
                "name": "Visa Card",
                "credit_limit": 5000.0,
                "current_balance": 1500.0,
                "opened": "2020-11-01",
                "closed": None,
            },
        )


if __name__ == "__main__":
    unittest.main()