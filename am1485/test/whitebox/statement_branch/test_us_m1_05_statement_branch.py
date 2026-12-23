import json
import unittest

from ingestion.applicant_storage import serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM105StatementBranch(unittest.TestCase):
    """US-M1-05: Statement and branch coverage tests for serialize_applicant."""

    def test_fallback_credit_accounts_attribute_and_non_dict_entries(self) -> None:
        app = CreditApplicant(applicant_id="APP-3001", name="Cara", age=28)
        if hasattr(app, "accounts"):
            delattr(app, "accounts")
        app.credit_accounts = [
            "skip-me",
            {"name": "  Amex ", "credit_limit": "4000", "current_balance": "100", "opened": "2019-01-01", "closed": "2022-01-01"},
        ]
        parsed = json.loads(serialize_applicant(app))
        self.assertEqual(len(parsed["accounts"]), 1)
        self.assertEqual(parsed["accounts"][0]["name"], "Amex")
        self.assertEqual(parsed["accounts"][0]["closed"], "2022-01-01")


if __name__ == "__main__":
    unittest.main()