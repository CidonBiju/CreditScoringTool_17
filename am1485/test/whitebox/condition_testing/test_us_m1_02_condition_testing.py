import unittest

from ingestion.applicant_input import validate_personal_info


class TestUSM102ConditionTesting(unittest.TestCase):
    """US-M1-02: Condition tests for type guards, boolean-as-int, and whitespace checks."""

    def test_non_string_name_and_id_conditions(self) -> None:
        self.assertIn("Name must be text.", validate_personal_info(None, "APP-1001", 30))
        self.assertIn(
            "Applicant ID must be text.", validate_personal_info("Jane Doe", 123, 30)
        )

    def test_boolean_and_non_integer_age_conditions(self) -> None:
        # bool is a subclass of int in Python, so explicit bool rejection matters
        self.assertIn("Age must be a whole number.", validate_personal_info("Jane Doe", "APP-1001", True))
        self.assertIn("Age must be a whole number.", validate_personal_info("Jane Doe", "APP-1001", False))
        self.assertIn("Age must be a whole number.", validate_personal_info("Jane Doe", "APP-1001", 30.5))
        self.assertIn("Age must be a whole number.", validate_personal_info("Jane Doe", "APP-1001", "30"))

    def test_whitespace_only_name_and_id_conditions(self) -> None:
        self.assertIn(
            "Name must be at least 2 characters long.",
            validate_personal_info("   ", "APP-1001", 30),
        )
        self.assertIn(
            "Applicant ID is required.",
            validate_personal_info("Jane Doe", "   ", 30),
        )


if __name__ == "__main__":
    unittest.main()