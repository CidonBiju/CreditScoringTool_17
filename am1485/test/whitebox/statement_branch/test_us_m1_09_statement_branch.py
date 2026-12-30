import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ingestion.menu import run_ingestion_menu


class TestUSM109StatementBranch(unittest.TestCase):
    """US-M1-09: Statement and branch coverage tests for save and validation failures."""

    def test_save_failure_and_empty_list_branches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            with patch("builtins.input", side_effect=["2", "0"]), redirect_stdout(buf):
                run_ingestion_menu(file_path=path)
            self.assertIn("No saved applicants found.", buf.getvalue())

            inputs = [
                "1",
                "Bob Jones", "APP-2001", "40",
                "3000", "", "800", "0", "800", "0", "4000", "500", "30", "done", "done",
                "0",
            ]
            buf2 = io.StringIO()
            with (
                patch("builtins.input", side_effect=inputs),
                patch("ingestion.menu.save_applicant_record", return_value=False),
                redirect_stdout(buf2),
            ):
                run_ingestion_menu(file_path=path)
            self.assertIn("Error: could not save applicant record.", buf2.getvalue())


if __name__ == "__main__":
    unittest.main()