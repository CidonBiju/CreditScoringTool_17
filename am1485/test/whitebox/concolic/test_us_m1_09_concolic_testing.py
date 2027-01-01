from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ingestion.menu import run_ingestion_menu, run_main_menu


class TestUSM109ConcolicTesting(unittest.TestCase):
    """Concolic seed-and-flip cases for US-M1-09 menu routing."""

    def test_trace_3_invalid_cutoff_flip_to_reset_and_exit(self) -> None:
        """Trace 3: seed invalid cutoff -> flip via valid option '2' -> exit."""
        with tempfile.TemporaryDirectory() as tmpdir:
            data_file = Path(tmpdir) / "applicants.txt"
            data_file.write_text("", encoding="utf-8")

            with patch("builtins.input", side_effect=["99", "99", "99"]):
                run_ingestion_menu(file_path=data_file, max_invalid_choices=3)

            with patch("builtins.input", side_effect=["99", "99", "2", "0"]):
                run_ingestion_menu(file_path=data_file, max_invalid_choices=3)

    def test_eof_interrupt_and_main_menu_alias(self) -> None:
        """Seed EOFError exit -> verify run_main_menu delegates cleanly."""
        with patch("ingestion.menu.run_ingestion_menu") as mock_run:
            run_main_menu(file_path="data/applicants.txt", max_invalid_choices=5)
            mock_run.assert_called_once_with(
                file_path="data/applicants.txt",
                max_invalid_choices=5,
            )

        with patch("builtins.input", side_effect=EOFError):
            run_ingestion_menu(file_path="data/applicants.txt")


if __name__ == "__main__":
    unittest.main()