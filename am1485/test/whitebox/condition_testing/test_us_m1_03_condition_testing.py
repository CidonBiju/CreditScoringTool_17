import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103ConditionTesting(unittest.TestCase):
    """US-M1-03: Condition tests for non-finite floats (nan/inf) and non-string input returns."""

    def test_rejects_nan_and_inf_strings_and_non_string_inputs(self) -> None:
        # math.isfinite(amount) catches 'nan' and 'inf'; isinstance guards handle None
        inputs = [
            "nan", "inf", "-inf", None, "1800",  # monthly_income
            "",                                   # income_type -> salaried
            "700",                                # housing_payment
            "0",                                  # loan_payments
            "900",                                # monthly_expenses
            "0",                                  # total_debt
            "3000",                               # credit_limit
            "200", None,                          # current_balance (None retries, then 200)
            "50",                                 # card_min_payment
            "done", "done",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(data["monthly_income"], 1800.0)
        self.assertEqual(data["accounts"], [])


if __name__ == "__main__":
    unittest.main()