import unittest

from ingestion.applicant_input import validate_financial_data


class TestUSM104SymbolicExecution(unittest.TestCase):
    """US-M1-04: Symbolic path tests for numeric range and closed >= opened constraints."""

    def test_numeric_and_date_ordering_constraints(self) -> None:
        # Path: valid finite amounts in [0, max] and closed_parsed >= opened_parsed
        valid = {
            "monthly_income": 4000.0,
            "monthly_expenses": 1500.0,
            "total_debt": 1000.0,
            "credit_limit": 6000.0,
            "current_balance": 500.0,
            "accounts": [
                {
                    "name": "Main",
                    "credit_limit": 6000.0,
                    "current_balance": 500.0,
                    "opened": "2020-11-01",
                    "closed": "2021-11-01",
                }
            ],
        }
        self.assertEqual(validate_financial_data(valid), [])


if __name__ == "__main__":
    unittest.main()