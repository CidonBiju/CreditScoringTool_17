import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103SymbolicExecution(unittest.TestCase):
    """US-M1-03: Symbolic path tests for float conversion and finite non-negative constraints."""

    def test_symbolic_path_constraints_for_signed_and_whitespace_numbers(self) -> None:
        # Path constraint: cleaned string parses as float AND isfinite(x) AND x >= 0
        inputs = [
            " +3100.40 ", "", " 800 ", " 0 ", " 1200 ", " 0 ", " 6000 ", " 450.5 ", " 45 ", "done", "done"
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            data = input_financial_data()

        self.assertEqual(data["monthly_income"], 3100.4)
        self.assertEqual(data["current_balance"], 450.5)


if __name__ == "__main__":
    unittest.main()