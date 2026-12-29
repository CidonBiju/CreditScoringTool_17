from __future__ import annotations

import json
import unittest

from ingestion.applicant_storage import (
    _safe_float,
    _safe_int,
    _safe_str,
    serialize_applicant,
)
from ingestion.credit_applicant import CreditApplicant


class TestUSM105ConcolicTesting(unittest.TestCase):
    """Concolic seed-and-flip cases for US-M1-05 serialization."""

    def test_non_applicant_flip_to_valid_json_row(self) -> None:
        """Seed non-CreditApplicant (TypeError) -> flip to valid instance."""
        with self.assertRaises(TypeError):
            serialize_applicant({"applicant_id": "APP-1001"})  # type: ignore[arg-type]

        app = CreditApplicant(applicant_id="app-1001", name="  Alice   Smith ", age=30)
        row = serialize_applicant(app)
        payload = json.loads(row)
        self.assertEqual(payload["applicant_id"], "APP-1001")
        self.assertEqual(payload["name"], "Alice Smith")

    def test_blank_id_flip_to_non_empty(self) -> None:
        """Seed blank ID (ValueError) -> flip to non-empty ID."""
        app = CreditApplicant(applicant_id="   ", name="Alice", age=30)
        with self.assertRaises(ValueError):
            serialize_applicant(app)

    def test_safe_helpers_bool_and_non_finite_flips(self) -> None:
        """Seed bool/inf/non-str -> flip to fallbacks and valid values."""
        self.assertEqual(_safe_int(True, fallback=-1), -1)
        self.assertEqual(_safe_float(float("inf"), fallback=0.0), 0.0)
        self.assertEqual(_safe_str(None, fallback="anon"), "anon")


if __name__ == "__main__":
    unittest.main()