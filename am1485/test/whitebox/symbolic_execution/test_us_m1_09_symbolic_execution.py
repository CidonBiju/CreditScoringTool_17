import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ingestion.menu import run_ingestion_menu


class TestUSM109SymbolicExecution(unittest.TestCase):
    """US-M1-09: Symbolic path tests for quit aliases and retry ValueError recovery."""

    def test_quit_alias_and_cancelled_entry_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            with patch("builtins.input", side_effect=["  Q "]), redirect_stdout(buf):
                run_ingestion_menu(file_path=path)
            self.assertIn("Goodbye.", buf.getvalue())

            buf2 = io.StringIO()
            with (
                patch("builtins.input", side_effect=["1", "0"]),
                patch("ingestion.menu.create_applicant_profile", side_effect=ValueError("limit")),
                redirect_stdout(buf2),
            ):
                run_ingestion_menu(file_path=path)
            self.assertIn("Applicant entry cancelled: limit", buf2.getvalue())


if __name__ == "__main__":
    unittest.main()