import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ingestion.menu import run_ingestion_menu


class TestUSM109LoopTesting(unittest.TestCase):
    """US-M1-09: Loop tests for multi-iteration menu usage."""

    def test_multiple_list_and_invalid_iterations_before_exit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            with patch("builtins.input", side_effect=["2", "99", "2", "0"]), redirect_stdout(buf):
                run_ingestion_menu(file_path=path)
            self.assertEqual(buf.getvalue().count("No saved applicants found."), 2)


if __name__ == "__main__":
    unittest.main()