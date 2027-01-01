import unittest
from unittest.mock import patch

from ingestion.applicant_input import input_financial_data


class TestUSM103LoopTesting(unittest.TestCase):
    """US-M1-03: Loop tests covering 0, 1, and multiple iterations of the account entry loop."""

    def test_zero_accounts_and_multiple_accounts_loop_iterations(self) -> None:
        zero_acc_inputs = [
            "2000", "", "800", "0", "800", "0", "3000", "100", "25", "done", "done"
        ]
        with patch("builtins.input", side_effect=zero_acc_inputs), patch("builtins.print"):
            data_zero = input_financial_data()
        self.assertEqual(len(data_zero["accounts"]), 0)

        multi_acc_inputs = [
            "4500", "", "1200", "300", "1500", "2000", "12000", "2000", "100",
            "Card A", "", "7000", "1200", "2019-06-01", "none", "",
            "Card B", "credit_card", "5000", "800", "2020-11-01", "2023-03-15", "closed",
            "done", "done", "done",
        ]
        with patch("builtins.input", side_effect=multi_acc_inputs), patch("builtins.print"):
            data_multi = input_financial_data()
        self.assertEqual(len(data_multi["accounts"]), 2)
        self.assertEqual(data_multi["accounts"][0]["closed"], None)
        self.assertEqual(data_multi["accounts"][0]["status"], "open")
        self.assertEqual(data_multi["accounts"][1]["closed"], "2023-03-15")
        self.assertEqual(data_multi["accounts"][1]["status"], "closed")


if __name__ == "__main__":
    unittest.main()