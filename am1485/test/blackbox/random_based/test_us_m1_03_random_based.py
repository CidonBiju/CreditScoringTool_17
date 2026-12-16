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
            vals = [round(rng.uniform(0.0, 25000.0), 2) for _ in range(5)]
            inputs = [str(v) for v in vals] + ["done"]
            with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
                data = input_financial_data()

            self.assertEqual(data["monthly_income"], vals[0])
            self.assertEqual(data["monthly_expenses"], vals[1])
            self.assertEqual(data["total_debt"], vals[2])
            self.assertEqual(data["credit_limit"], vals[3])
            self.assertEqual(data["current_balance"], vals[4])


if __name__ == "__main__":
    unittest.main()