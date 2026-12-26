import unittest

from ingestion.applicant_storage import parse_applicant_records


class TestUSM108StatementBranch(unittest.TestCase):
    """US-M1-08: Statement and branch coverage tests for parse_applicant_records."""

    def test_non_list_input_and_non_dict_json_branches(self) -> None:
        parsed, skipped = parse_applicant_records("bad")  # type: ignore[arg-type]
        self.assertEqual(parsed, [])
        self.assertEqual(skipped, ["raw_rows must be a list."])

        parsed, skipped = parse_applicant_records(["[1,2,3]", "   ", 123])  # type: ignore[list-item]
        self.assertEqual(parsed, [])
        self.assertEqual(len(skipped), 3)


if __name__ == "__main__":
    unittest.main()