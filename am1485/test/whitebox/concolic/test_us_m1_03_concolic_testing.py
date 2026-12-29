from __future__ import annotations

import unittest
from unittest.mock import patch

from ingestion.applicant_input import (
    _prompt_amount,
    _prompt_iso_date,
    input_financial_data,
)


class TestUSM103ConcolicTesting(unittest.TestCase):
    """Concolic seed-and-flip cases for US-M1-03 input helpers."""

    def test_prompt_amount_negative_flip_to_rounded_float(self) -> None:
        """Seed -10.0 / nan -> flip to valid 1234.567 -> 1234.57."""
        with patch("builtins.input", side_effect=["-10.0", "nan", "1234.567"]):
            result = _prompt_amount("Amount: ", allow_zero=False, max_attempts=3)
        self.assertEqual(result, 1234.57)

    def test_prompt_iso_date_min_date_flip(self) -> None:
        """Seed date < min_date -> flip to >= min_date; then test allow_none."""
        with patch("builtins.input", side_effect=["2019-12-31", "2020-01-01"]):
            opened = _prompt_iso_date("Opened: ", min_date="2020-01-01", max_attempts=2)
        self.assertEqual(opened, "2020-01-01")

        with patch("builtins.input", side_effect=["none"]):
            closed = _prompt_iso_date("Closed: ", allow_none=True, min_date=opened)
        self.assertIsNone(closed)

    def test_input_financial_data_blank_account_flip_to_done(self) -> None:
        """Seed blank account label (PC_1) -> flip to 'done' (PC_2)."""
        prompts = [
            "3000", "1200", "5000", "10000", "2000",
            "   ",   # PC_1: blank warning, loops
            "done",  # PC_2: exits account loop
        ]
        with patch("builtins.input", side_effect=prompts):
            data = input_financial_data()
        self.assertEqual(data["monthly_income"], 3000.0)
        self.assertEqual(data["accounts"], [])


if __name__ == "__main__":
    unittest.main()