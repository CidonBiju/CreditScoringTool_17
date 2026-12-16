import unittest

from ingestion.applicant_input import validate_personal_info


class TestUSM102EquivalencePartitioning(unittest.TestCase):
    """US-M1-02: Equivalence partitioning tests for valid and invalid personal info classes."""

    def test_valid_personal_info_partitions(self) -> None:
        # Standard, accented, hyphenated, and apostrophe names in valid partitions pass
        self.assertEqual(validate_personal_info("Jane Doe", "APP-1001", 30), [])
        self.assertEqual(
            validate_personal_info("Mary-Jane O'Connor", "CRD-12345", 42), []
        )
        self.assertEqual(validate_personal_info("José Álvarez", "USR-99", 24), [])

    def test_invalid_name_partitions(self) -> None:
        # Empty name and names with digits/symbols fall into invalid partitions
        self.assertNotEqual(validate_personal_info("", "APP-1001", 30), [])
        self.assertNotEqual(validate_personal_info("Jane123", "APP-1001", 30), [])
        self.assertNotEqual(validate_personal_info("Jane@Doe", "APP-1001", 30), [])

    def test_invalid_applicant_id_partitions(self) -> None:
        # Missing ID or wrong pattern (missing hyphen or wrong prefix/digit format) fails
        self.assertNotEqual(validate_personal_info("Jane Doe", "", 30), [])
        self.assertNotEqual(validate_personal_info("Jane Doe", "APP1001", 30), [])
        self.assertNotEqual(validate_personal_info("Jane Doe", "123-ABCD", 30), [])


if __name__ == "__main__":
    unittest.main()