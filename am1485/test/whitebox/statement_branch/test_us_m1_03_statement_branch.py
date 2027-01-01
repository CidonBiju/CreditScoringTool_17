import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103StatementBranch(unittest.TestCase):
    """US-M1-03: Statement and branch coverage tests for input_financial_data."""

    def test_exercises_blank_account_branch_conversion_error_and_account_addition(self) -> None:
        inputs = [
            "abc", "-10", "2500",  # monthly_income
            "",                     # income_type -> salaried
            "850",                  # housing_payment
            "150",                  # loan_payments
            "1100",                 # monthly_expenses
            "500",                  # total_debt
            "4000",                 # credit_limit
            "300",                  # current_balance
            "30",                   # card_min_payment
            "   ",                  # blank account name -> retry
            "  Main   Card ",       # account name
            "",                     # account type -> credit_card
            "4000",                 # limit
            "300",                  # balance
            "bad-date", "2021-02-30", "2021-02-15",  # opened
            "2020-01-01", "2022-05-01",              # closed
            "",                     # status -> closed (inferred)
            "done", "done",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(data["accounts"][0]["name"], "Main Card")
        self.assertEqual(data["accounts"][0]["opened"], "2021-02-15")
        self.assertEqual(data["accounts"][0]["closed"], "2022-05-01")
        self.assertEqual(data["accounts"][0]["status"], "closed")


if __name__ == "__main__":
    unittest.main()