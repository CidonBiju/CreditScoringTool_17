import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import load_applicant_records


class TestUSM107SymbolicExecution(unittest.TestCase):
    """US-M1-07: Symbolic path test for Path object acceptance."""

    def test_path_instance_accepted_directly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            path.write_text('{"applicant_id":"APP-7"}\n', encoding="utf-8")
            self.assertEqual(load_applicant_records(path), ['{"applicant_id":"APP-7"}'])  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()