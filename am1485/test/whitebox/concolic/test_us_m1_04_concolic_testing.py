from __future__ import annotations

import unittest

from ingestion.applicant_input import (
    _parse_iso_date_strict,
    validate_financial_data,
)


def _valid_financial_payload() -> dict:
    return {
        "monthly_income": 3500.0,
        "monthly_expenses": 1500.0,
        "total_debt": 4000.0,
        "credit_limit": 10000.0,
        "current_balance": 1500.0,
        "accounts": [
            {
                "name": "Card A",
                "credit_limit": 5000.0,
                "current_balance": 1500.0,
                "opened": "2021-01-10",
                "closed": None,
            }
        ],
    }


class TestUSM104ConcolicTesting(unittest.TestCase):
    """Concolic seed-and-flip cases for validate_financial_data."""

    def test_non_dict_flip_to_valid_payload(self) -> None:
        """Seed non-dict (PC_1) -> flip to valid dict (PC_2)."""
        self.assertEqual(validate_financial_data("not-a-dict"), ["Financial data must be a dictionary."])
        self.assertEqual(validate_financial_data(_valid_financial_payload()), [])

    def test_closed_before_opened_flip_to_valid_order(self) -> None:
        """Seed closed < opened -> flip closed date to >= opened."""
        payload = _valid_financial_payload()
        payload["accounts"][0]["closed"] = "2020-12-31"
        errors = validate_financial_data(payload)
        self.assertTrue(any("earlier than 'opened'" in e for e in errors))

        payload["accounts"][0]["closed"] = "2022-05-01"
        self.assertEqual(validate_financial_data(payload), [])

    def test_parse_iso_date_strict_flip(self) -> None:
        """Seed impossible calendar date -> flip to valid ISO date."""
        self.assertIsNone(_parse_iso_date_strict("2026-02-30"))
        self.assertIsNotNone(_parse_iso_date_strict("2026-02-28"))


if __name__ == "__main__":
    unittest.main()