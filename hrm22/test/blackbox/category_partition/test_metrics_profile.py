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


class TestMetricsProfileCategoryPartition(unittest.TestCase):


    # Acceptance criterion 1: fully valid applicant
    def test_fully_valid(self):
        result = profile()
        self.assertEqual(set(result), KEYS)
        self.assertTrue(all(result[k] is not None for k in KEYS))
        self.assertEqual(result["data_issues"], [])
        self.assertEqual(result["completeness"], "COMPLETE")
        self.assertEqual(result["dti"], 34.0)

    # Acceptance criterion 2: no payment records
    def test_no_payment_records(self):
        result = profile(payment_records=[])
        self.assertIsNone(result["payment_history"])
        self.assertIsNone(result["delinquency"])
        self.assertEqual(result["data_issues"], ["payment records missing"])
        self.assertEqual(result["completeness"], "PARTIAL")

    # Acceptance criterion 3: income 0 is caught, others still calculated
    def test_income_zero(self):
        result = profile(monthly_income=0)
        self.assertIsNone(result["dti"])
        self.assertEqual(result["data_issues"],
                         ["income: monthly_income must be greater than 0"])
        self.assertEqual(result["overall_utilisation"]["utilisation"], 24.0)

    # Acceptance criterion 4: income, accounts and payments missing
    def test_insufficient(self):
        result = profile(monthly_income=None, accounts=[], payment_records=[])
        self.assertEqual(result["completeness"], "INSUFFICIENT")
        self.assertTrue(result["thin_file"])

    # Acceptance criterion 5: applicant None raises
    def test_none_applicant(self):
        with self.assertRaises(ValueError):
            build_metrics_profile(None, TODAY)

    # Category: no accounts
    def test_no_accounts(self):
        result = profile(accounts=[])
        self.assertIsNone(result["overall_utilisation"])
        self.assertIsNone(result["recent_activity"])
        self.assertEqual(result["data_issues"], ["accounts missing"])

    # Category: invalid account data
    def test_invalid_accounts(self):
        result = profile(accounts=BAD_ACCOUNTS)
        self.assertIsNone(result["overall_utilisation"])
        self.assertIsNone(result["credit_history_age"])
        self.assertTrue(result["data_issues"][0].startswith("accounts:"))

    # Category: invalid search, account metrics still filled
    def test_invalid_search(self):
        result = profile(searches=[{"date": "2026-10-01", "kind": "medium"}])
        self.assertIsNone(result["recent_activity"])
        self.assertIsNotNone(result["overall_utilisation"])
        self.assertEqual(result["completeness"], "PARTIAL")

    # Category: unknown payment status
    def test_invalid_payments(self):
        result = profile(payment_records=["PAID"])
        self.assertIsNone(result["payment_history"])
        self.assertTrue(result["data_issues"][0].startswith("payment"))

    # Category: invalid public record
    def test_invalid_public_record(self):
        result = profile(public_records=[{"type": "ARREARS",
                                          "date": "2024-01-01"}])
        self.assertIsNone(result["negative_records"])
        self.assertEqual(len(result["data_issues"]), 1)

    # Category: empty public records and searches are not issues
    def test_empty_optional_sections(self):
        result = profile(public_records=[], searches=[])
        self.assertEqual(result["completeness"], "COMPLETE")
        self.assertEqual(result["negative_records"]["active_count"], 0)

    # Boundary value: exactly 2 issues is still PARTIAL
    def test_two_issues(self):
        result = profile(monthly_income=None, payment_records=[])
        self.assertEqual(result["completeness"], "PARTIAL")

    # Category: thin credit history
    def test_thin_file(self):
        result = profile(accounts=ACCOUNTS[:1])
        self.assertTrue(result["thin_file"])

    # Category: established credit history
    def test_not_thin_file(self):
        self.assertFalse(profile()["thin_file"])

    # Category: only cards go to per-card utilisation
    def test_card_filter(self):
        self.assertEqual(profile()["card_utilisation"]["highest_card_id"],
                         "C1")


if __name__ == "__main__":
    unittest.main()
