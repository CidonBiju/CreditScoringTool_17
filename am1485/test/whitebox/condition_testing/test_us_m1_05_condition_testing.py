import json
import unittest

from ingestion.applicant_storage import serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM105ConditionTesting(unittest.TestCase):
    """US-M1-05: Condition tests for bool/nan/inf and non-list accounts."""

    def test_bool_and_non_finite_values_fall_back_safely(self) -> None:
        app = CreditApplicant(applicant_id="APP-4001", name="Dan", age=33)
        app.age = True  # bool must not be treated as int 1
        app.monthly_income = float("nan")
        app.monthly_expenses = float("inf")
        app.accounts = "not-a-list"

        parsed = json.loads(serialize_applicant(app))
        self.assertEqual(parsed["age"], 0)
        self.assertEqual(parsed["monthly_income"], 0.0)
        self.assertEqual(parsed["monthly_expenses"], 0.0)
        self.assertEqual(parsed["accounts"], [])


if __name__ == "__main__":
    unittest.main()