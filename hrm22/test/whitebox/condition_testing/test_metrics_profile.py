import unittest

from ingestion.credit_applicant import CreditApplicant
from metrics.financial_metrics import build_metrics_profile

TODAY = "2026-11-01"
KEYS = {"dti", "overall_utilisation", "card_utilisation", "credit_history_age",
        "recent_activity", "payment_history", "delinquency",
        "negative_records", "thin_file", "completeness", "data_issues"}


def account(acc_id, kind, balance, limit, opened):
    return {"id": acc_id, "type": kind, "balance": balance, "limit": limit,
            "status": "open", "opened": opened, "closed": None}


ACCOUNTS = [account("C1", "credit_card", 500, 2000, "2019-01-01"),
            account("L1", "personal_loan", 3000, 5000, "2021-06-01"),
            account("C2", "store_card", 100, 500, "2023-01-01")]
BAD_ACCOUNTS = [account("C1", "credit_card", 100, 0, "2025-01-01")]


def applicant(**changes):
    data = {"applicant_id": "A1", "name": "Test", "age": 30,
            "monthly_income": 3000.0, "housing_payment": 800.0,
            "loan_payments": 200.0, "card_balance": 600.0,
            "card_min_payment": 20.0, "accounts": ACCOUNTS,
            "payment_records": ["ON_TIME"] * 24,
            "public_records": [{"type": "CCJ", "date": "2022-03-01",
                                "satisfied": True}],
            "searches": [{"date": "2026-10-01", "kind": "hard"}]}
    data.update(changes)
    return CreditApplicant(**data)


def profile(**changes):
    return build_metrics_profile(applicant(**changes), TODAY)


class TestMetricsProfileConditions(unittest.TestCase):


    # Condition applicant is None: True
    def test_applicant_none_true(self):
        with self.assertRaises(ValueError):
            build_metrics_profile(None, TODAY)

    # Condition applicant is None: False
    def test_applicant_none_false(self):
        self.assertEqual(profile()["completeness"], "COMPLETE")

    # Condition monthly_income is None: True
    def test_income_none_true(self):
        self.assertEqual(profile(monthly_income=None)["data_issues"],
                         ["income missing"])

    # Condition monthly_income is None: False, DTI raises (except taken)
    def test_income_except(self):
        self.assertIsNone(profile(monthly_income=-5)["dti"])

    # Condition not accounts: True
    def test_no_accounts_true(self):
        self.assertIn("accounts missing", profile(accounts=[])["data_issues"])

    # Condition not accounts: False, account metrics raise
    def test_accounts_except(self):
        self.assertIsNone(profile(accounts=BAD_ACCOUNTS)
                          ["overall_utilisation"])

    # Searches raise inside the accounts branch
    def test_searches_except(self):
        result = profile(searches=[{"date": "2027-01-01", "kind": "hard"}])
        self.assertEqual(result["data_issues"],
                         ["searches: search dated in the future"])

    # Condition not records: True
    def test_no_payments_true(self):
        self.assertIsNone(profile(payment_records=[])["delinquency"])

    # Condition not records: False, payment metrics raise
    def test_payments_except(self):
        self.assertIsNone(profile(payment_records=["BAD"])["delinquency"])

    # Public records raise
    def test_public_records_except(self):
        result = profile(public_records=[{"type": "CCJ",
                                          "date": "2030-01-01"}])
        self.assertIsNone(result["negative_records"])

    # Compound condition history is None or thin: True/-
    def test_thin_history_none(self):
        self.assertTrue(profile(accounts=[])["thin_file"])

    # Compound condition: False/True
    def test_thin_history_thin(self):
        self.assertTrue(profile(accounts=ACCOUNTS[:2])["thin_file"])

    # Compound condition: False/False
    def test_thin_history_established(self):
        self.assertFalse(profile()["thin_file"])

    # Condition not issues / len(issues) <= 2: every outcome
    def test_completeness_conditions(self):
        self.assertEqual(profile()["completeness"], "COMPLETE")
        self.assertEqual(profile(payment_records=[])["completeness"],
                         "PARTIAL")
        self.assertEqual(profile(monthly_income=None, accounts=[],
                                 payment_records=[])["completeness"],
                         "INSUFFICIENT")


if __name__ == "__main__":
    unittest.main()
