import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103StatementBranch(unittest.TestCase):
    """US-M1-03: Statement and branch coverage tests for input_financial_data."""

    def test_exercises_blank_account_branch_conversion_error_and_account_addition(self) -> None:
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
            "bad-date",
            "2021-02-30",
            "2021-02-15",
            "2020-01-01",
            "2022-05-01",
            "done",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(data["accounts"][0]["name"], "Main Card")
        self.assertEqual(data["accounts"][0]["opened"], "2021-02-15")
        self.assertEqual(data["accounts"][0]["closed"], "2022-05-01")


if __name__ == "__main__":
    unittest.main()