import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ingestion.menu import run_ingestion_menu


class TestUSM109ConditionTesting(unittest.TestCase):
    """US-M1-09: Condition tests for EOF exit, validation errors, and skipped rows."""

    def test_eof_exit_validation_failure_and_skipped_row_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            path.write_text("not-json\n", encoding="utf-8")

            buf = io.StringIO()
            with patch("builtins.input", side_effect=EOFError()), redirect_stdout(buf):
                run_ingestion_menu(file_path=path)
            self.assertIn("Exiting menu.", buf.getvalue())

            inputs = [
                "1",
                "Cara Lee", "APP-3001", "28",
                "3000", "", "800", "0", "800", "0", "4000", "500", "30", "done", "done",
                "0",
            ]
            buf2 = io.StringIO()
            with (
                patch("builtins.input", side_effect=inputs),
                patch("ingestion.menu.validate_financial_data", return_value=["bad data"]),
                redirect_stdout(buf2),
            ):
                run_ingestion_menu(file_path=path)
            out = buf2.getvalue()
            self.assertIn("Warning:", out)
            self.assertIn("Financial validation failed: bad data", out)


if __name__ == "__main__":
    unittest.main()