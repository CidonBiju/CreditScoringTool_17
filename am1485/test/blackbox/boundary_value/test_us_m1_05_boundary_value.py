import json
import unittest

from ingestion.applicant_storage import serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM105BoundaryValue(unittest.TestCase):
    """US-M1-05: Boundary value tests for serialize_applicant."""

    def test_empty_accounts_and_zero_amounts_serialize_cleanly(self) -> None:
        applicant = CreditApplicant(applicant_id="app-1", name="Al", age=18)
        row = serialize_applicant(applicant)
        self.assertNotIn("\n", row)
        parsed = json.loads(row)
        self.assertEqual(parsed["applicant_id"], "APP-1")
        self.assertEqual(parsed["accounts"], [])

    def test_blank_applicant_id_raises_value_error(self) -> None:
        applicant = CreditApplicant(applicant_id="   ", name="Alice", age=30)
        with self.assertRaises(ValueError):
            serialize_applicant(applicant)


if __name__ == "__main__":
    unittest.main()