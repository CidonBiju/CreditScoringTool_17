import json
import unittest

from ingestion.applicant_storage import serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM105EquivalencePartitioning(unittest.TestCase):
    """US-M1-05: Equivalence partitioning tests for valid and invalid inputs."""

    def test_valid_applicant_preserves_account_dates_and_escapes_delimiters(self) -> None:
        applicant = CreditApplicant(applicant_id="app-2001", name='Bob, "Jr"\nSmith', age=40)
        applicant.accounts = [
            {
                "name": "Visa|Card",
                "credit_limit": 5000.0,
                "current_balance": 1200.555,
                "opened": "2020-11-01",
                "closed": None,
            }
        ]
        row = serialize_applicant(applicant)
        self.assertNotIn("\n", row)

        parsed = json.loads(row)
        self.assertEqual(parsed["applicant_id"], "APP-2001")
        self.assertEqual(parsed["accounts"][0]["opened"], "2020-11-01")
        self.assertIsNone(parsed["accounts"][0]["closed"])
        self.assertEqual(parsed["accounts"][0]["current_balance"], 1200.56)

    def test_non_applicant_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            serialize_applicant({"applicant_id": "APP-1"})  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()