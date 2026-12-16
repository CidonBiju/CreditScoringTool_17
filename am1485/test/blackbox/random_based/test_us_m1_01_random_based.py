import random
import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile


class TestUSM101RandomBased(unittest.TestCase):
    """US-M1-01: Seeded random-based tests for profile creation prompts."""

    def test_seeded_random_valid_profiles_succeed(self) -> None:
        # Fixed seed gives repeatable random valid inputs across test runs
        rng = random.Random(101)
        for idx in range(5):
            name = f"Applicant {rng.choice(['Alpha', 'Beta', 'Gamma', 'Delta'])}"
            applicant_id = f"APP-{1000 + idx * 10 + rng.randint(1, 9)}"
            age = rng.randint(18, 120)
            with (
                patch("builtins.input", side_effect=[name, applicant_id, str(age)]),
                patch("builtins.print"),
            ):
                applicant = create_applicant_profile([])
            self.assertEqual(applicant.applicant_id, applicant_id)
            self.assertEqual(applicant.age, age)


if __name__ == "__main__":
    unittest.main()