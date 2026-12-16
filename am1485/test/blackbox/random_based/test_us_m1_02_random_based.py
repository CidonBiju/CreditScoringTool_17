import random
import string
import unittest

from ingestion.applicant_input import validate_personal_info


class TestUSM102RandomBased(unittest.TestCase):
    """US-M1-02: Seeded random-based tests for personal info validation."""

    def test_seeded_random_valid_combinations_pass(self) -> None:
        # Repeatable random sampling of valid names, formatted IDs, and ages [18, 120]
        rng = random.Random(202)
        for _ in range(15):
            first = "".join(rng.choice(string.ascii_letters) for _ in range(rng.randint(2, 10)))
            last = "".join(rng.choice(string.ascii_letters) for _ in range(rng.randint(2, 10)))
            prefix = "".join(rng.choice(string.ascii_uppercase) for _ in range(rng.randint(2, 5)))
            digits = "".join(rng.choice(string.digits) for _ in range(rng.randint(2, 8)))
            age = rng.randint(18, 120)
            self.assertEqual(
                validate_personal_info(f"{first} {last}", f"{prefix}-{digits}", age), []
            )

    def test_seeded_random_invalid_ages_fail(self) -> None:
        # Randomly sampled ages outside [18, 120] should always report errors
        rng = random.Random(303)
        for _ in range(10):
            bad_age = rng.choice([-25, 0, 17, 121, 200])
            self.assertNotEqual(
                validate_personal_info("Valid Name", "APP-1234", bad_age), []
            )


if __name__ == "__main__":
    unittest.main()