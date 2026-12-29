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


class TestMetricsProfileStatementBranch(unittest.TestCase):


    # Branch: applicant None raises
    def test_none(self):
        with self.assertRaises(ValueError):
            build_metrics_profile(None, TODAY)

    # Branches: every section valid, COMPLETE
    def test_all_valid(self):
        self.assertEqual(profile()["completeness"], "COMPLETE")

    # Branches: every section missing, INSUFFICIENT
    def test_all_missing(self):
        result = profile(monthly_income=None, accounts=[], payment_records=[])
        self.assertEqual(result["data_issues"],
                         ["income missing", "accounts missing",
                          "payment records missing"])

    # Branches: every except clause taken
    def test_all_invalid(self):
        result = profile(monthly_income=0, accounts=BAD_ACCOUNTS,
                         searches=[{"date": "2026-10-01", "kind": "x"}],
                         payment_records=["PAID"],
                         public_records=[{"type": "X", "date": "2024-01-01"}])
        self.assertEqual(len(result["data_issues"]), 5)

    # Branch: 1-2 issues gives PARTIAL
    def test_partial(self):
        self.assertEqual(profile(payment_records=[])["completeness"],
                         "PARTIAL")


if __name__ == "__main__":
    unittest.main()
