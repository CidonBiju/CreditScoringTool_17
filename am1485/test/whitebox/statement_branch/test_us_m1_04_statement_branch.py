import unittest

from ingestion.applicant_input import validate_financial_data


class TestUSM104StatementBranch(unittest.TestCase):
    """US-M1-04: Statement and branch coverage tests for validate_financial_data."""

    def test_non_dict_input_and_non_list_accounts_branches(self) -> None:
        self.assertEqual(
            validate_financial_data(["not", "a", "dict"]),  # type: ignore[arg-type]
            ["Financial data must be a dictionary."],
        )

        bad_accounts = {
            "monthly_income": 2000.0,
            "monthly_expenses": 900.0,
            "total_debt": 0.0,
            "credit_limit": 2000.0,
            "current_balance": 100.0,
            "accounts": "not-a-list",
        }
        self.assertIn("'accounts' must be a list.", validate_financial_data(bad_accounts))

    def test_invalid_account_entry_and_missing_account_keys(self) -> None:
        data = {
            "monthly_income": 2000.0,
            "monthly_expenses": 900.0,
            "total_debt": 0.0,
            "credit_limit": 2000.0,
            "current_balance": 100.0,
            "accounts": ["bad-entry", {"name": ""}],
        }
        errors = validate_financial_data(data)
        self.assertTrue(any("must be a dictionary" in e for e in errors))
        self.assertTrue(any("non-empty name" in e for e in errors))


if __name__ == "__main__":
    unittest.main()