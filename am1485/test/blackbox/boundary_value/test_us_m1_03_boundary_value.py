import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103BoundaryValue(unittest.TestCase):
    """US-M1-03: Boundary value tests for zero amounts, decimal rounding, and retry limits."""

    def test_zero_financial_values_boundary_accepted(self) -> None:
        # Exact boundary 0.0 should be accepted across all financial prompts
        inputs = [
            "0",        # monthly_income
            "",         # income_type -> salaried
            "0",        # housing_payment
            "0",        # loan_payments
            "0.0",      # monthly_expenses
            "0.00",     # total_debt
            "0",        # credit_limit
            "0",        # current_balance
            "0",        # card_min_payment
            "done", "done",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(data["monthly_income"], 0.0)
        self.assertEqual(data["income_type"], "salaried")
        self.assertEqual(data["housing_payment"], 0.0)
        self.assertEqual(data["loan_payments"], 0.0)
        self.assertEqual(data["monthly_expenses"], 0.0)
        self.assertEqual(data["total_debt"], 0.0)
        self.assertEqual(data["credit_limit"], 0.0)
        self.assertEqual(data["current_balance"], 0.0)
        self.assertEqual(data["card_balance"], 0.0)
        self.assertEqual(data["card_min_payment"], 0.0)
        self.assertEqual(data["accounts"], [])

    def test_just_below_zero_rejected_and_exact_fifth_attempt_succeeds(self) -> None:
        # -0.01 fails; 4 invalid entries followed by valid 5th attempt succeeds
        inputs = [
            "-0.01", "-1", "abc", "", "2500.555",  # monthly_income (5th attempt)
            "salaried",                          # income_type
            "900",                               # housing_payment
            "150",                               # loan_payments
            "1000",                              # monthly_expenses
            "0",                                 # total_debt
            "5000",                              # credit_limit
            "250",                               # current_balance
            "25",                                # card_min_payment
            "done", "done",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(data["monthly_income"], 2500.55)

    def test_five_invalid_attempts_raises_value_error(self) -> None:
        # Exhausting max_attempts=5 on a prompt raises ValueError
        inputs = ["bad"] * 5
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            with self.assertRaises(ValueError):
                input_financial_data()


if __name__ == "__main__":
    unittest.main()