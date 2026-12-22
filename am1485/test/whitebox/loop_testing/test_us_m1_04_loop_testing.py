import unittest

from ingestion.applicant_input import validate_financial_data


class TestUSM104LoopTesting(unittest.TestCase):
    """US-M1-04: Loop tests across 0, 1, and multiple account entries."""

    def test_zero_one_and_multiple_accounts(self) -> None:
        base = {
            "monthly_income": 3000.0,
            "monthly_expenses": 1000.0,
            "total_debt": 500.0,
            "credit_limit": 5000.0,
            "current_balance": 500.0,
        }
        self.assertEqual(validate_financial_data({**base, "accounts": []}), [])

        acc = {
            "name": "Card 1",
            "credit_limit": 2000.0,
            "current_balance": 100.0,
            "opened": "2020-01-01",
            "closed": None,
        }
        self.assertEqual(validate_financial_data({**base, "accounts": [acc]}), [])
        self.assertEqual(
            validate_financial_data(
                {**base, "accounts": [acc, {**acc, "name": "Card 2", "closed": "2022-01-01"}]}
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()