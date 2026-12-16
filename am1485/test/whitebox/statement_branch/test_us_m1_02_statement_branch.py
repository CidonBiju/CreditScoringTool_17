import unittest

from ingestion.applicant_input import validate_personal_info


class TestUSM102StatementBranch(unittest.TestCase):
    """US-M1-02: Statement and branch coverage tests for validate_personal_info."""

    def test_all_three_fields_invalid_collects_errors_across_blocks(self) -> None:
        # Hits error branches for name, applicant_id, and age in a single call
        errors = validate_personal_info("", "bad", 15)
        self.assertEqual(len(errors), 3)

    def test_whitespace_normalisation_branch_passes(self) -> None:
        # Extra spaces around/inside valid fields normalise cleanly with zero errors
        self.assertEqual(
            validate_personal_info("  Jane   Doe  ", "  app-1001  ", 30), []
        )


if __name__ == "__main__":
    unittest.main()