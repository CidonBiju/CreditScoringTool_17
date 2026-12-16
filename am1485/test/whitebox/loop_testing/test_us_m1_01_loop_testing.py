import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile


class TestUSM101LoopTesting(unittest.TestCase):
    """US-M1-01: Loop tests covering retry loop iterations and empty existing_ids."""

    def test_zero_existing_ids_and_single_iteration_success(self) -> None:
        # Loop executes once when valid data is entered immediately with no prior IDs
        inputs = ["Jane Doe", "APP-1001", "28"]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            applicant = create_applicant_profile([])

        self.assertEqual(applicant.applicant_id, "APP-1001")

    def test_multiple_retry_iterations_before_success(self) -> None:
        # Loop runs 3 times: duplicate ID, then bad age, then valid input
        inputs = [
            "Jane Doe",
            "APP-1001",
            "28",
            "Jane Doe",
            "APP-1002",
            "15",
            "Jane Doe",
            "APP-1002",
            "28",
        ]
        with patch("builtins.input", side_effect=inputs), patch("builtins.print"):
            applicant = create_applicant_profile(["APP-1001"])

        self.assertEqual(applicant.applicant_id, "APP-1002")


if __name__ == "__main__":
    unittest.main()