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


class TestMetricsProfileMutation(unittest.TestCase):


    # Kills SVR mutant: raise for None applicant removed
    def test_none_raises(self):
        with self.assertRaises(ValueError):
            build_metrics_profile(None, TODAY)

    # Kills ROR mutant: is None -> is not None for income
    def test_income_present(self):
        self.assertEqual(profile()["dti"], 34.0)

    # Kills SVR mutant: "income missing" issue removed
    def test_income_missing_issue(self):
        self.assertEqual(profile(monthly_income=None)["data_issues"],
                         ["income missing"])

    # Kills mutant: DTI arguments swapped (balance and minimum payment)
    def test_dti_arguments(self):
        self.assertEqual(profile(card_balance=1000, card_min_payment=0)
                         ["dti"], 34.33)

    # Kills COR mutant: not accounts -> accounts
    def test_accounts_used(self):
        self.assertEqual(profile()["overall_utilisation"]["utilisation"],
                         24.0)

    # Kills SVR mutant: profile.update(account_metrics) removed
    def test_account_metrics_stored(self):
        self.assertEqual(profile()["credit_history_age"]["oldest_months"],
                         94)

    # Kills CRP mutant: store_card removed from CARD_TYPES
    def test_store_card_kept(self):
        self.assertEqual(profile()["card_utilisation"]["cards_over_30"], 0)
        store = [account("S1", "store_card", 400, 500, "2020-01-01")]
        self.assertEqual(profile(accounts=store)["card_utilisation"]
                         ["highest_card_id"], "S1")

    # Kills mutant: loans passed to per-card analysis
    def test_loan_not_a_card(self):
        loan = [account("L1", "personal_loan", 900, 1000, "2020-01-01")]
        self.assertIsNone(profile(accounts=loan)["card_utilisation"]
                          ["highest_card_id"])

    # Kills mutant: searches or [] -> searches (None searches)
    def test_searches_none(self):
        person = applicant()
        person.searches = None
        self.assertEqual(build_metrics_profile(person, TODAY)
                         ["recent_activity"]["hard_searches_12m"], 0)

    # None public records are treated as an empty list
    def test_public_records_none(self):
        person = applicant()
        person.public_records = None
        self.assertEqual(build_metrics_profile(person, TODAY)
                         ["negative_records"]["active_count"], 0)

    # Kills SVR mutant: profile.update(payment_metrics) removed
    def test_payment_metrics_stored(self):
        self.assertEqual(profile()["payment_history"]["consistency_score"],
                         100.0)

    # Kills ROR mutant: len(issues) <= 2 -> < 2
    def test_two_issues_partial(self):
        self.assertEqual(profile(monthly_income=None, payment_records=[])
                         ["completeness"], "PARTIAL")

    # Kills ROR mutant: len(issues) <= 2 -> <= 3
    def test_three_issues_insufficient(self):
        self.assertEqual(profile(monthly_income=None, accounts=[],
                                 payment_records=[])["completeness"],
                         "INSUFFICIENT")

    # Kills COR mutant: not issues -> issues
    def test_complete(self):
        self.assertEqual(profile()["completeness"], "COMPLETE")

    # Kills COR mutant: or -> and in thin_file
    def test_thin_file_no_accounts(self):
        self.assertTrue(profile(accounts=[])["thin_file"])

    # Kills mutant: thin_file forced True
    def test_not_thin(self):
        self.assertFalse(profile()["thin_file"])

    # Kills mutant: issues not returned
    def test_issue_messages(self):
        self.assertEqual(profile(payment_records=["X"])["data_issues"],
                         ["payment records: Unknown payment status: X"])


if __name__ == "__main__":
    unittest.main()
