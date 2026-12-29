from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import save_applicant_record


class TestUSM106ConcolicTesting(unittest.TestCase):
    """Concolic seed-and-flip cases for save_applicant_record."""

    def test_newline_record_flip_to_single_line_save(self) -> None:
        """Seed record containing '\\n' (False) -> flip to single JSON line (True)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "nested" / "applicants.txt"
            self.assertFalse(save_applicant_record('{"id":"APP-1"}\n{"id":"APP-2"}', target))
            self.assertTrue(save_applicant_record('{"applicant_id":"APP-1001"}', target))
            self.assertEqual(target.read_text(encoding="utf-8"), '{"applicant_id":"APP-1001"}\n')

    def test_directory_target_flip_to_file_path(self) -> None:
        """Seed existing directory path (False) -> flip to file inside it (True)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            dir_path = Path(tmpdir)
            self.assertFalse(save_applicant_record('{"applicant_id":"APP-1001"}', dir_path))
            self.assertTrue(save_applicant_record('{"applicant_id":"APP-1001"}', dir_path / "out.txt"))


if __name__ == "__main__":
    unittest.main()