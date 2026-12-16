import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile
from ingestion.credit_applicant import CreditApplicant


class TestCreateApplicantProfileWhiteBox(unittest.TestCase):
    """US-M1-01: White-box tests covering internal filters, parsing paths, and attempt limits."""

    def test_ignores_blank_and_non_string_entries_in_existing_ids(self) -> None:
        # Messy entries in existing_ids should be skipped cleanly without breaking duplicate checks
        existing = [None, "", "   ", 42, "APP-5000"]
        inputs = [
            "Alice Smith",
            "app-5000",
            "34",
            "Alice Smith",
            "app-5001",
            "34",
        ]
        with (
            patch("builtins.input", side_effect=inputs),
            patch("builtins.print"),
        ):
            applicant = create_applicant_profile(existing)

        self.assertEqual(applicant.applicant_id, "APP-5001")

    def test_handles_non_string_input_return_values_safely(self) -> None:
        # If input() ever yields non-string values, safe guards should avoid AttributeError and retry
        inputs = [
            None,
            123,
            "25",
            "Bob Jones",
            "APP-6000",
            "25",
        ]
        with (
            patch("builtins.input", side_effect=inputs),
            patch("builtins.print"),
        ):
            applicant = create_applicant_profile([])

        self.assertIsInstance(applicant, CreditApplicant)
        self.assertEqual(applicant.name, "Bob Jones")
        self.assertEqual(applicant.applicant_id, "APP-6000")
        self.assertEqual(applicant.age, 25)

    def test_parses_signed_and_padded_age_strings_through_validation(self) -> None:
        # A leading plus sign with spaces parses to 25 and passes, while a negative age retries
        inputs = [
            "Bob Jones",
            "APP-6001",
            " -5 ",
            "Bob Jones",
            "APP-6001",
            " +25 ",
        ]
        with (
            patch("builtins.input", side_effect=inputs),
            patch("builtins.print"),
        ):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.age, 25)

    def test_succeeds_on_fifth_and_final_attempt(self) -> None:
        # Passing on attempt 5 should still return a valid CreditApplicant before the fallback raises
        inputs = [
            "A",
            "bad",
            "15",
            "A",
            "bad",
            "15",
            "A",
            "bad",
            "15",
            "A",
            "bad",
            "15",
            "Clara Oswald",
            "APP-7000",
            "29",
        ]
        with (
            patch("builtins.input", side_effect=inputs),
            patch("builtins.print"),
        ):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.name, "Clara Oswald")
        self.assertEqual(applicant.applicant_id, "APP-7000")
        self.assertEqual(applicant.age, 29)


if __name__ == "__main__":
    unittest.main()