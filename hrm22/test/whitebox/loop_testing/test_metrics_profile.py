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



def cards(n):
    return [account(f"C{i}", "credit_card", 100, 1000, "2020-01-01")
            for i in range(n)]


class TestMetricsProfileLoop(unittest.TestCase):


    # Loop testing: 0 cards kept (only a loan)
    def test_zero_cards(self):
        loan = [account("L1", "personal_loan", 100, 1000, "2020-01-01")]
        self.assertIsNone(profile(accounts=loan)["card_utilisation"]
                          ["highest_pct"])

    # Loop testing: 1 card
    def test_one_card(self):
        self.assertTrue(profile(accounts=cards(1))["card_utilisation"]
                        ["highest_pct"] == 10.0)

    # Loop testing: 2 cards
    def test_two_cards(self):
        self.assertEqual(profile(accounts=cards(2))["card_utilisation"]
                         ["highest_card_id"], "C0")

    # Loop testing: typical number (m = 5) mixed with loans
    def test_typical_cards(self):
        mixed = cards(5) + [account("L1", "personal_loan", 0, 1, "2020-01-01")]
        result = profile(accounts=mixed)
        self.assertEqual(result["credit_history_age"]["oldest_months"], 82)
        self.assertEqual(result["card_utilisation"]["highest_pct"], 10.0)

    # Loop testing: n - 1, n and n + 1 cards (n = 20)
    def test_large_cards(self):
        for n in (19, 20, 21):
            with self.subTest(n=n):
                result = profile(accounts=cards(n))
                self.assertEqual(result["overall_utilisation"]
                                 ["utilisation"], 10.0)


if __name__ == "__main__":
    unittest.main()
