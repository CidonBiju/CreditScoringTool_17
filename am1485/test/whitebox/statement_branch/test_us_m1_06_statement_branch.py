import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import save_applicant_record


class TestUSM106StatementBranch(unittest.TestCase):
    """US-M1-06: Statement and branch tests for target path edge cases."""

    def test_directory_target_and_os_error_recovery_return_false(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dir_path = Path(tmp)
            # Passing an existing directory as target file should fail safely
            self.assertFalse(save_applicant_record('{"id":"APP-1"}', str(dir_path)))

            bad_file = dir_path / "applicants.txt"
            with unittest.mock.patch.object(Path, "open", side_effect=OSError("disk full")):
                self.assertFalse(save_applicant_record('{"id":"APP-1"}', str(bad_file)))


if __name__ == "__main__":
    unittest.main()