import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile
from ingestion.credit_applicant import CreditApplicant


class TestUSM101EquivalencePartitioning(unittest.TestCase):
    """US-M1-01: Equivalence partitioning tests for valid creation, retries, and duplicates."""

    def test_valid_partition_creates_credit_applicant(self) -> None:
        # Valid prompts normalise name/ID and populate default financial fields
        with (
            patch("builtins.input", side_effect=["  Jane   Doe ", "app-1001", "30"]),
            patch("builtins.print"),
        ):
            applicant = create_applicant_profile(["APP-2000"])

        self.assertIsInstance(applicant, CreditApplicant)
        self.assertEqual(applicant.name, "Jane Doe")
        self.assertEqual(applicant.applicant_id, "APP-1001")
        self.assertEqual(applicant.age, 30)
        self.assertEqual(applicant.monthly_income, 0.0)
        self.assertEqual(applicant.accounts, [])

    def test_non_numeric_age_partition_triggers_retry(self) -> None:
        # Non-integer age text should prompt a retry rather than crashing
        inputs = ["Jane Doe", "APP-1001", "not-a-number", "Jane Doe", "APP-1001", "27"]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.age, 27)

    def test_duplicate_id_partition_rejected_case_insensitively(self) -> None:
        # Duplicate IDs matching regardless of case/whitespace should be rejected and retried
        inputs = ["Jane Doe", "  app-1001 ", "32", "Jane Doe", "APP-1002", "32"]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            applicant = create_applicant_profile(["APP-1001"])

        self.assertEqual(applicant.applicant_id, "APP-1002")


if __name__ == "__main__":
    unittest.main()