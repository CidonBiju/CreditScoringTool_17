import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import save_applicant_record


class TestUSM106SymbolicExecution(unittest.TestCase):
    """US-M1-06: Symbolic path test for strip/flush/fsync execution."""

    def test_path_trims_outer_whitespace_and_flushes_record(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            ok = save_applicant_record('  {"applicant_id":"APP-777"}  ', str(path))
            self.assertTrue(ok)
            self.assertEqual(path.read_text(encoding="utf-8"), '{"applicant_id":"APP-777"}\n')


if __name__ == "__main__":
    unittest.main()