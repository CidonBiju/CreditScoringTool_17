import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import save_applicant_record, serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM106BoundaryValue(unittest.TestCase):
    """US-M1-06: Boundary value tests for save_applicant_record."""

    def test_empty_and_whitespace_records_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            self.assertFalse(save_applicant_record("", str(path)))
            self.assertFalse(save_applicant_record("   \t  ", str(path)))
            self.assertFalse(path.exists())

    def test_single_valid_row_creates_file_and_appends_second_row(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            row1 = serialize_applicant(CreditApplicant(applicant_id="APP-1", name="Alice", age=25))
            row2 = serialize_applicant(CreditApplicant(applicant_id="APP-2", name="Bob", age=35))

            self.assertTrue(save_applicant_record(row1, str(path)))
            self.assertTrue(save_applicant_record(row2, str(path)))

            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 2)


if __name__ == "__main__":
    unittest.main()