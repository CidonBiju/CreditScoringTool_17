import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile


class TestUSM101ConditionTesting(unittest.TestCase):
    """US-M1-01: Condition tests for existing_ids filtering and non-string prompt values."""

    def test_filters_non_string_and_blank_entries_in_existing_ids(self) -> None:
        # Compound filter should ignore None, ints, empty strings, and whitespace-only items
        existing = [None, "", "   ", 99, "APP-1001"]
        inputs = ["Jane Doe", "app-1001", "30", "Jane Doe", "APP-1002", "30"]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            applicant = create_applicant_profile(existing)

        self.assertEqual(applicant.applicant_id, "APP-1002")

    def test_handles_non_string_input_return_values(self) -> None:
        # Non-string mocked input() values should safely default to empty strings and retry
        inputs = [None, 123, "30", "Jane Doe", "APP-1003", "30"]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.name, "Jane Doe")
        self.assertEqual(applicant.applicant_id, "APP-1003")


if __name__ == "__main__":
    unittest.main()