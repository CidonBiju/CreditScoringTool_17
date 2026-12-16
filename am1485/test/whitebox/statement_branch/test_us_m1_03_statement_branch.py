import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103StatementBranch(unittest.TestCase):
    """US-M1-03: Statement and branch coverage tests for input_financial_data and _prompt_amount."""

    def test_exercises_blank_account_branch_conversion_error_and_account_addition(self) -> None:
        # Hits ValueError branch, negative branch, blank account continue branch, and break branch
        inputs = [
            "abc",
            "-10",
            "2500",
            "1100",
            "500",
            "4000",
            "300",
            "   ",
            "  Main   Card ",
            "4000",
            "300",
            "done",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(data["accounts"][0]["name"], "Main Card")


if __name__ == "__main__":
    unittest.main()