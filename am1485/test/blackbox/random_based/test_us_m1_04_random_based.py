import random
import unittest

from ingestion.applicant_input import validate_financial_data


class TestUSM104RandomBased(unittest.TestCase):
    """US-M1-04: Seeded random-based tests for financial data validation."""

    def test_seeded_random_valid_payloads_pass(self) -> None:
        rng = random.Random(104)
        for _ in range(10):
            data = {
                "monthly_income": round(rng.uniform(0, 50000), 2),
                "monthly_expenses": round(rng.uniform(0, 50000), 2),
                "total_debt": round(rng.uniform(0, 100000), 2),
                "credit_limit": round(rng.uniform(0, 100000), 2),
                "current_balance": round(rng.uniform(0, 50000), 2),
                "accounts": [],
            }
            self.assertEqual(validate_financial_data(data), [])


if __name__ == "__main__":
    unittest.main()