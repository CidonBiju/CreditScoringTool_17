from __future__ import annotations

import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile


class TestUSM101ConcolicTesting(unittest.TestCase):
    """Concolic seed-and-flip cases for create_applicant_profile."""

    def test_age_regex_flip_to_valid_profile(self) -> None:
        """Seed (PC_1: non-numeric age) -> flip to valid whole-number age (PC_3)."""
        # Seed: age='abc' fails regex ^[+-]?\\d+$, exhausting attempts.
        with patch("builtins.input", side_effect=["Alice Smith", "APP-1001", "abc"] * 5):
            with self.assertRaises(ValueError):
                create_applicant_profile([])

        # Flip: solve age constraint to '30' and normalize lowercase ID 'app-1001'.
        with patch("builtins.input", side_effect=["Alice Smith", "app-1001", "30"]):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.applicant_id, "APP-1001")
        self.assertEqual(applicant.name, "Alice Smith")
        self.assertEqual(applicant.age, 30)

    def test_duplicate_id_flip_to_unique_id(self) -> None:
        """Seed (PC_2: duplicate ID rejected) -> flip ID to unique value (PC_3)."""
        # Seed: 'APP-1001' collides with existing_ids.
        inputs = [
            "Alice Smith", "APP-1001", "30",
            "Alice Smith", "APP-1002", "30",
        ]
        with patch("builtins.input", side_effect=inputs):
            applicant = create_applicant_profile(["app-1001"])

        self.assertEqual(applicant.applicant_id, "APP-1002")

    def test_retry_exhaustion_concolic_path(self) -> None:
        """Seed (PC_2: invalid name/age across all 5 attempts) -> ValueError."""
        inputs = ["A", "BAD", "15"] * 5
        with patch("builtins.input", side_effect=inputs):
            with self.assertRaises(ValueError):
                create_applicant_profile([])


if __name__ == "__main__":
    unittest.main()