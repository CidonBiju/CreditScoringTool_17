import unittest

from ingestion.applicant_input import validate_financial_data


class TestUSM104EquivalencePartitioning(unittest.TestCase):
    """US-M1-04: Equivalence partitioning tests for valid and invalid financial dicts."""

    def test_valid_payload_with_open_and_closed_accounts_passes(self) -> None:
        data = {
            "monthly_income": 3500.0,
            "monthly_expenses": 1400.0,
            "total_debt": 2000.0,
            "credit_limit": 8000.0,
            "current_balance": 1000.0,
            "accounts": [
                {
                    "name": "Visa Card",
                    "credit_limit": 5000.0,
                    "current_balance": 1000.0,
                    "opened": "2020-11-01",
                    "closed": None,
                },
                {
                    "name": "Store Card",
                    "credit_limit": 3000.0,
                    "current_balance": 0.0,
                    "opened": "2018-01-15",
                    "closed": "2021-06-30",
                },
            ],
        }
        self.assertEqual(validate_financial_data(data), [])

    def test_missing_fields_and_unparseable_values_fail(self) -> None:
        errors = validate_financial_data({"monthly_income": "not-a-number"})
        self.assertGreaterEqual(len(errors), 5)

    def test_invalid_account_dates_and_order_fail(self) -> None:
        data = {
            "monthly_income": 2500.0,
            "monthly_expenses": 1000.0,
            "total_debt": 500.0,
            "credit_limit": 3000.0,
            "current_balance": 200.0,
            "accounts": [
                {
                    "name": "Bad Dates",
                    "credit_limit": 3000.0,
                    "current_balance": 200.0,
                    "opened": "2022-10-01",
                    "closed": "2021-10-01",
                }
            ],
        }
        errors = validate_financial_data(data)
        self.assertTrue(any("earlier than 'opened'" in e for e in errors))


if __name__ == "__main__":
    unittest.main()