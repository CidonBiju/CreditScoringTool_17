import unittest

from ingestion.applicant_input import validate_personal_info


class TestUSM102LoopTesting(unittest.TestCase):
    """US-M1-02: Repetitive validation checks across varied input combinations."""

    def test_repeated_validation_calls_across_cases(self) -> None:
        cases = [
            ("Jane Doe", "APP-1001", 18, True),
            ("Jane Doe", "APP-1001", 120, True),
            ("Jane Doe", "APP-1001", 17, False),
            ("Jane Doe", "APP-1001", 121, False),
        ]
        for name, app_id, age, expected_valid in cases:
            errors = validate_personal_info(name, app_id, age)
            self.assertEqual(len(errors) == 0, expected_valid)


if __name__ == "__main__":
    unittest.main()