import unittest

from ingestion.applicant_storage import (
    parse_applicant_records,
    serialize_applicant,
)
from ingestion.credit_applicant import CreditApplicant


class TestUSM108EquivalencePartitioning(unittest.TestCase):
    """US-M1-08: Equivalence partitioning tests for valid and malformed rows."""

    def test_valid_row_preserves_financials_and_hrm22_account_dates(self) -> None:
        app = CreditApplicant(applicant_id="APP-200", name="Bob", age=34)
        app.monthly_income = 4000.0
        app.accounts = [
            {
                "name": "Visa",
                "credit_limit": 5000.0,
                "current_balance": 1200.0,
                "opened": "2020-11-01",
                "closed": None,
            }
        ]
        row = serialize_applicant(app)

        parsed, skipped = parse_applicant_records([row, "not-json"])
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0].monthly_income, 4000.0)
        self.assertEqual(parsed[0].accounts[0]["opened"], "2020-11-01")
        self.assertIsNone(parsed[0].accounts[0]["closed"])
        self.assertEqual(len(skipped), 1)


if __name__ == "__main__":
    unittest.main()