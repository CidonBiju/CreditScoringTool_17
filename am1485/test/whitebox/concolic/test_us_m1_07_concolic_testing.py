from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import load_applicant_records


class TestUSM107ConcolicTesting(unittest.TestCase):
    """Concolic seed-and-flip cases for load_applicant_records."""

    def test_missing_file_flip_to_populated_rows(self) -> None:
        """Seed non-existent path ([]) -> flip to file with blank & valid lines."""
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "applicants.txt"
            self.assertEqual(load_applicant_records(target), [])

            target.write_text('\n{"applicant_id":"APP-1001"}\r\n   \n', encoding="utf-8")
            rows = load_applicant_records(target)
            self.assertEqual(rows, ['{"applicant_id":"APP-1001"}'])

    def test_directory_target_returns_empty(self) -> None:
        """Seed directory path -> returns [] without raising."""
        with tempfile.TemporaryDirectory() as tmpdir:
            self.assertEqual(load_applicant_records(tmpdir), [])


if __name__ == "__main__":
    unittest.main()