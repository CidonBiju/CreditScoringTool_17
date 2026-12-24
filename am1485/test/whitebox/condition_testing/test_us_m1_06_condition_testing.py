import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ingestion.applicant_storage import save_applicant_record


class TestUSM106ConditionTesting(unittest.TestCase):
    """US-M1-06: Condition tests for permission checks and CR/LF rejection."""

    def test_carriage_return_rejected_and_unwritable_parent_returns_false(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            self.assertFalse(save_applicant_record('{"id":"APP-1"}\r{"id":"APP-2"}', str(path)))

            with patch("os.access", return_value=False):
                self.assertFalse(save_applicant_record('{"id":"APP-1"}', str(path)))


if __name__ == "__main__":
    unittest.main()