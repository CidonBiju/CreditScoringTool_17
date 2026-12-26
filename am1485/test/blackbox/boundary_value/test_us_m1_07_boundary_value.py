import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import load_applicant_records, save_applicant_record, serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM107BoundaryValue(unittest.TestCase):
    """US-M1-07: Boundary value tests for load_applicant_records."""

    def test_missing_and_empty_files_return_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.txt"
            self.assertEqual(load_applicant_records(str(missing)), [])

            empty = Path(tmp) / "empty.txt"
            empty.write_text("", encoding="utf-8")
            self.assertEqual(load_applicant_records(str(empty)), [])

    def test_single_row_and_blank_lines_filtered(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            row = serialize_applicant(CreditApplicant(applicant_id="APP-1", name="Alice", age=25))
            self.assertTrue(save_applicant_record(row, str(path)))
            path.write_text(f"\n{row}\n   \n", encoding="utf-8")

            loaded = load_applicant_records(str(path))
            self.assertEqual(loaded, [row])


if __name__ == "__main__":
    unittest.main()