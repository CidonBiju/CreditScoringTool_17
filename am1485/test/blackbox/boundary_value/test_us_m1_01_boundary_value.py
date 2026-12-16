import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile


class TestUSM101BoundaryValue(unittest.TestCase):
    """US-M1-01: Boundary value tests for interactive profile creation retries and limits."""

    def test_succeeds_on_exact_fifth_attempt_boundary(self) -> None:
        # Four invalid attempts followed by a valid fifth attempt should succeed
        inputs = ["A", "bad", "17"] * 4 + ["Jane Doe", "APP-1005", "18"]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.applicant_id, "APP-1005")
        self.assertEqual(applicant.age, 18)

    def test_raises_value_error_at_sixth_attempt_after_five_failures(self) -> None:
        # Five invalid attempts exhausts max_attempts=5 and raises ValueError
        inputs = ["A", "bad", "17"] * 5
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            with self.assertRaises(ValueError):
                create_applicant_profile([])


if __name__ == "__main__":
    unittest.main()