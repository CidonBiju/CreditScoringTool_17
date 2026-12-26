import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import load_applicant_records


class TestUSM107Mutation(unittest.TestCase):
    """US-M1-07: Mutation tests for newline stripping and empty-file mutants."""

    def test_kills_rstrip_and_empty_return_mutants(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            path.write_text('{"id":"1"}\n', encoding="utf-8")
            rows = load_applicant_records(str(path))
            self.assertEqual(rows, ['{"id":"1"}'])
            self.assertFalse(rows[0].endswith("\n"))


if __name__ == "__main__":
    unittest.main()