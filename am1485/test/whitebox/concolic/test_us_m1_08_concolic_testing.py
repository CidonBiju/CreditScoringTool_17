from __future__ import annotations

import unittest

from ingestion.applicant_storage import parse_applicant_records


class TestUSM108ConcolicTesting(unittest.TestCase):
    """Concolic seed-and-flip cases for parse_applicant_records."""

    def test_trace_2_incremental_row_repair(self) -> None:
        """Trace 2: blank -> invalid JSON -> missing ID -> valid CreditApplicant."""
        rows = [
            "",
            "{bad-json",
            '{"name":"NoId"}',
            '{"applicant_id":"app-1001","name":"Alice","age":30}',
        ]
        applicants, skipped = parse_applicant_records(rows)
        self.assertEqual(len(skipped), 3)
        self.assertEqual(len(applicants), 1)
        self.assertEqual(applicants[0].applicant_id, "APP-1001")

    def test_non_list_input_guard(self) -> None:
        """Seed non-list raw_rows -> early error tuple."""
        applicants, skipped = parse_applicant_records("not-a-list")  # type: ignore[arg-type]
        self.assertEqual(applicants, [])
        self.assertEqual(skipped, ["raw_rows must be a list."])


if __name__ == "__main__":
    unittest.main()