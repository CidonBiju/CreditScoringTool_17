import unittest

from ingestion.applicant_input import validate_personal_info


class TestUSM102BoundaryValue(unittest.TestCase):
    """US-M1-02: Boundary value tests for name length, ID length, and age limits."""

    def test_name_length_boundaries_1_2_100_101(self) -> None:
        # Valid name length range is inclusive [2, 100]
        self.assertNotEqual(validate_personal_info("A", "APP-1001", 30), [])
        self.assertEqual(validate_personal_info("Al", "APP-1001", 30), [])
        self.assertEqual(validate_personal_info("A" * 100, "APP-1001", 30), [])
        self.assertNotEqual(validate_personal_info("A" * 101, "APP-1001", 30), [])

    def test_applicant_id_length_boundaries_3_4_15_16(self) -> None:
        # Valid formatted IDs span 4 chars (e.g. AB-12) up to 15 chars (e.g. ABCDE-12345678)
        self.assertNotEqual(validate_personal_info("Jane Doe", "A-1", 30), [])
        self.assertEqual(validate_personal_info("Jane Doe", "AB-12", 30), [])
        self.assertEqual(validate_personal_info("Jane Doe", "ABCDE-12345678", 30), [])
        self.assertNotEqual(validate_personal_info("Jane Doe", "ABCDE-123456789", 30), [])

    def test_age_boundaries_17_18_120_121(self) -> None:
        # Valid applicant age range is inclusive [18, 120]
        self.assertNotEqual(validate_personal_info("Jane Doe", "APP-1001", 17), [])
        self.assertEqual(validate_personal_info("Jane Doe", "APP-1001", 18), [])
        self.assertEqual(validate_personal_info("Jane Doe", "APP-1001", 120), [])
        self.assertNotEqual(validate_personal_info("Jane Doe", "APP-1001", 121), [])


if __name__ == "__main__":
    unittest.main()