import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ingestion.menu import run_ingestion_menu


class TestUSM109BoundaryValue(unittest.TestCase):
    """US-M1-09: Boundary value tests for menu exit and invalid-choice cap."""

    def test_immediate_exit_and_max_invalid_choices_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            with patch("builtins.input", side_effect=["0"]), redirect_stdout(buf):
                run_ingestion_menu(file_path=path)
            self.assertIn("Goodbye.", buf.getvalue())

            buf2 = io.StringIO()
            with patch("builtins.input", side_effect=["x", "y"]), redirect_stdout(buf2):
                run_ingestion_menu(file_path=path, max_invalid_choices=2)
            self.assertIn("Too many invalid choices", buf2.getvalue())


if __name__ == "__main__":
    unittest.main()