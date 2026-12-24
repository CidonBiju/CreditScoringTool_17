import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import save_applicant_record


class TestUSM106Mutation(unittest.TestCase):
    """US-M1-06: Mutation tests targeting newline guards and return booleans."""

    def test_kills_newline_guard_and_append_mode_mutants(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            self.assertTrue(save_applicant_record('{"id":"1"}', str(path)))
            self.assertTrue(save_applicant_record('{"id":"2"}', str(path)))
            self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), 2)
            self.assertFalse(save_applicant_record('{"id":"1"}\n{"id":"2"}', str(path)))


if __name__ == "__main__":
    unittest.main()