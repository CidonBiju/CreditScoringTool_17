import unittest

from ingestion.applicant_input import validate_financial_data


class TestUSM104ConditionTesting(unittest.TestCase):
    """US-M1-04: Condition tests for booleans, non-finite floats, and malformed ISO dates."""

    def test_boolean_and_non_finite_conditions_rejected(self) -> None:
        data = {
            "monthly_income": True,
            "monthly_expenses": float("inf"),
            "total_debt": float("nan"),
            "credit_limit": 1000.0,
            "current_balance": 200.0,
            "accounts": [
                {
                    "name": "Card",
                    "credit_limit": False,
                    "current_balance": "abc",
                    "opened": "2020-13-01",
                    "closed": "01-11-2021",
                }
            ],
        }
        errors = validate_financial_data(data)
        self.assertTrue(any("'monthly_income' must be a number." in e for e in errors))
        self.assertTrue(any("'monthly_expenses' must be a finite number." in e for e in errors))
        self.assertTrue(any("'total_debt' must be a finite number." in e for e in errors))
        self.assertTrue(any("'opened' must be a valid YYYY-MM-DD date." in e for e in errors))
        self.assertTrue(any("'closed' must be YYYY-MM-DD or None." in e for e in errors))


if __name__ == "__main__":
    unittest.main()