import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import save_applicant_record, serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM106EquivalencePartitioning(unittest.TestCase):
    """US-M1-06: Equivalence partitioning tests for valid and invalid inputs."""

    def test_valid_serialized_record_persists_to_nested_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            nested_file = Path(tmp) / "nested" / "dir" / "applicants.txt"
            applicant = CreditApplicant(applicant_id="APP-101", name="Cara", age=31)
            applicant.accounts = [
                {
                    "name": "Visa",
                    "credit_limit": 4000.0,
                    "current_balance": 500.0,
                    "opened": "2020-11-01",
                    "closed": None,
                }
            ]
            row = serialize_applicant(applicant)
            self.assertTrue(save_applicant_record(row, str(nested_file)))
            self.assertIn("2020-11-01", nested_file.read_text(encoding="utf-8"))

    def test_invalid_types_and_multiline_records_return_false(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            self.assertFalse(save_applicant_record(None, str(path)))  # type: ignore[arg-type]
            self.assertFalse(save_applicant_record('{"a":1}\n{"b":2}', str(path)))
            self.assertFalse(save_applicant_record('{"a":1}', ""))


if __name__ == "__main__":
    unittest.main()