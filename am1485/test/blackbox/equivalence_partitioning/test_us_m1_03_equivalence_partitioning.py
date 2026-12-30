import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103EquivalencePartitioning(unittest.TestCase):
    """US-M1-03: Equivalence partitioning tests for valid financial inputs, retries, and accounts."""

    def test_valid_financial_partition_without_extra_accounts(self) -> None:
        # Standard positive numeric inputs with immediate 'DONE'
        inputs = [
            "3200.50",      # monthly_income
            "contract",     # income_type
            "850",          # housing_payment
            "120",          # loan_payments
            "1450.25",      # monthly_expenses
            "4000",         # total_debt
            "10000",        # credit_limit
            "1200.75",      # current_balance
            "60",           # card_min_payment
            "DONE", "done",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(
            data,
            {
                "monthly_income": 3200.5,
                "income_type": "contract",
                "housing_payment": 850.0,
                "loan_payments": 120.0,
                "monthly_expenses": 1450.25,
                "total_debt": 4000.0,
                "payment_records": [],
                "public_records": [],
                "searches": [],
                "credit_limit": 10000.0,
                "current_balance": 1200.75,
                "card_balance": 1200.75,
                "card_min_payment": 60.0,
                "accounts": [],
            },
        )

    def test_non_numeric_and_negative_partitions_reprompt_and_collect_accounts(self) -> None:
        inputs = [
            "three thousand",
            "-500",
            "3000",         # monthly_income
            "",             # income_type -> salaried
            "900",          # housing_payment
            "200",          # loan_payments
            "1200",         # monthly_expenses
            "2000",         # total_debt
            "8000",         # credit_limit
            "1500",         # current_balance
            "75",           # card_min_payment
            "Visa Card",    # account name
            "",             # account type -> credit_card
            "5000",         # limit
            "1500",         # balance
            "2020-11-01",   # opened
            "none",         # closed
            "",             # status -> open
            "done", "done",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(data["monthly_income"], 3000.0)
        self.assertEqual(len(data["accounts"]), 1)
        self.assertEqual(
            data["accounts"][0],
            {
                "id": "ACC-1",
                "name": "Visa Card",
                "type": "credit_card",
                "balance": 1500.0,
                "limit": 5000.0,
                "credit_limit": 5000.0,
                "current_balance": 1500.0,
                "status": "open",
                "opened": "2020-11-01",
                "closed": None,
            },
        )


if __name__ == "__main__":
    unittest.main()