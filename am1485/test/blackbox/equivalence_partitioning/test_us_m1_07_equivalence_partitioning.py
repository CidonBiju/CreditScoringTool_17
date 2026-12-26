import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import load_applicant_records, save_applicant_record, serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM107EquivalencePartitioning(unittest.TestCase):
    """US-M1-07: Equivalence partitioning tests for valid files and invalid paths."""

    def test_valid_multi_row_file_returns_rows_in_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            row1 = serialize_applicant(CreditApplicant(applicant_id="APP-1", name="Alice", age=25))
            row2 = serialize_applicant(CreditApplicant(applicant_id="APP-2", name="Bob", age=30))
            save_applicant_record(row1, str(path))
            save_applicant_record(row2, str(path))

            self.assertEqual(load_applicant_records(str(path)), [row1, row2])

    def test_invalid_path_types_return_empty_list(self) -> None:
        self.assertEqual(load_applicant_records(""), [])
        self.assertEqual(load_applicant_records("   "), [])
        self.assertEqual(load_applicant_records(None), [])  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()