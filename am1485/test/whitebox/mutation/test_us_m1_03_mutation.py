import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103Mutation(unittest.TestCase):
    """US-M1-03: Mutation-focused tests targeting < 0 boundary, rounding, and dictionary keys."""

    def test_kills_negative_boundary_and_dictionary_key_mutants(self) -> None:
        # Flipping amount < 0 to amount <= 0 would reject valid 0.0 inputs
        inputs = [
            "0.0", "", "0.0", "0.0", "100.0", "200.0", "500.0", "50.0", "10.0", "done", "done"
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(
            set(data.keys()),
            {
                "monthly_income",
                "income_type",
                "housing_payment",
                "loan_payments",
                "monthly_expenses",
                "total_debt",
                "credit_limit",
                "current_balance",
                "card_balance",
                "card_min_payment",
                "accounts",
                "payment_records",
                "public_records",
                "searches",
            },
        )
        self.assertEqual(data["monthly_income"], 0.0)
        self.assertEqual(data["current_balance"], 50.0)


if __name__ == "__main__":
    unittest.main()