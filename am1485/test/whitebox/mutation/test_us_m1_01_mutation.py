import unittest
from unittest.mock import patch

from ingestion.applicant_input import create_applicant_profile


class TestUSM101Mutation(unittest.TestCase):
    """US-M1-01: Mutation-focused tests targeting retry count, ID casing, and error output."""

    def test_kills_attempt_limit_and_duplicate_id_mutants(self) -> None:
        # Mutants changing max_attempts (< vs <= or off-by-one) would fail either test
        inputs_five_bad = ["A", "bad", "15"] * 5
        with patch("builtins.input", side_effect=inputs_five_bad), patch("builtins.print"):
            with self.assertRaises(ValueError):
                create_applicant_profile([])

        # Mutants skipping ID normalisation or duplicate check would accept "app-1001"
        inputs_dup = ["Jane Doe", "app-1001", "30", "Jane Doe", "APP-1009", "30"]
        with patch("builtins.input", side_effect=inputs_dup), patch("builtins.print") as mock_print:
            applicant = create_applicant_profile(["APP-1001"])

        self.assertEqual(applicant.applicant_id, "APP-1009")
        printed_messages = " ".join(
            str(call.args[0]) for call in mock_print.call_args_list if call.args
        )
        self.assertIn("APP-1001", printed_messages)


if __name__ == "__main__":
    unittest.main()