import json
import unittest

from ingestion.applicant_storage import serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM105LoopTesting(unittest.TestCase):
    """US-M1-05: Loop tests across 0, 1, and multiple accounts."""

    def test_zero_one_and_multiple_accounts_serialization(self) -> None:
        app = CreditApplicant(applicant_id="APP-5001", name="Eve", age=29)
        app.accounts = []
        self.assertEqual(json.loads(serialize_applicant(app))["accounts"], [])

        app.accounts = [{"name": "A", "credit_limit": 1000, "current_balance": 0, "opened": "2020-01-01", "closed": None}]
        self.assertEqual(len(json.loads(serialize_applicant(app))["accounts"]), 1)

        app.accounts.append({"name": "B", "credit_limit": 2000, "current_balance": 50, "opened": "2021-01-01", "closed": None})
        self.assertEqual(len(json.loads(serialize_applicant(app))["accounts"]), 2)


if __name__ == "__main__":
    unittest.main()