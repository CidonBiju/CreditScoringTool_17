import unittest

from ingestion.applicant_input import validate_personal_info


class TestUSM102Mutation(unittest.TestCase):
    """US-M1-02: Mutation-focused tests targeting boundary comparisons and exact error messages."""

    def test_kills_relational_boundary_mutants_on_age_and_lengths(self) -> None:
        # Flipping < to <= or > to >= on 18 or 120 will break these assertions
        self.assertEqual(validate_personal_info("Jane Doe", "APP-1001", 18), [])
        self.assertIn(
            "Applicant must be at least 18 years old.",
            validate_personal_info("Jane Doe", "APP-1001", 17),
        )
        self.assertEqual(validate_personal_info("Jane Doe", "APP-1001", 120), [])
        self.assertIn(
            "Age must not exceed 120.",
            validate_personal_info("Jane Doe", "APP-1001", 121),
        )

    def test_kills_length_comparison_mutants_on_name(self) -> None:
        self.assertIn(
            "Name must be at least 2 characters long.",
            validate_personal_info("X", "APP-1001", 25),
        )
        self.assertIn(
            "Name must not exceed 100 characters.",
            validate_personal_info("X" * 101, "APP-1001", 25),
        )


if __name__ == "__main__":
    unittest.main()