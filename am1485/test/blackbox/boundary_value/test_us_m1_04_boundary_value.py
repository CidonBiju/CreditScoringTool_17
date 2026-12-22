import unittest

from ingestion.applicant_input import validate_financial_data


def _valid_payload() -> dict:
    return {
        "monthly_income": 3000.0,
        "monthly_expenses": 1200.0,
        "total_debt": 5000.0,
        "credit_limit": 10000.0,
        "current_balance": 1500.0,
        "accounts": [],
    }


class TestUSM104BoundaryValue(unittest.TestCase):
    """US-M1-04: Boundary value tests for zero, negative, and maximum financial amounts."""

    def test_zero_and_exact_upper_bounds_pass(self) -> None:
        data = {
            "monthly_income": 0.0,
            "monthly_expenses": 1_000_000.0,
            "total_debt": 0.0,
            "credit_limit": 10_000_000.0,
            "current_balance": 0.0,
            "accounts": [],
        }
        self.assertEqual(validate_financial_data(data), [])

    def test_just_below_zero_and_above_max_fail(self) -> None:
        neg = _valid_payload()
        neg["monthly_income"] = -0.01
        self.assertNotEqual(validate_financial_data(neg), [])

        over = _valid_payload()
        over["total_debt"] = 10_000_000.01
        self.assertNotEqual(validate_financial_data(over), [])

    def test_closed_date_equal_to_opened_date_boundary_passes(self) -> None:
        data = _valid_payload()
        data["accounts"] = [
            {
                "name": "Same Day Card",
                "credit_limit": 1000.0,
                "current_balance": 0.0,
                "opened": "2022-05-10",
                "closed": "2022-05-10",
            }
        ]
        self.assertEqual(validate_financial_data(data), [])


if __name__ == "__main__":
    unittest.main()