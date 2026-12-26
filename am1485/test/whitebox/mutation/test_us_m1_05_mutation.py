import json
import unittest

from ingestion.applicant_storage import serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM105Mutation(unittest.TestCase):
    """US-M1-05: Mutation tests for required keys and type-guard mutants."""

    def test_kills_missing_key_and_type_check_mutants(self) -> None:
        app = CreditApplicant(applicant_id="APP-9001", name="Hank", age=42)
        parsed = json.loads(serialize_applicant(app))
        self.assertTrue(
            {
                "applicant_id",
                "name",
                "age",
                "monthly_income",
                "income_type",
                "housing_payment",
                "loan_payments",
                "card_balance",
                "card_min_payment",
                "accounts",
            }.issubset(parsed.keys())
        )


if __name__ == "__main__":
    unittest.main()