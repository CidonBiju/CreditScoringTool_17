import unittest

from ingestion.applicant_input import validate_personal_info


class TestValidatePersonalInfoBlackBox(unittest.TestCase):
    """US-M1-02: Black-box tests checking valid inputs, edge boundaries, and bad formats."""

    # Happy-path cases where all applicant details should pass without any errors

    def test_valid_standard_applicant(self) -> None:
        # A normal full name, standard ID format, and adult age should return no errors
        self.assertEqual(validate_personal_info("Jane Doe", "APP-1001", 30), [])

    def test_valid_name_with_hyphen_apostrophe_and_accents(self) -> None:
        # Real names often include hyphens, apostrophes, or accented letters
        self.assertEqual(
            validate_personal_info("Mary-Jane O'Connor", "CRD-99999", 45),
            [],
        )
        self.assertEqual(
            validate_personal_info("José Álvarez", "LON-12", 22),
            [],
        )

    def test_valid_applicant_id_length_boundaries(self) -> None:
        # IDs at the shortest allowed length (4 chars) and longest allowed length (15 chars)
        self.assertEqual(validate_personal_info("Jane Doe", "AB-12", 25), [])
        self.assertEqual(
            validate_personal_info("Jane Doe", "ABCDE-12345678", 25),
            [],
        )

    # Age boundary checks around the allowed 18 to 120 range

    def test_age_below_minimum_17(self) -> None:
        # One year under the minimum age of 18 should be flagged
        errors = validate_personal_info("Jane Doe", "APP-1001", 17)
        self.assertTrue(any("18" in err for err in errors))

    def test_age_at_minimum_18(self) -> None:
        # Exactly 18 is the youngest valid age and should pass
        self.assertEqual(validate_personal_info("Jane Doe", "APP-1001", 18), [])

    def test_age_at_maximum_120(self) -> None:
        # Exactly 120 is the oldest valid age and should pass
        self.assertEqual(validate_personal_info("Jane Doe", "APP-1001", 120), [])

    def test_age_above_maximum_121(self) -> None:
        # One year over the maximum age of 120 should be flagged
        errors = validate_personal_info("Jane Doe", "APP-1001", 121)
        self.assertTrue(any("120" in err for err in errors))

    # Name length limits and disallowed characters

    def test_name_too_short_1_char_and_empty(self) -> None:
        # Blank names or single initials don't meet the 2-character minimum
        self.assertTrue(
            any("at least 2" in err for err in validate_personal_info("A", "APP-1001", 25))
        )
        self.assertTrue(
            any("at least 2" in err for err in validate_personal_info("", "APP-1001", 25))
        )

    def test_name_length_at_2_and_100_chars_valid(self) -> None:
        # Names right on the 2-character lower limit and 100-character upper limit should pass
        self.assertEqual(validate_personal_info("Jo", "APP-1001", 25), [])
        self.assertEqual(validate_personal_info("A" * 100, "APP-1001", 25), [])

    def test_name_too_long_101_chars(self) -> None:
        # Anything over 100 characters exceeds the maximum allowed length
        errors = validate_personal_info("A" * 101, "APP-1001", 25)
        self.assertTrue(any("100" in err for err in errors))

    def test_name_invalid_characters(self) -> None:
        # Numbers, underscores, and symbols shouldn't be accepted in a person's name
        for bad_name in ["Jane123", "Jane_Doe", "Jane@Doe"]:
            with self.subTest(name=bad_name):
                errors = validate_personal_info(bad_name, "APP-1001", 25)
                self.assertTrue(any("invalid characters" in err for err in errors))

    # Applicant ID presence, length limits, and prefix-number format

    def test_applicant_id_missing_or_bad_length(self) -> None:
        # Blank IDs and IDs shorter than 4 or longer than 15 characters should fail
        self.assertTrue(
            any("required" in err for err in validate_personal_info("Jane Doe", "", 25))
        )
        self.assertTrue(
            any(
                "4 and 15" in err
                for err in validate_personal_info("Jane Doe", "A-1", 25)
            )
        )
        self.assertTrue(
            any(
                "4 and 15" in err
                for err in validate_personal_info("Jane Doe", "ABCDE-1234567890", 25)
            )
        )

    def test_applicant_id_wrong_format(self) -> None:
        # IDs must follow 2-5 letters, a hyphen, and 2-8 digits (like APP-1234)
        for bad_id in ["12345", "APP1001", "A-1234", "ABCDEF-1234", "APP-1"]:
            with self.subTest(applicant_id=bad_id):
                errors = validate_personal_info("Jane Doe", bad_id, 25)
                self.assertTrue(any("APP-1234" in err for err in errors))


if __name__ == "__main__":
    unittest.main()