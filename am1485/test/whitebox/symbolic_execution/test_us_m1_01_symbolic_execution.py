import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile


class TestUSM101SymbolicExecution(unittest.TestCase):
    """US-M1-01: Symbolic path tests for integer age regex, duplicate constraint, and return."""

    def test_signed_age_path_constraint_evaluation(self) -> None:
        # Path 1: age_text="-5" matches integer regex -> int(-5) -> fails age>=18 in validate_personal_info
        # Path 2: age_text="+25" matches integer regex -> int(25) -> passes validation and returns applicant
        inputs = [
            "Jane Doe",
            "APP-1001",
            " -5 ",
            "Jane Doe",
            "APP-1001",
            " +25 ",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.age, 25)


if __name__ == "__main__":
    unittest.main()