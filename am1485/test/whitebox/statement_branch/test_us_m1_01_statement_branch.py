import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile


class TestUSM101StatementBranch(unittest.TestCase):
    """US-M1-01: Statement and branch coverage tests for create_applicant_profile."""

    def test_branch_non_numeric_age_then_validation_error_then_success(self) -> None:
        # Exercises non-numeric age branch, validation-error branch, and success return branch
        inputs = [
            "Jane Doe",
            "APP-1001",
            "abc",
            "A",
            "APP-1001",
            "25",
            "Jane Doe",
            "APP-1001",
            "25",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.name, "Jane Doe")
        self.assertEqual(applicant.applicant_id, "APP-1001")


if __name__ == "__main__":
    unittest.main()