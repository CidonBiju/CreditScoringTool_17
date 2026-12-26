import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ingestion.applicant_storage import load_applicant_records


class TestUSM107StatementBranch(unittest.TestCase):
    """US-M1-07: Statement and branch coverage tests for load_applicant_records."""

    def test_directory_target_and_os_error_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(load_applicant_records(tmp), [])

            file_path = Path(tmp) / "applicants.txt"
            file_path.write_text('{"id":"1"}\n', encoding="utf-8")
            with patch.object(Path, "open", side_effect=OSError("read failed")):
                self.assertEqual(load_applicant_records(str(file_path)), [])


if __name__ == "__main__":
    unittest.main()