import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile
from ingestion.credit_applicant import CreditApplicant


class TestCreateApplicantProfile(unittest.TestCase):
    """US-M1-01: Tests for interactive profile creation, retries, duplicates, and fallback."""

    def test_valid_input_creates_applicant_with_defaults(self) -> None:
        # Normalise name spacing and uppercase ID while keeping default financial fields
        with (
            patch("builtins.input", side_effect=["  Jane   Doe ", "app-1001", " 30 "]),
            patch("builtins.print"),
        ):
            applicant = create_applicant_profile(["APP-2000"])

        self.assertIsInstance(applicant, CreditApplicant)
        self.assertEqual(applicant.name, "Jane Doe")
        self.assertEqual(applicant.applicant_id, "APP-1001")
        self.assertEqual(applicant.age, 30)
        self.assertEqual(applicant.monthly_income, 0.0)
        self.assertEqual(applicant.accounts, [])

    def test_retries_after_non_numeric_age_then_succeeds(self) -> None:
        # Typing text or decimals for age should prompt a retry instead of crashing
        inputs = [
            "Jane Doe",
            "APP-1001",
            "thirty",
            "Jane Doe",
            "APP-1001",
            "25.5",
            "Jane Doe",
            "APP-1001",
            "25",
        ]
        with (
            patch("builtins.input", side_effect=inputs),
            patch("builtins.print"),
        ):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.age, 25)
        self.assertEqual(applicant.applicant_id, "APP-1001")

    def test_rejects_duplicate_id_case_insensitively_before_accepting_new_id(self) -> None:
        # Existing IDs should match regardless of casing or extra spaces
        inputs = [
            "Jane Doe",
            "  app-1001 ",
            "28",
            "Jane Doe",
            "APP-1002",
            "28",
        ]
        with (
            patch("builtins.input", side_effect=inputs),
            patch("builtins.print"),
        ):
            applicant = create_applicant_profile(["APP-1001"])

        self.assertEqual(applicant.applicant_id, "APP-1002")

    def test_retries_when_validation_fails_then_succeeds(self) -> None:
        # Underage applicant (17) fails validation first, then a valid entry succeeds
        inputs = [
            "Jane Doe",
            "APP-1001",
            "17",
            "Jane Doe",
            "APP-1001",
            "18",
        ]
        with (
            patch("builtins.input", side_effect=inputs),
            patch("builtins.print"),
        ):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.age, 18)

    def test_raises_value_error_after_exceeding_max_attempts(self) -> None:
        # Five invalid attempts should trigger the fallback ValueError rather than hanging
        bad_attempt = ["A", "bad-id", "12"]
        inputs = bad_attempt * 5
        with (
            patch("builtins.input", side_effect=inputs),
            patch("builtins.print"),
        ):
            with self.assertRaises(ValueError):
                create_applicant_profile([])


if __name__ == "__main__":
    unittest.main()