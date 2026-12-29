from __future__ import annotations

import unittest

from ingestion.applicant_input import validate_personal_info


class TestUSM102ConcolicTesting(unittest.TestCase):
    """Concolic seed-and-flip cases for validate_personal_info."""

    def test_age_lower_boundary_flip(self) -> None:
        """Trace 1: seed age=16 (PC_2) -> flip age>=18 (PC_1) -> flip age>120 (PC_2)."""
        self.assertTrue(any("18" in e for e in validate_personal_info("Alice Smith", "APP-1001", 16)))
        self.assertEqual(validate_personal_info("Alice Smith", "APP-1001", 18), [])
        self.assertTrue(any("120" in e for e in validate_personal_info("Alice Smith", "APP-1001", 121)))

    def test_bool_vs_int_guard_flip(self) -> None:
        """Seed age=True (bool guard) -> flip to int age=25 (valid)."""
        self.assertTrue(any("whole number" in e.lower() for e in validate_personal_info("Alice Smith", "APP-1001", True)))
        self.assertEqual(validate_personal_info("Alice Smith", "APP-1001", 25), [])

    def test_id_format_flip_to_valid_pattern(self) -> None:
        """Seed bad ID format -> flip to [A-Z]{2,5}-\\d{2,8}."""
        self.assertTrue(any("format" in e.lower() for e in validate_personal_info("Alice Smith", "12345", 30)))
        self.assertEqual(validate_personal_info("Alice Smith", "app-1001", 30), [])

    def test_name_length_and_charset_flip(self) -> None:
        """Seed short/invalid name -> flip to valid accented name."""
        self.assertTrue(validate_personal_info("A", "APP-1001", 30))
        self.assertEqual(validate_personal_info("  Élodie   O'Connor  ", "APP-1001", 30), [])


if __name__ == "__main__":
    unittest.main()