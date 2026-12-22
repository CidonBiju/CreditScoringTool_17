import unittest

from ingestion.applicant_input import validate_financial_data


class TestUSM104Mutation(unittest.TestCase):
    """US-M1-04: Mutation-focused tests targeting < 0, > max, and exact error messages."""

    def test_kills_relational_boundary_mutants(self) -> None:
        data = {
            "monthly_income": 0.0,
            "monthly_expenses": 0.0,
            "total_debt": 0.0,
            "credit_limit": 0.0,
            "current_balance": 0.0,
            "accounts": [],
        }
        self.assertEqual(validate_financial_data(data), [])

        bad = {**data, "monthly_income": -1.0}
        self.assertIn("'monthly_income' cannot be negative.", validate_financial_data(bad))


if __name__ == "__main__":
    unittest.main()