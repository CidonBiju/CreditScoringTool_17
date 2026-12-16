import unittest

from ingestion.applicant_input import validate_personal_info


class TestValidatePersonalInfoWhiteBox(unittest.TestCase):
    """US-M1-02: White-box tests targeting every internal branch and edge type."""

    # Type-guard branches (non-string inputs should fail cleanly without crashing)

    def test_non_string_name_hits_type_branch(self) -> None:
        # Passing None or a number triggers the isinstance(name, str) branch
        errors = validate_personal_info(None, "APP-1001", 25)  # type: ignore[arg-type]
        self.assertEqual(errors, ["Name must be text."])

    def test_non_string_applicant_id_hits_type_branch(self) -> None:
        # Passing an integer instead of a string triggers the isinstance(applicant_id, str) branch
        errors = validate_personal_info("Jane Doe", 12345, 25)  # type: ignore[arg-type]
        self.assertEqual(errors, ["Applicant ID must be text."])

    # Whitespace normalization & falsy cleaned-string branches

    def test_whitespace_normalization_passes_for_name_and_id(self) -> None:
        # Extra spaces and lowercase IDs should be trimmed/uppercased before validation
        errors = validate_personal_info("   Jane    Doe   ", "  app-1001  ", 25)
        self.assertEqual(errors, [])

    def test_whitespace_only_name_triggers_length_without_regex_duplicate(self) -> None:
        # Spaces-only name collapses to "" (fails length < 2, skips invalid-character message)
        errors = validate_personal_info("     ", "APP-1001", 25)
        self.assertEqual(len(errors), 1)
        self.assertIn("at least 2", errors[0])

    def test_whitespace_only_applicant_id_hits_required_branch(self) -> None:
        # Spaces-only ID strips to "" and hits the `if not cleaned_id:` branch
        errors = validate_personal_info("Jane Doe", "    ", 25)
        self.assertEqual(errors, ["Applicant ID is required."])

    # Age type-guard branches (bool subclass of int, float, and string)

    def test_boolean_age_rejected_despite_being_int_subclass(self) -> None:
        # In Python bool inherits from int, so True/False must hit the explicit bool guard
        for bool_age in (True, False):
            with self.subTest(age=bool_age):
                errors = validate_personal_info("Jane Doe", "APP-1001", bool_age)  # type: ignore[arg-type]
                self.assertEqual(errors, ["Age must be a whole number."])

    def test_non_integer_age_types_rejected(self) -> None:
        # Strings and decimals should hit the `not isinstance(age, int)` branch
        for bad_age in ("25", 25.5, None):
            with self.subTest(age=bad_age):
                errors = validate_personal_info("Jane Doe", "APP-1001", bad_age)  # type: ignore[arg-type]
                self.assertEqual(errors, ["Age must be a whole number."])

    # Combined multi-branch path

    def test_all_three_fields_invalid_collects_all_errors(self) -> None:
        # Verifies the function does not return early and collects errors across all three blocks
        errors = validate_personal_info(123, "", False)  # type: ignore[arg-type]
        self.assertEqual(len(errors), 3)


if __name__ == "__main__":
    unittest.main()