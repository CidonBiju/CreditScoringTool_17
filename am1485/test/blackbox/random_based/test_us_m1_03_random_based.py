import random
import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103RandomBased(unittest.TestCase):
    """US-M1-03: Seeded random-based tests for financial prompt conversion."""

    def test_seeded_random_valid_financial_sets_converted_accurately(self) -> None:
        # Fixed seed ensures repeatable random financial inputs across runs
        rng = random.Random(103)
        for _ in range(8):
            vals = [round(rng.uniform(0.0, 25000.0), 2) for _ in range(8)]
            inputs = [
                str(vals[0]),  # monthly_income
                "",            # income_type -> salaried
                str(vals[1]),  # housing_payment
                str(vals[2]),  # loan_payments
                str(vals[3]),  # monthly_expenses
                str(vals[4]),  # total_debt
                str(vals[5]),  # credit_limit
                str(vals[6]),  # current_balance
                str(vals[7]),  # card_min_payment
                "done", "done",
            ]
            with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
                data = input_financial_data()

            self.assertEqual(data["monthly_income"], vals[0])
            self.assertEqual(data["housing_payment"], vals[1])
            self.assertEqual(data["loan_payments"], vals[2])
            self.assertEqual(data["monthly_expenses"], vals[3])
            self.assertEqual(data["total_debt"], vals[4])
            self.assertEqual(data["credit_limit"], vals[5])
            self.assertEqual(data["current_balance"], vals[6])
            self.assertEqual(data["card_min_payment"], vals[7])


if __name__ == "__main__":
    unittest.main()