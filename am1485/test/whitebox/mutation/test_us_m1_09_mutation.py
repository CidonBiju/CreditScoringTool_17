import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ingestion.menu import run_ingestion_menu


class TestUSM109Mutation(unittest.TestCase):
    """US-M1-09: Mutation tests for dispatch and persistence guards."""

    def test_kills_serialization_error_and_case_lookup_mutants(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            inputs = [
                "1",
                "Dan Ray", "APP-4001", "35",
                "2000", "", "500", "0", "500", "0", "3000", "100", "20", "done", "done",
                "0",
            ]
            buf = io.StringIO()
            with (
                patch("builtins.input", side_effect=inputs),
                patch("ingestion.menu.serialize_applicant", side_effect=TypeError("bad type")),
                redirect_stdout(buf),
            ):
                run_ingestion_menu(file_path=path)
            self.assertIn("Serialization failed: bad type", buf.getvalue())


if __name__ == "__main__":
    unittest.main()