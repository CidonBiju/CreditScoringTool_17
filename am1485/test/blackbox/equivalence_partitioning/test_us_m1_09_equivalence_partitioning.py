import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ingestion.menu import run_ingestion_menu


class TestUSM109EquivalencePartitioning(unittest.TestCase):
    """US-M1-09: Equivalence partitioning tests for add, list, and find flows."""

    def test_add_list_find_and_missing_id_flows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            inputs = [
                "1",
                "Alice Smith", "APP-1001", "30",
                "3000", "", "900", "150", "900", "1000", "5000", "1200", "60", "done", "done",
                "2",
                "3", "app-1001",
                "3", "   ",
                "3", "APP-9999",
                "0",
            ]
            buf = io.StringIO()
            with patch("builtins.input", side_effect=inputs), redirect_stdout(buf):
                run_ingestion_menu(file_path=path)

            out = buf.getvalue()
            self.assertIn("Saved applicant APP-1001.", out)
            self.assertIn("APP-1001 | Alice Smith | age=30", out)
            self.assertIn("Found APP-1001:", out)
            self.assertIn("Applicant ID cannot be blank.", out)
            self.assertIn("Applicant 'APP-9999' not found.", out)


if __name__ == "__main__":
    unittest.main()