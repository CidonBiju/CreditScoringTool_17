import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import load_applicant_records


class TestUSM107LoopTesting(unittest.TestCase):
    """US-M1-07: Loop tests for line stripping across CRLF and blank lines."""

    def test_strips_crlf_and_skips_blank_lines(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            path.write_bytes(b'{"id":"1"}\r\n\r\n{"id":"2"}\n')
            self.assertEqual(load_applicant_records(str(path)), ['{"id":"1"}', '{"id":"2"}'])


if __name__ == "__main__":
    unittest.main()