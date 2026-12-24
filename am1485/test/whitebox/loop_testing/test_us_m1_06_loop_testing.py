import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import save_applicant_record


class TestUSM106LoopTesting(unittest.TestCase):
    """US-M1-06: Repeated append loop tests across multiple records."""

    def test_repeated_appends_preserve_line_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            records = [f'{{"applicant_id":"APP-{i}"}}' for i in range(1, 6)]
            for rec in records:
                self.assertTrue(save_applicant_record(rec, str(path)))

            self.assertEqual(path.read_text(encoding="utf-8").splitlines(), records)


if __name__ == "__main__":
    unittest.main()