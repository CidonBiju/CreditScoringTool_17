import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ingestion.applicant_storage import load_applicant_records


class TestUSM107ConditionTesting(unittest.TestCase):
    """US-M1-07: Condition tests for unreadable file permission check."""

    def test_unreadable_file_returns_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            path.write_text('{"id":"1"}\n', encoding="utf-8")
            with patch("os.access", return_value=False):
                self.assertEqual(load_applicant_records(str(path)), [])


if __name__ == "__main__":
    unittest.main()