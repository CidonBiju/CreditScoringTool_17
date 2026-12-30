"""Concolic testing for US-M1-03 (input_financial_data & prompt helpers).

Technique: White-box concolic testing (negating numeric, finiteness,
date-format, and min-date guards). Cross-reference:
evidence/am1485/symbolic_concolic_research.md.
"""

from __future__ import annotations

import unittest
from unittest.mock import patch

from ingestion.applicant_input import (
    _prompt_amount,
    _prompt_iso_date,
    input_financial_data,
)


def _financial_inputs(
    *,
    monthly_income: str = "3000",
    income_type: str = "",
    housing_payment: str = "900",
    loan_payments: str = "150",
    monthly_expenses: str = "1200",
    total_debt: str = "5000",
    credit_limit: str = "10000",
    current_balance: str = "2000",
    card_min_payment: str = "100",
    accounts: list[str] | None = None,
) -> list[str]:
    base = [
        monthly_income,
        income_type,
        housing_payment,
        loan_payments,
        monthly_expenses,
        total_debt,
        credit_limit,
        current_balance,
        card_min_payment,
    ]
    if accounts is not None:
        base.extend(accounts)
    return base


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
        prompts = _financial_inputs(accounts=["   ", "done", "done"])
        with patch("builtins.input", side_effect=prompts):
            data = input_financial_data()
        self.assertEqual(data["monthly_income"], 3000.0)
        self.assertEqual(data["income_type"], "salaried")
        self.assertEqual(data["housing_payment"], 900.0)
        self.assertEqual(data["loan_payments"], 150.0)
        self.assertEqual(data["card_min_payment"], 100.0)
        self.assertEqual(data["accounts"], [])


if __name__ == "__main__":
    unittest.main()